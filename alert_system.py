"""
WiFi Intrusion Detection System - Alert System
================================================
Handles intrusion alerts: logging, desktop notifications,
sound alerts, and triggering auto-disconnect.
"""

import os
import time
import logging
import threading
from datetime import datetime
from collections import deque

import config

logger = logging.getLogger("WIDS.AlertSystem")

# Try to import desktop notification library
try:
    from plyer import notification as desktop_notify
    PLYER_AVAILABLE = True
except ImportError:
    PLYER_AVAILABLE = False

# Try to import winsound for alert sounds
try:
    import winsound
    WINSOUND_AVAILABLE = True
except ImportError:
    WINSOUND_AVAILABLE = False


class Alert:
    """Represents a single intrusion alert."""

    def __init__(self, attack_type, severity, confidence, anomaly_score,
                 details=None, network_info=None):
        self.id = id(self)
        self.timestamp = time.time()
        self.datetime_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.attack_type = attack_type
        self.severity = severity
        self.confidence = confidence
        self.anomaly_score = anomaly_score
        self.details = details or {}
        self.network_info = network_info or {}
        self.acknowledged = False
        self.auto_disconnected = False

    def __str__(self):
        return (
            f"[{self.datetime_str}] [{self.severity}] {self.attack_type} "
            f"(confidence: {self.confidence:.1%}, score: {self.anomaly_score:.3f})"
        )

    def to_dict(self):
        return {
            "id": self.id,
            "timestamp": self.timestamp,
            "datetime": self.datetime_str,
            "attack_type": self.attack_type,
            "severity": self.severity,
            "confidence": self.confidence,
            "anomaly_score": self.anomaly_score,
            "details": self.details,
            "network_info": self.network_info,
            "acknowledged": self.acknowledged,
            "auto_disconnected": self.auto_disconnected,
        }


