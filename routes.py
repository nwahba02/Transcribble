from flask import render_template, request, redirect, url_for, flash, session
from app import app
from models import add_user, verify_user, get_user_by_email, get_user_by_username, save_story, cursor, db_connection
from functools import wraps

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("You need to log in to access this page.", "warning")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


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
    genre = request.args.get('genre')
    difficulty = request.args.get('difficulty')

    if genre and difficulty:
        session['genre'] = genre
        session['difficulty'] = difficulty
        return redirect(url_for('step2'))
    
    return render_template('step1.html')



@app.route('/step2', methods=['GET'])
def step2():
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
    if request.method == 'POST':
        content = request.form.get('content')  # Retrieve content from the form
        if content:
            save_story(
                session['user_id'],
                session.get('genre'),
                session.get('difficulty'),
                session.get('title'),
                session.get('description'),
                content
            )
            
            # Clear session data after saving the story
            session.pop('genre', None)
            session.pop('difficulty', None)
            session.pop('title', None)
            session.pop('description', None)
            
            return redirect(url_for('UserProfile'))
        
    
    return render_template('step3.html')  # Render the story writing form


# Read a Story route
@app.route('/read/<int:story_id>')
def read(story_id):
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

    return render_template('read.html', story=story)




@app.route('/settings', methods=['GET', 'POST'])
def settings():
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
    return render_template('UserDraft.html')

# User Profile route
@app.route('/user_profile')
@app.route('/user_profile/<int:user_id>')
def UserProfile(user_id=None):
    if user_id is None:
        # If no user_id is provided, show the current logged-in user's profile
        user_id = session.get('user_id')  # Ensure user_id is stored in session after login
        if not user_id:
            return redirect(url_for('login'))  # Redirect to login if not authenticated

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

    return render_template('UserProfile.html', user=user, stories=stories)


@app.route('/delete_story/<int:story_id>', methods=['POST'])
def delete_story(story_id):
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



# User Profile route
@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))