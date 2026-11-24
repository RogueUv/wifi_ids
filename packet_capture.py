"""
WiFi Intrusion Detection System - Packet Capture Engine
========================================================
Captures network packets using Scapy and feeds them to the feature extractor.
Supports both monitor mode (raw 802.11 frames) and managed mode (IP-level).
"""

import time
import threading
import logging
from collections import deque
from datetime import datetime

try:
    from scapy.all import (
        sniff, Ether, IP, TCP, UDP, ICMP, ARP, DNS,
        Dot11, Dot11Deauth, Dot11Beacon, Dot11ProbeReq,
        conf, get_if_list
    )
    SCAPY_AVAILABLE = True
except ImportError:
    SCAPY_AVAILABLE = False

import config

logger = logging.getLogger("WIDS.PacketCapture")


class PacketInfo:
    """Structured representation of a captured packet's key fields."""

    __slots__ = [
        "timestamp", "src_mac", "dst_mac", "src_ip", "dst_ip",
        "protocol", "src_port", "dst_port", "size", "ttl",
        "flags", "frame_type", "frame_subtype",
    ]

    def __init__(self):
        self.timestamp = 0.0
        self.src_mac = ""
        self.dst_mac = ""
        self.src_ip = ""
        self.dst_ip = ""
        self.protocol = ""
        self.src_port = 0
        self.dst_port = 0
        self.size = 0
        self.ttl = 0
        self.flags = ""
        self.frame_type = ""       # For 802.11: management, control, data
        self.frame_subtype = ""    # e.g., deauth, beacon, probe-req


