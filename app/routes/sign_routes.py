from __future__ import annotations
from flask import Blueprint, Response, jsonify
import cv2
import base64
import sys
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from modules.sign_to_text import SignRecognizer
from app.utils.tts import speak

sign_bp = Blueprint("sign", __name__)

# Singleton recognizer (shared across requests)
_recognizer: SignRecognizer | None = None


def _get_recognizer() -> SignRecognizer:
    global _recognizer
    if _recognizer is None:
        _recognizer = SignRecognizer()
    return _recognizer


@sign_bp.route("/api/sign-to-text/frame", methods=["POST"])
def analyze_frame():
    """
    Accepts a base64-encoded JPEG image and returns a sign prediction.

    Body (JSON):
        { "image": "<base64-jpeg-string>" }

    Response (JSON):
        { "label": "A", "confidence": 0.95, "mode": "model" }
        or
        { "label": null }
    """
    from flask import request
    data = request.get_json(force=True)
    if not data or "image" not in data:
        return jsonify({"error": "Missing 'image' field"}), 400

    try:
        img_bytes = base64.b64decode(data["image"])
        nparr = __import__("numpy").frombuffer(img_bytes, __import__("numpy").uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    except Exception as e:
        return jsonify({"error": f"Invalid image data: {e}"}), 400

    recognizer = _get_recognizer()
    _, prediction = recognizer.predict(frame)

    if prediction:
        # Optionally speak the detected sign (non-blocking)
        speak(prediction["label"], block=False)
        return jsonify(prediction)
    return jsonify({"label": None})


@sign_bp.route("/api/sign-to-text/stream")
def stream():
    """
    MJPEG stream endpoint — open in an <img> tag or fetch loop.
    Annotates frames with detected sign label in real time.
    """
    def generate():
        cap = cv2.VideoCapture(0)
        recognizer = _get_recognizer()
        last_label = ""
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                annotated, pred = recognizer.predict(frame)
                if pred:
                    last_label = f"{pred['label']} ({pred['confidence']:.0%})"
                cv2.putText(annotated, last_label, (20, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 100), 3)
                _, jpeg = cv2.imencode(".jpg", annotated)
                yield (b"--frame\r\nContent-Type: image/jpeg\r\n\r\n"
                       + jpeg.tobytes() + b"\r\n")
        finally:
            cap.release()

    return Response(generate(),
                    mimetype="multipart/x-mixed-replace; boundary=frame")
