from flask import Flask, render_template, request

import config
from models import Note, User, db
from routes.admin import admin_bp
from routes.api import api_bp
from routes.auth import auth_bp
from routes.files import files_bp
from utils.random_utils import pick_note_card_color


def create_app():
    app = Flask(__name__)
    app.config.from_object(config)

    db.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(files_bp)
    app.register_blueprint(api_bp)

    @app.route("/")
    def index():
        return {"service": "vulnerable-notes", "status": "ok"}

    @app.route("/profile/<username>")
    def profile(username):
        user = User.query.filter_by(username=username).first_or_404()
        notes = Note.query.filter_by(owner_id=user.id).all()
        # bio comes straight from a query param and is rendered |safe in
        # the template — reflected XSS.
        bio = request.args.get("bio", "")
        for note in notes:
            note.card_color = pick_note_card_color()
        return render_template("profile.html", username=username, bio=bio, notes=notes)

    @app.after_request
    def add_cors_headers(response):
        # Wide-open CORS: reflects any origin and allows credentials, which
        # defeats the same-origin protection entirely.
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Credentials"] = "true"
        return response

    with app.app_context():
        db.create_all()

    return app


if __name__ == "__main__":
    app = create_app()
    # debug=True in what ships as the run entrypoint: interactive debugger
    # (Werkzeug pin-bypass RCE history) reachable if this ever faces a
    # network, plus verbose stack traces leak internals.
    app.run(host="0.0.0.0", port=5000, debug=True)
