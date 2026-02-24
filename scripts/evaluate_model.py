"""
Model Evaluation Script
Loads the trained model and generates:
  - Confusion matrix (saved as models/confusion_matrix.png)
  - Classification report (saved as models/evaluation_report.txt)

Usage:
    python scripts/evaluate_model.py
"""
import os
import sys
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from config import DATASET_DIR, MODEL_PATH, SIGN_LABELS_PATH, SEQUENCE_LENGTH, NUM_LANDMARKS


def load_dataset():
    from scripts.train_model import load_dataset as _load
    return _load()


def evaluate():
    import tensorflow as tf
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from sklearn.metrics import classification_report, confusion_matrix
    import seaborn  # optional pretty heatmap

    if not os.path.exists(MODEL_PATH):
        print(f"[ERROR] Model not found at {MODEL_PATH}. Run train_model.py first.")
        sys.exit(1)

    print("Loading model …")
    model = tf.keras.models.load_model(MODEL_PATH)
    labels = list(np.load(SIGN_LABELS_PATH, allow_pickle=True))

    print("Loading dataset …")
    X, y, _ = load_dataset()

    print("Running predictions …")
    preds = model.predict(X, verbose=1)
    y_pred = np.argmax(preds, axis=1)

    report = classification_report(y, y_pred, target_names=labels)
    print("\n" + report)

    report_path = os.path.join(os.path.dirname(MODEL_PATH), "evaluation_report.txt")
    with open(report_path, "w") as f:
        f.write(report)
    print(f"Report saved → {report_path}")

    # Confusion matrix
    cm = confusion_matrix(y, y_pred)
    fig, ax = plt.subplots(figsize=(max(8, len(labels)), max(6, len(labels) - 2)))
    try:
        seaborn.heatmap(cm, annot=True, fmt="d", xticklabels=labels,
                        yticklabels=labels, cmap="Blues", ax=ax)
    except Exception:
        im = ax.imshow(cm, interpolation="nearest", cmap="Blues")
        ax.set_xticks(range(len(labels)))
        ax.set_yticks(range(len(labels)))
        ax.set_xticklabels(labels, rotation=45, ha="right")
        ax.set_yticklabels(labels)

    ax.set_xlabel("Predicted")
    ax.set_ylabel("True")
    ax.set_title("Sign Language Recognition — Confusion Matrix")
    plt.tight_layout()

    cm_path = os.path.join(os.path.dirname(MODEL_PATH), "confusion_matrix.png")
    plt.savefig(cm_path, dpi=150)
    print(f"Confusion matrix saved → {cm_path}")


if __name__ == "__main__":
    evaluate()
