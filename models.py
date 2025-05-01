import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
import smtplib
from flask import render_template, request, redirect, url_for, flash, session, jsonify
from app import app
import openai
from flask import jsonify
import smtplib
import os
from datetime import datetime, timedelta
import requests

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
def add_user(first_name, last_name, username, email, hashed_password):
    query = "INSERT INTO users (first_name, last_name, username, email, password) VALUES (%s, %s, %s, %s, %s)"
    cursor.execute(query, (first_name, last_name, username, email, hashed_password))
    db_connection.commit()

# Function to verify login credentials
from werkzeug.security import check_password_hash

def verify_user(email, password):
    query = "SELECT * FROM users WHERE email = %s"
    cursor.execute(query, (email,))
    user = cursor.fetchone()

    if user:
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
    query = """
        INSERT INTO stories (user_id, genre, difficulty, title, description, content, is_draft) 
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    cursor.execute(query, (user_id, genre, difficulty, title, description, content, is_draft))
    db_connection.commit()
    story_id = cursor.lastrowid  # Get the new story's ID

    return story_id  # Return the new story ID

def get_user_points(user_id):
    # Get points based on stories' difficulty
    query = """
    SELECT SUM(CASE WHEN difficulty = 'easy' THEN 3 
                     WHEN difficulty = 'medium' THEN 6 
                     WHEN difficulty = 'hard' THEN 9 
                     ELSE 0 END) AS total_points
    FROM stories
    WHERE user_id = %s AND is_draft = FALSE
    """
    cursor.execute(query, (user_id,))
    result = cursor.fetchone()
    total_points = result['total_points'] if result and result['total_points'] is not None else 0

    # Get number of followers
    followers_query = """
    SELECT COUNT(*) AS follower_count
    FROM followers
    WHERE followed_id = %s
    """
    cursor.execute(followers_query, (user_id,))
    followers_result = cursor.fetchone()
    total_points += followers_result['follower_count'] if followers_result and followers_result['follower_count'] is not None else 0

    # Bonus: Profile picture uploaded
    profile_pic_query = """
    SELECT profile_pic FROM users WHERE id = %s
    """
    cursor.execute(profile_pic_query, (user_id,))
    profile_result = cursor.fetchone()
    if profile_result and profile_result['profile_pic'] != 'profile_pics/default.png':
        total_points += 1

    # Bonus: 1 point per unique story reviewed
    review_query = """
    SELECT COUNT(DISTINCT story_id) AS review_count
    FROM reviews
    WHERE user_id = %s
    """
    cursor.execute(review_query, (user_id,))
    review_result = cursor.fetchone()
    total_points += review_result['review_count'] if review_result and review_result['review_count'] is not None else 0


    # Update user points
    update_points_query = """
    UPDATE users
    SET points_earned = %s
    WHERE id = %s
    """
    cursor.execute(update_points_query, (total_points, user_id))
    db_connection.commit()

    return total_points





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

import google.generativeai as genai

genai.configure(api_key="AIzaSyDj2ipL1_YQo4Q8qhsGqJ41w8UeEp7jQfc")

def generate_words(genre, difficulty):
    prompt = (
        f"Generate 10 unique English words related to the {genre} genre that are "
        f"{'simple and commonly used' if difficulty == 'Easy' else 'moderately complex' if difficulty == 'Medium' else 'advanced and sophisticated'} "
        f"(only the words, comma-separated)."
    )

    model = genai.GenerativeModel("gemini-1.5-flash")
    response = model.generate_content(prompt)

    # Properly split by commas, strip spaces, and filter out any empty values
    words = [word.strip().capitalize() for word in response.text.strip().split(",") if word.strip()]

    # Ensure we only take the first 10 words in case of AI over-generation
    numbered_words = [f"{i+1}. {word}" for i, word in enumerate(words[:10])]

    return numbered_words

def add_review(user_id, story_id, comment, rating, parent_review_id=None):
    if not rating or not rating.isdigit():
        rating = 1  # Default rating if none provided or invalid

    # If it's a reply, parent_review_id should be passed. If it's None, it's a regular review.
    print(f"Adding review for story_id {story_id}, parent_review_id {parent_review_id}")

    query = """
        INSERT INTO reviews (user_id, story_id, comment, rating, parent_review_id) 
        VALUES (%s, %s, %s, %s, %s)
    """
    cursor.execute(query, (user_id, story_id, comment, rating, parent_review_id))
    db_connection.commit()


def store_reset_code(email, code):
    query = "REPLACE INTO password_resets (email, code) VALUES (%s, %s)"
    cursor.execute(query, (email, code))
    db_connection.commit()

def verify_reset_code(email, code):
    query = "SELECT * FROM password_resets WHERE email = %s AND code = %s"
    cursor.execute(query, (email, code))
    return cursor.fetchone() is not None

def update_password(email, new_password):
    hashed_password = generate_password_hash(new_password)  # Hash the password
    query = "UPDATE users SET password = %s WHERE email = %s"
    cursor.execute(query, (hashed_password, email))
    db_connection.commit()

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

UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# Helper function to check allowed file types
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def save_ai_words(story_id, words):
    """Saves AI-generated words to the database."""
    if not story_id or not words:
        return  # Ensure we have a valid story ID and word list

    # Prepare SQL statement to insert words into the `ai_words` table
    sql = """
    INSERT INTO AI_words (story_id, word1, word2, word3, word4, word5, word6, word7, word8, word9, word10)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    
    values = (
        story_id,
        words[0] if len(words) > 0 else None,
        words[1] if len(words) > 1 else None,
        words[2] if len(words) > 2 else None,
        words[3] if len(words) > 3 else None,
        words[4] if len(words) > 4 else None,
        words[5] if len(words) > 5 else None,
        words[6] if len(words) > 6 else None,
        words[7] if len(words) > 7 else None,
        words[8] if len(words) > 8 else None,
        words[9] if len(words) > 9 else None
    )
    
    # Execute the SQL query and commit the transaction
    cursor.execute(sql, values)
    db_connection.commit()

