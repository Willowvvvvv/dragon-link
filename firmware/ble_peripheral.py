"""Dragon Link - BLE GATT Peripheral for fallback communication.

Exposes a custom service with characteristics for state, commands, and audio.
Used when WiFi/WebSocket is unavailable.
"""

import json

try:
    import bluetooth
    _HAS_BLE = True
except ImportError:
    _HAS_BLE = False

# Custom UUIDs
_SERVICE_UUID = bluetooth.UUID("12340001-0000-1000-8000-00805f9b34fb") if _HAS_BLE else None
_STATE_CHAR_UUID = bluetooth.UUID("12340002-0000-1000-8000-00805f9b34fb") if _HAS_BLE else None
_CMD_CHAR_UUID = bluetooth.UUID("12340003-0000-1000-8000-00805f9b34fb") if _HAS_BLE else None
_AUDIO_CHAR_UUID = bluetooth.UUID("12340004-0000-1000-8000-00805f9b34fb") if _HAS_BLE else None

_IRQ_CENTRAL_CONNECT = 1
_IRQ_CENTRAL_DISCONNECT = 2
_IRQ_GATTS_WRITE = 3


class BLEPeripheral:
    """BLE GATT server running on the M5StickC Plus2."""

    def __init__(self, name="DragonLink"):
        self._name = name
        self._ble = None
        self._connected = False
        self._conn_handle = None
        self._handles = {}
        self._cmd_callback = None
        self._audio_callback = None

    def start(self):
        if not _HAS_BLE:
            return

        self._ble = bluetooth.BLE()
        self._ble.active(True)
        self._ble.irq(self._irq_handler)

        state_char = (
            _STATE_CHAR_UUID,
            bluetooth.FLAG_READ | bluetooth.FLAG_NOTIFY,
        )
        cmd_char = (
            _CMD_CHAR_UUID,
            bluetooth.FLAG_WRITE | bluetooth.FLAG_WRITE_NO_RESPONSE,
        )
        audio_char = (
            _AUDIO_CHAR_UUID,
            bluetooth.FLAG_WRITE | bluetooth.FLAG_READ | bluetooth.FLAG_NOTIFY,
        )

        service = (_SERVICE_UUID, (state_char, cmd_char, audio_char))
        ((self._handles["state"], self._handles["cmd"], self._handles["audio"]),) = (
            self._ble.gatts_register_services((service,))
        )

        self._advertise()

    def _advertise(self):
        name_bytes = self._name.encode()
        adv_data = bytearray(b'\x02\x01\x06')
        adv_data += bytes([len(name_bytes) + 1, 0x09]) + name_bytes
        self._ble.gap_advertise(100_000, adv_data)

    def _irq_handler(self, event, data):
        if event == _IRQ_CENTRAL_CONNECT:
            self._conn_handle = data[0]
            self._connected = True
            print("[ble] Central connected")

        elif event == _IRQ_CENTRAL_DISCONNECT:
            self._connected = False
            self._conn_handle = None
            print("[ble] Central disconnected")
            self._advertise()

        elif event == _IRQ_GATTS_WRITE:
            conn_handle, attr_handle = data
            value = self._ble.gatts_read(attr_handle)
            if attr_handle == self._handles.get("cmd"):
                self._on_cmd(value)
            elif attr_handle == self._handles.get("audio"):
                self._on_audio(value)

    def _on_cmd(self, value):
        try:
            msg = json.loads(value.decode())
            if self._cmd_callback:
                self._cmd_callback(msg)
        except (ValueError, UnicodeError):
            pass

    def _on_audio(self, value):
        if self._audio_callback:
            self._audio_callback(value)

    def on_command(self, callback):
        self._cmd_callback = callback

    def on_audio(self, callback):
        self._audio_callback = callback

    def notify_state(self, state_dict):
        if not self._connected or not _HAS_BLE:
            return
        data = json.dumps(state_dict).encode()
        # BLE MTU limits: chunk if needed (default MTU ~23 bytes payload)
        self._ble.gatts_notify(self._conn_handle, self._handles["state"], data[:512])

    @property
    def connected(self):
        return self._connected

    def stop(self):
        if self._ble:
            self._ble.active(False)
