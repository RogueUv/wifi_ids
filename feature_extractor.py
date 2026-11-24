"""
WiFi Intrusion Detection System - Feature Extractor
=====================================================
Extracts statistical features from captured packets over time windows
for use by the ML model to detect intrusions.
"""

import math
import time
import logging
from collections import Counter, defaultdict

import numpy as np

import config

logger = logging.getLogger("WIDS.FeatureExtractor")


def _entropy(values):
    """Calculate Shannon entropy of a list of values."""
    if not values:
        return 0.0
    counter = Counter(values)
    total = len(values)
    ent = 0.0
    for count in counter.values():
        p = count / total
        if p > 0:
            ent -= p * math.log2(p)
    return ent


class FeatureExtractor:
    """
    Transforms raw packet data into feature vectors suitable for ML.
    Aggregates packets over configurable time windows.
    """

    def __init__(self, window_size=None):
        self.window_size = window_size or config.WINDOW_SIZE_SECONDS

    def extract_features(self, packets):
        """
        Extract a feature dictionary from a list of PacketInfo objects.

        Returns:
            dict: Feature name → value mapping matching config.FEATURE_COLUMNS
        """
        if not packets:
            return self._empty_features()

        # ── Collect raw data ─────────────────────────────────────────
        sizes = []
        src_macs = []
        dst_macs = []
        src_ips = []
        dst_ips = []
        protocols = []
        src_ports = []
        dst_ports = []
        ttls = []
        flags_list = []
        timestamps = []

        tcp_count = 0
        udp_count = 0
        icmp_count = 0
        arp_count = 0
        dns_count = 0
        http_count = 0
        syn_count = 0
        syn_ack_count = 0
        fin_count = 0
        rst_count = 0
        ack_count = 0

        for pkt in packets:
            sizes.append(pkt.size)
            timestamps.append(pkt.timestamp)

            if pkt.src_mac:
                src_macs.append(pkt.src_mac)
            if pkt.dst_mac:
                dst_macs.append(pkt.dst_mac)
            if pkt.src_ip:
                src_ips.append(pkt.src_ip)
            if pkt.dst_ip:
                dst_ips.append(pkt.dst_ip)
            if pkt.src_port:
                src_ports.append(pkt.src_port)
            if pkt.dst_port:
                dst_ports.append(pkt.dst_port)
            if pkt.ttl:
                ttls.append(pkt.ttl)

            proto = pkt.protocol.upper()
            protocols.append(proto)

            if proto == "TCP":
                tcp_count += 1
            elif proto == "UDP":
                udp_count += 1
            elif proto == "ICMP":
                icmp_count += 1
            elif proto == "ARP":
                arp_count += 1
            elif proto == "DNS":
                dns_count += 1
            elif proto == "HTTP":
                http_count += 1
                tcp_count += 1  # HTTP is over TCP

            # TCP flag analysis
            flags = pkt.flags.upper() if pkt.flags else ""
            if "S" in flags and "A" not in flags:
                syn_count += 1
            if "S" in flags and "A" in flags:
                syn_ack_count += 1
            if "F" in flags:
                fin_count += 1
            if "R" in flags:
                rst_count += 1
            if "A" in flags:
                ack_count += 1

        # ── Compute features ─────────────────────────────────────────
        n = len(packets)
        all_ports = src_ports + dst_ports

        # Time-based features
        if len(timestamps) >= 2:
            time_span = max(timestamps) - min(timestamps)
        else:
            time_span = self.window_size
        time_span = max(time_span, 0.001)  # Avoid division by zero

        total_bytes = sum(sizes)

        features = {
            # Volume features
            "packet_count": n,
            "unique_src_macs": len(set(src_macs)),
            "unique_dst_macs": len(set(dst_macs)),

            # Size statistics
            "avg_packet_size": np.mean(sizes) if sizes else 0,
            "std_packet_size": np.std(sizes) if len(sizes) > 1 else 0,
            "max_packet_size": max(sizes) if sizes else 0,
            "min_packet_size": min(sizes) if sizes else 0,

            # Protocol counts
            "tcp_count": tcp_count,
            "udp_count": udp_count,
            "icmp_count": icmp_count,
            "arp_count": arp_count,
            "dns_count": dns_count,
            "http_count": http_count,

            # TCP flag counts
            "syn_count": syn_count,
            "syn_ack_count": syn_ack_count,
            "fin_count": fin_count,
            "rst_count": rst_count,
            "ack_count": ack_count,

            # Unique endpoints
            "unique_ports": len(set(all_ports)),

            # TTL
            "avg_ttl": np.mean(ttls) if ttls else 0,

            # Rate features
            "packets_per_second": n / time_span,
            "bytes_per_second": total_bytes / time_span,

            # Entropy features (measure of randomness / diversity)
            "src_entropy": _entropy(src_ips),
            "dst_entropy": _entropy(dst_ips),
            "port_entropy": _entropy(all_ports),

            # Ratio features
            "arp_ratio": arp_count / n if n > 0 else 0,
            "syn_ratio": syn_count / n if n > 0 else 0,
            "icmp_ratio": icmp_count / n if n > 0 else 0,
            "small_packet_ratio": sum(1 for s in sizes if s < 100) / n if n > 0 else 0,
            "large_packet_ratio": sum(1 for s in sizes if s > 1000) / n if n > 0 else 0,
        }

        return features

    def _empty_features(self):
        """Return a zero-valued feature dictionary."""
        return {col: 0 for col in config.FEATURE_COLUMNS}

    def features_to_vector(self, features):
        """Convert a feature dict to a numpy array in the correct column order."""
        return np.array(
            [features.get(col, 0) for col in config.FEATURE_COLUMNS],
            dtype=np.float64,
        )

    def extract_and_vectorize(self, packets):
        """One-step: extract features and return as a numpy vector."""
        features = self.extract_features(packets)
        return self.features_to_vector(features), features
