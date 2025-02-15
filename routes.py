from flask import render_template, request, redirect, url_for, flash, session, jsonify
from app import app
from models import add_review, add_user, verify_user, get_user_by_email, update_password, store_reset_code, verify_reset_code,save_story,generate_words,update_draft, jsonify, cursor, db_connection
from functools import wraps
import random



# Default route
@app.route('/')
def default():
    return redirect(url_for('about'))

# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = verify_user(email, password)
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']  # Store username in session
            flash('Login successful!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Invalid email or password', 'danger')
    return render_template('login.html')

# Registration route
@app.route('/register', methods=['GET', 'POST'])
def register():
    from models import add_user, get_user_by_email, get_user_by_username

    if request.method == 'POST':
        username = request.form['Name']
        email = request.form['Email-Two-2']
        password = request.form['Password-Two-2']

        # Check if the username or email already exists
        existing_user_by_email = get_user_by_email(email)
        existing_user_by_username = get_user_by_username(username)

        if existing_user_by_email or existing_user_by_username:
            flash("Username or email already exists. Please choose a different one.", "error")
            return redirect(url_for('register'))

        # If the user doesn't exist, proceed to create the user
        add_user(username, email, password)
        flash("Account created successfully!", "success")
        return redirect(url_for('login'))

    return render_template('register.html')

# Homepage route
@app.route('/home')
def home():
    return render_template('home.html')

# Write a Story route
@app.route('/step1', methods=['GET'])
def step1():
    if 'user_id' not in session:
        return redirect(url_for('login'))  # Ensure the user is logged in
    genre = request.args.get('genre')
    difficulty = request.args.get('difficulty')

    if genre and difficulty:
        session['genre'] = genre
        session['difficulty'] = difficulty
        return redirect(url_for('step2'))
    
    return render_template('step1.html')



@app.route('/step2', methods=['GET'])
def step2():
    if 'user_id' not in session:
        return redirect(url_for('login'))  # Ensure the user is logged in
    # Retrieve query parameters from the URL
    title = request.args.get('title')
    description = request.args.get('description')

    if title and description:
        session['title'] = title
        session['description'] = description
        return redirect(url_for('step3'))

    return render_template('step2.html')  # Render step2 form if parameters are not present


@app.route('/step3', methods=['GET', 'POST'])
def step3():
    if 'user_id' not in session:
        return redirect(url_for('login'))  # Ensure the user is logged in

    # Generate the AI words for the genre based on difficulty
    genre = session.get('genre', 'romance')  # Default to 'fantasy' if genre is not set
    difficulty = session.get('difficulty', 'easy')  # Default to 'easy' if difficulty is not set
    words = generate_words(genre, difficulty)  # Pass both genre and difficulty
    print(genre)
    print(difficulty)

    if request.method == 'POST':
        content = request.form.get('content')  # Retrieve story content from the form
        save_draft = request.form.get('save_draft')  # Check if "Save Draft" was clicked
        draft_id = session.get('draft_id')  # Retrieve draft ID if editing an existing draft

        # Save as draft or as a completed story
        if content:
            user_id = session['user_id']
            genre = session.get('genre')
            difficulty = session.get('difficulty')
            title = session.get('title')
            description = session.get('description')

            if save_draft:  # If saving as a draft
                if draft_id:  # Update existing draft
                    update_draft(draft_id, genre, difficulty, title, description, content)
                else:  # Save new draft
                    draft_id = save_story(user_id, genre, difficulty, title, description, content, is_draft=True)
                    session['draft_id'] = draft_id  # Store the new draft ID in the session
                return redirect(url_for('UserDraft'))  # Redirect to "My Drafts"
            else:  # If submitting as a completed story
                save_story(user_id, genre, difficulty, title, description, content, is_draft=False)
                # Clear session data after saving the story
                session.pop('genre', None)
                session.pop('difficulty', None)
                session.pop('title', None)
                session.pop('description', None)
                session.pop('content', None)
                session.pop('draft_id', None)  # Clear draft ID from session
                return redirect(url_for('UserProfile'))  # Redirect to user profile

    # Preload draft content if available
    content = session.get('content', '')  # Retrieve content if coming from a draft
    return render_template('step3.html', content=content, words=words)  # Pass the generated words to the template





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


