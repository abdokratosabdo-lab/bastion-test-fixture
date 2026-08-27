"""Minimal smoke test — this fixture is scanned, not unit-tested, so this
just confirms the app factory wires up without crashing."""

from app import create_app


def test_app_boots():
    app = create_app()
    client = app.test_client()
    resp = client.get("/")
    assert resp.status_code == 200
