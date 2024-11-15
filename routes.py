from flask import render_template, request, redirect, url_for, flash, session
from app import app
from models import add_user, verify_user, get_user_by_email, get_user_by_username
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
@app.route('/step1')
@login_required
def step1():
    return render_template('step1.html')

@app.route('/step2')
@login_required
def step2():
    return render_template('step2.html')

@app.route('/step3')
@login_required
def step3():
    return render_template('step3.html')

# Read a Story route
@app.route('/read')
@login_required
def read():
    return render_template('read.html')

# Read a Story route
@app.route('/settings')
def settings():
    return render_template('settings.html')

# Story Dashboard route
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

# User Profile route
@app.route('/UserDraft')
def UserDraft():
    return render_template('UserDraft.html')

# User Profile route
@app.route('/UserProfile')
def UserProfile():
    return render_template('UserProfile.html')

# User Profile route
@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))