"""Dragon Link - Lightweight WebSocket client for MicroPython.

Implements RFC 6455 basics: text frames, ping/pong, close.
Runs over usocket with minimal memory footprint.
"""

try:
    import usocket
    import ubinascii
    import urandom
    import ustruct
    import uselect
except ImportError:
    import socket as usocket
    import binascii as ubinascii
    import random as _random
    import struct as ustruct
    import select as uselect
    class _urandom_compat:
        @staticmethod
        def getrandbits(n):
            return _random.getrandbits(n)
    urandom = _urandom_compat()
import json


class WebSocketClient:
    """Minimal WebSocket client for ESP32 MicroPython."""

    def __init__(self, url):
        self._url = url
        self._sock = None
        self._connected = False
        self._poll = None
        self._parse_url(url)

    def _parse_url(self, url):
        proto, rest = url.split("://", 1)
        self._ssl = proto == "wss"
        if "/" in rest:
            hostport, self._path = rest.split("/", 1)
            self._path = "/" + self._path
        else:
            hostport = rest
            self._path = "/"
        if ":" in hostport:
            self._host, port_str = hostport.split(":", 1)
            self._port = int(port_str)
        else:
            self._host = hostport
            self._port = 443 if self._ssl else 80

    def connect(self):
        """Perform WebSocket handshake."""
        addr = usocket.getaddrinfo(self._host, self._port)[0][-1]
        self._sock = usocket.socket()
        self._sock.settimeout(5)
        self._sock.connect(addr)

        if self._ssl:
            import ussl
            self._sock = ussl.wrap_socket(self._sock, server_hostname=self._host)

        # Generate random key
        key_bytes = bytes([urandom.getrandbits(8) for _ in range(16)])
        key = ubinascii.b2a_base64(key_bytes).strip().decode()

        # HTTP upgrade request
        req = (
            "GET {} HTTP/1.1\r\n"
            "Host: {}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            "Sec-WebSocket-Key: {}\r\n"
            "Sec-WebSocket-Version: 13\r\n"
            "\r\n"
        ).format(self._path, self._host, key)

        self._sock.send(req.encode())

        # Read response headers
        resp = b""
        while b"\r\n\r\n" not in resp:
            chunk = self._sock.recv(256)
            if not chunk:
                raise OSError("WebSocket handshake failed: no response")
            resp += chunk

        if b"101" not in resp.split(b"\r\n")[0]:
            raise OSError("WebSocket handshake failed: " + resp[:80].decode())

        self._sock.setblocking(False)
        self._poll = uselect.poll()
        self._poll.register(self._sock, uselect.POLLIN)
        self._connected = True

    @property
    def connected(self):
        return self._connected

    def send(self, data):
        """Send a text frame."""
        if not self._connected:
            return
        if isinstance(data, str):
            data = data.encode()
        self._send_frame(0x81, data)

    def send_binary(self, data):
        """Send a binary frame (opcode 0x82)."""
        if not self._connected:
            return
        if isinstance(data, str):
            data = data.encode()
        self._send_frame(0x82, data)

    def send_json(self, obj):
        self.send(json.dumps(obj))

    def _send_frame(self, opcode, payload):
        """Build and send a WebSocket frame with zero-mask (no XOR needed)."""
        length = len(payload)
        # Zero mask: XOR with 0 = no-op, skip the entire masking loop
        mask_key = b'\x00\x00\x00\x00'

        header = bytearray([opcode])
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header += ustruct.pack("!H", length)
        else:
            header.append(0x80 | 127)
            header += ustruct.pack("!Q", length)
        header += mask_key

        try:
            self._sock.setblocking(True)
            self._sock.settimeout(15)
            self._sock.send(header)
            # Send payload directly in chunks — no XOR loop needed
            CHUNK = 2048
            mv = memoryview(payload)
            for offset in range(0, length, CHUNK):
                end = min(offset + CHUNK, length)
                self._sock.send(mv[offset:end])
            self._sock.setblocking(False)
        except OSError as e:
            self._connected = False

    def recv(self, timeout_ms=0):
        """Non-blocking receive. Returns decoded text or None."""
        if not self._connected:
            return None

        events = self._poll.poll(timeout_ms)
        if not events:
            return None

        try:
            header = self._sock.recv(2)
            if not header or len(header) < 2:
                self._connected = False
                return None

            opcode = header[0] & 0x0F
            masked = (header[1] & 0x80) != 0
            length = header[1] & 0x7F

            if length == 126:
                length = ustruct.unpack("!H", self._sock.recv(2))[0]
            elif length == 127:
                length = ustruct.unpack("!Q", self._sock.recv(8))[0]

            mask_key = self._sock.recv(4) if masked else None

            payload = b""
            while len(payload) < length:
                chunk = self._sock.recv(min(length - len(payload), 4096))
                if not chunk:
                    break
                payload += chunk

            if masked and mask_key:
                payload = bytes([payload[i] ^ mask_key[i % 4] for i in range(len(payload))])

            if opcode == 0x08:  # Close
                self._connected = False
                return None
            elif opcode == 0x09:  # Ping -> Pong
                self._send_frame(0x8A, payload)
                return None
            elif opcode == 0x0A:  # Pong
                return None
            elif opcode in (0x01, 0x02):  # Text or Binary
                return payload.decode("utf-8") if opcode == 0x01 else payload

        except OSError:
            self._connected = False
            return None

    def recv_json(self, timeout_ms=0):
        data = self.recv(timeout_ms)
        if data:
            try:
                return json.loads(data)
            except (ValueError, KeyError):
                pass
        return None

    def close(self):
        if self._sock:
            try:
                self._send_frame(0x88, b"")
            except Exception:
                pass
            try:
                self._sock.close()
            except Exception:
                pass
        self._connected = False
        self._sock = None
