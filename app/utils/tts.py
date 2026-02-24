"""
Text-to-Speech utility using pyttsx3 (offline, no API key required).
"""
import threading
import sys
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from config import TTS_RATE, TTS_VOLUME

_engine = None
_lock = threading.Lock()


def _get_engine():
    global _engine
    if _engine is None:
        import pyttsx3
        _engine = pyttsx3.init()
        _engine.setProperty("rate", TTS_RATE)
        _engine.setProperty("volume", TTS_VOLUME)
    return _engine


def speak(text: str, block: bool = True) -> None:
    """
    Speak the given text aloud.

    Parameters
    ----------
    text  : str  – text to speak
    block : bool – if False, runs TTS in a background thread
    """
    if not text or not text.strip():
        return

    def _speak():
        with _lock:
            engine = _get_engine()
            engine.say(text)
            engine.runAndWait()

    if block:
        _speak()
    else:
        thread = threading.Thread(target=_speak, daemon=True)
        thread.start()


# ── CLI demo ──────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    msg = input("Text to speak: ")
    speak(msg)
