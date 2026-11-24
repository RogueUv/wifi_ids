"""
WiFi Intrusion Detection System - Network Manager
===================================================
Manages WiFi connections on Windows. Handles auto-disconnect
when a critical threat is detected.
"""

import subprocess
import logging
import re
import time

import config

logger = logging.getLogger("WIDS.NetworkManager")


class NetworkManager:
    """
    Windows WiFi network management.
    Uses 'netsh wlan' commands to query and control WiFi connections.
    """

    def __init__(self):
        self._disconnect_history = []

    def get_current_connection(self):
        """
        Get the currently connected WiFi network info.

        Returns:
            dict or None: {name, bssid, signal, auth, cipher, channel} or None
        """
        try:
            result = subprocess.run(
                ["netsh", "wlan", "show", "interfaces"],
                capture_output=True, text=True, timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            output = result.stdout

            if "disconnected" in output.lower() or "There is no" in output:
                return None

            info = {}
            patterns = {
                "name": r"SSID\s*:\s*(.+)",
                "bssid": r"BSSID\s*:\s*(.+)",
                "signal": r"Signal\s*:\s*(.+)",
                "auth": r"Authentication\s*:\s*(.+)",
                "cipher": r"Cipher\s*:\s*(.+)",
                "channel": r"Channel\s*:\s*(\d+)",
                "radio_type": r"Radio type\s*:\s*(.+)",
                "state": r"State\s*:\s*(.+)",
            }

            for key, pattern in patterns.items():
                match = re.search(pattern, output, re.IGNORECASE)
                if match:
                    info[key] = match.group(1).strip()

            return info if info.get("name") else None

        except subprocess.TimeoutExpired:
            logger.error("Timeout getting WiFi info")
            return None
        except Exception as e:
            logger.error(f"Error getting WiFi info: {e}")
            return None

    def get_available_networks(self):
        """List available WiFi networks."""
        try:
            result = subprocess.run(
                ["netsh", "wlan", "show", "networks", "mode=bssid"],
                capture_output=True, text=True, timeout=15,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            networks = []
            current = {}

            for line in result.stdout.split("\n"):
                line = line.strip()
                if line.startswith("SSID") and "BSSID" not in line:
                    if current:
                        networks.append(current)
                    current = {}
                    match = re.search(r"SSID\s*\d*\s*:\s*(.+)", line)
                    if match:
                        current["ssid"] = match.group(1).strip()
                elif "BSSID" in line:
                    match = re.search(r"BSSID\s*\d*\s*:\s*(.+)", line)
                    if match:
                        current["bssid"] = match.group(1).strip()
                elif "Signal" in line:
                    match = re.search(r"Signal\s*:\s*(\d+)%", line)
                    if match:
                        current["signal"] = int(match.group(1))
                elif "Authentication" in line:
                    match = re.search(r"Authentication\s*:\s*(.+)", line)
                    if match:
                        current["auth"] = match.group(1).strip()

            if current:
                networks.append(current)

            return networks

        except Exception as e:
            logger.error(f"Error listing networks: {e}")
            return []

    def disconnect(self, reason="Intrusion detected"):
        """
        Disconnect from the current WiFi network.

        Args:
            reason: Human-readable reason for the disconnect.

        Returns:
            bool: True if disconnect was successful.
        """
        current = self.get_current_connection()
        if not current:
            logger.info("No WiFi connection to disconnect.")
            return False

        network_name = current.get("name", "Unknown")
        logger.warning(
            f"⚠ DISCONNECTING from '{network_name}' — Reason: {reason}"
        )

        try:
            result = subprocess.run(
                ["netsh", "wlan", "disconnect"],
                capture_output=True, text=True, timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )

            success = "disconnected" in result.stdout.lower() or result.returncode == 0

            if success:
                logger.info(f"✓ Successfully disconnected from '{network_name}'")
                self._disconnect_history.append({
                    "network": network_name,
                    "reason": reason,
                    "timestamp": time.time(),
                    "bssid": current.get("bssid", ""),
                })
            else:
                logger.error(f"✗ Failed to disconnect: {result.stdout}")

            return success

        except subprocess.TimeoutExpired:
            logger.error("Disconnect command timed out")
            return False
        except Exception as e:
            logger.error(f"Disconnect error: {e}")
            return False

    def block_network(self, ssid):
        """
        Block a specific WiFi network by adding a deny filter (Windows).

        Args:
            ssid: The SSID to block.

        Returns:
            bool: True if the block was successful.
        """
        try:
            # Add a filter to deny this network
            result = subprocess.run(
                ["netsh", "wlan", "add", "filter",
                 f"permission=block", f"ssid={ssid}", "networktype=infrastructure"],
                capture_output=True, text=True, timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            success = result.returncode == 0
            if success:
                logger.info(f"✓ Blocked network '{ssid}'")
            else:
                logger.error(f"✗ Failed to block '{ssid}': {result.stdout}")
            return success
        except Exception as e:
            logger.error(f"Error blocking network: {e}")
            return False

    def unblock_network(self, ssid):
        """Remove a block filter for a WiFi network."""
        try:
            result = subprocess.run(
                ["netsh", "wlan", "delete", "filter",
                 f"permission=block", f"ssid={ssid}", "networktype=infrastructure"],
                capture_output=True, text=True, timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            return result.returncode == 0
        except Exception as e:
            logger.error(f"Error unblocking network: {e}")
            return False

    def reconnect(self, ssid):
        """Attempt to reconnect to a specific WiFi network."""
        try:
            result = subprocess.run(
                ["netsh", "wlan", "connect", f"ssid={ssid}", f"name={ssid}"],
                capture_output=True, text=True, timeout=15,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            success = result.returncode == 0
            if success:
                logger.info(f"✓ Reconnected to '{ssid}'")
            return success
        except Exception as e:
            logger.error(f"Reconnect error: {e}")
            return False

    def get_disconnect_history(self):
        """Return the history of auto-disconnects."""
        return list(self._disconnect_history)

    def should_auto_disconnect(self, severity):
        """Check if the given severity level should trigger auto-disconnect."""
        if not config.ENABLE_AUTO_DISCONNECT:
            return False
        return severity in config.AUTO_DISCONNECT_SEVERITY
