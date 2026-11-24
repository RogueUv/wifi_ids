"""
WiFi Intrusion Detection System - Real-Time Dashboard
=======================================================
Tkinter-based GUI dashboard for monitoring WiFi traffic,
viewing alerts, and controlling the IDS in real-time.
"""

import time
import threading
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from datetime import datetime
from collections import deque
import logging

import config

logger = logging.getLogger("WIDS.Dashboard")


class Dashboard:
    """
    Real-time monitoring dashboard for the WiFi IDS.
    Shows live traffic stats, alerts, and system controls.
    """

    def __init__(self, ids_engine):
        """
        Args:
            ids_engine: Reference to the main IDSEngine instance.
        """
        self.engine = ids_engine
        self.root = None
        self._running = False
        self._alert_queue = deque(maxlen=100)
        self._traffic_data = deque(maxlen=config.MAX_CHART_POINTS)

    def run(self):
        """Launch the dashboard (blocks until window is closed)."""
        self.root = tk.Tk()
        self.root.title("🛡️ WiFi Intrusion Detection System")
        self.root.geometry("1100x750")
        self.root.minsize(900, 600)
        self.root.configure(bg=config.COLORS["bg"])

        # Set icon and styling
        self._setup_styles()
        self._build_ui()
        self._running = True

        # Register alert callback
        self.engine.alert_system.add_callback(self._on_alert)

        # Start periodic refresh
        self._refresh()

        # Handle window close
        self.root.protocol("WM_DELETE_CLOSE", self._on_close)

        try:
            self.root.mainloop()
        finally:
            self._running = False

    def _setup_styles(self):
        """Configure ttk styles for dark theme."""
        style = ttk.Style()
        style.theme_use("clam")

        c = config.COLORS
        style.configure("Dark.TFrame", background=c["bg"])
        style.configure("Surface.TFrame", background=c["surface"])
        style.configure("Card.TFrame", background=c["surface"], relief="solid")

        style.configure("Title.TLabel",
                        background=c["bg"], foreground=c["text"],
                        font=("Segoe UI", 18, "bold"))
        style.configure("Heading.TLabel",
                        background=c["surface"], foreground=c["text"],
                        font=("Segoe UI", 12, "bold"))
        style.configure("Stat.TLabel",
                        background=c["surface"], foreground=c["accent"],
                        font=("Consolas", 24, "bold"))
        style.configure("StatLabel.TLabel",
                        background=c["surface"], foreground=c["text_dim"],
                        font=("Segoe UI", 9))
        style.configure("Normal.TLabel",
                        background=c["surface"], foreground=c["text"],
                        font=("Segoe UI", 10))
        style.configure("Status.TLabel",
                        background=c["bg"], foreground=c["success"],
                        font=("Segoe UI", 10, "bold"))

        style.configure("Green.TButton",
                        background=c["success"], foreground="white",
                        font=("Segoe UI", 10, "bold"), padding=8)
        style.configure("Red.TButton",
                        background=c["danger"], foreground="white",
                        font=("Segoe UI", 10, "bold"), padding=8)
        style.configure("Blue.TButton",
                        background=c["accent"], foreground="white",
                        font=("Segoe UI", 10, "bold"), padding=8)

    def _build_ui(self):
        """Build the dashboard UI layout."""
        c = config.COLORS

        # ── Title Bar ────────────────────────────────────────────────
        title_frame = tk.Frame(self.root, bg=c["bg"], pady=10)
        title_frame.pack(fill=tk.X, padx=15)

        tk.Label(title_frame, text="🛡️ WiFi Intrusion Detection System",
                 bg=c["bg"], fg=c["text"],
                 font=("Segoe UI", 18, "bold")).pack(side=tk.LEFT)

        self.status_label = tk.Label(title_frame, text="● INITIALIZING",
                                     bg=c["bg"], fg=c["warning"],
                                     font=("Segoe UI", 11, "bold"))
        self.status_label.pack(side=tk.RIGHT)

        # ── Stats Cards Row ──────────────────────────────────────────
        stats_frame = tk.Frame(self.root, bg=c["bg"])
        stats_frame.pack(fill=tk.X, padx=15, pady=(0, 10))

        self.stat_cards = {}
        card_defs = [
            ("packets", "Total Packets", "0", c["accent"]),
            ("pps", "Packets/sec", "0", c["accent"]),
            ("alerts", "Total Alerts", "0", c["warning"]),
            ("critical", "Critical", "0", c["danger"]),
            ("network", "Connected To", "—", c["success"]),
        ]

        for i, (key, label, default, color) in enumerate(card_defs):
            card = tk.Frame(stats_frame, bg=c["surface"],
                           highlightbackground=c["border"],
                           highlightthickness=1, padx=15, pady=10)
            card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=3)

            val_label = tk.Label(card, text=default, bg=c["surface"],
                                fg=color, font=("Consolas", 22, "bold"))
            val_label.pack()

            tk.Label(card, text=label, bg=c["surface"],
                    fg=c["text_dim"], font=("Segoe UI", 9)).pack()

            self.stat_cards[key] = val_label

        # ── Main Content (Notebook with tabs) ────────────────────────
        notebook_frame = tk.Frame(self.root, bg=c["bg"])
        notebook_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 5))

        self.notebook = ttk.Notebook(notebook_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Tab 1: Live Alerts
        self._build_alerts_tab()

        # Tab 2: Traffic Monitor
        self._build_traffic_tab()

        # Tab 3: Network Info
        self._build_network_tab()

        # ── Control Bar ──────────────────────────────────────────────
        self._build_control_bar()

    def _build_alerts_tab(self):
        """Build the alerts tab."""
        c = config.COLORS
        alerts_frame = tk.Frame(self.notebook, bg=c["surface"])
        self.notebook.add(alerts_frame, text="  🚨 Live Alerts  ")

        # Alert log (scrolled text)
        self.alert_text = scrolledtext.ScrolledText(
            alerts_frame, bg=c["bg"], fg=c["text"],
            font=("Consolas", 10), wrap=tk.WORD,
            insertbackground=c["text"], selectbackground=c["accent"],
            relief=tk.FLAT, padx=10, pady=10,
        )
        self.alert_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.alert_text.config(state=tk.DISABLED)

        # Configure text tags for severity colors
        self.alert_text.tag_config("CRITICAL", foreground=c["critical"],
                                    font=("Consolas", 10, "bold"))
        self.alert_text.tag_config("HIGH", foreground="#ff6b6b")
        self.alert_text.tag_config("MEDIUM", foreground=c["warning"])
        self.alert_text.tag_config("INFO", foreground=c["success"])
        self.alert_text.tag_config("NORMAL", foreground=c["text_dim"])
        self.alert_text.tag_config("HEADER", foreground=c["accent"],
                                    font=("Consolas", 10, "bold"))
        self.alert_text.tag_config("DISCONNECT", foreground="#ff4444",
                                    font=("Consolas", 11, "bold"))

        # Add welcome message
        self._append_alert_text(
            "WiFi IDS Alert Monitor Started\n"
            "Waiting for traffic analysis...\n"
            "─" * 60 + "\n",
            "HEADER"
        )

    def _build_traffic_tab(self):
        """Build the traffic monitoring tab."""
        c = config.COLORS
        traffic_frame = tk.Frame(self.notebook, bg=c["surface"])
        self.notebook.add(traffic_frame, text="  📊 Traffic Monitor  ")

        # Traffic details
        self.traffic_text = scrolledtext.ScrolledText(
            traffic_frame, bg=c["bg"], fg=c["text"],
            font=("Consolas", 10), wrap=tk.WORD,
            insertbackground=c["text"], relief=tk.FLAT,
            padx=10, pady=10,
        )
        self.traffic_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.traffic_text.config(state=tk.DISABLED)
        self.traffic_text.tag_config("LABEL", foreground=c["accent"])
        self.traffic_text.tag_config("VALUE", foreground=c["text"])
        self.traffic_text.tag_config("HEADER", foreground=c["accent"],
                                     font=("Consolas", 11, "bold"))

    def _build_network_tab(self):
        """Build the network info tab."""
        c = config.COLORS
        network_frame = tk.Frame(self.notebook, bg=c["surface"])
        self.notebook.add(network_frame, text="  📡 Network Info  ")

        self.network_text = scrolledtext.ScrolledText(
            network_frame, bg=c["bg"], fg=c["text"],
            font=("Consolas", 10), wrap=tk.WORD,
            insertbackground=c["text"], relief=tk.FLAT,
            padx=10, pady=10,
        )
        self.network_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.network_text.config(state=tk.DISABLED)
        self.network_text.tag_config("LABEL", foreground=c["accent"])
        self.network_text.tag_config("HEADER", foreground=c["accent"],
                                     font=("Consolas", 11, "bold"))

    def _build_control_bar(self):
        """Build the bottom control bar."""
        c = config.COLORS
        control_frame = tk.Frame(self.root, bg=c["surface"],
                                highlightbackground=c["border"],
                                highlightthickness=1, pady=8)
        control_frame.pack(fill=tk.X, padx=15, pady=(0, 10))

        # Interface selector
        tk.Label(control_frame, text="Interface:", bg=c["surface"], fg=c["text_dim"]).pack(side=tk.LEFT, padx=(15, 5))
        self.iface_combo = ttk.Combobox(control_frame, state="readonly", width=30)
        self.iface_combo.pack(side=tk.LEFT, padx=5)
        ifaces = ["Any/Default"]
        if hasattr(self.engine.capture, "get_available_interfaces"):
            ifaces.extend(self.engine.capture.get_available_interfaces())
        self.iface_combo["values"] = ifaces
        self.iface_combo.current(0)

        # Start/Stop button
        self.start_btn = tk.Button(
            control_frame, text="▶ Start Monitoring",
            bg=c["success"], fg="white",
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT, padx=15, pady=5,
            command=self._toggle_monitoring,
        )
        self.start_btn.pack(side=tk.LEFT, padx=5)

        # Clear Alerts button
        tk.Button(
            control_frame, text="🗑 Clear Alerts",
            bg=c["surface2"], fg=c["text"],
            font=("Segoe UI", 10),
            relief=tk.FLAT, padx=15, pady=5,
            command=self._clear_alerts,
        ).pack(side=tk.LEFT, padx=5)

        # Manual Disconnect button
        tk.Button(
            control_frame, text="🔌 Disconnect WiFi",
            bg=c["danger"], fg="white",
            font=("Segoe UI", 10, "bold"),
            relief=tk.FLAT, padx=15, pady=5,
            command=self._manual_disconnect,
        ).pack(side=tk.LEFT, padx=5)

        # Auto-disconnect toggle
        self.auto_disconnect_var = tk.BooleanVar(value=config.ENABLE_AUTO_DISCONNECT)
        tk.Checkbutton(
            control_frame, text="Auto-Disconnect on Threats",
            variable=self.auto_disconnect_var,
            bg=c["surface"], fg=c["text"],
            selectcolor=c["bg"],
            font=("Segoe UI", 10),
            command=self._toggle_auto_disconnect,
        ).pack(side=tk.RIGHT, padx=10)

    # ─── UI Update Methods ───────────────────────────────────────────────────

    def _refresh(self):
        """Periodic UI refresh."""
        if not self._running:
            return

        try:
            self._update_stats()
            self._update_traffic_tab()
            self._update_network_tab()
            self._process_alert_queue()
        except Exception as e:
            logger.error(f"Dashboard refresh error: {e}")

        if self._running and self.root:
            self.root.after(config.DASHBOARD_REFRESH_MS, self._refresh)

    def _update_stats(self):
        """Update the stats cards."""
        # Capture stats
        if hasattr(self.engine, 'capture') and self.engine.capture:
            stats = self.engine.capture.get_stats()
            self.stat_cards["packets"].config(
                text=f"{stats.get('total_packets', 0):,}")
            self.stat_cards["pps"].config(
                text=f"{stats.get('packets_per_second', 0):.0f}")

        # Alert stats
        alert_stats = self.engine.alert_system.get_stats()
        self.stat_cards["alerts"].config(text=str(alert_stats["total"]))
        self.stat_cards["critical"].config(text=str(alert_stats["critical"]))

        # Network info
        if hasattr(self.engine, 'network_manager'):
            conn = self.engine.network_manager.get_current_connection()
            if conn:
                name = conn.get("name", "Unknown")
                self.stat_cards["network"].config(text=name[:15])
            else:
                self.stat_cards["network"].config(
                    text="Disconnected",
                    fg=config.COLORS["danger"])

        # Status indicator
        if hasattr(self.engine, '_monitoring') and self.engine._monitoring:
            self.status_label.config(text="● MONITORING",
                                     fg=config.COLORS["success"])
            self.start_btn.config(text="⏹ Stop Monitoring",
                                  bg=config.COLORS["danger"])
        else:
            self.status_label.config(text="● STOPPED",
                                     fg=config.COLORS["text_dim"])
            self.start_btn.config(text="▶ Start Monitoring",
                                  bg=config.COLORS["success"])

    def _update_traffic_tab(self):
        """Update traffic monitor tab with latest analysis."""
        if not hasattr(self.engine, '_last_features') or not self.engine._last_features:
            return

        features = self.engine._last_features
        prediction = getattr(self.engine, '_last_prediction', None)

        self.traffic_text.config(state=tk.NORMAL)
        self.traffic_text.delete("1.0", tk.END)

        self.traffic_text.insert(tk.END, "═══ Latest Traffic Window Analysis ═══\n\n",
                                "HEADER")

        if prediction:
            status = "🔴 ANOMALY" if prediction["is_anomaly"] else "🟢 NORMAL"
            self.traffic_text.insert(tk.END, f"Status:       {status}\n", "VALUE")
            self.traffic_text.insert(tk.END,
                f"Attack Type:  {prediction['attack_type']}\n", "VALUE")
            self.traffic_text.insert(tk.END,
                f"Confidence:   {prediction['confidence']:.1%}\n", "VALUE")
            self.traffic_text.insert(tk.END,
                f"Anomaly Score: {prediction['anomaly_score']:.4f}\n", "VALUE")
            self.traffic_text.insert(tk.END, "\n")

        self.traffic_text.insert(tk.END, "─── Packet Statistics ───\n", "HEADER")
        stat_keys = [
            ("packet_count", "Packets"),
            ("packets_per_second", "Packets/sec"),
            ("bytes_per_second", "Bytes/sec"),
            ("unique_src_macs", "Unique Src MACs"),
            ("unique_dst_macs", "Unique Dst MACs"),
            ("avg_packet_size", "Avg Packet Size"),
        ]
        for key, label in stat_keys:
            val = features.get(key, 0)
            if isinstance(val, float):
                self.traffic_text.insert(tk.END,
                    f"  {label:.<25s} {val:>10.1f}\n", "VALUE")
            else:
                self.traffic_text.insert(tk.END,
                    f"  {label:.<25s} {val:>10}\n", "VALUE")

        self.traffic_text.insert(tk.END, "\n─── Protocol Breakdown ───\n", "HEADER")
        proto_keys = [
            ("tcp_count", "TCP"), ("udp_count", "UDP"),
            ("icmp_count", "ICMP"), ("arp_count", "ARP"),
            ("dns_count", "DNS"), ("http_count", "HTTP"),
        ]
        for key, label in proto_keys:
            val = features.get(key, 0)
            self.traffic_text.insert(tk.END,
                f"  {label:.<25s} {val:>10.0f}\n", "VALUE")

        self.traffic_text.insert(tk.END, "\n─── TCP Flags ───\n", "HEADER")
        flag_keys = [
            ("syn_count", "SYN"), ("syn_ack_count", "SYN-ACK"),
            ("ack_count", "ACK"), ("fin_count", "FIN"),
            ("rst_count", "RST"),
        ]
        for key, label in flag_keys:
            val = features.get(key, 0)
            self.traffic_text.insert(tk.END,
                f"  {label:.<25s} {val:>10.0f}\n", "VALUE")

        self.traffic_text.insert(tk.END, "\n─── Entropy / Ratios ───\n", "HEADER")
        entropy_keys = [
            ("src_entropy", "Source Entropy"),
            ("dst_entropy", "Dest Entropy"),
            ("port_entropy", "Port Entropy"),
            ("arp_ratio", "ARP Ratio"),
            ("syn_ratio", "SYN Ratio"),
            ("icmp_ratio", "ICMP Ratio"),
        ]
        for key, label in entropy_keys:
            val = features.get(key, 0)
            self.traffic_text.insert(tk.END,
                f"  {label:.<25s} {val:>10.4f}\n", "VALUE")

        self.traffic_text.config(state=tk.DISABLED)

    def _update_network_tab(self):
        """Update network info tab."""
        if not hasattr(self.engine, 'network_manager'):
            return

        self.network_text.config(state=tk.NORMAL)
        self.network_text.delete("1.0", tk.END)

        conn = self.engine.network_manager.get_current_connection()

        self.network_text.insert(tk.END, "═══ Current WiFi Connection ═══\n\n",
                                "HEADER")

        if conn:
            for key, value in conn.items():
                label = key.replace("_", " ").title()
                self.network_text.insert(tk.END,
                    f"  {label:.<25s} {value}\n")
        else:
            self.network_text.insert(tk.END,
                "  ⚠ Not connected to any WiFi network\n")

        # Disconnect history
        history = self.engine.network_manager.get_disconnect_history()
        if history:
            self.network_text.insert(tk.END,
                "\n═══ Auto-Disconnect History ═══\n\n", "HEADER")
            for entry in reversed(history[-10:]):
                ts = datetime.fromtimestamp(entry["timestamp"]).strftime(
                    "%H:%M:%S")
                self.network_text.insert(tk.END,
                    f"  [{ts}] {entry['network']} — {entry['reason']}\n")

        self.network_text.config(state=tk.DISABLED)

    def _on_alert(self, alert):
        """Callback when a new alert is raised (may be from another thread)."""
        self._alert_queue.append(alert)

    def _process_alert_queue(self):
        """Process queued alerts (thread-safe UI update)."""
        while self._alert_queue:
            alert = self._alert_queue.popleft()
            severity_symbols = {
                "CRITICAL": "⛔ CRITICAL",
                "HIGH": "🔴 HIGH",
                "MEDIUM": "🟡 MEDIUM",
                "INFO": "🟢 INFO",
            }
            symbol = severity_symbols.get(alert.severity, "⚠ UNKNOWN")

            text = (
                f"\n{'━' * 55}\n"
                f"  {symbol} — {alert.attack_type}\n"
                f"  Time:       {alert.datetime_str}\n"
                f"  Confidence: {alert.confidence:.1%}\n"
                f"  Score:      {alert.anomaly_score:.4f}\n"
            )

            if alert.network_info.get("name"):
                text += f"  Network:    {alert.network_info['name']}\n"

            if alert.auto_disconnected:
                text += f"  ⚡ AUTO-DISCONNECTED from network!\n"

            self._append_alert_text(text, alert.severity)

            if alert.auto_disconnected:
                self._append_alert_text(
                    "  🔌 Network disconnected for safety.\n",
                    "DISCONNECT"
                )

    def _append_alert_text(self, text, tag="NORMAL"):
        """Append text to the alert log."""
        self.alert_text.config(state=tk.NORMAL)
        self.alert_text.insert(tk.END, text, tag)
        self.alert_text.see(tk.END)
        self.alert_text.config(state=tk.DISABLED)

    # ─── Control Actions ─────────────────────────────────────────────────────

    def _toggle_monitoring(self):
        """Start or stop monitoring."""
        if hasattr(self.engine, '_monitoring') and self.engine._monitoring:
            self.engine.stop_monitoring()
            if hasattr(self, 'iface_combo'):
                self.iface_combo.config(state='readonly')
            self._append_alert_text(
                f"\n⏹ Monitoring stopped at {datetime.now().strftime('%H:%M:%S')}\n",
                "HEADER"
            )
        else:
            selected_iface = None
            if hasattr(self, 'iface_combo'):
                selected_iface = self.iface_combo.get()
                if selected_iface == 'Any/Default':
                    selected_iface = None
                self.iface_combo.config(state=tk.DISABLED)
            self.engine.start_monitoring(interface=selected_iface)
            self._append_alert_text(
                f"\n▶ Monitoring started at {datetime.now().strftime('%H:%M:%S')}\n",
                "HEADER"
            )

    def _clear_alerts(self):
        """Clear the alert log."""
        self.engine.alert_system.clear_alerts()
        self.alert_text.config(state=tk.NORMAL)
        self.alert_text.delete("1.0", tk.END)
        self._append_alert_text("Alert log cleared.\n", "HEADER")

    def _manual_disconnect(self):
        """Manually disconnect from WiFi."""
        if messagebox.askyesno(
            "Confirm Disconnect",
            "Are you sure you want to disconnect from the current WiFi network?"
        ):
            success = self.engine.network_manager.disconnect(
                reason="Manual disconnect by user"
            )
            if success:
                self._append_alert_text(
                    "\n🔌 Manually disconnected from WiFi.\n", "DISCONNECT"
                )
            else:
                self._append_alert_text(
                    "\n⚠ Could not disconnect (not connected?).\n", "MEDIUM"
                )

    def _toggle_auto_disconnect(self):
        """Toggle auto-disconnect setting."""
        config.ENABLE_AUTO_DISCONNECT = self.auto_disconnect_var.get()
        state = "enabled" if config.ENABLE_AUTO_DISCONNECT else "disabled"
        self._append_alert_text(
            f"\nℹ Auto-disconnect {state}.\n", "HEADER"
        )

    def _on_close(self):
        """Handle window close."""
        self._running = False
        if hasattr(self.engine, '_monitoring') and self.engine._monitoring:
            self.engine.stop_monitoring()
            if hasattr(self, 'iface_combo'):
                self.iface_combo.config(state='readonly')
        self.root.destroy()
