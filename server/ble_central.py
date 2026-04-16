"""Dragon Link - BLE Central (Mac side) using bleak.

Connects to the M5StickC Plus2 BLE peripheral as a fallback
when WebSocket is unavailable.
"""

import asyncio
import json
import logging

from bleak import BleakClient, BleakScanner

logger = logging.getLogger("dragon-link.ble")

SERVICE_UUID = "12340001-0000-1000-8000-00805f9b34fb"
STATE_CHAR_UUID = "12340002-0000-1000-8000-00805f9b34fb"
CMD_CHAR_UUID = "12340003-0000-1000-8000-00805f9b34fb"
AUDIO_CHAR_UUID = "12340004-0000-1000-8000-00805f9b34fb"


class BLECentral:
    """BLE Central role for connecting to the Dragon Link device."""

    def __init__(self, on_state=None):
        self._client = None
        self._on_state = on_state
        self._connected = False

    async def scan_and_connect(self, timeout=10.0):
        """Scan for DragonLink device and connect."""
        logger.info("Scanning for DragonLink BLE device...")

        device = await BleakScanner.find_device_by_filter(
            lambda d, adv: d.name and "DragonLink" in d.name,
            timeout=timeout,
        )

        if not device:
            logger.warning("DragonLink device not found via BLE")
            return False

        logger.info("Found device: %s (%s)", device.name, device.address)

        self._client = BleakClient(device.address)
        await self._client.connect()
        self._connected = True

        # Subscribe to state notifications
        await self._client.start_notify(STATE_CHAR_UUID, self._state_handler)

        logger.info("BLE connected to %s", device.name)
        return True

    def _state_handler(self, sender, data):
        """Handle state characteristic notifications."""
        try:
            state = json.loads(data.decode())
            if self._on_state:
                self._on_state(state)
        except (json.JSONDecodeError, UnicodeError):
            pass

    async def send_command(self, cmd_dict):
        """Send a command to the device via CMD characteristic."""
        if not self._connected or not self._client:
            return
        data = json.dumps(cmd_dict).encode()
        try:
            await self._client.write_gatt_char(CMD_CHAR_UUID, data)
        except Exception as e:
            logger.warning("BLE send failed: %s", e)
            self._connected = False

    async def send_audio(self, audio_bytes):
        """Send audio data to the device via AUDIO characteristic (chunked)."""
        if not self._connected or not self._client:
            return
        chunk_size = 512
        for i in range(0, len(audio_bytes), chunk_size):
            chunk = audio_bytes[i:i + chunk_size]
            try:
                await self._client.write_gatt_char(AUDIO_CHAR_UUID, chunk)
            except Exception as e:
                logger.warning("BLE audio send failed: %s", e)
                self._connected = False
                break

    @property
    def connected(self):
        return self._connected

    async def disconnect(self):
        if self._client and self._connected:
            await self._client.disconnect()
        self._connected = False
