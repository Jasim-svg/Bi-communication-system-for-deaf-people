"""
LSTM Model Training Script for Sign Language Recognition.

Usage:
    python scripts/train_model.py --epochs 50 --batch-size 32

Expects dataset/ to contain sub-folders named after each sign label,
each containing .npy files of shape (SEQUENCE_LENGTH, NUM_LANDMARKS).
"""
import argparse
import os
import sys
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from config import DATASET_DIR, MODEL_PATH, SIGN_LABELS_PATH, SEQUENCE_LENGTH, NUM_LANDMARKS


def load_dataset():
    X, y, labels = [], [], []
    label_dirs = sorted([
        d for d in os.listdir(DATASET_DIR)
        if os.path.isdir(os.path.join(DATASET_DIR, d))
    ])

    if not label_dirs:
        raise RuntimeError(f"No label directories found in '{DATASET_DIR}'. "
                           "Run scripts/collect_data.py first.")

    for idx, label in enumerate(label_dirs):
        label_dir = os.path.join(DATASET_DIR, label)
        files = [f for f in os.listdir(label_dir) if f.endswith(".npy")]
        print(f"  [{idx:3d}] {label:<20} {len(files)} samples")
        for npy_file in files:
            seq = np.load(os.path.join(label_dir, npy_file))
            if seq.shape == (SEQUENCE_LENGTH, NUM_LANDMARKS):
                X.append(seq)
                y.append(idx)
        labels.append(label)

    return np.array(X), np.array(y), labels


def build_model(num_classes: int) -> "tf.keras.Model":
    import tensorflow as tf
    model = tf.keras.Sequential([
        tf.keras.layers.Input(shape=(SEQUENCE_LENGTH, NUM_LANDMARKS)),
        tf.keras.layers.LSTM(128, return_sequences=True),
        tf.keras.layers.Dropout(0.3),
        tf.keras.layers.LSTM(64),
        tf.keras.layers.Dropout(0.3),
        tf.keras.layers.Dense(64, activation="relu"),
        tf.keras.layers.Dense(num_classes, activation="softmax"),
    ])
    model.compile(
        optimizer="adam",
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    return model


def train(epochs: int, batch_size: int, val_split: float = 0.2):
    import tensorflow as tf
    from sklearn.model_selection import train_test_split

    print("Loading dataset …")
    X, y, labels = load_dataset()
    print(f"Dataset: {X.shape[0]} samples | {len(labels)} classes")

    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=val_split, random_state=42, stratify=y
    )

    model = build_model(len(labels))
    model.summary()

    callbacks = [
        tf.keras.callbacks.EarlyStopping(patience=10, restore_best_weights=True),
        tf.keras.callbacks.ReduceLROnPlateau(patience=5, factor=0.5),
        tf.keras.callbacks.ModelCheckpoint(MODEL_PATH, save_best_only=True),
    ]

    history = model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=epochs,
        batch_size=batch_size,
        callbacks=callbacks,
    )

    # Save labels array
    os.makedirs(os.path.dirname(SIGN_LABELS_PATH), exist_ok=True)
    np.save(SIGN_LABELS_PATH, np.array(labels))
    print(f"\nModel saved → {MODEL_PATH}")
    print(f"Labels saved → {SIGN_LABELS_PATH}")

    final_acc = history.history["val_accuracy"][-1]
    print(f"Final validation accuracy: {final_acc:.2%}")


def main():
    parser = argparse.ArgumentParser(description="Train LSTM sign language model")
    parser.add_argument("--epochs", type=int, default=50)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--val-split", type=float, default=0.2)
    args = parser.parse_args()
    train(args.epochs, args.batch_size, args.val_split)


if __name__ == "__main__":
    main()
