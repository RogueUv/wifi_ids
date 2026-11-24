"""
WiFi Intrusion Detection System - Synthetic Data Generator
============================================================
Generates realistic synthetic network traffic data for training
the ML model when real labeled data is unavailable.
"""

import numpy as np
import pandas as pd
import logging

import config

logger = logging.getLogger("WIDS.SyntheticData")


def _add_noise(value, noise_pct=0.15):
    """Add Gaussian noise to a value."""
    return max(0, value + np.random.normal(0, value * noise_pct))


def generate_normal_traffic(n_samples=2000):
    """Generate features representing normal WiFi traffic."""
    data = []
    for _ in range(n_samples):
        sample = {
            "packet_count": _add_noise(np.random.randint(50, 300)),
            "unique_src_macs": _add_noise(np.random.randint(3, 15)),
            "unique_dst_macs": _add_noise(np.random.randint(3, 15)),
            "avg_packet_size": _add_noise(np.random.uniform(200, 800)),
            "std_packet_size": _add_noise(np.random.uniform(100, 400)),
            "max_packet_size": _add_noise(np.random.randint(1000, 1500)),
            "min_packet_size": _add_noise(np.random.randint(40, 80)),
            "tcp_count": _add_noise(np.random.randint(30, 200)),
            "udp_count": _add_noise(np.random.randint(10, 80)),
            "icmp_count": _add_noise(np.random.randint(0, 10)),
            "arp_count": _add_noise(np.random.randint(1, 15)),
            "dns_count": _add_noise(np.random.randint(5, 30)),
            "http_count": _add_noise(np.random.randint(5, 50)),
            "syn_count": _add_noise(np.random.randint(5, 30)),
            "syn_ack_count": _add_noise(np.random.randint(5, 25)),
            "fin_count": _add_noise(np.random.randint(3, 20)),
            "rst_count": _add_noise(np.random.randint(0, 5)),
            "ack_count": _add_noise(np.random.randint(20, 150)),
            "unique_ports": _add_noise(np.random.randint(5, 30)),
            "avg_ttl": _add_noise(np.random.uniform(50, 128)),
            "packets_per_second": _add_noise(np.random.uniform(5, 30)),
            "bytes_per_second": _add_noise(np.random.uniform(2000, 20000)),
            "src_entropy": _add_noise(np.random.uniform(1.5, 3.5)),
            "dst_entropy": _add_noise(np.random.uniform(1.5, 3.5)),
            "port_entropy": _add_noise(np.random.uniform(2.0, 4.0)),
            "arp_ratio": np.random.uniform(0.01, 0.08),
            "syn_ratio": np.random.uniform(0.02, 0.10),
            "icmp_ratio": np.random.uniform(0.0, 0.05),
            "small_packet_ratio": np.random.uniform(0.05, 0.25),
            "large_packet_ratio": np.random.uniform(0.1, 0.4),
        }
        data.append(sample)
    return data


def generate_deauth_attack(n_samples=300):
    """Deauthentication attack: flood of small deauth frames."""
    data = []
    for _ in range(n_samples):
        sample = {
            "packet_count": _add_noise(np.random.randint(500, 3000)),
            "unique_src_macs": _add_noise(np.random.randint(1, 5)),
            "unique_dst_macs": _add_noise(np.random.randint(1, 50)),
            "avg_packet_size": _add_noise(np.random.uniform(40, 80)),
            "std_packet_size": _add_noise(np.random.uniform(5, 20)),
            "max_packet_size": _add_noise(np.random.randint(80, 150)),
            "min_packet_size": _add_noise(np.random.randint(26, 40)),
            "tcp_count": _add_noise(np.random.randint(0, 5)),
            "udp_count": _add_noise(np.random.randint(0, 5)),
            "icmp_count": _add_noise(np.random.randint(0, 3)),
            "arp_count": _add_noise(np.random.randint(0, 5)),
            "dns_count": _add_noise(np.random.randint(0, 3)),
            "http_count": 0,
            "syn_count": _add_noise(np.random.randint(0, 3)),
            "syn_ack_count": 0,
            "fin_count": 0,
            "rst_count": 0,
            "ack_count": _add_noise(np.random.randint(0, 5)),
            "unique_ports": _add_noise(np.random.randint(0, 3)),
            "avg_ttl": 0,
            "packets_per_second": _add_noise(np.random.uniform(50, 300)),
            "bytes_per_second": _add_noise(np.random.uniform(3000, 20000)),
            "src_entropy": _add_noise(np.random.uniform(0.0, 1.0)),
            "dst_entropy": _add_noise(np.random.uniform(0.5, 4.0)),
            "port_entropy": _add_noise(np.random.uniform(0.0, 0.5)),
            "arp_ratio": np.random.uniform(0.0, 0.02),
            "syn_ratio": np.random.uniform(0.0, 0.02),
            "icmp_ratio": np.random.uniform(0.0, 0.02),
            "small_packet_ratio": np.random.uniform(0.85, 1.0),
            "large_packet_ratio": np.random.uniform(0.0, 0.02),
        }
        data.append(sample)
    return data


