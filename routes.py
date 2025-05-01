from flask import render_template, request, redirect, url_for, flash, session, jsonify
from app import app
from models import UPLOAD_FOLDER,allowed_file, check_login_attempts, update_login_attempts, get_user_by_username,save_ai_words,add_review,get_user_points, add_user, verify_user, get_user_by_email, update_password, store_reset_code, verify_reset_code,save_story, send_reset_email, generate_words,update_draft, jsonify, cursor, db_connection
from functools import wraps
import random
import os
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash
import re
from better_profanity import profanity
import bleach

# Default route
@app.route('/')
def default():
    return redirect(url_for('about'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    app.logger.debug("Login route hit - checking rate limit")  # Debugging
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        # Check if the user has too many failed attempts
        user = get_user_by_email(email)
        
        if user:
            # Check if login attempts should be blocked
            if not check_login_attempts(user['id']):
                flash('Your account is temporarily locked due to multiple failed login attempts. Please try again later.', 'danger')
                return render_template('login.html')

            # Proceed to verify user credentials
            user = verify_user(email, password)

            if user:  # Ensure user is not None before proceeding
                # Reset login attempts on successful login
                update_login_attempts(user['id'], success=True)
                
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['is_admin'] = user['is_admin']
                return redirect(url_for('home'))
            else:
                # Increment failed attempts on invalid login
                if user:
                    update_login_attempts(user['id'], success=False)

                flash('Invalid email or password', 'danger')

    return render_template('login.html')



def check_login_attempts(user_id):
    query = "SELECT attempts, last_attempt FROM login_attempts WHERE user_id = %s"
    cursor.execute(query, (user_id,))
    result = cursor.fetchone()

    if result:
        attempts = result['attempts']
        last_attempt = result['last_attempt']

        # Block login if attempts >= 5 and the last attempt was less than 5 minutes ago
        if attempts >= 5 and (datetime.now() - last_attempt) < timedelta(minutes=5):
            return False
    return True


# Registration route
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # Get form data and sanitize
        first_name = bleach.clean(request.form['first_name'], tags=[], strip=True)
        last_name = bleach.clean(request.form['last_name'], tags=[], strip=True)
        username = bleach.clean(request.form['Name'], tags=[], strip=True)
        email = bleach.clean(request.form['Email-Two-2'], tags=[], strip=True)
        password = request.form['Password-Two-2']  # Hash below, no need to bleach this

        # Check for duplicate email or username
        if get_user_by_email(email) or get_user_by_username(username):
            flash("Username or email already exists. Please choose a different one.", "error")
            return redirect(url_for('register'))

        # ✅ Secure: hash the password before storing
        hashed_pw = generate_password_hash(password)

        # Save user
        add_user(first_name, last_name, username, email, hashed_pw)

        flash("Account created successfully! You may now log in.", "success")
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/home')
def home():
    # Fetch top 3 users for homepage display
    query = """
        SELECT id, username, first_name, last_name, profile_pic, bio, points_earned
        FROM users
        ORDER BY points_earned DESC
        LIMIT 3;
    """
    cursor.execute(query)
    top_users = cursor.fetchall()

    # ✅ Set the logged-in user's profile_pic in session (if logged in)
    if 'username' in session:
        user_query = "SELECT profile_pic FROM users WHERE username = %s"
        cursor.execute(user_query, (session['username'],))
        user_result = cursor.fetchone()
        if user_result:
            session['profile_pic'] = (
                user_result['profile_pic'] if user_result['profile_pic'] else 'profile_pics/default.png'
            )

    # Debugging: Print the top_users to ensure data is fetched correctly
    print("Top Users Data:", top_users)

    return render_template('home.html', top_users=top_users)



# Write a Story route
@app.route('/step1', methods=['GET'])
def step1():
    if 'user_id' not in session:
        return redirect(url_for('login'))  # Ensure the user is logged in
    
    # Clear any existing story session data
    for key in ['genre', 'difficulty', 'title', 'description', 'content', 'draft_id', 'ai_words']:
        session.pop(key, None)

    session['came_from_step1_or_2'] = True  # Mark that we are coming from Step 1

    genre = request.args.get('genre')
    difficulty = request.args.get('difficulty')

    if genre and difficulty:
        # 🔐 Sanitize user selections
        clean_genre = bleach.clean(genre, tags=[], strip=True)
        clean_difficulty = bleach.clean(difficulty, tags=[], strip=True)

        session['genre'] = clean_genre
        session['difficulty'] = clean_difficulty
        return redirect(url_for('step2'))
    
    return render_template('step1.html')



@app.route('/step2', methods=['GET'])
def step2():
    if 'user_id' not in session:
        return redirect(url_for('login'))  # Ensure the user is logged in

    session['came_from_step1_or_2'] = True  # Mark that we are coming from Step 2

    title = request.args.get('title')
    description = request.args.get('description')

    if title and description:
        # 🔐 Sanitize both inputs before storing in session
        clean_title = bleach.clean(title, tags=[], strip=True)
        clean_description = bleach.clean(description, tags=[], strip=True)

        session['title'] = clean_title
        session['description'] = clean_description
        return redirect(url_for('step3'))

    return render_template('step2.html')



@app.route('/step3', methods=['GET', 'POST'])
def step3():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    genre = session.get('genre', 'romance')
    difficulty = session.get('difficulty', 'easy')

    if 'ai_words' not in session:
        genre = session.get('genre', 'romance')
        difficulty = session.get('difficulty', 'easy')
        raw_words = generate_words(genre, difficulty)
        ai_words = [word.split('. ', 1)[1].capitalize() if '. ' in word else word.capitalize() for word in raw_words]
        session['ai_words'] = ai_words

    words = session["ai_words"]
    words = [word.split('. ', 1)[1].capitalize() if '. ' in word else word.capitalize() for word in words]

    response = {"status": "success", "message": ""}

    if request.method == 'POST':
        raw_content = request.form.get('content')
        content = bleach.clean(raw_content, tags=[], strip=True)  # 🔐 Clean content

        save_draft_flag = request.form.get('save_draft')
        save_story_flag = request.form.get('save_story')
        draft_id = session.get('draft_id')

        if save_story_flag:
            words_used = sum(1 for word in words if word.lower() in content.lower())
            min_char_limit = 500
            if len(content.strip()) < min_char_limit:
                flash(f"Your story must be at least {min_char_limit} characters long.", "error")
                return render_template('step3.html', content=raw_content, words=words)

            if profanity.contains_profanity(content):
                flash("Your story contains inappropriate language. Please revise and try again.", "error")
                return render_template('step3.html', content=raw_content, words=words)

            if words_used < 10:
                response["status"] = "error"
                response["message"] = f"You must use all 10 AI words in your story before submitting!"
                flash(response["message"], "error")
                return render_template('step3.html', content=raw_content, words=words)

        if content:
            user_id = session['user_id']
            genre = session.get('genre')
            difficulty = session.get('difficulty')
            title = session.get('title')
            description = session.get('description')

            if save_draft_flag:
                if draft_id:
                    update_draft(draft_id, genre, difficulty, title, description, content)
                    print("I am editing an old Draft")
                else:
                    draft_id = save_story(user_id, genre, difficulty, title, description, content, is_draft=True)
                    print("This is a new Draft")

                save_ai_words(draft_id, words)
                clear_story_session()
                return redirect(url_for('UserDraft'))

            elif save_story_flag:
                story_id = save_story(user_id, genre, difficulty, title, description, content, is_draft=False)
                save_ai_words(story_id, words)
                clear_story_session()
                return redirect(url_for('UserProfile'))

    return render_template('step3.html', content=session.get('content', ''), words=words)


def clear_story_session():
    for key in ['ai_words', 'genre', 'difficulty', 'title', 'description', 'content', 'draft_id']:
        session.pop(key, None)



@app.route('/check-words', methods=['POST'])
def check_words():
    import re

    story_text = request.json.get('story', "").lower().strip()
    ai_words = session.get("ai_words", [])

    print("✅ Received Story Text:", story_text)
    print("✅ AI Words from session:", ai_words)

    if not ai_words:
        print("❌ Error: AI words missing from session!")
        return jsonify({"error": "AI words not found"}), 400

    used_words = []
    for word in ai_words:
        pattern = rf'\b{re.escape(word.lower())}\b'
        if re.search(pattern, story_text):
            used_words.append(word)

    print(f"✅ Words Matched: {len(used_words)}/{len(ai_words)}")
    print("✅ Used Words:", used_words)

    return jsonify({
        "words_used": len(used_words),
        "total_words": len(ai_words),
        "used_words": used_words
    })




@app.route('/edit_draft/<int:draft_id>', methods=['GET', 'POST'])
def edit_draft(draft_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))  # Ensure the user is logged in

    user_id = session['user_id']
    try:

        # Fetch the draft details
        draft_query = """
            SELECT genre, difficulty, title, description, content 
            FROM stories 
            WHERE id = %s AND user_id = %s AND is_draft = TRUE
        """
        cursor.execute(draft_query, (draft_id, user_id))
        draft = cursor.fetchone()

        if draft is None:
            return "Draft not found", 404

        # Store draft details in the session
        session['genre'] = draft['genre']
        session['difficulty'] = draft['difficulty']
        session['title'] = draft['title']
        session['description'] = draft['description']
        session['content'] = draft['content']  # Include the story content
        session['draft_id'] = draft_id  # Store draft ID for updates

        # Redirect to step3 for editing
        return redirect(url_for('step3'))
    except Exception as e:
        app.logger.error(f"Error loading draft: {e}")
        return "An error occurred while loading the draft.", 500


@app.route('/read/<int:story_id>')
def read(story_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))  # Ensure the user is logged in

    # Fetch story details
    query = """
        SELECT stories.id, stories.title, stories.description, stories.content, stories.genre, stories.difficulty,
               users.id AS user_id, users.username AS author_name
        FROM stories 
        JOIN users ON stories.user_id = users.id 
        WHERE stories.id = %s
    """
    cursor.execute(query, (story_id,))
    story = cursor.fetchone()  # Ensure you're using a DictCursor for dictionary results

    if story is None:
        return "Story not found", 404

    # Fetch AI-generated words for this story
    ai_words_query = """
        SELECT word1, word2, word3, word4, word5, word6, word7, word8, word9, word10 
        FROM AI_words 
        WHERE story_id = %s
    """
    cursor.execute(ai_words_query, (story_id,))
    ai_words_result = cursor.fetchone()

    # Convert fetched words into a list (excluding None values)
    ai_words = [word for word in ai_words_result.values() if word] if ai_words_result else []

    # Fetch reviews and replies for the story
    reviews_query = """
        SELECT reviews.id, reviews.comment, reviews.rating, reviews.user_id, 
            users.username, reviews.parent_review_id
        FROM reviews 
        JOIN users ON reviews.user_id = users.id 
        WHERE reviews.story_id = %s
        ORDER BY reviews.id DESC
    """
    cursor.execute(reviews_query, (story_id,))
    reviews = cursor.fetchall()

    # Organize reviews into a nested structure
    reviews_by_parent = {}
    for review in reviews:
        parent_id = review['parent_review_id'] if review['parent_review_id'] else 'root'
        if parent_id not in reviews_by_parent:
            reviews_by_parent[parent_id] = []
        reviews_by_parent[parent_id].append(review)

    return render_template(
        'read.html',
        story=story,
        reviews_by_parent=reviews_by_parent,
        story_id=story_id,
        ai_words=ai_words,
        user_id=session['user_id']  # ✅ THIS IS CRUCIAL
    )


