"""
Bi-directional Sign Language AI Communication System
Flask Application Entry Point
"""
import os
import sys

# Make project root importable
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from config import PORT, DEBUG

from app.routes.sign_routes import sign_bp
from app.routes.speech_routes import speech_bp
from app.routes.text_routes import text_bp

# ── App factory ──────────────────────────────────────────────────────────────
app = Flask(__name__, static_folder=os.path.join(ROOT, "frontend"))
CORS(app)

# Register blueprints
app.register_blueprint(sign_bp)
app.register_blueprint(speech_bp)
app.register_blueprint(text_bp)

# ── Core routes ──────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Serve the frontend single-page app."""
    return send_from_directory(os.path.join(ROOT, "frontend"), "index.html")


@app.route("/signs/<path:filename>")
def sign_assets(filename):
    """Serve sign images/gifs from frontend/signs/."""
    return send_from_directory(os.path.join(ROOT, "frontend", "signs"), filename)


@app.route("/api/status", methods=["GET"])
def status():
    return jsonify({
        "status": "running",
        "version": "1.0.0",
        "modules": {
            "sign_to_text": "active — POST /api/sign-to-text/frame | GET /api/sign-to-text/stream",
            "speech_to_text": "active — POST /api/speech-to-text/transcribe | POST /api/speech-to-text/record",
            "text_to_sign": "active — POST /api/text-to-sign | GET /api/text-to-sign/dictionary",
        },
    })


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"healthy": True})


# ── Error handlers ────────────────────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Endpoint not found", "hint": "GET /api/status for available routes"}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({"error": "Internal server error", "detail": str(e)}), 500


# ── Run ────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print(f"""
╔══════════════════════════════════════════════════════════╗
║   Bi-directional Sign Language AI System                ║
║   http://localhost:{PORT}                                   ║
╚══════════════════════════════════════════════════════════╝
    """)
    app.run(host="0.0.0.0", port=PORT, debug=DEBUG)