def generate_arp_spoofing(n_samples=300):
    """ARP spoofing: excessive ARP replies with few unique sources."""
    data = []
    for _ in range(n_samples):
        sample = {
            "packet_count": _add_noise(np.random.randint(100, 800)),
            "unique_src_macs": _add_noise(np.random.randint(1, 4)),
            "unique_dst_macs": _add_noise(np.random.randint(5, 30)),
            "avg_packet_size": _add_noise(np.random.uniform(40, 60)),
            "std_packet_size": _add_noise(np.random.uniform(5, 15)),
            "max_packet_size": _add_noise(np.random.randint(60, 100)),
            "min_packet_size": _add_noise(np.random.randint(28, 42)),
            "tcp_count": _add_noise(np.random.randint(0, 10)),
            "udp_count": _add_noise(np.random.randint(0, 10)),
            "icmp_count": _add_noise(np.random.randint(0, 5)),
            "arp_count": _add_noise(np.random.randint(80, 600)),
            "dns_count": _add_noise(np.random.randint(0, 5)),
            "http_count": 0,
            "syn_count": _add_noise(np.random.randint(0, 5)),
            "syn_ack_count": _add_noise(np.random.randint(0, 3)),
            "fin_count": 0,
            "rst_count": 0,
            "ack_count": _add_noise(np.random.randint(0, 10)),
            "unique_ports": _add_noise(np.random.randint(0, 5)),
            "avg_ttl": 0,
            "packets_per_second": _add_noise(np.random.uniform(10, 80)),
            "bytes_per_second": _add_noise(np.random.uniform(500, 5000)),
            "src_entropy": _add_noise(np.random.uniform(0.0, 1.0)),
            "dst_entropy": _add_noise(np.random.uniform(2.0, 4.5)),
            "port_entropy": 0,
            "arp_ratio": np.random.uniform(0.5, 0.95),
            "syn_ratio": np.random.uniform(0.0, 0.03),
            "icmp_ratio": np.random.uniform(0.0, 0.03),
            "small_packet_ratio": np.random.uniform(0.8, 1.0),
            "large_packet_ratio": 0,
        }
        data.append(sample)
    return data


def generate_port_scan(n_samples=300):
    """Port scan: connections to many unique ports from few sources."""
    data = []
    for _ in range(n_samples):
        sample = {
            "packet_count": _add_noise(np.random.randint(200, 2000)),
            "unique_src_macs": _add_noise(np.random.randint(1, 3)),
            "unique_dst_macs": _add_noise(np.random.randint(1, 5)),
            "avg_packet_size": _add_noise(np.random.uniform(40, 80)),
            "std_packet_size": _add_noise(np.random.uniform(5, 20)),
            "max_packet_size": _add_noise(np.random.randint(60, 120)),
            "min_packet_size": _add_noise(np.random.randint(40, 60)),
            "tcp_count": _add_noise(np.random.randint(150, 1800)),
            "udp_count": _add_noise(np.random.randint(0, 50)),
            "icmp_count": _add_noise(np.random.randint(0, 20)),
            "arp_count": _add_noise(np.random.randint(0, 10)),
            "dns_count": _add_noise(np.random.randint(0, 10)),
            "http_count": _add_noise(np.random.randint(0, 5)),
            "syn_count": _add_noise(np.random.randint(100, 1500)),
            "syn_ack_count": _add_noise(np.random.randint(5, 50)),
            "fin_count": _add_noise(np.random.randint(0, 10)),
            "rst_count": _add_noise(np.random.randint(50, 500)),
            "ack_count": _add_noise(np.random.randint(10, 100)),
            "unique_ports": _add_noise(np.random.randint(100, 1000)),
            "avg_ttl": _add_noise(np.random.uniform(50, 128)),
            "packets_per_second": _add_noise(np.random.uniform(20, 200)),
            "bytes_per_second": _add_noise(np.random.uniform(1000, 15000)),
            "src_entropy": _add_noise(np.random.uniform(0.0, 0.8)),
            "dst_entropy": _add_noise(np.random.uniform(0.0, 1.0)),
            "port_entropy": _add_noise(np.random.uniform(6.0, 10.0)),
            "arp_ratio": np.random.uniform(0.0, 0.03),
            "syn_ratio": np.random.uniform(0.5, 0.95),
            "icmp_ratio": np.random.uniform(0.0, 0.05),
            "small_packet_ratio": np.random.uniform(0.7, 1.0),
            "large_packet_ratio": np.random.uniform(0.0, 0.05),
        }
        data.append(sample)
    return data