class AlertSystem:
    """
    Manages intrusion alerts, notifications, and auto-disconnect triggers.
    """

    def __init__(self, network_manager=None):
        self.alerts = deque(maxlen=config.MAX_ALERT_HISTORY)
        self.network_manager = network_manager
        self._callbacks = []  # UI callbacks
        self._alert_count = 0
        self._critical_count = 0
        self._lock = threading.Lock()

        # Setup file logging for alerts
        self._setup_alert_logger()

    def _setup_alert_logger(self):
        """Setup a dedicated file logger for alerts."""
        self._file_logger = logging.getLogger("WIDS.AlertFile")
        self._file_logger.setLevel(logging.DEBUG)

        os.makedirs(os.path.dirname(config.ALERT_LOG_FILE), exist_ok=True)
        fh = logging.FileHandler(config.ALERT_LOG_FILE, encoding="utf-8")
        fh.setFormatter(logging.Formatter(
            "%(asctime)s | %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
        ))
        self._file_logger.addHandler(fh)

    def add_callback(self, callback):
        """Register a callback for new alerts (used by the dashboard)."""
        self._callbacks.append(callback)

    @property
    def alert_count(self):
        return self._alert_count

    @property
    def critical_count(self):
        return self._critical_count

    def raise_alert(self, prediction, features=None, network_info=None):
        """
        Raise an alert based on ML model prediction.

        Args:
            prediction: dict from WIDSModel.predict()
            features: dict of extracted features (optional, for details)
            network_info: dict of current WiFi connection info (optional)

        Returns:
            Alert object or None if traffic is normal
        """
        if not prediction.get("is_anomaly", False):
            return None

        attack_type = prediction["attack_type"]
        severity = prediction["severity"]
        confidence = prediction["confidence"]
        anomaly_score = prediction["anomaly_score"]

        # Create alert
        alert = Alert(
            attack_type=attack_type,
            severity=severity,
            confidence=confidence,
            anomaly_score=anomaly_score,
            details=features or {},
            network_info=network_info or {},
        )

        with self._lock:
            self.alerts.append(alert)
            self._alert_count += 1
            if severity == "CRITICAL":
                self._critical_count += 1

        # Log to file
        self._file_logger.warning(str(alert))
        logger.warning(f"🚨 ALERT: {alert}")

        # Desktop notification
        if config.ENABLE_DESKTOP_NOTIFICATIONS:
            self._send_notification(alert)

        # Sound alert
        if config.ENABLE_SOUND_ALERTS and severity in ("CRITICAL", "HIGH"):
            self._play_sound(severity)

        # Auto-disconnect
        if self.network_manager and self.network_manager.should_auto_disconnect(severity):
            self._auto_disconnect(alert)

        # Notify UI callbacks
        for cb in self._callbacks:
            try:
                cb(alert)
            except Exception as e:
                logger.error(f"Alert callback error: {e}")

        return alert

    def _send_notification(self, alert):
        """Send a desktop notification."""
        if not PLYER_AVAILABLE:
            return

        try:
            severity_icon = {
                "CRITICAL": "⛔",
                "HIGH": "🔴",
                "MEDIUM": "🟡",
                "INFO": "🟢",
            }
            icon = severity_icon.get(alert.severity, "⚠")

            title = f"{icon} WiFi IDS: {alert.attack_type}"
            message = (
                f"Severity: {alert.severity}\n"
                f"Confidence: {alert.confidence:.1%}\n"
                f"Time: {alert.datetime_str}"
            )
            if alert.network_info.get("name"):
                message += f"\nNetwork: {alert.network_info['name']}"

            # Run in thread to avoid blocking
            threading.Thread(
                target=desktop_notify.notify,
                kwargs={
                    "title": title,
                    "message": message,
                    "timeout": 10,
                    "app_name": "WiFi IDS",
                },
                daemon=True,
            ).start()

        except Exception as e:
            logger.error(f"Notification error: {e}")

    def _play_sound(self, severity):
        """Play an alert sound."""
        if not WINSOUND_AVAILABLE:
            return

        def _beep():
            try:
                if severity == "CRITICAL":
                    # Urgent rapid beeps
                    for _ in range(3):
                        winsound.Beep(1000, 200)
                        time.sleep(0.1)
                elif severity == "HIGH":
                    winsound.Beep(800, 500)
                else:
                    winsound.Beep(600, 300)
            except Exception:
                pass

        threading.Thread(target=_beep, daemon=True).start()

    def _auto_disconnect(self, alert):
        """Trigger auto-disconnect from the network."""
        if not self.network_manager:
            return

        reason = f"{alert.attack_type} detected (confidence: {alert.confidence:.1%})"
        success = self.network_manager.disconnect(reason=reason)
        alert.auto_disconnected = success

        if success:
            logger.critical(
                f"🔌 AUTO-DISCONNECTED from network due to: {alert.attack_type}"
            )

    def get_recent_alerts(self, count=20):
        """Get the most recent alerts."""
        with self._lock:
            alerts = list(self.alerts)
        return alerts[-count:]

    def get_alerts_by_severity(self, severity):
        """Get alerts filtered by severity."""
        with self._lock:
            return [a for a in self.alerts if a.severity == severity]

    def get_stats(self):
        """Get alert statistics."""
        with self._lock:
            alerts = list(self.alerts)

        if not alerts:
            return {
                "total": 0, "critical": 0, "high": 0,
                "medium": 0, "info": 0, "attack_types": {},
            }

        severity_counts = {}
        attack_counts = {}
        for alert in alerts:
            severity_counts[alert.severity] = severity_counts.get(alert.severity, 0) + 1
            attack_counts[alert.attack_type] = attack_counts.get(alert.attack_type, 0) + 1

        return {
            "total": len(alerts),
            "critical": severity_counts.get("CRITICAL", 0),
            "high": severity_counts.get("HIGH", 0),
            "medium": severity_counts.get("MEDIUM", 0),
            "info": severity_counts.get("INFO", 0),
            "attack_types": attack_counts,
        }

    def clear_alerts(self):
        """Clear all alerts."""
        with self._lock:
            self.alerts.clear()
            self._alert_count = 0
            self._critical_count = 0
