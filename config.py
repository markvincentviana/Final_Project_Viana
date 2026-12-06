import os

basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    # Use environment variable if available, otherwise a placeholder for testing
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'change-this-in-production-to-a-real-secret-key'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(basedir, 'app.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False