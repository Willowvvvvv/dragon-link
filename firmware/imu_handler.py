"""Dragon Link - IMU gesture recognition (MPU6886).

Detects:
  - Petting: sustained slow clockwise rotation
  - Shaking: rapid acceleration changes
  - Tilt: device orientation for UI effects
"""

import time
import math

try:
    import M5
    from M5 import Imu
    _HAS_M5 = True
except ImportError:
    _HAS_M5 = False

GESTURE_NONE  = 0
GESTURE_PAT   = 1
GESTURE_SHAKE = 2

SHAKE_THRESHOLD = 2.5   # g-force
PAT_GYRO_THRESHOLD = 50  # degrees/s sustained rotation
PAT_DURATION_MS = 800


class IMUHandler:
    def __init__(self):
        self._gesture = GESTURE_NONE
        self._pat_start = 0
        self._shake_count = 0
        self._last_check = time.ticks_ms()

    def update(self):
        """Poll IMU and detect gestures. Returns gesture code."""
        if not _HAS_M5:
            return GESTURE_NONE

        now = time.ticks_ms()
        if time.ticks_diff(now, self._last_check) < 100:  # 10 Hz
            return self._gesture
        self._last_check = now

        try:
            ax, ay, az = Imu.getAccel()
            gx, gy, gz = Imu.getGyro()
        except Exception:
            return GESTURE_NONE

        accel_mag = math.sqrt(ax * ax + ay * ay + az * az)
        gyro_mag = math.sqrt(gx * gx + gy * gy + gz * gz)

        # Shake detection
        if accel_mag > SHAKE_THRESHOLD:
            self._shake_count += 1
            if self._shake_count > 3:
                self._gesture = GESTURE_SHAKE
                self._shake_count = 0
                return GESTURE_SHAKE
        else:
            self._shake_count = max(0, self._shake_count - 1)

        # Pat detection (sustained rotation)
        if gyro_mag > PAT_GYRO_THRESHOLD:
            if self._pat_start == 0:
                self._pat_start = now
            elif time.ticks_diff(now, self._pat_start) > PAT_DURATION_MS:
                self._gesture = GESTURE_PAT
                self._pat_start = 0
                return GESTURE_PAT
        else:
            self._pat_start = 0

        self._gesture = GESTURE_NONE
        return GESTURE_NONE

    def get_accel(self):
        if not _HAS_M5:
            return (0, 0, 1)
        try:
            return Imu.getAccel()
        except Exception:
            return (0, 0, 1)
