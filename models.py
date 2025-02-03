import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config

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
def verify_user(email, password):
    query = "SELECT * FROM users WHERE email = %s"
    cursor.execute(query, (email,))
    user = cursor.fetchone()
    if user and check_password_hash(user['password'], password):
        return user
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