def check_login_attempts(user_id):
    query = """
    SELECT attempts, last_attempt FROM login_attempts WHERE user_id = %s
    """
    cursor.execute(query, (user_id,))
    result = cursor.fetchone()

    if result:
        attempts = result['attempts']
        last_attempt = result['last_attempt']

        # If the last attempt was less than 5 minutes ago and attempts are > 5, block login
        if attempts >= 5 and (datetime.now() - last_attempt) < timedelta(minutes=5):
            return False  # Block login attempt
    return True

def update_login_attempts(user_id, success=False):
    # If successful login, reset the attempts
    if success:
        print(f"✅ Successful login for user {user_id}. Resetting attempts.")
        query = "UPDATE login_attempts SET attempts = 0, last_attempt = %s WHERE user_id = %s"
        cursor.execute(query, (datetime.now(), user_id))
        db_connection.commit()
    else:
        # Increment login attempts on failure
        query = "SELECT attempts FROM login_attempts WHERE user_id = %s"
        cursor.execute(query, (user_id,))
        result = cursor.fetchone()

        if result:
            # If user exists in the login_attempts table, increment attempts
            attempts = result['attempts'] + 1
            print(f"❌ Failed login attempt for user {user_id}. Attempts: {attempts}")
            query = "UPDATE login_attempts SET attempts = %s, last_attempt = %s WHERE user_id = %s"
            cursor.execute(query, (attempts, datetime.now(), user_id))
            db_connection.commit()
        else:
            # If no record exists, create one with 1 failed attempt
            print(f"❌ Creating new login attempt record for user {user_id}.")
            query = "INSERT INTO login_attempts (user_id, attempts, last_attempt) VALUES (%s, %s, %s)"
            cursor.execute(query, (user_id, 1, datetime.now()))
            db_connection.commit()