@app.route('/edit_review/<int:review_id>', methods=['GET', 'POST'])
def edit_review(review_id):
    cursor.execute("SELECT * FROM reviews WHERE id = %s", (review_id,))
    review = cursor.fetchone()

    if review['user_id'] != session['user_id']:
        return "Unauthorized", 403

    if request.method == 'POST':
        raw_comment = request.form['comment']
        clean_comment = bleach.clean(raw_comment, tags=[], strip=True)

        update_query = "UPDATE reviews SET comment = %s WHERE id = %s"
        cursor.execute(update_query, (clean_comment, review_id))
        db_connection.commit()

        return redirect(request.referrer or url_for('read', story_id=review['story_id']))

    return render_template('edit_review.html', review=review)

@app.route('/delete_review/<int:review_id>', methods=['POST'])
def delete_review(review_id):
    cursor.execute("SELECT user_id, story_id FROM reviews WHERE id = %s", (review_id,))
    review = cursor.fetchone()

    if not review or review['user_id'] != session['user_id']:
        return "Unauthorized", 403

    # First, delete any replies to this review
    cursor.execute("DELETE FROM reviews WHERE parent_review_id = %s", (review_id,))
    
    # Then delete the review itself
    cursor.execute("DELETE FROM reviews WHERE id = %s", (review_id,))
    db_connection.commit()

    return redirect(request.referrer or url_for('read', story_id=review['story_id']))


