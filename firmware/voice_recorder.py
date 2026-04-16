"""Dragon Link - Voice recorder using UIFlow2 Mic API (SPM1423)."""

import time

try:
    import ubinascii
except ImportError:
    import binascii as ubinascii

try:
    from M5 import Mic, Speaker
    _HAS_M5 = True
except ImportError:
    _HAS_M5 = False

SAMPLE_RATE = 16000
MAX_DURATION_S = 30
BUF_SIZE = SAMPLE_RATE * MAX_DURATION_S * 2  # 960KB, fits in 2MB PSRAM


class VoiceRecorder:
    def __init__(self):
        self._buf = bytearray(BUF_SIZE)
        self._recording = False
        self._start_time = 0
        self.last_error = ""

    def start(self):
        if not _HAS_M5:
            self.last_error = "no M5"
            return
        self.last_error = ""
        try:
            Speaker.end()
        except Exception:
            pass
        try:
            Mic.begin()
            Mic.record(self._buf, SAMPLE_RATE, False)
            self._recording = True
            self._start_time = time.ticks_ms()
        except Exception as e:
            self.last_error = "mic:" + str(e)
            self._recording = False

    def stop(self):
        if not _HAS_M5 or not self._recording:
            self.last_error = "not_rec"
            return None
        self._recording = False
        elapsed_ms = time.ticks_diff(time.ticks_ms(), self._start_time)
        try:
            Mic.end()
        except Exception:
            pass

        if elapsed_ms < 300:
            self.last_error = "short:%dms" % elapsed_ms
            return None

        bytes_recorded = min(BUF_SIZE, int(SAMPLE_RATE * 2 * elapsed_ms / 1000))
        bytes_recorded = bytes_recorded & ~1

        if bytes_recorded < 1600:
            self.last_error = "few:%d" % bytes_recorded
            return None

        # Check for silence
        nonzero = 0
        for i in range(0, min(bytes_recorded, 400), 2):
            val = self._buf[i] | (self._buf[i+1] << 8)
            if val != 0 and val != 0xFFFF:
                nonzero += 1
        if nonzero < 5:
            self.last_error = "silent"
            return None

        self.last_error = "ok:%d" % bytes_recorded
        return bytes(self._buf[:bytes_recorded])

    @property
    def is_recording(self):
        return self._recording

    @property
    def duration_ms(self):
        if not self._recording:
            return 0
        return time.ticks_diff(time.ticks_ms(), self._start_time)
