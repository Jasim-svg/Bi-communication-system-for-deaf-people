"""
Speech-to-Text Module
Captures live microphone audio and transcribes it using OpenAI Whisper.
"""
import os
import sys
import tempfile
import warnings
warnings.filterwarnings("ignore")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from config import WHISPER_MODEL

# ── Lazy imports (heavy libraries) ──────────────────────────────────────────
whisper = None
sounddevice = None
scipy_write = None

def _ensure_imports():
    global whisper, sounddevice, scipy_write
    if whisper is None:
        import whisper as _whisper
        whisper = _whisper
    if sounddevice is None:
        import sounddevice as sd
        sounddevice = sd
    if scipy_write is None:
        from scipy.io.wavfile import write as _write
        scipy_write = _write


class SpeechToText:
    """
    Transcribes audio using OpenAI Whisper.

    Usage — from file
    -----------------
    stt = SpeechToText()
    text = stt.transcribe("path/to/audio.wav")

    Usage — live mic
    ----------------
    text = stt.record_and_transcribe(seconds=5)
    """

    SAMPLE_RATE = 16_000  # Whisper expects 16 kHz

    def __init__(self, model_name: str = WHISPER_MODEL):
        _ensure_imports()
        print(f"[SpeechToText] Loading Whisper model '{model_name}' …")
        self._model = whisper.load_model(model_name)
        print("[SpeechToText] Ready.")

    # ── Core transcription ───────────────────────────────────────────────────

    def transcribe(self, audio_path: str) -> str:
        """Transcribe an audio file and return clean text."""
        result = self._model.transcribe(audio_path, fp16=False)
        return result["text"].strip()

    def record_and_transcribe(self, seconds: int = 5) -> str:
        """
        Record `seconds` of audio from the default microphone,
        save to a temporary WAV file, and return the transcription.
        """
        _ensure_imports()
        print(f"[SpeechToText] Recording {seconds}s …")
        audio = sounddevice.rec(
            int(seconds * self.SAMPLE_RATE),
            samplerate=self.SAMPLE_RATE,
            channels=1,
            dtype="int16",
        )
        sounddevice.wait()
        print("[SpeechToText] Recording done. Transcribing …")

        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp_path = tmp.name

        try:
            scipy_write(tmp_path, self.SAMPLE_RATE, audio)
            text = self.transcribe(tmp_path)
        finally:
            os.unlink(tmp_path)

        return text


# ── CLI demo ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    stt = SpeechToText()
    duration = int(input("Recording duration in seconds [5]: ") or 5)
    text = stt.record_and_transcribe(seconds=duration)
    print(f"\nTranscription: {text}")