def generate_ddos_flood(n_samples=300):
    """DDoS / flood attack: massive packet counts, many sources."""
    data = []
    for _ in range(n_samples):
        sample = {
            "packet_count": _add_noise(np.random.randint(2000, 10000)),
            "unique_src_macs": _add_noise(np.random.randint(20, 200)),
            "unique_dst_macs": _add_noise(np.random.randint(1, 5)),
            "avg_packet_size": _add_noise(np.random.uniform(60, 200)),
            "std_packet_size": _add_noise(np.random.uniform(20, 80)),
            "max_packet_size": _add_noise(np.random.randint(200, 1500)),
            "min_packet_size": _add_noise(np.random.randint(40, 60)),
            "tcp_count": _add_noise(np.random.randint(500, 5000)),
            "udp_count": _add_noise(np.random.randint(500, 5000)),
            "icmp_count": _add_noise(np.random.randint(100, 2000)),
            "arp_count": _add_noise(np.random.randint(0, 20)),
            "dns_count": _add_noise(np.random.randint(100, 1000)),
            "http_count": _add_noise(np.random.randint(100, 2000)),
            "syn_count": _add_noise(np.random.randint(500, 5000)),
            "syn_ack_count": _add_noise(np.random.randint(10, 100)),
            "fin_count": _add_noise(np.random.randint(0, 20)),
            "rst_count": _add_noise(np.random.randint(100, 1000)),
            "ack_count": _add_noise(np.random.randint(100, 3000)),
            "unique_ports": _add_noise(np.random.randint(10, 100)),
            "avg_ttl": _add_noise(np.random.uniform(30, 128)),
            "packets_per_second": _add_noise(np.random.uniform(200, 1000)),
            "bytes_per_second": _add_noise(np.random.uniform(50000, 500000)),
            "src_entropy": _add_noise(np.random.uniform(4.0, 8.0)),
            "dst_entropy": _add_noise(np.random.uniform(0.0, 1.0)),
            "port_entropy": _add_noise(np.random.uniform(2.0, 5.0)),
            "arp_ratio": np.random.uniform(0.0, 0.02),
            "syn_ratio": np.random.uniform(0.2, 0.7),
            "icmp_ratio": np.random.uniform(0.05, 0.3),
            "small_packet_ratio": np.random.uniform(0.3, 0.7),
            "large_packet_ratio": np.random.uniform(0.05, 0.2),
        }
        data.append(sample)
    return data


def generate_evil_twin(n_samples=250):
    """Evil twin: duplicate SSIDs / beacons with different MACs."""
    data = []
    for _ in range(n_samples):
        sample = {
            "packet_count": _add_noise(np.random.randint(100, 500)),
            "unique_src_macs": _add_noise(np.random.randint(2, 8)),
            "unique_dst_macs": _add_noise(np.random.randint(5, 30)),
            "avg_packet_size": _add_noise(np.random.uniform(100, 300)),
            "std_packet_size": _add_noise(np.random.uniform(50, 150)),
            "max_packet_size": _add_noise(np.random.randint(300, 500)),
            "min_packet_size": _add_noise(np.random.randint(40, 80)),
            "tcp_count": _add_noise(np.random.randint(20, 100)),
            "udp_count": _add_noise(np.random.randint(10, 60)),
            "icmp_count": _add_noise(np.random.randint(0, 10)),
            "arp_count": _add_noise(np.random.randint(5, 30)),
            "dns_count": _add_noise(np.random.randint(10, 50)),
            "http_count": _add_noise(np.random.randint(5, 30)),
            "syn_count": _add_noise(np.random.randint(10, 50)),
            "syn_ack_count": _add_noise(np.random.randint(5, 30)),
            "fin_count": _add_noise(np.random.randint(2, 15)),
            "rst_count": _add_noise(np.random.randint(5, 30)),
            "ack_count": _add_noise(np.random.randint(15, 80)),
            "unique_ports": _add_noise(np.random.randint(5, 20)),
            "avg_ttl": _add_noise(np.random.uniform(50, 128)),
            "packets_per_second": _add_noise(np.random.uniform(10, 50)),
            "bytes_per_second": _add_noise(np.random.uniform(3000, 15000)),
            "src_entropy": _add_noise(np.random.uniform(1.0, 2.5)),
            "dst_entropy": _add_noise(np.random.uniform(2.5, 4.5)),
            "port_entropy": _add_noise(np.random.uniform(2.0, 3.5)),
            "arp_ratio": np.random.uniform(0.05, 0.20),
            "syn_ratio": np.random.uniform(0.05, 0.15),
            "icmp_ratio": np.random.uniform(0.0, 0.05),
            "small_packet_ratio": np.random.uniform(0.15, 0.4),
            "large_packet_ratio": np.random.uniform(0.1, 0.3),
        }
        data.append(sample)
    return data


