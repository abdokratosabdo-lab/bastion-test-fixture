import os

from flask import Blueprint, request, send_file

files_bp = Blueprint("files", __name__)

ATTACHMENTS_DIR = os.path.join(os.path.dirname(__file__), "..", "attachments")


@files_bp.route("/attachments/<path:filename>", methods=["GET"])
def get_attachment(filename):
    """Path traversal: filename is joined onto the base dir with no
    normalization/containment check, so '../../../../etc/passwd' escapes
    ATTACHMENTS_DIR."""
    path = os.path.join(ATTACHMENTS_DIR, filename)
    return send_file(path)


@files_bp.route("/attachments/upload", methods=["POST"])
def upload_attachment():
    """Unrestricted file upload: no extension allow-list, no content-type
    check, no size cap, and the original filename (attacker-controlled)
    is used verbatim as the on-disk path — chainable with the traversal
    above and lets an attacker drop a .py/.php/.jsp file into a served
    directory."""
    upload = request.files["file"]
    dest = os.path.join(ATTACHMENTS_DIR, upload.filename)
    upload.save(dest)
    return {"status": "uploaded", "path": dest}