class PacketCapture:
    """
    Captures packets from the network interface and stores them in a
    thread-safe buffer for the feature extractor to consume.
    """

    def __init__(self, interface=None, buffer_size=10000):
        self.interface = interface or config.SNIFF_INTERFACE
        self.buffer = deque(maxlen=buffer_size)
        self._lock = threading.Lock()
        self._running = False
        self._thread = None
        self._packet_count = 0
        self._start_time = None
        self._callbacks = []  # Functions called on each packet

        if not SCAPY_AVAILABLE:
            logger.warning(
                "Scapy not installed. Install with: pip install scapy"
            )

    @property
    def is_running(self):
        return self._running

    @property
    def packet_count(self):
        return self._packet_count

    @property
    def packets_per_second(self):
        if self._start_time and self._running:
            elapsed = time.time() - self._start_time
            return self._packet_count / max(elapsed, 1)
        return 0.0

    def add_callback(self, callback):
        """Register a callback function to be called for each packet."""
        self._callbacks.append(callback)

    def get_available_interfaces(self):
        """List available network interfaces."""
        if not SCAPY_AVAILABLE:
            return []
        try:
            return get_if_list()
        except Exception as e:
            logger.error(f"Failed to list interfaces: {e}")
            return []

    def auto_detect_interface(self):
        return None

    def _parse_packet(self, packet):
        """Parse a raw Scapy packet into a PacketInfo object."""
        info = PacketInfo()
        info.timestamp = time.time()
        info.size = len(packet)

        # ── 802.11 Layer (monitor mode) ──────────────────────────────
        if packet.haslayer(Dot11):
            dot11 = packet[Dot11]
            info.src_mac = dot11.addr2 or ""
            info.dst_mac = dot11.addr1 or ""

            frame_type = dot11.type
            if frame_type == 0:
                info.frame_type = "management"
            elif frame_type == 1:
                info.frame_type = "control"
            elif frame_type == 2:
                info.frame_type = "data"

            if packet.haslayer(Dot11Deauth):
                info.frame_subtype = "deauth"
            elif packet.haslayer(Dot11Beacon):
                info.frame_subtype = "beacon"
            elif packet.haslayer(Dot11ProbeReq):
                info.frame_subtype = "probe-req"

        # ── Ethernet Layer ───────────────────────────────────────────
        if packet.haslayer(Ether):
            info.src_mac = packet[Ether].src
            info.dst_mac = packet[Ether].dst

        # ── IP Layer ─────────────────────────────────────────────────
        if packet.haslayer(IP):
            ip_layer = packet[IP]
            info.src_ip = ip_layer.src
            info.dst_ip = ip_layer.dst
            info.ttl = ip_layer.ttl

        # ── TCP Layer ────────────────────────────────────────────────
        if packet.haslayer(TCP):
            tcp = packet[TCP]
            info.protocol = "TCP"
            info.src_port = tcp.sport
            info.dst_port = tcp.dport
            info.flags = str(tcp.flags)

        # ── UDP Layer ────────────────────────────────────────────────
        elif packet.haslayer(UDP):
            udp = packet[UDP]
            info.protocol = "UDP"
            info.src_port = udp.sport
            info.dst_port = udp.dport

        # ── ICMP Layer ───────────────────────────────────────────────
        elif packet.haslayer(ICMP):
            info.protocol = "ICMP"

        # ── ARP Layer ────────────────────────────────────────────────
        if packet.haslayer(ARP):
            info.protocol = "ARP"
            arp = packet[ARP]
            info.src_ip = arp.psrc
            info.dst_ip = arp.pdst
            info.src_mac = arp.hwsrc
            info.dst_mac = arp.hwdst

        # ── DNS Layer ────────────────────────────────────────────────
        if packet.haslayer(DNS):
            info.protocol = "DNS"

        # HTTP heuristic (port 80 or 8080)
        if info.dst_port in (80, 8080) or info.src_port in (80, 8080):
            if info.protocol == "TCP":
                info.protocol = "HTTP"

        return info

    def _packet_handler(self, packet):
        """Handle each captured packet."""
        try:
            info = self._parse_packet(packet)
            with self._lock:
                self.buffer.append(info)
            self._packet_count += 1

            # Notify callbacks
            for cb in self._callbacks:
                try:
                    cb(info)
                except Exception as e:
                    logger.error(f"Callback error: {e}")

        except Exception as e:
            logger.error(f"Packet parsing error: {e}")

    def _sniff_loop(self):
        """Main sniffing loop running in a background thread."""
        logger.info(f"Starting packet capture on interface: {self.interface}")
        try:
            sniff(
                iface=self.interface,
                prn=self._packet_handler,
                store=False,
                stop_filter=lambda _: not self._running,
                timeout=config.SNIFF_TIMEOUT or None,
            )
        except PermissionError:
            logger.error(
                "Permission denied! Run as Administrator to capture packets."
            )
        except Exception as e:
            logger.error(f"Sniffing error: {e}")
        finally:
            self._running = False
            logger.info("Packet capture stopped.")

    def start(self):
        """Start capturing packets in a background thread."""
        if self._running:
            logger.warning("Capture already running.")
            return

        if not SCAPY_AVAILABLE:
            logger.error("Cannot start: Scapy is not installed.")
            return

        if not self.interface:
            pass # Let scapy use default conf.iface

        self._running = True
        self._start_time = time.time()
        self._packet_count = 0
        self._thread = threading.Thread(
            target=self._sniff_loop, daemon=True, name="PacketCapture"
        )
        self._thread.start()
        logger.info("Packet capture started.")

    def stop(self):
        """Stop capturing packets."""
        self._running = False
        if self._thread:
            self._thread.join(timeout=5)
        logger.info(
            f"Capture stopped. Total packets: {self._packet_count}"
        )

    def get_packets(self, clear=True):
        """Retrieve buffered packets. Optionally clear the buffer."""
        with self._lock:
            packets = list(self.buffer)
            if clear:
                self.buffer.clear()
        return packets

    def get_stats(self):
        """Return capture statistics."""
        elapsed = time.time() - self._start_time if self._start_time else 0
        return {
            "interface": self.interface,
            "running": self._running,
            "total_packets": self._packet_count,
            "elapsed_seconds": round(elapsed, 1),
            "packets_per_second": round(self.packets_per_second, 1),
            "buffer_size": len(self.buffer),
        }
