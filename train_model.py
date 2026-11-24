"""
WiFi Intrusion Detection System - Model Training Script
=========================================================
Generates synthetic training data and trains the ML models.
Run this ONCE before starting the main WIDS application.

Usage:
    python train_model.py
"""

import sys
import os
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("WIDS.Train")

import numpy as np
import pandas as pd

import config
from synthetic_data import generate_full_dataset
from ml_model import WIDSModel


def main():
    print("=" * 60)
    print("   WiFi Intrusion Detection System — Model Training")
    print("=" * 60)
    print()

    # ── Step 1: Generate synthetic data ──────────────────────────
    print("[1/4] Generating synthetic training data...")
    df = generate_full_dataset()

    # Save dataset for reference
    dataset_path = os.path.join(config.DATA_DIR, "training_data.csv")
    df.to_csv(dataset_path, index=False)
    print(f"  -> Dataset saved to: {dataset_path}")
    print(f"  -> Samples: {len(df)}")
    print(f"  -> Features: {len(config.FEATURE_COLUMNS)}")
    print(f"  -> Classes: {df['label'].nunique()}")
    print()

    # Print class distribution
    print("  Class Distribution:")
    for label in sorted(df["label"].unique()):
        count = len(df[df["label"] == label])
        name = config.ATTACK_TYPES.get(label, f"Unknown-{label}")
        bar = "#" * (count // 20)
        print(f"    {label} - {name:.<25s} {count:>5d} {bar}")
    print()

    # ── Step 2: Prepare features and labels ──────────────────────
    print("[2/4] Preparing feature matrix...")
    X = df[config.FEATURE_COLUMNS].values
    y = df["label"].values
    print(f"  -> Feature matrix shape: {X.shape}")
    print()

    # ── Step 3: Train the model ──────────────────────────────────
    print("[3/4] Training ML models...")
    model = WIDSModel()
    model.train(X, y)
    print()

    # ── Step 4: Save the model ───────────────────────────────────
    print("[4/4] Saving trained models...")
    model.save()
    print(f"  -> Model saved to: {config.MODEL_FILE}")
    print(f"  -> Scaler saved to: {config.SCALER_FILE}")
    print()

    # ── Feature importance ───────────────────────────────────────
    importance = model.get_feature_importance()
    if importance:
        print("Top 10 Most Important Features:")
        sorted_features = sorted(importance.items(), key=lambda x: x[1], reverse=True)
        for i, (name, score) in enumerate(sorted_features[:10], 1):
            bar = "#" * int(score * 100)
            print(f"  {i:>2d}. {name:.<30s} {score:.4f} {bar}")
    print()

    # ── Quick validation ─────────────────────────────────────────
    print("Quick Validation Test:")
    # Test with a normal sample
    normal_vec = X[y == 0][0]
    pred = model.predict(normal_vec)
    print(f"  Normal traffic  -> {pred['attack_type']} "
          f"(anomaly={pred['is_anomaly']}, conf={pred['confidence']:.2%})")

    # Test with an attack sample
    attack_vec = X[y == 1][0]
    pred = model.predict(attack_vec)
    print(f"  Deauth attack   -> {pred['attack_type']} "
          f"(anomaly={pred['is_anomaly']}, conf={pred['confidence']:.2%})")

    attack_vec = X[y == 4][0]
    pred = model.predict(attack_vec)
    print(f"  DDoS flood      -> {pred['attack_type']} "
          f"(anomaly={pred['is_anomaly']}, conf={pred['confidence']:.2%})")

    print()
    print("[OK] Training complete! You can now run: python main.py")
    print("=" * 60)


if __name__ == "__main__":
    main()
