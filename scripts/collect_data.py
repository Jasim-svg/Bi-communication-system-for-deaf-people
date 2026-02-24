"""
Dataset Collection Script
Captures hand landmark sequences from the webcam and saves them as .npy files.

Usage:
    python scripts/collect_data.py --label "A" --samples 100 --frames 30
"""
import argparse
import os
import sys
import numpy as np
import cv2

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from modules.sign_to_text import SignRecognizer
from config import DATASET_DIR, SEQUENCE_LENGTH


def collect(label: str, num_samples: int, frames_per_sample: int):
    save_dir = os.path.join(DATASET_DIR, label)
    os.makedirs(save_dir, exist_ok=True)

    existing = len([f for f in os.listdir(save_dir) if f.endswith(".npy")])
    print(f"Collecting {num_samples} samples for label '{label}' → {save_dir}")
    print("Press SPACE to start each capture. Press Q to quit early.\n")

    cap = cv2.VideoCapture(0)
    recognizer = SignRecognizer()
    collected = 0

    while collected < num_samples:
        ret, frame = cap.read()
        if not ret:
            break

        cv2.putText(frame, f"Label: {label} | Collected: {collected}/{num_samples}",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
        cv2.putText(frame, "SPACE = capture  |  Q = quit",
                    (10, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 1)
        cv2.imshow("Data Collector", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        if key == ord(" "):
            # Collect `frames_per_sample` frames for this sample
            sequence = []
            print(f"  Capturing sample {collected + 1} …", end=" ", flush=True)
            while len(sequence) < frames_per_sample:
                ret, f = cap.read()
                if not ret:
                    break
                _, results = recognizer.process_frame(f)
                lm = recognizer._extract_landmarks(results)
                if lm is not None:
                    sequence.append(lm)
                    cv2.putText(f, f"Capturing: {len(sequence)}/{frames_per_sample}",
                                (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                cv2.imshow("Data Collector", f)
                cv2.waitKey(1)

            if len(sequence) == frames_per_sample:
                path = os.path.join(save_dir, f"{existing + collected:04d}.npy")
                np.save(path, np.array(sequence))
                collected += 1
                print(f"saved → {path}")
            else:
                print("skipped (not enough landmarks detected)")

    cap.release()
    cv2.destroyAllWindows()
    print(f"\nDone. {collected} samples saved for label '{label}'.")


def main():
    parser = argparse.ArgumentParser(description="Sign language dataset collector")
    parser.add_argument("--label", required=True, help="Sign label (e.g. A, hello)")
    parser.add_argument("--samples", type=int, default=100, help="Number of samples to collect")
    parser.add_argument("--frames", type=int, default=SEQUENCE_LENGTH,
                        help="Frames per sample sequence")
    args = parser.parse_args()
    collect(args.label, args.samples, args.frames)


if __name__ == "__main__":
    main()
