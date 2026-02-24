from __future__ import annotations
from flask import Blueprint, request, jsonify
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from modules.text_to_sign import TextToSignConverter
from app.utils.tts import speak

text_bp = Blueprint("text", __name__)

_converter: TextToSignConverter | None = None


def _get_converter() -> TextToSignConverter:
    global _converter
    if _converter is None:
        _converter = TextToSignConverter()
    return _converter


@text_bp.route("/api/text-to-sign", methods=["POST"])
def convert():
    """
    Convert text to an ordered list of sign descriptors.

    Body (JSON):  { "text": "hello friend" }

    Response (JSON):
        { "signs": [ {"token": "hello", "type": "word", "sign": "hello.gif", "path": "signs/hello.gif"}, … ] }
    """
    data = request.get_json(force=True) or {}
    text = data.get("text", "").strip()
    if not text:
        return jsonify({"error": "Missing or empty 'text' field"}), 400

    converter = _get_converter()
    signs = converter.convert(text)
    # Speak the text aloud via TTS (non-blocking)
    speak(text, block=False)
    return jsonify({"input": text, "signs": signs})


@text_bp.route("/api/text-to-sign/dictionary", methods=["GET"])
def dictionary():
    """Return all available words/letters in the sign dictionary."""
    converter = _get_converter()
    return jsonify({"words": converter.get_available_words()})
