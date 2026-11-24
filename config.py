"""
WiFi Intrusion Detection System - Configuration
================================================
Central configuration for all WIDS components.
"""

import os

# â”€â”€â”€ Paths â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
MODEL_DIR = os.path.join(BASE_DIR, "models")
LOG_DIR = os.path.join(BASE_DIR, "logs")

# Create directories if they don't exist
for d in [DATA_DIR, MODEL_DIR, LOG_DIR]:
    os.makedirs(d, exist_ok=True)

# â”€â”€â”€ Packet Capture Settings â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
SNIFF_INTERFACE = None          # None = auto-detect; set to e.g. "Wi-Fi" on Windows
SNIFF_TIMEOUT = 0               # 0 = continuous
MONITOR_MODE = False            # Set True if your adapter supports monitor mode

# â”€â”€â”€ Feature Extraction â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
WINDOW_SIZE_SECONDS = 3        # Aggregate packets over this window
SLIDING_WINDOW_STEP = 1         # Step size for sliding window (seconds)

# â”€â”€â”€ ML Model Settings â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
MODEL_FILE = os.path.join(MODEL_DIR, "wids_model.joblib")
SCALER_FILE = os.path.join(MODEL_DIR, "wids_scaler.joblib")
ANOMALY_THRESHOLD = -0.3        # Isolation Forest decision threshold
CONTAMINATION = 0.05            # Expected proportion of anomalies in training data

# Feature columns used by the model
FEATURE_COLUMNS = [
    "packet_count",
    "unique_src_macs",
    "unique_dst_macs",
    "avg_packet_size",
    "std_packet_size",
    "max_packet_size",
    "min_packet_size",
    "tcp_count",
    "udp_count",
    "icmp_count",
    "arp_count",
    "dns_count",
    "http_count",
    "syn_count",
    "syn_ack_count",
    "fin_count",
    "rst_count",
    "ack_count",
    "unique_ports",
    "avg_ttl",
    "packets_per_second",
    "bytes_per_second",
    "src_entropy",
    "dst_entropy",
    "port_entropy",
    "arp_ratio",
    "syn_ratio",
    "icmp_ratio",
    "small_packet_ratio",
    "large_packet_ratio",
]

# â”€â”€â”€ Attack Classification Labels â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
ATTACK_TYPES = {
    0: "Normal",
    1: "Deauth Attack",
    2: "ARP Spoofing",
    3: "Port Scan",
    4: "DDoS / Flood",
    5: "Evil Twin",
    6: "Man-in-the-Middle",
    7: "DNS Spoofing",
    8: "Beacon Flood",
    9: "Unknown Anomaly",
}

SEVERITY_LEVELS = {
    "Normal": "INFO",
    "Deauth Attack": "CRITICAL",
    "ARP Spoofing": "HIGH",
    "Port Scan": "MEDIUM",
    "DDoS / Flood": "CRITICAL",
    "Evil Twin": "CRITICAL",
    "Man-in-the-Middle": "CRITICAL",
    "DNS Spoofing": "HIGH",
    "Beacon Flood": "MEDIUM",
    "Unknown Anomaly": "MEDIUM",
}

# â”€â”€â”€ Alert Settings â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
ENABLE_DESKTOP_NOTIFICATIONS = True
ENABLE_SOUND_ALERTS = True
ENABLE_AUTO_DISCONNECT = True       # Auto-disconnect on CRITICAL threats
AUTO_DISCONNECT_SEVERITY = ["CRITICAL", "HIGH"]  # Severities that trigger disconnect
ALERT_LOG_FILE = os.path.join(LOG_DIR, "alerts.log")
PACKET_LOG_FILE = os.path.join(LOG_DIR, "packets.log")

# â”€â”€â”€ Dashboard Settings â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
DASHBOARD_REFRESH_MS = 2000         # Dashboard refresh interval in ms
MAX_ALERT_HISTORY = 200             # Max alerts to keep in memory
MAX_CHART_POINTS = 60               # Max data points on live charts

# â”€â”€â”€ Colors (for dashboard) â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
COLORS = {
    "bg": "#0d1117",
    "surface": "#161b22",
    "surface2": "#21262d",
    "border": "#30363d",
    "text": "#c9d1d9",
    "text_dim": "#8b949e",
    "accent": "#58a6ff",
    "success": "#3fb950",
    "warning": "#d29922",
    "danger": "#f85149",
    "critical": "#ff4444",
    "info": "#58a6ff",
}