def generate_mitm_attack(n_samples=250):
    """Man-in-the-Middle: ARP spoofing + altered traffic patterns."""
    data = []
    for _ in range(n_samples):
        sample = {
            "packet_count": _add_noise(np.random.randint(200, 1000)),
            "unique_src_macs": _add_noise(np.random.randint(2, 6)),
            "unique_dst_macs": _add_noise(np.random.randint(2, 10)),
            "avg_packet_size": _add_noise(np.random.uniform(200, 600)),
            "std_packet_size": _add_noise(np.random.uniform(100, 300)),
            "max_packet_size": _add_noise(np.random.randint(800, 1500)),
            "min_packet_size": _add_noise(np.random.randint(40, 60)),
            "tcp_count": _add_noise(np.random.randint(100, 600)),
            "udp_count": _add_noise(np.random.randint(20, 100)),
            "icmp_count": _add_noise(np.random.randint(0, 15)),
            "arp_count": _add_noise(np.random.randint(30, 150)),
            "dns_count": _add_noise(np.random.randint(10, 50)),
            "http_count": _add_noise(np.random.randint(20, 100)),
            "syn_count": _add_noise(np.random.randint(15, 60)),
            "syn_ack_count": _add_noise(np.random.randint(10, 40)),
            "fin_count": _add_noise(np.random.randint(5, 25)),
            "rst_count": _add_noise(np.random.randint(5, 30)),
            "ack_count": _add_noise(np.random.randint(50, 400)),
            "unique_ports": _add_noise(np.random.randint(10, 40)),
            "avg_ttl": _add_noise(np.random.uniform(30, 64)),
            "packets_per_second": _add_noise(np.random.uniform(20, 100)),
            "bytes_per_second": _add_noise(np.random.uniform(10000, 50000)),
            "src_entropy": _add_noise(np.random.uniform(0.8, 2.0)),
            "dst_entropy": _add_noise(np.random.uniform(1.0, 2.5)),
            "port_entropy": _add_noise(np.random.uniform(2.5, 4.0)),
            "arp_ratio": np.random.uniform(0.10, 0.40),
            "syn_ratio": np.random.uniform(0.03, 0.10),
            "icmp_ratio": np.random.uniform(0.0, 0.05),
            "small_packet_ratio": np.random.uniform(0.1, 0.3),
            "large_packet_ratio": np.random.uniform(0.15, 0.4),
        }
        data.append(sample)
    return data


def generate_dns_spoofing(n_samples=250):
    """DNS Spoofing: abnormal DNS traffic patterns."""
    data = []
    for _ in range(n_samples):
        sample = {
            "packet_count": _add_noise(np.random.randint(100, 600)),
            "unique_src_macs": _add_noise(np.random.randint(1, 5)),
            "unique_dst_macs": _add_noise(np.random.randint(3, 15)),
            "avg_packet_size": _add_noise(np.random.uniform(60, 200)),
            "std_packet_size": _add_noise(np.random.uniform(30, 100)),
            "max_packet_size": _add_noise(np.random.randint(200, 512)),
            "min_packet_size": _add_noise(np.random.randint(40, 70)),
            "tcp_count": _add_noise(np.random.randint(5, 40)),
            "udp_count": _add_noise(np.random.randint(80, 500)),
            "icmp_count": _add_noise(np.random.randint(0, 10)),
            "arp_count": _add_noise(np.random.randint(2, 20)),
            "dns_count": _add_noise(np.random.randint(80, 500)),
            "http_count": _add_noise(np.random.randint(0, 10)),
            "syn_count": _add_noise(np.random.randint(0, 10)),
            "syn_ack_count": _add_noise(np.random.randint(0, 5)),
            "fin_count": _add_noise(np.random.randint(0, 5)),
            "rst_count": _add_noise(np.random.randint(0, 10)),
            "ack_count": _add_noise(np.random.randint(0, 30)),
            "unique_ports": _add_noise(np.random.randint(2, 10)),
            "avg_ttl": _add_noise(np.random.uniform(30, 128)),
            "packets_per_second": _add_noise(np.random.uniform(10, 60)),
            "bytes_per_second": _add_noise(np.random.uniform(1000, 10000)),
            "src_entropy": _add_noise(np.random.uniform(0.0, 1.5)),
            "dst_entropy": _add_noise(np.random.uniform(1.5, 3.5)),
            "port_entropy": _add_noise(np.random.uniform(0.5, 2.0)),
            "arp_ratio": np.random.uniform(0.01, 0.08),
            "syn_ratio": np.random.uniform(0.0, 0.05),
            "icmp_ratio": np.random.uniform(0.0, 0.03),
            "small_packet_ratio": np.random.uniform(0.3, 0.7),
            "large_packet_ratio": np.random.uniform(0.0, 0.1),
        }
        data.append(sample)
    return data


