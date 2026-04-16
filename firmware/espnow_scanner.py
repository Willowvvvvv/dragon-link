"""Dragon Link - ESP-NOW broadcasting and scanning for nearby devices.

Periodically broadcasts a compact "dragon ID" beacon and listens
for beacons from other Dragon Link devices.
"""

import time
import json

try:
    import network
    import espnow as _espnow
    _HAS_ESPNOW = True
except ImportError:
    _HAS_ESPNOW = False

BROADCAST_ADDR = b'\xff\xff\xff\xff\xff\xff'
BEACON_PREFIX = b'DL:'  # Dragon Link beacon marker
SCAN_INTERVAL_MS = 3000
EXPIRE_MS = 30000  # devices not seen for 30s are removed


class ESPNowScanner:
    def __init__(self, dragon_id):
        self._id = dragon_id
        self._en = None
        self._nearby = {}  # {dragon_id: last_seen_ticks}
        self._last_broadcast = 0

    def start(self):
        if not _HAS_ESPNOW:
            return

        sta = network.WLAN(network.STA_IF)
        sta.active(True)

        self._en = _espnow.ESPNow()
        self._en.active(True)
        self._en.add_peer(BROADCAST_ADDR)

    def update(self):
        """Call periodically. Broadcasts beacon and checks for nearby devices."""
        if not _HAS_ESPNOW or not self._en:
            return []

        now = time.ticks_ms()

        # Broadcast own beacon
        if time.ticks_diff(now, self._last_broadcast) > SCAN_INTERVAL_MS:
            self._last_broadcast = now
            beacon = BEACON_PREFIX + self._id.encode()
            try:
                self._en.send(BROADCAST_ADDR, beacon)
            except OSError:
                pass

        # Receive beacons
        while True:
            try:
                host, msg = self._en.recv(0)  # non-blocking
                if msg is None:
                    break
                if msg.startswith(BEACON_PREFIX):
                    peer_id = msg[len(BEACON_PREFIX):].decode()
                    if peer_id != self._id:
                        self._nearby[peer_id] = now
            except (OSError, ValueError):
                break

        # Expire old entries
        expired = [k for k, v in self._nearby.items()
                   if time.ticks_diff(now, v) > EXPIRE_MS]
        for k in expired:
            del self._nearby[k]

        return list(self._nearby.keys())

    def stop(self):
        if self._en:
            self._en.active(False)
