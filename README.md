# WiFi Intrusion Detection System (WIDS/WIPS)

A **Machine Learning-powered Wireless Intrusion Detection and Prevention System** that monitors your network traffic in real-time, detects attacks, fires desktop alerts, and **automatically disconnects** from compromised WiFi networks.

> **Academic Project** | Department of Computer Science and Engineering  
> Shri Shankaracharya Technical Campus, Bhilai, Chhattisgarh, India  
> Project Guide: Dr. Megha Mishra | Academic Session: 2026-2027

---

## Features

| Feature | Description |
|---------|-------------|
| **Real-Time Monitoring** | Captures and analyzes live network packets using Scapy + Npcap |
| **Dual-Stage ML Detection** | Isolation Forest (anomaly) + Random Forest (200-tree classifier) |
| **9 Attack Classes** | Deauth, ARP Spoofing, Port Scan, DDoS, Evil Twin, MITM, DNS Spoofing, Beacon Flood, Unknown Anomaly |
| **Auto-Disconnect** | Automatically disconnects from WiFi on CRITICAL/HIGH threats via `netsh wlan` |
| **Desktop Alerts** | Windows toast notifications with severity levels |
| **Sound Alerts** | Audible warning beeps for critical threats |
| **GUI Dashboard** | Dark-themed Tkinter dashboard with live stats, alert log, and traffic charts |
| **30-Feature Engineering** | Volume, packet size moments, protocol distributions, TCP flags, triple Shannon entropy |

---

## Project Structure

```
wifi_ids/
├── main.py               # Main entry point & IDS engine orchestrator
├── config.py             # Central configuration
├── packet_capture.py     # Scapy-based packet capture engine
├── feature_extractor.py  # Sliding-window statistical feature extraction (30 features)
├── ml_model.py           # Isolation Forest + Random Forest ML models
├── synthetic_data.py     # Synthetic training data generator
├── network_manager.py    # WiFi disconnect/block/reconnect (Windows netsh)
├── alert_system.py       # Alert handling, notifications, sound
├── dashboard.py          # Tkinter real-time monitoring GUI
├── train_model.py        # Model training script
├── requirements.txt      # Python dependencies
├── data/                 # Training data (auto-generated)
├── models/               # Saved ML models (auto-generated)
└── logs/                 # Alert & packet logs
```

---

## Prerequisites

- **Python 3.8+**
- **Windows OS** (uses `netsh wlan` for WiFi management)
- **Administrator privileges** (required for packet capture and disconnect)
- **[Npcap](https://npcap.com/#download)** — Install with *"WinPcap API-compatible Mode"* checked

---

## Installation

```bash
# 1. Clone the repository
git clone https://github.com/YuvrajPrasad797/wifi_ids.git
cd wifi_ids

# 2. (Optional) Create a virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Usage

### Step 1: Train the ML Model
```bash
python train_model.py
```
Generates 4,200 synthetic labeled traffic windows and trains both models. Models are saved to `models/`.

### Step 2: Run the IDS Dashboard (as Administrator)
```bash
# GUI mode (recommended)
python main.py

# Auto-start monitoring
python main.py --auto-start

# Headless / console-only mode
python main.py --headless

# Specify a network interface
python main.py --interface "Wi-Fi"
```

---

## Attack Detection

| ID | Attack Name | Severity | Layer |
|----|-------------|----------|-------|
| 0 | Normal Traffic | INFO | All |
| 1 | Deauth Attack | CRITICAL | L2 |
| 2 | ARP Spoofing | HIGH | L2/L3 |
| 3 | Port Scan | MEDIUM | L4 |
| 4 | DDoS / Flood | CRITICAL | L3/L4 |
| 5 | Evil Twin | CRITICAL | L2 |
| 6 | Man-in-the-Middle | CRITICAL | L3 |
| 7 | DNS Spoofing | HIGH | L7 |
| 8 | Beacon Flood | MEDIUM | L2 |
| 9 | Unknown Anomaly | MEDIUM | Multi |

---

## Configuration

Edit `config.py` to customize behaviour:

```python
ENABLE_AUTO_DISCONNECT = True       # Auto-disconnect on CRITICAL/HIGH threats
AUTO_DISCONNECT_SEVERITY = ["CRITICAL", "HIGH"]
WINDOW_SIZE_SECONDS = 3             # Feature extraction window
SLIDING_WINDOW_STEP = 1             # Update frequency in seconds
DASHBOARD_REFRESH_MS = 2000         # UI refresh rate
```

---

## Academic Papers

The `docs/` folder contains the full IEEE-formatted academic papers:

- **Research Paper**: `docs/RESEARCH_PAPER_IEEE_FORMAT.pdf` — Full IEEE two-column paper on the system design, feature engineering, dual ML architecture, and evaluation.
- **Base Paper Analysis**: `docs/BASE_PAPER_IEEE_FORMAT.pdf` — Critical review and comparative analysis of foundational IDS literature (Puketza et al., UC Davis).

---

## License

This project is developed for academic purposes under the Department of Computer Science and Engineering, SSTC Bhilai. All rights reserved.
