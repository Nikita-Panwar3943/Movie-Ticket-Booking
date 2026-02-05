"""
Configuration file for Movie Magic application
"""
import os
from datetime import timedelta

class Config:
    """Base configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)
    
    # AWS Configuration
    AWS_REGION = os.environ.get('AWS_REGION') or 'us-east-1'
    AWS_ACCESS_KEY_ID = os.environ.get('AWS_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = os.environ.get('AWS_SECRET_ACCESS_KEY')
    
    # Local mode: use SQLite instead of AWS when credentials are not set
    USE_LOCAL_MODE = not (os.environ.get('AWS_ACCESS_KEY_ID') and os.environ.get('AWS_SECRET_ACCESS_KEY'))
    
    # DynamoDB Table Names
    USERS_TABLE = 'movie_magic_users'
    MOVIES_TABLE = 'movie_magic_movies'
    BOOKINGS_TABLE = 'movie_magic_bookings'
    
    # SNS Configuration
    SNS_TOPIC_ARN = os.environ.get('SNS_TOPIC_ARN') or ''
    
    # Application Settings
    DEBUG = os.environ.get('FLASK_ENV') == 'development'
