from __future__ import annotations
from flask import Blueprint, request, jsonify
import os
import sys
import tempfile
import base64

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from modules.speech_to_text import SpeechToText

speech_bp = Blueprint("speech", __name__)

_stt: SpeechToText | None = None


def _get_stt() -> SpeechToText:
    global _stt
    if _stt is None:
        _stt = SpeechToText()
    return _stt


@speech_bp.route("/api/speech-to-text/transcribe", methods=["POST"])
def transcribe():
    """
    Transcribe an uploaded WAV/MP3 file.

    Body (multipart/form-data):  file=<audio>
    OR (JSON):                   { "audio": "<base64-wav-string>" }

    Response (JSON):
        { "text": "Hello world" }
    """
    stt = _get_stt()
    tmp_path = None

    try:
        if request.content_type and "multipart" in request.content_type:
            file = request.files.get("file")
            if not file:
                return jsonify({"error": "No file uploaded"}), 400
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                tmp_path = tmp.name
                file.save(tmp_path)
        else:
            data = request.get_json(force=True)
            if not data or "audio" not in data:
                return jsonify({"error": "Missing 'audio' field"}), 400
            audio_bytes = base64.b64decode(data["audio"])
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                tmp_path = tmp.name
                tmp.write(audio_bytes)

        text = stt.transcribe(tmp_path)
        return jsonify({"text": text})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)


@speech_bp.route("/api/speech-to-text/record", methods=["POST"])
def record():
    """
    Record from server microphone for N seconds and transcribe.

    Body (JSON):  { "seconds": 5 }
    """
    data = request.get_json(force=True) or {}
    seconds = int(data.get("seconds", 5))
    stt = _get_stt()
    try:
        text = stt.record_and_transcribe(seconds=seconds)
        return jsonify({"text": text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500
