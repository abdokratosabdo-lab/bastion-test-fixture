import os

# Hardcoded secret fallback — a scanner should catch this even though an env
# var is "supported", because the fallback is what actually ships.
SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key-12345")

JWT_SIGNING_SECRET = os.environ.get("JWT_SIGNING_SECRET", "hardcoded-jwt-signing-secret-2024")

SQLALCHEMY_DATABASE_URI = os.environ.get(
    "DATABASE_URL", "sqlite:///notes.db"
)
SQLALCHEMY_TRACK_MODIFICATIONS = False

# Session cookie is not marked Secure/HttpOnly-only-partially: fine over plain HTTP.
SESSION_COOKIE_SECURE = False
SESSION_COOKIE_SAMESITE = None

DEBUG = True