# Write a review route
@app.route('/story/<int:story_id>/review', methods=['POST'])
def leave_review(story_id):
    if request.content_type == 'application/json':
        data = request.json
    else:
        data = request.form

    user_id = session['user_id']
    raw_comment = data.get('comment')
    clean_comment = bleach.clean(raw_comment, tags=[], strip=True)
    rating = data.get('rating')

    add_review(user_id, story_id, clean_comment, rating)
    return redirect(url_for('read', story_id=story_id))


@app.route('/story/<int:story_id>/review/reply/<int:parent_review_id>', methods=['POST'])
def reply_to_review(story_id, parent_review_id):
    if request.content_type == 'application/json':
        data = request.json
    else:
        data = request.form

    user_id = session['user_id']
    raw_comment = data.get('comment')
    clean_comment = bleach.clean(raw_comment, tags=[], strip=True)
    rating = data.get('rating')

    add_review(user_id, story_id, clean_comment, rating, parent_review_id)
    return redirect(url_for('read', story_id=story_id))



UPLOAD_FOLDER = os.path.join('static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session.get('user_id')

    if request.method == 'POST':
        # Get form data
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        username = request.form.get('username')
        bio = request.form.get('bio')

        profile_pic_filename = None
        # Check if a file was uploaded
        if 'profile_picture' in request.files:
            file = request.files['profile_picture']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                profile_pic_filename = filename

        # Build the SQL query based on whether a profile picture was uploaded
        if profile_pic_filename:
            query = """
                UPDATE users 
                SET first_name = %s, last_name = %s, username = %s, bio = %s, profile_pic = %s
                WHERE id = %s
            """
            cursor.execute(query, (first_name, last_name, username, bio, profile_pic_filename, user_id))
        else:
            query = """
                UPDATE users 
                SET first_name = %s, last_name = %s, username = %s, bio = %s
                WHERE id = %s
            """
            cursor.execute(query, (first_name, last_name, username, bio, user_id))

        db_connection.commit()
        session['username'] = username

        return redirect(url_for('UserProfile', user_id=user_id))

   # Fetch current user settings to prefill the form
    user_id = session.get('user_id')
    query = "SELECT first_name, last_name, username, bio, profile_pic FROM users WHERE id = %s"
    cursor.execute(query, (user_id,))
    user = cursor.fetchone()


    return render_template('settings.html', user=user)

# Story Dashboard route

@app.route('/dashboard')
def dashboard():
    name_filter = request.args.get('name', '')
    genre_filter = request.args.get('field', '')
    difficulty_filter = request.args.get('difficulty', '')
    page = request.args.get('page', 1, type=int)
    per_page = 10  # Number of stories per page

    # Base query
    query = """
        SELECT stories.id, stories.title, stories.genre, stories.description, 
               stories.difficulty, users.id AS user_id, users.username AS author_name
        FROM stories
        JOIN users ON stories.user_id = users.id
        WHERE stories.is_draft = FALSE
    """
    params = []

    # Apply combined search (story title + author name)
    if name_filter:
        query += """
            AND (
                stories.title LIKE %s OR
                users.username LIKE %s OR
                users.first_name LIKE %s OR
                users.last_name LIKE %s
            )
        """
        params.extend([f"%{name_filter}%"] * 4)

    # Genre filter
    if genre_filter:
        query += " AND stories.genre = %s"
        params.append(genre_filter)

    # Difficulty filter
    if difficulty_filter:
        query += " AND LOWER(stories.difficulty) = LOWER(%s)"
        params.append(difficulty_filter)

    # Add pagination
    query += " ORDER BY stories.id DESC LIMIT %s OFFSET %s"
    params.extend([per_page, (page - 1) * per_page])

    cursor.execute(query, params)
    stories = cursor.fetchall()

    # Total count for pagination
    count_query = """
        SELECT COUNT(*) 
        FROM stories 
        JOIN users ON stories.user_id = users.id 
        WHERE stories.is_draft = FALSE
    """
    count_params = []

    if name_filter:
        count_query += """
            AND (
                stories.title LIKE %s OR
                users.username LIKE %s OR
                users.first_name LIKE %s OR
                users.last_name LIKE %s
            )
        """
        count_params.extend([f"%{name_filter}%"] * 4)

    if genre_filter:
        count_query += " AND stories.genre = %s"
        count_params.append(genre_filter)

    if difficulty_filter:
        count_query += " AND LOWER(stories.difficulty) = LOWER(%s)"
        count_params.append(difficulty_filter)

    cursor.execute(count_query, count_params)
    total_stories = cursor.fetchone()['COUNT(*)']
    total_pages = (total_stories + per_page - 1) // per_page

    return render_template(
        'dashboard.html',
        stories=stories,
        page=page,
        total_pages=total_pages
    )




# User Profile route
@app.route('/UserDraft')
def UserDraft():
    if 'user_id' not in session:
        return redirect(url_for('login'))  # Redirect if not logged in

    user_id = session['user_id']
    try:
        # Fetch drafts for the logged-in user
        drafts_query = """
            SELECT id, title, description 
            FROM stories 
            WHERE user_id = %s AND is_draft = TRUE
        """
        cursor.execute(drafts_query, (user_id,))
        drafts = cursor.fetchall()

    except Exception as e:
        app.logger.error(f"Error fetching drafts: {e}")
        return "An error occurred while fetching your drafts.", 500

    return render_template('UserDraft.html', drafts=drafts)


# User Profile route
@app.route('/user_profile', methods=['GET', 'POST'])
@app.route('/user_profile/<int:user_id>', methods=['GET', 'POST'])
def UserProfile(user_id=None):
    if user_id is None:
        user_id = session.get('user_id')
        if not user_id:
            return redirect(url_for('login'))

    current_user_id = session.get('user_id')

    # Fetch user details from the database, including profile picture URL
    user_query = """
        SELECT id, username, bio, points_earned, profile_pic
        FROM users 
        WHERE id = %s
    """
    cursor.execute(user_query, (user_id,))
    user = cursor.fetchone()

    if user is None:
        return "User not found", 404

    # Fetch user stories and followers
    stories_query = """
        SELECT id, title, description, difficulty, genre
        FROM stories
        WHERE user_id = %s AND is_draft = 0
    """
    cursor.execute(stories_query, (user_id,))
    stories = cursor.fetchall()

    followers_query = """
        SELECT users.id, users.username 
        FROM followers
        JOIN users ON followers.follower_id = users.id
        WHERE followers.followed_id = %s
    """
    cursor.execute(followers_query, (user_id,))
    followers = cursor.fetchall()

    # Fetch users that the viewed profile user (user_id) is following
    following_query = """
        SELECT users.id, users.username 
        FROM followers
        JOIN users ON followers.followed_id = users.id
        WHERE followers.follower_id = %s
    """
    cursor.execute(following_query, (user_id,))  # Change current_user_id to user_id
    following = cursor.fetchall()

    # Check if the current user is following this user
    follow_status_query = """
        SELECT 1 FROM followers 
        WHERE follower_id = %s AND followed_id = %s
    """
    cursor.execute(follow_status_query, (current_user_id, user_id))
    is_following = cursor.fetchone() is not None

    # Get the user's points from the get_user_points function
    user_points = get_user_points(user_id)

    # Return the profile page with user data, stories, followers, following, and points
    return render_template(
        'UserProfile.html',
        user=user,
        stories=stories,
        followers=followers,
        following=following,  # Pass following list of the viewed user to the template
        current_user_id=current_user_id,
        is_following=is_following,
        user_points=user_points  # Pass calculated points to the template
    )

@app.route('/follow/<int:followed_id>', methods=['POST'])
def follow_user(followed_id):
    follower_id = session.get('user_id')
    if not follower_id:
        return redirect(url_for('login'))  # Ensure user is logged in

    # Check if the user is already followed
    follow_check_query = """
        SELECT 1 FROM followers WHERE follower_id = %s AND followed_id = %s
    """
    cursor.execute(follow_check_query, (follower_id, followed_id))
    already_followed = cursor.fetchone()

    if not already_followed:
        # Add follow record to the database
        follow_query = """
            INSERT INTO followers (follower_id, followed_id) VALUES (%s, %s)
        """
        cursor.execute(follow_query, (follower_id, followed_id))
        db_connection.commit()

    return redirect(url_for('UserProfile', user_id=followed_id))


@app.route('/unfollow/<int:followed_id>', methods=['POST'])
def unfollow_user(followed_id):
    follower_id = session.get('user_id')
    if not follower_id:
        return redirect(url_for('login'))  # Ensure user is logged in

    # Remove follow record from the database
    unfollow_query = """
        DELETE FROM followers WHERE follower_id = %s AND followed_id = %s
    """
    cursor.execute(unfollow_query, (follower_id, followed_id))
    db_connection.commit()

    return redirect(url_for('UserProfile', user_id=followed_id))


@app.route('/delete_story/<int:story_id>', methods=['POST'])
def delete_story(story_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))  # Ensure the user is logged in
    user_id = session.get('user_id')  # Ensure the user is logged in

    # Check if the story belongs to the logged-in user
    check_query = "SELECT * FROM stories WHERE id = %s AND user_id = %s"
    cursor.execute(check_query, (story_id, user_id))
    story = cursor.fetchone()

    if not story:
        return "You are not authorized to delete this story.", 403

    # Delete the story
    delete_query = "DELETE FROM stories WHERE id = %s"
    cursor.execute(delete_query, (story_id,))
    db_connection.commit()

    return redirect(url_for('UserProfile', user_id=user_id))

