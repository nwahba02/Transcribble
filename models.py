import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
import smtplib
from flask import render_template, request, redirect, url_for, flash, session, jsonify
from app import app


# Database connection (MySQL using mysql.connector)
db_connection = mysql.connector.connect(
    host=Config.MYSQL_HOST,
    port=Config.MYSQL_PORT,  # Ensure the correct port (13007) is used
    user=Config.MYSQL_USER,
    password=Config.MYSQL_PASSWORD,
    database=Config.MYSQL_DB,
    ssl_ca=Config.MYSQL_SSL_CA  # Ensure SSL is properly configured
)

cursor = db_connection.cursor(dictionary=True)

# Function to add a new user
def add_user(username, email, password):
    hashed_password = generate_password_hash(password)
    query = "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)"
    cursor.execute(query, (username, email, hashed_password))
    db_connection.commit()

# Function to verify login credentials
from werkzeug.security import check_password_hash

def verify_user(email, password):
    query = "SELECT * FROM users WHERE email = %s"
    cursor.execute(query, (email,))
    user = cursor.fetchone()

    if user:
        print(f"🔹 Checking password for {email}")  # Debugging
        print(f"🔹 Stored password hash: {user['password']}")  # Debugging

        if check_password_hash(user['password'], password):
            print("✅ Password matched!")  # Debugging
            return user
        else:
            print("❌ Password did not match!")  # Debugging
    return None


# Function to check if a user exists by email
def get_user_by_email(email):
    query = "SELECT * FROM users WHERE email = %s"
    cursor.execute(query, (email,))
    return cursor.fetchone()

# Function to check if a user exists by username
def get_user_by_username(username):
    query = "SELECT * FROM users WHERE username = %s"
    cursor.execute(query, (username,))
    return cursor.fetchone()

def save_story(user_id, genre, difficulty, title, description, content, is_draft=False):
    """
    Save a story to the database. Returns the ID of the new story.
    """
    query = """
        INSERT INTO stories (user_id, genre, difficulty, title, description, content, is_draft) 
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    cursor.execute(query, (user_id, genre, difficulty, title, description, content, is_draft))
    db_connection.commit()
    return cursor.lastrowid  # Return the ID of the newly created story

def update_draft(draft_id, genre, difficulty, title, description, content):
    """
    Update an existing draft in the database.
    """
    query = """
        UPDATE stories 
        SET genre = %s, difficulty = %s, title = %s, description = %s, content = %s 
        WHERE id = %s AND is_draft = TRUE
    """
    cursor.execute(query, (genre, difficulty, title, description, content, draft_id))
    db_connection.commit()

def send_reset_email(email, reset_code):
    sender_email = "your-email@gmail.com"  # Update with actual sender email
    sender_password = "your-email-password"  # Update with actual email password
    subject = "Your Password Reset Code"
    body = f"Your password reset code is: {reset_code}"
    
    message = f"Subject: {subject}\n\n{body}"
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, email, message)
    except Exception as e:
        print("Error sending email:", e)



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

from werkzeug.security import generate_password_hash

def update_password(email, new_password):
    hashed_password = generate_password_hash(new_password)  # ✅ Hash the new password

    print(f"🔹 Updating password for {email}")  # Debugging
    print(f"🔹 New hashed password: {hashed_password}")  # Debugging

    query = "UPDATE users SET password = %s WHERE email = %s"
    cursor.execute(query, (hashed_password, email))
    db_connection.commit()

    print("✅ Password update committed to database")  # Debugging

def add_review(user_id, story_id, comment, rating): #I dont think there is any issue here, this seems to run perfectly fine
    if not rating or not rating.isdigit(): #However, I forcefully made the rating = 1 to see if it was fetching the rating correctly which it is not, unsure if it is due to the route or database issue
        rating = 1
    query = """
        INSERT INTO reviews (user_id, story_id, comment, rating) 
        VALUES (%s, %s, %s, %s)
    """
    cursor.execute(query,(user_id, story_id, comment, rating))
    db_connection.commit()