# Read a Story route
@app.route('/read/<int:story_id>')
def read(story_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))  # Ensure the user is logged in
    query = """
        SELECT stories.id, stories.title, stories.description, stories.content, 
               users.id AS user_id, users.username AS author_name
        FROM stories 
        JOIN users ON stories.user_id = users.id 
        WHERE stories.id = %s
    """
    cursor.execute(query, (story_id,))
    story = cursor.fetchone()  # Ensure you're using a DictCursor for dictionary results

    if story is None:
        return "Story not found", 404
    
    #Fetches reviews for the story, made some slight changes to this function to make it work with different model, I believe the issue might be in the database instead
    reviews_query = """  
        SELECT reviews.comment, reviews.rating, users.username 
        FROM reviews 
        JOIN users ON reviews.user_id = users.id 
        WHERE reviews.story_id = %s
        ORDER BY reviews.id DESC  # Show latest reviews first
    """
    cursor.execute(reviews_query, (story_id,))
    reviews = cursor.fetchall()

    # Fetches reviews for the story, made some slight changes to this function to make it work with different model, I believe the issue might be in the database instead
    reviews_query = """  
        SELECT reviews.comment, reviews.rating, users.username 
        FROM reviews 
        JOIN users ON reviews.user_id = users.id 
        WHERE reviews.story_id = %s
        ORDER BY reviews.id DESC  # Show latest reviews first
    """
    cursor.execute(reviews_query, (story_id,))
    reviews = cursor.fetchall()

    return render_template('read.html', story=story, reviews=reviews, story_id=story_id)


# Write a review route
@app.route('/story/<int:story_id>/review', methods=['POST']) #issue might be in this function, possibly the content type
def leave_review(story_id):

    if request.content_type == 'application/json':
        data = request.json
    else:
        data = request.form

    user_id = session['user_id']
    comment = data.get('comment')
    rating = data.get('rating')

    add_review(user_id, story_id, comment, rating)
    flash('Review successfully submitted', 'success') 
    return redirect(url_for('read',story_id=story_id))


@app.route('/settings', methods=['GET', 'POST'])
def settings():
    if 'user_id' not in session:
        return redirect(url_for('login'))  # Ensure the user is logged in
    if request.method == 'POST':
        # Get the form data
        first_name = request.form.get('first_name')
        last_name = request.form.get('last_name')
        username = request.form.get('username')
        bio = request.form.get('bio')
        user_id = session.get('user_id')  # Assuming the user's ID is stored in the session

        # Update the user's details in the database
        query = """
            UPDATE users 
            SET first_name = %s, last_name = %s, username = %s, bio = %s
            WHERE id = %s
        """
        cursor.execute(query, (first_name, last_name, username, bio, user_id))
        db_connection.commit()  # Commit the transaction

        # Update the session with the new username
        session['username'] = username

        # Redirect or show success message
        return redirect(url_for('UserProfile', user_id=user_id))

    # Fetch current user settings to prefill the form
    user_id = session.get('user_id')
    query = "SELECT first_name, last_name, username, bio FROM users WHERE id = %s"
    cursor.execute(query, (user_id,))
    user = cursor.fetchone()

    return render_template('settings.html', user=user)

# Write a review route
@app.route('/story/<int:story_id>/review', methods=['POST']) #issue might be in this function, possibly the content type
def leave_review(story_id):
    
    if request.content_type == 'application/json':
        data = request.json
    else:
        data = request.form

    user_id = session['user_id']
    comment = data.get('comment')
    rating = data.get('rating')

    add_review(user_id, story_id, comment, rating)
    flash('Review successfully submitted', 'success') 
    return redirect(url_for('read',story_id=story_id))

# Story Dashboard route