def generate_beacon_flood(n_samples=250):
    """Beacon flood: massive beacon frames from many fake APs."""
    data = []
    for _ in range(n_samples):
        sample = {
            "packet_count": _add_noise(np.random.randint(1000, 5000)),
            "unique_src_macs": _add_noise(np.random.randint(50, 500)),
            "unique_dst_macs": _add_noise(np.random.randint(1, 3)),
            "avg_packet_size": _add_noise(np.random.uniform(100, 250)),
            "std_packet_size": _add_noise(np.random.uniform(20, 60)),
            "max_packet_size": _add_noise(np.random.randint(250, 400)),
            "min_packet_size": _add_noise(np.random.randint(80, 120)),
            "tcp_count": 0,
            "udp_count": 0,
            "icmp_count": 0,
            "arp_count": 0,
            "dns_count": 0,
            "http_count": 0,
            "syn_count": 0,
            "syn_ack_count": 0,
            "fin_count": 0,
            "rst_count": 0,
            "ack_count": 0,
            "unique_ports": 0,
            "avg_ttl": 0,
            "packets_per_second": _add_noise(np.random.uniform(100, 500)),
            "bytes_per_second": _add_noise(np.random.uniform(20000, 100000)),
            "src_entropy": _add_noise(np.random.uniform(5.0, 9.0)),
            "dst_entropy": _add_noise(np.random.uniform(0.0, 0.5)),
            "port_entropy": 0,
            "arp_ratio": 0,
            "syn_ratio": 0,
            "icmp_ratio": 0,
            "small_packet_ratio": np.random.uniform(0.2, 0.5),
            "large_packet_ratio": np.random.uniform(0.0, 0.1),
        }
        data.append(sample)
    return data


def generate_full_dataset():
    """
    Generate a complete labeled dataset with all attack types.

    Returns:
        pd.DataFrame with feature columns and a 'label' column.
    """
    logger.info("Generating synthetic training dataset...")

    all_data = []

    # Normal traffic (label=0)
    for sample in generate_normal_traffic(2000):
        sample["label"] = 0
        all_data.append(sample)

    # Deauth attack (label=1)
    for sample in generate_deauth_attack(300):
        sample["label"] = 1
        all_data.append(sample)

    # ARP spoofing (label=2)
    for sample in generate_arp_spoofing(300):
        sample["label"] = 2
        all_data.append(sample)

    # Port scan (label=3)
    for sample in generate_port_scan(300):
        sample["label"] = 3
        all_data.append(sample)

    # DDoS / Flood (label=4)
    for sample in generate_ddos_flood(300):
        sample["label"] = 4
        all_data.append(sample)

    # Evil Twin (label=5)
    for sample in generate_evil_twin(250):
        sample["label"] = 5
        all_data.append(sample)

    # MITM (label=6)
    for sample in generate_mitm_attack(250):
        sample["label"] = 6
        all_data.append(sample)

    # DNS Spoofing (label=7)
    for sample in generate_dns_spoofing(250):
        sample["label"] = 7
        all_data.append(sample)

    # Beacon Flood (label=8)
    for sample in generate_beacon_flood(250):
        sample["label"] = 8
        all_data.append(sample)

    df = pd.DataFrame(all_data)

    # Ensure correct column order
    cols = config.FEATURE_COLUMNS + ["label"]
    df = df[cols]

    logger.info(f"Generated {len(df)} samples across {df['label'].nunique()} classes")
    logger.info(f"Class distribution:\n{df['label'].value_counts().sort_index()}")

    return df
