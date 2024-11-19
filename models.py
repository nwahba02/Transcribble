import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config

# Database connection (MySQL using mysql.connector)
db_connection = mysql.connector.connect(
    host=Config.MYSQL_HOST,
    user=Config.MYSQL_USER,
    password=Config.MYSQL_PASSWORD,
    database=Config.MYSQL_DB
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

def save_story(user_id, genre, difficulty, title, description, content):

    print("test")

    query = """
        INSERT INTO stories (user_id, genre, difficulty, title, description, content) 
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    cursor.execute(query, (user_id, genre, difficulty, title, description, content))
    db_connection.commit()

