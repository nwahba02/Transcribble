from flask import Flask
from dotenv import load_dotenv
from config import Config
from flask_wtf.csrf import CSRFProtect
from flask_limiter.util import get_remote_address

# Load environment variables
load_dotenv()

# Create the Flask app
app = Flask(__name__)
app.config.from_object(Config)


# Initialize CSRF protection
csrf = CSRFProtect(app)

# Session cookie security settings
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SECURE=True,  # Only True if using HTTPS
    SESSION_COOKIE_SAMESITE='Lax'
)

# Optional: Add security headers
@app.after_request
def set_security_headers(response):
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['Content-Security-Policy'] = (
        "default-src 'self'; "
        "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://cdn.jsdelivr.net; "
        "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://code.jquery.com https://www.google.com/recaptcha/ https://www.gstatic.com/recaptcha/; "
        "frame-src https://www.google.com/recaptcha/; "
        "img-src 'self' https://www.transparenttextures.com; "
    )
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return response

# Import routes after app setup to avoid circular imports
from routes import *

# Run the app
if __name__ == '__main__':
    app.run(debug=False)
