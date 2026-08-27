import jwt
from flask import Blueprint, jsonify, request

from config import JWT_SIGNING_SECRET
from models import User, db, find_user_by_username
from utils.crypto_utils import generate_reset_token, hash_password, verify_password

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(force=True)
    username = data.get("username")
    password = data.get("password")

    user = User(username=username, password_hash=hash_password(password))
    db.session.add(user)
    db.session.commit()
    return jsonify({"status": "created", "username": username})


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(force=True)
    username = data.get("username", "")
    password = data.get("password", "")

    # Reachable SQL injection: username flows straight from the request
    # body into models.find_user_by_username's string-built query.
    row = find_user_by_username(username)
    if row is None or not verify_password(password, row.password_hash):
        return jsonify({"error": "invalid credentials"}), 401

    token = jwt.encode(
        {"sub": row.username, "is_admin": row.is_admin},
        JWT_SIGNING_SECRET,
        algorithm="HS256",
    )
    return jsonify({"token": token})


@auth_bp.route("/verify", methods=["POST"])
def verify():
    """Accepts attacker-supplied alg, including 'none', instead of pinning
    the expected algorithm — lets a forged token with no signature through."""
    token = request.get_json(force=True).get("token", "")
    try:
        claims = jwt.decode(token, options={"verify_signature": False})
        return jsonify({"claims": claims})
    except jwt.InvalidTokenError:
        return jsonify({"error": "invalid token"}), 400


@auth_bp.route("/reset-password", methods=["POST"])
def reset_password():
    username = request.get_json(force=True).get("username", "")
    token = generate_reset_token()
    # In the real product this would email the token; here it's returned
    # directly in the response, which is its own separate finding
    # (secret/token disclosure) on top of the token being predictable.
    return jsonify({"username": username, "reset_token": token})
