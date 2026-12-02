"""Sample Python 3.12 Flask application for GHCR CI/CD pipeline."""

from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/")
def index():
    """Return service welcome payload."""
    return jsonify({"message": "Hello from cicd-ghcr-pipeline!"}), 200


@app.get("/health")
def health():
    """Return service health status."""
    return jsonify({"status": "ok"}), 200
