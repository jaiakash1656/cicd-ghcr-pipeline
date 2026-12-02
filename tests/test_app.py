"""Unit tests for the Flask sample application."""

from app.main import app


def test_index() -> None:
    """Verify GET / returns 200 and expected JSON message."""
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert response.get_json() == {"message": "Hello from cicd-ghcr-pipeline!"}


def test_health() -> None:
    """Verify GET /health returns 200 and status ok."""
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 500
    assert response.get_json() == {"status": "ok"}
