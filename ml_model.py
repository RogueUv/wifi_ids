"""
WiFi Intrusion Detection System - ML Model
============================================
Machine learning engine combining Isolation Forest (anomaly detection)
and Random Forest (attack classification) for WiFi intrusion detection.
"""

import os
import logging
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import joblib

import config

logger = logging.getLogger("WIDS.MLModel")


class WIDSModel:
    """
    Dual-model intrusion detection:
      1. Isolation Forest  → unsupervised anomaly detection
      2. Random Forest     → supervised attack type classification
    """

    def __init__(self):
        self.scaler = StandardScaler()
        self.anomaly_detector = IsolationForest(
            contamination=config.CONTAMINATION,
            n_estimators=200,
            max_samples="auto",
            random_state=42,
            n_jobs=-1,
        )
        self.classifier = RandomForestClassifier(
            n_estimators=200,
            max_depth=20,
            min_samples_split=5,
            random_state=42,
            n_jobs=-1,
        )
        self._is_fitted = False
        self._classifier_fitted = False

    @property
    def is_ready(self):
        return self._is_fitted

    # ─── Training ────────────────────────────────────────────────────────────

    def train(self, X, y=None):
        """
        Train both models.

        Args:
            X: Feature matrix (numpy array or DataFrame), shape (n_samples, n_features)
            y: Optional labels array. If provided, trains the classifier too.
               Labels should use config.ATTACK_TYPES keys (0=Normal, 1=Deauth, etc.)
        """
        logger.info(f"Training on {X.shape[0]} samples with {X.shape[1]} features...")

        if isinstance(X, pd.DataFrame):
            X = X[config.FEATURE_COLUMNS].values

        # Scale features
        X_scaled = self.scaler.fit_transform(X)

        # Train anomaly detector (unsupervised)
        logger.info("Training Isolation Forest anomaly detector...")
        self.anomaly_detector.fit(X_scaled)
        self._is_fitted = True

        # Train classifier (supervised) if labels provided
        if y is not None:
            logger.info("Training Random Forest classifier...")
            X_train, X_test, y_train, y_test = train_test_split(
                X_scaled, y, test_size=0.2, random_state=42, stratify=y
            )
            self.classifier.fit(X_train, y_train)
            self._classifier_fitted = True

            # Evaluate
            y_pred = self.classifier.predict(X_test)
            acc = accuracy_score(y_test, y_pred)
            logger.info(f"Classifier accuracy: {acc:.4f}")
            logger.info("\n" + classification_report(
                y_test, y_pred,
                target_names=[config.ATTACK_TYPES.get(i, f"Class_{i}")
                              for i in sorted(set(y))],
                zero_division=0,
            ))

        logger.info("Training complete.")

    def save(self, model_path=None, scaler_path=None):
        """Save trained models to disk."""
        model_path = model_path or config.MODEL_FILE
        scaler_path = scaler_path or config.SCALER_FILE

        model_data = {
            "anomaly_detector": self.anomaly_detector,
            "classifier": self.classifier,
            "is_fitted": self._is_fitted,
            "classifier_fitted": self._classifier_fitted,
        }
        joblib.dump(model_data, model_path)
        joblib.dump(self.scaler, scaler_path)
        logger.info(f"Models saved to {model_path}")

    def load(self, model_path=None, scaler_path=None):
        """Load trained models from disk."""
        model_path = model_path or config.MODEL_FILE
        scaler_path = scaler_path or config.SCALER_FILE

        if not os.path.exists(model_path):
            logger.warning(f"Model file not found: {model_path}")
            return False

        try:
            model_data = joblib.load(model_path)
            self.anomaly_detector = model_data["anomaly_detector"]
            self.classifier = model_data["classifier"]
            self._is_fitted = model_data["is_fitted"]
            self._classifier_fitted = model_data["classifier_fitted"]
            self.scaler = joblib.load(scaler_path)
            logger.info("Models loaded successfully.")
            return True
        except Exception as e:
            logger.error(f"Failed to load models: {e}")
            return False

    # ─── Prediction ──────────────────────────────────────────────────────────

    def predict(self, feature_vector):
        """
        Predict whether a feature vector is normal or an intrusion.

        Args:
            feature_vector: 1D numpy array of features

        Returns:
            dict with keys:
                - is_anomaly (bool)
                - anomaly_score (float): lower = more anomalous
                - attack_type (str): classified attack name
                - attack_label (int): numeric label
                - confidence (float): classifier confidence 0-1
                - severity (str): from config.SEVERITY_LEVELS
        """
        if not self._is_fitted:
            logger.warning("Model not trained yet. Run train_model.py first.")
            return self._default_prediction()

        # Reshape for single sample
        X = feature_vector.reshape(1, -1)
        X_scaled = self.scaler.transform(X)

        # Anomaly detection
        anomaly_pred = self.anomaly_detector.predict(X_scaled)[0]  # 1=normal, -1=anomaly
        anomaly_score = self.anomaly_detector.decision_function(X_scaled)[0]
        is_anomaly = anomaly_pred == -1

        # Attack classification
        attack_label = 0  # Normal
        confidence = 1.0
        if self._classifier_fitted:
            attack_label = int(self.classifier.predict(X_scaled)[0])
            probabilities = self.classifier.predict_proba(X_scaled)[0]
            confidence = float(max(probabilities))
        elif is_anomaly:
            attack_label = 9  # Unknown Anomaly
            confidence = min(1.0, abs(anomaly_score) / 0.5)

        attack_type = config.ATTACK_TYPES.get(attack_label, "Unknown Anomaly")
        severity = config.SEVERITY_LEVELS.get(attack_type, "MEDIUM")

        # Override: if anomaly detector says normal but classifier disagrees
        if not is_anomaly and attack_label != 0 and confidence > 0.7:
            is_anomaly = True

        # Override: if anomaly but classified as Normal
        if is_anomaly and attack_label == 0:
            attack_type = "Unknown Anomaly"
            attack_label = 9
            severity = "MEDIUM"

        return {
            "is_anomaly": is_anomaly,
            "anomaly_score": round(float(anomaly_score), 4),
            "attack_type": attack_type,
            "attack_label": attack_label,
            "confidence": round(confidence, 4),
            "severity": severity,
        }

    def _default_prediction(self):
        return {
            "is_anomaly": False,
            "anomaly_score": 0.0,
            "attack_type": "Normal",
            "attack_label": 0,
            "confidence": 0.0,
            "severity": "INFO",
        }

    def get_feature_importance(self):
        """Get feature importance from the Random Forest classifier."""
        if not self._classifier_fitted:
            return {}
        importances = self.classifier.feature_importances_
        return dict(zip(config.FEATURE_COLUMNS, importances))
