import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or os.urandom(24).hex()
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL") or "sqlite:///stocksim.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Harden session cookies
    SESSION_COOKIE_HTTPONLY = True      # Blocks JavaScript from reading session cookies (XSS protection)
    SESSION_COOKIE_SAMESITE = "Lax"     # Protects against cross-site request forgery
    REMEMBER_COOKIE_HTTPONLY = True