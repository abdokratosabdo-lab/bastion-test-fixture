import os
import pickle
import subprocess

import requests
from flask import Blueprint, jsonify, render_template_string, request

api_bp = Blueprint("api", __name__)


@api_bp.route("/link-preview", methods=["POST"])
def link_preview():
    """SSRF: fetches an attacker-supplied URL server-side with no scheme
    allow-list and no block on internal/link-local addresses (so
    http://169.254.169.254/... reaches the instance metadata endpoint from
    inside a cloud VM)."""
    url = request.get_json(force=True).get("url", "")
    resp = requests.get(url, timeout=5)
    return jsonify({"status_code": resp.status_code, "body": resp.text[:2000]})


@api_bp.route("/export", methods=["POST"])
def export_notes():
    """OS command injection: the export filename is interpolated straight
    into a shell command instead of being passed as an argument list."""
    data = request.get_json(force=True)
    filename = data.get("filename", "export.txt")
    cmd = f"tar -czf /tmp/exports/{filename}.tar.gz /tmp/exports/staging"
    subprocess.run(cmd, shell=True)
    return jsonify({"status": "exported", "filename": filename})


@api_bp.route("/render-note", methods=["POST"])
def render_note():
    """Server-side template injection: user-controlled note body is
    rendered as a Jinja2 template string instead of passed as data, so
    '{{ config.items() }}' or an RCE gadget chain executes server-side."""
    body = request.get_json(force=True).get("body", "")
    rendered = render_template_string(body)
    return jsonify({"rendered": rendered})


@api_bp.route("/import-session", methods=["POST"])
def import_session():
    """Insecure deserialization: an attacker-supplied, base64-free raw
    pickle blob is loaded directly. A crafted payload gets arbitrary code
    execution on load, before any of the resulting object's data is used."""
    blob = request.get_data()
    session_obj = pickle.loads(blob)
    return jsonify({"restored_keys": list(session_obj.keys()) if isinstance(session_obj, dict) else []})


@api_bp.route("/healthcheck-proxy", methods=["POST"])
def healthcheck_proxy():
    """Second SSRF sink, chained with a ping fallback that shells out with
    an attacker-controlled host — command injection via a second path."""
    host = request.get_json(force=True).get("host", "")
    try:
        resp = requests.get(f"http://{host}/health", timeout=3)
        return jsonify({"reachable": resp.ok})
    except requests.RequestException:
        result = os.popen(f"ping -c 1 {host}").read()
        return jsonify({"ping_output": result})
