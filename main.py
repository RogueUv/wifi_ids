"""
WiFi Intrusion Detection System — Main Entry Point
=====================================================
Orchestrates all components: packet capture, feature extraction,
ML prediction, alerting, auto-disconnect, and the dashboard GUI.

Usage:
    1. First train the model:   python train_model.py
    2. Then run the system:     python main.py
    3. (Run as Administrator for packet capture & disconnect features)
"""

import sys
import os
import time
import logging
import threading
import argparse
from datetime import datetime

import numpy as np

import config
from packet_capture import PacketCapture
from feature_extractor import FeatureExtractor
from ml_model import WIDSModel
from network_manager import NetworkManager
from alert_system import AlertSystem
from dashboard import Dashboard

# ─── Logging Setup ───────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(
            os.path.join(config.LOG_DIR, "wids.log"),
            encoding="utf-8",
        ),
    ],
)
logger = logging.getLogger("WIDS.Main")


class IDSEngine:
    """
    Core IDS engine that ties all components together.
    Runs a monitoring loop that:
      1. Captures packets over a time window
      2. Extracts features from the window
      3. Feeds features to the ML model
      4. Raises alerts on detected intrusions
      5. Auto-disconnects on critical threats
    """

    def __init__(self, interface=None, headless=False):
        logger.info("Initializing WiFi Intrusion Detection System...")

        # Components
        self.capture = PacketCapture(interface=interface)
        self.extractor = FeatureExtractor()
        self.model = WIDSModel()
        self.network_manager = NetworkManager()
        self.alert_system = AlertSystem(network_manager=self.network_manager)

        # State
        self._monitoring = False
        self._monitor_thread = None
        self._last_features = None
        self._last_prediction = None
        self._analysis_count = 0
        self._headless = headless

        # Load trained model
        if not self.model.load():
            logger.error(
                "No trained model found! Run 'python train_model.py' first."
            )
            print("\n" + "=" * 55)
            print("  ⚠ No trained model found!")
            print("  Run this command first:")
            print("    python train_model.py")
            print("=" * 55 + "\n")

    def start_monitoring(self, interface=None):
        """Start the full monitoring pipeline."""
        if self._monitoring:
            logger.warning("Monitoring already running.")
            return

        if interface is not None:
            self.capture.interface = interface

        logger.info("Starting monitoring pipeline...")
        self._monitoring = True

        # Start packet capture
        self.capture.start()

        # Start analysis loop in background
        self._monitor_thread = threading.Thread(
            target=self._monitoring_loop,
            daemon=True,
            name="MonitoringLoop",
        )
        self._monitor_thread.start()
        logger.info("✓ Monitoring pipeline started.")

    def stop_monitoring(self):
        """Stop the monitoring pipeline."""
        logger.info("Stopping monitoring pipeline...")
        self._monitoring = False
        self.capture.stop()
        if self._monitor_thread:
            self._monitor_thread.join(timeout=10)
        logger.info("✓ Monitoring pipeline stopped.")

    def _monitoring_loop(self):
        """
        Main monitoring loop. Runs in a background thread.
        Collects packets, extracts features, runs ML, raises alerts.
        """
        logger.info(
            f"Analysis loop started (window: {config.WINDOW_SIZE_SECONDS}s, "
            f"step: {config.SLIDING_WINDOW_STEP}s)"
        )

        while self._monitoring:
            try:
                # Wait for the window duration
                time.sleep(config.SLIDING_WINDOW_STEP)

                if not self._monitoring:
                    break

                # Get captured packets
                packets = self.capture.get_packets(clear=True)

                if not packets:
                    continue

                # Extract features
                feature_vector, features = self.extractor.extract_and_vectorize(
                    packets
                )
                self._last_features = features
                self._analysis_count += 1

                # Run ML prediction
                prediction = self.model.predict(feature_vector)
                self._last_prediction = prediction

                # Log analysis
                status = "🔴 ANOMALY" if prediction["is_anomaly"] else "🟢 Normal"
                logger.info(
                    f"Window #{self._analysis_count}: {status} | "
                    f"Type: {prediction['attack_type']} | "
                    f"Conf: {prediction['confidence']:.1%} | "
                    f"Score: {prediction['anomaly_score']:.3f} | "
                    f"Packets: {len(packets)}"
                )

                # Raise alert if anomaly detected
                if prediction["is_anomaly"]:
                    network_info = self.network_manager.get_current_connection() or {}
                    self.alert_system.raise_alert(
                        prediction=prediction,
                        features=features,
                        network_info=network_info,
                    )

            except Exception as e:
                logger.error(f"Monitoring loop error: {e}", exc_info=True)
                time.sleep(1)

        logger.info("Analysis loop stopped.")

    def get_status(self):
        """Get current system status."""
        capture_stats = self.capture.get_stats() if self.capture else {}
        alert_stats = self.alert_system.get_stats()
        return {
            "monitoring": self._monitoring,
            "model_ready": self.model.is_ready,
            "analysis_count": self._analysis_count,
            "capture": capture_stats,
            "alerts": alert_stats,
            "last_prediction": self._last_prediction,
        }


def main():
    parser = argparse.ArgumentParser(
        description="WiFi Intrusion Detection System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                    Launch with GUI dashboard
  python main.py --headless         Run without GUI (console only)
  python main.py --interface Wi-Fi  Specify network interface
  python main.py --auto-start       Auto-start monitoring on launch
        """,
    )
    parser.add_argument(
        "--interface", "-i", type=str, default=None,
        help="Network interface to monitor (default: auto-detect)",
    )
    parser.add_argument(
        "--headless", action="store_true",
        help="Run without the GUI dashboard (console output only)",
    )
    parser.add_argument(
        "--auto-start", action="store_true",
        help="Automatically start monitoring on launch",
    )
    parser.add_argument(
        "--no-auto-disconnect", action="store_true",
        help="Disable auto-disconnect feature",
    )
    args = parser.parse_args()

    # Banner
    print()
    print("=" * 56)
    print("|     [!] WiFi Intrusion Detection System [!]        |")
    print("|     ML-Powered Network Security Monitor            |")
    print("=" * 56)
    print()

    if args.no_auto_disconnect:
        config.ENABLE_AUTO_DISCONNECT = False

    # Initialize the IDS engine
    engine = IDSEngine(
        interface=args.interface,
        headless=args.headless,
    )

    if not engine.model.is_ready:
        print("⚠ Model not trained. Run 'python train_model.py' first.")
        sys.exit(1)

    if args.auto_start:
        engine.start_monitoring()

    if args.headless:
        # Console-only mode
        logger.info("Running in headless mode. Press Ctrl+C to stop.")
        if not args.auto_start:
            engine.start_monitoring()
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n\nShutting down...")
            engine.stop_monitoring()
            print("Goodbye!")
    else:
        # Launch GUI dashboard
        logger.info("Launching dashboard...")
        dashboard = Dashboard(engine)
        dashboard.run()

        # Cleanup on dashboard close
        if engine._monitoring:
            engine.stop_monitoring()
        print("\nGoodbye!")


if __name__ == "__main__":
    main()
