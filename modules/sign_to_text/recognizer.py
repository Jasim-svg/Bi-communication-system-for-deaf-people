from __future__ import annotations
"""
Sign Language Recognition Module
Extracts hand landmarks via MediaPipe and classifies gestures using a
trained LSTM model (or rule-based fallback when no model is present).
"""
import cv2
import numpy as np
import mediapipe as mp
from collections import deque
import os
import sys

# Allow imports from project root
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from config import (
    MODEL_PATH,
    SIGN_LABELS_PATH,
    SEQUENCE_LENGTH,
    NUM_LANDMARKS,
    CONFIDENCE_THRESHOLD,
)

# ── ASL alphabet demo labels used when no trained model is present ──────────
DEMO_LABELS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ") + ["SPACE", "DELETE", "NOTHING"]


class SignRecognizer:
    """
    Real-time sign language recognizer.

    Usage
    -----
    recognizer = SignRecognizer()
    cap = cv2.VideoCapture(0)
    while True:
        ret, frame = cap.read()
        annotated, prediction = recognizer.predict(frame)
        # prediction: {"label": str, "confidence": float} or None
    """

    def __init__(self):
        # MediaPipe hands
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5,
        )
        self.mp_draw = mp.solutions.drawing_utils

        # Rolling window of landmark sequences
        self.sequence: deque = deque(maxlen=SEQUENCE_LENGTH)

        # Load model + labels if available
        self.model = None
        self.labels = DEMO_LABELS
        self._load_model()

    # ── Internal helpers ─────────────────────────────────────────────────────

    def _load_model(self):
        if os.path.exists(MODEL_PATH) and os.path.exists(SIGN_LABELS_PATH):
            try:
                import tensorflow as tf  # lazy import
                self.model = tf.keras.models.load_model(MODEL_PATH)
                self.labels = list(np.load(SIGN_LABELS_PATH, allow_pickle=True))
                print(f"[SignRecognizer] Loaded model from {MODEL_PATH}")
            except Exception as e:
                print(f"[SignRecognizer] Could not load model: {e}. Using demo mode.")
        else:
            print("[SignRecognizer] No trained model found — running in demo/heuristic mode.")

    def _extract_landmarks(self, results) -> np.ndarray | None:
        """Return a flat (NUM_LANDMARKS,) array or None if no hand detected."""
        if not results.multi_hand_landmarks:
            return None
        hand = results.multi_hand_landmarks[0]
        landmarks = np.array([[lm.x, lm.y, lm.z] for lm in hand.landmark], dtype=np.float32)

        # Normalise relative to wrist (landmark 0)
        wrist = landmarks[0]
        landmarks -= wrist

        # Scale by the distance from wrist to middle-finger-MCP (landmark 9)
        scale = np.linalg.norm(landmarks[9]) + 1e-6
        landmarks /= scale

        return landmarks.flatten()  # shape (63,)

    def _heuristic_predict(self, landmarks: np.ndarray) -> dict:
        """
        Very simple rule-based demo predictor.
        Returns a random-looking but deterministic label based on the
        dominant direction of the index fingertip (landmark 8).
        """
        # Index fingertip is at position 8 → flattened index 8*3 = 24
        tip_y = landmarks[25]  # y-coord of index tip (normalised, after wrist subtraction)
        tip_x = landmarks[24]

        if tip_y < -0.3:
            label = "A"
        elif tip_y > 0.3:
            label = "B"
        elif tip_x < -0.2:
            label = "C"
        else:
            label = "D"

        return {"label": label, "confidence": 0.0, "mode": "heuristic"}

    # ── Public API ───────────────────────────────────────────────────────────

    def process_frame(self, frame: np.ndarray):
        """Return (annotated_frame, raw_mediapipe_results)."""
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb)
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                self.mp_draw.draw_landmarks(
                    frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS
                )
        return frame, results

    def predict(self, frame: np.ndarray) -> tuple[np.ndarray, dict | None]:
        """
        Process a single BGR frame and return:
          - annotated frame
          - prediction dict {"label", "confidence"} or None
        """
        annotated, results = self.process_frame(frame)
        landmarks = self._extract_landmarks(results)

        if landmarks is None:
            self.sequence.clear()
            return annotated, None

        self.sequence.append(landmarks)

        if len(self.sequence) < SEQUENCE_LENGTH:
            return annotated, None  # not enough frames yet

        if self.model is not None:
            seq = np.expand_dims(np.array(self.sequence), axis=0)  # (1, 30, 63)
            preds = self.model.predict(seq, verbose=0)[0]
            idx = int(np.argmax(preds))
            confidence = float(preds[idx])
            if confidence >= CONFIDENCE_THRESHOLD:
                return annotated, {"label": self.labels[idx], "confidence": confidence, "mode": "model"}
            return annotated, None
        else:
            return annotated, self._heuristic_predict(landmarks)


# ── CLI demo ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    cap = cv2.VideoCapture(0)
    recognizer = SignRecognizer()
    last_label = ""

    print("Sign Recognition running — press Q to quit")
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        annotated, pred = recognizer.predict(frame)

        if pred:
            last_label = f"{pred['label']}  ({pred['confidence']:.0%})"

        cv2.putText(annotated, last_label, (30, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 120), 3)
        cv2.imshow("Sign Recognition", annotated)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