@app.route('/delete_draft/<int:draft_id>', methods=['POST'])
def delete_draft(draft_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))  # Redirect if not logged in

    user_id = session['user_id']
    try:
        # Ensure the user owns the draft
        delete_query = """
            DELETE FROM stories 
            WHERE id = %s AND user_id = %s AND is_draft = TRUE
        """
        cursor.execute(delete_query, (draft_id, user_id))
        db_connection.commit()
    except Exception as e:
        app.logger.error(f"Error deleting draft: {e}")
        return "An error occurred while deleting the draft.", 500

    return redirect(url_for('UserDraft'))

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@app.route('/password-reset', methods=['GET', 'POST'])
def password_reset():
    if request.method == 'POST':
        email = request.form['email']
        user = get_user_by_email(email)
        if user:
            reset_code = random.randint(100000, 999999)  # Generate 6-digit code
            store_reset_code(email, reset_code)  # Save to database
            send_reset_email(email, reset_code)  # Send email
            session['reset_email'] = email  # Store email in session for verification
            return redirect(url_for('reset_confirmation'))
        else:
            flash("Email not found.", "danger")
    return render_template('PasswordReset.html')


@app.route('/reset-confirmation', methods=['GET', 'POST'])
def reset_confirmation():
    if request.method == 'POST':
        email = session.get('reset_email')
        entered_code = request.form.get('code')
        new_password = request.form.get('password')  # ✅ Get new password from form

        if verify_reset_code(email, entered_code):  # ✅ Check if code matches
            update_password(email, new_password)  # ✅ Call function to update password
            flash("Password reset successful. You can now log in with your new password.", "success")
            return redirect(url_for('reset_success'))
        else:
            flash("Invalid code. Please try again.", "danger")
    
    return render_template('ResetConfirmation.html')