@app.route('/dashboard')
def dashboard():
    name_filter = request.args.get('name', '')
    genre_filter = request.args.get('field', '')

    # Query to fetch stories along with their authors' usernames and IDs
    query = """
        SELECT stories.id, stories.title, stories.genre, stories.description, 
               users.id AS user_id, users.username AS author_name
        FROM stories
        JOIN users ON stories.user_id = users.id
        WHERE 1=1
    """
    params = []

    if name_filter:
        query += " AND stories.title LIKE %s"
        params.append(f"%{name_filter}%")
    if genre_filter:
        query += " AND stories.genre = %s"
        params.append(genre_filter)

    cursor.execute(query, params)
    stories = cursor.fetchall()

    return render_template('dashboard.html', stories=stories)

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
@app.route('/user_profile')
@app.route('/user_profile/<int:user_id>')
def UserProfile(user_id=None):
    if user_id is None:
        # If no user_id is provided, show the current logged-in user's profile
        user_id = session.get('user_id')  # Ensure user_id is stored in session after login
        if not user_id:
            return redirect(url_for('login'))  # Redirect to login if not authenticated

    # Get the currently logged-in user's ID from the session
    current_user_id = session.get('user_id')

    # Fetch user details including the id to pass to the template
    user_query = """
        SELECT id, username, bio, points_earned 
        FROM users 
        WHERE id = %s
    """
    cursor.execute(user_query, (user_id,))
    user = cursor.fetchone()

    if user is None:
        return "User not found", 404

    # Fetch user's submitted stories
    stories_query = """
        SELECT id, title, description 
        FROM stories 
        WHERE user_id = %s
    """
    cursor.execute(stories_query, (user_id,))
    stories = cursor.fetchall()

    # Fetch the followers of the user
    followers_query = """
        SELECT users.id, users.username 
        FROM followers
        JOIN users ON followers.follower_id = users.id
        WHERE followers.followed_id = %s
    """
    cursor.execute(followers_query, (user_id,))
    followers = cursor.fetchall()

    # Check if the current user is following this profile user
    follow_status_query = """
        SELECT 1 FROM followers 
        WHERE follower_id = %s AND followed_id = %s
    """
    cursor.execute(follow_status_query, (current_user_id, user_id))
    is_following = cursor.fetchone() is not None

    return render_template(
        'UserProfile.html',
        user=user,
        stories=stories,
        followers=followers,           # Pass followers data to the template
        current_user_id=current_user_id,
        is_following=is_following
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

@app.route('/password-reset')
def PasswordReset():
    return render_template('PasswordReset.html')


import smtplib
from config import Config

def send_reset_email(email, reset_code):
    sender_email = Config.MAIL_USERNAME
    sender_password = Config.MAIL_PASSWORD
    subject = "Your Password Reset Code"
    body = f"Your password reset code is: {reset_code}"

    message = f"Subject: {subject}\n\n{body}"
    
    try:
        with smtplib.SMTP_SSL(Config.MAIL_SERVER, Config.MAIL_PORT) as server:
            print("🔹 Connecting to email server...")  # Debugging
            server.login(sender_email, sender_password)
            print(f"✅ Logged in as {sender_email}")  # Debugging
            server.sendmail(sender_email, email, message)
            print(f"✅ Email sent to {email}")  # Debugging
    except Exception as e:
        print(f"❌ Error sending email: {e}")  # Debugging



@app.route('/password-reset', methods=['GET', 'POST'])
def password_reset():
    if request.method == 'POST':
        email = request.form['email']
        user = get_user_by_email(email)
        if user:
            reset_code = random.randint(100000, 999999)  # Generate 6-digit code
            print(f"🔹 Generated Reset Code for {email}: {reset_code}")  # Debugging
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

        # Debugging: Print received values
        print(f"🔹 Received reset code: {entered_code} for {email}")
        print(f"🔹 New password: {new_password}")

        if verify_reset_code(email, entered_code):  # ✅ Check if code matches
            update_password(email, new_password)  # ✅ Call function to update password
            print("✅ Password updated successfully!")  # Debugging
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

# Functions to store and verify reset codes
def store_reset_code(email, code):
    query = "REPLACE INTO password_resets (email, code) VALUES (%s, %s)"
    cursor.execute(query, (email, code))
    db_connection.commit()

def verify_reset_code(email, code):
    query = "SELECT * FROM password_resets WHERE email = %s AND code = %s"
    cursor.execute(query, (email, code))
    return cursor.fetchone() is not None

from werkzeug.security import generate_password_hash

def update_password(email, new_password):
    hashed_password = generate_password_hash(new_password)  # Hash the password
    query = "UPDATE users SET password = %s WHERE email = %s"
    cursor.execute(query, (hashed_password, email))
    db_connection.commit()

@app.route("/generate_words", methods=["GET"])
def get_words():
    genre = request.args.get("genre", "").lower()
    difficulty = request.args.get("difficulty", "easy").lower()

    print(f"Received genre: {genre}, difficulty: {difficulty}")  # Debugging

    words = generate_words(genre, difficulty)

    return jsonify({"genre": genre, "difficulty": difficulty, "words": words})
