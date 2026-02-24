"""
Central configuration for the Bi-directional Sign Language AI System.
Values can be overridden via environment variables (see .env.example).
"""
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

# ---------- Server ----------
PORT = int(os.getenv("PORT", 5000))
DEBUG = os.getenv("DEBUG", "true").lower() == "true"

# ---------- Model ----------
MODEL_PATH = os.getenv("MODEL_PATH", str(BASE_DIR / "models" / "sign_model.h5"))
SIGN_LABELS_PATH = os.getenv("SIGN_LABELS_PATH", str(BASE_DIR / "models" / "labels.npy"))
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base")   # tiny | base | small | medium | large

# ---------- Sign detector ----------
SEQUENCE_LENGTH = int(os.getenv("SEQUENCE_LENGTH", 30))   # frames per gesture
NUM_LANDMARKS = 63                                          # 21 points × 3 coords
CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", 0.7))

# ---------- Dataset ----------
DATASET_DIR = os.getenv("DATASET_DIR", str(BASE_DIR / "dataset"))

# ---------- TTS ----------
TTS_RATE = int(os.getenv("TTS_RATE", 175))   # words per minute
TTS_VOLUME = float(os.getenv("TTS_VOLUME", 0.9))