@app.route('/reset-success', methods=['GET', 'POST'])
def reset_success():
    if request.method == 'POST':
        email = session.get('reset_email')
        new_password = request.form['password']
        update_password(email, new_password)  # Update password in database
        flash("Password reset successful.", "success")
        return redirect(url_for('login'))
    return render_template('ResetSuccess.html')

@app.route("/generate_words", methods=["GET"])
def get_words():
    genre = request.args.get("genre", "").lower()
    difficulty = request.args.get("difficulty", "easy").lower()
    words = generate_words(genre, difficulty)

    return jsonify({"genre": genre, "difficulty": difficulty, "words": words})

@app.route('/userDashboard')
def userDashboard():
    search_query = request.args.get('name', '')
    page = int(request.args.get('page', 1))
    per_page = 10
    offset = (page - 1) * per_page

    if search_query:
        like_query = f"%{search_query}%"

        cursor.execute("""
            SELECT COUNT(*) AS total FROM users 
            WHERE username LIKE %s OR first_name LIKE %s OR last_name LIKE %s
        """, (like_query, like_query, like_query))
        result = cursor.fetchone()
        total_users = result['total']

        cursor.execute("""
            SELECT * FROM users
            WHERE username LIKE %s OR first_name LIKE %s OR last_name LIKE %s
            ORDER BY username
            LIMIT %s OFFSET %s
        """, (like_query, like_query, like_query, per_page, offset))
    else:
        cursor.execute("SELECT COUNT(*) AS total FROM users")
        result = cursor.fetchone()
        total_users = result['total']

        cursor.execute("""
            SELECT * FROM users
            ORDER BY username
            LIMIT %s OFFSET %s
        """, (per_page, offset))

    users = cursor.fetchall()
    total_pages = (total_users + per_page - 1) // per_page

    return render_template(
        'userDashboard.html',
        users=users,
        search_query=search_query,
        page=page,
        total_pages=total_pages
    )

