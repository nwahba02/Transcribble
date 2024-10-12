from flask import Flask, render_template, request, redirect, url_for, flash, session
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'seniorproject490'  # Change this to a random secret key

# MySQL Connection (Commented until we work on database)
'''
db_connection = mysql.connector.connect(
    host="localhost",
    user="nathan",       # Your MySQL username
    password="hydroflask69420",   # Your MySQL password
    database="Transcribble"  # The name of your database
)
cursor = db_connection.cursor(dictionary=True)
'''
# Default route
@app.route('/')
def default():
    return redirect(url_for('login'))  # Redirect to the login page

# Login route
@app.route('/login')
def login():
    return render_template('login.html')

# Registration route
@app.route('/register')
def register():
    return render_template('register.html')

# Homepage route 
@app.route('/homepage')
def homepage():
    return render_template('homepage.html')

# Write a Story route 
@app.route('/write')
def write():
    return render_template('write.html')

# Read a Story route 
@app.route('/read')
def read():
    return render_template('read.html')

# Story Dashboard route 
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

# User Profile route 
@app.route('/user')
def user():
    return render_template('user.html')

if __name__ == '__main__':
    app.run(debug=True)