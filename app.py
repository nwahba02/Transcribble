from flask import Flask
from config import Config

app = Flask(__name__)

# Load the configuration settings from config.py
app.config.from_object(Config)

# Import routes from routes.py
from routes import *
adf
if __name__ == '__main__':
    app.run(debug=True)
