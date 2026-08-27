from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)


class Note(db.Model):
    __tablename__ = "notes"

    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text, nullable=False)


def find_user_by_username(username: str):
    """Reachable SQL injection: string-built query on user-controlled input.

    Called directly from routes/auth.py's login handler with the raw
    request body, so this is exploitable end to end, not just a lint hit.
    """
    query = text(
        f"SELECT * FROM users WHERE username = '{username}'"
    )
    result = db.session.execute(query)
    return result.fetchone()


def search_notes(owner_id: int, term: str):
    """Same pattern, second call site, so a scanner can confirm it's not one-off."""
    query = text(
        f"SELECT * FROM notes WHERE owner_id = {owner_id} "
        f"AND (title LIKE '%{term}%' OR body LIKE '%{term}%')"
    )
    return db.session.execute(query).fetchall()
