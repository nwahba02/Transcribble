from flask import Flask, render_template, request, redirect, url_for, flash, session
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Change this to a random secret key

# MySQL Connection
db_connection = mysql.connector.connect(
    host="localhost",
    user="nathan",       # Your MySQL username
    password="hydroflask69420",   # Your MySQL password
    database="social_media_app"  # The name of your database
)

cursor = db_connection.cursor(dictionary=True)

# Welcome route
@app.route('/')
def welcome():
    return render_template('welcome.html')

# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        user_data = cursor.fetchone()

        if user_data and check_password_hash(user_data['password_hash'], password):
            session['username'] = username  # Save the username in the session
            return redirect(url_for('dashboard'))  # Redirect to a dashboard or feed after login
        else:
            flash("Invalid username or password")
    
    return render_template('login.html')

# Registration route
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        password_hash = generate_password_hash(password)

        # Check if the username or email already exists
        cursor.execute("SELECT * FROM users WHERE username = %s OR email = %s", (username, email))
        existing_user = cursor.fetchone()

        if existing_user:
            flash("Username or email already exists. Please choose a different one.")
            return redirect(url_for('register'))

        # Insert new user into the database
        cursor.execute("INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)",
                       (username, email, password_hash))
        db_connection.commit()

        flash("Registration successful! You can now log in.")
        return redirect(url_for('login'))

    return render_template('register.html')

# Dashboard route (protected)
@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    return f'Hello, {session["username"]}! Welcome to your dashboard.'

# Logout route
@app.route('/logout')
def logout():
    session.pop('username', None)  # Remove user from session
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
