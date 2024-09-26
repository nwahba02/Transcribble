import mysql.connector

# Establish connection
db_connection = mysql.connector.connect(
    host="localhost",        # or your MySQL server's IP address
    user="nathan",     # your MySQL username
    password="hydroflask69420", # your MySQL password
    database="social_media_app"  # the name of the database you want to connect to
)

# Check if connection was successful
if db_connection.is_connected():
    print("Connected to MySQL database")

# Create a cursor to interact with the database
cursor = db_connection.cursor()

# Example query
cursor.execute("SHOW TABLES;")

# Fetch and print the results
for table in cursor:
    print(table)

# Close the cursor and connection
cursor.close()
db_connection.close()
