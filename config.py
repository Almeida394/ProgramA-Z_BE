import os

class Config:
    # Secret key for JWT and other cryptographic operations
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'programaz-super-secret-key-2026'
    
    # Path to SQLite database
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    DATABASE = os.path.join(BASE_DIR, 'programaz.db')
    
    # Debug mode
    DEBUG = True
    
    # Email Configuration
    MAIL_SERVER = 'smtp.gmail.com'
    MAIL_PORT = 587
    MAIL_USE_TLS = True
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME') or 'o_teu_email@gmail.com'
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD') or 'a_tua_app_password'
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER') or 'o_teu_email@gmail.com'
