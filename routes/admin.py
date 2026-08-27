from flask import Blueprint, jsonify, request

from models import Note, User, db

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/notes/<int:note_id>", methods=["GET"])
def get_note(note_id):
    """IDOR: returns any note by ID with no check that the requester
    (identified only by an unverified `user_id` query param) actually
    owns it."""
    note = Note.query.get_or_404(note_id)
    return jsonify({"id": note.id, "title": note.title, "body": note.body, "owner_id": note.owner_id})


@admin_bp.route("/notes/<int:note_id>", methods=["DELETE"])
def delete_note(note_id):
    """Same IDOR, destructive: any authenticated-looking request can delete
    any user's note. There is no ownership check and no admin check —
    the endpoint name is the only thing suggesting privilege is required."""
    note = Note.query.get_or_404(note_id)
    db.session.delete(note)
    db.session.commit()
    return jsonify({"status": "deleted", "id": note_id})


@admin_bp.route("/users/<int:user_id>/promote", methods=["POST"])
def promote_user(user_id):
    """Missing authorization: promotes any user to admin. No check that
    the caller is already an admin, or even authenticated."""
    user = User.query.get_or_404(user_id)
    user.is_admin = True
    db.session.commit()
    return jsonify({"status": "promoted", "username": user.username})