@app.route('/tos')
def tos():
    return render_template('privpol-and-tos.html')

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('is_admin'):
            return redirect(url_for('home'))  # or show a 403 error page
        return f(*args, **kwargs)
    return decorated_function

@app.route('/admin')
@admin_required
def admin_dashboard():
    cursor.execute("SELECT s.id, s.title, u.username FROM stories s JOIN users u ON s.user_id = u.id")
    stories_raw = cursor.fetchall()

    cursor.execute("SELECT id, username, email, is_admin FROM users")
    users = cursor.fetchall()

    # Prepare a clean stories list
    stories = []
    for row in stories_raw:
        story = {
            'id': row['id'],        # Make sure 'id' is here
            'title': row['title'],
            'author': row['username']  # Get username from JOIN
        }
        stories.append(story)

    return render_template('adminDashboard.html', users=users, stories=stories)



@app.route('/admin/delete_story/<int:story_id>', methods=['POST'])
@admin_required
def admin_delete_story(story_id):
    cursor.execute("DELETE FROM stories WHERE id = %s", (story_id,))
    db_connection.commit()
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete_user/<int:user_id>', methods=['POST'])
@admin_required
def admin_delete_user(user_id):
    cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
    db_connection.commit()
    return redirect(url_for('admin_dashboard'))
