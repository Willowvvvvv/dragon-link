"""Dragon Link - Dragon state machine.

Three core metrics drive the dragon's visual state:
  hunger  (0-100): maps to battery level
  energy  (0-100): decays with interactions, recovers with idle/petting
  mood    (0-100): driven by AI conversation sentiment
"""

import time

# MicroPython / CPython compatibility
if not hasattr(time, 'ticks_ms'):
    time.ticks_ms = lambda: int(time.time() * 1000)
    time.ticks_add = lambda t, d: t + d
    time.ticks_diff = lambda a, b: a - b

# State enum
IDLE     = 0
HAPPY    = 1
SLEEPY   = 2
HUNGRY   = 3
THINKING = 4
TALKING  = 5
EATING   = 6
EXCITED  = 7
PETTING  = 8

STATE_NAMES = {
    IDLE: "idle", HAPPY: "happy", SLEEPY: "sleepy", HUNGRY: "hungry",
    THINKING: "thinking", TALKING: "talking", EATING: "eating",
    EXCITED: "excited", PETTING: "petting",
}


class DragonState:
    def __init__(self):
        self.hunger = 80
        self.energy = 100
        self.mood = 60
        self.state = IDLE
        self.accessory = None  # "doctor_hat", "devil_horn", etc.
        self.heartbeat_bpm = 60
        self.charging = False
        self.nearby_dragons = []

        self._override_state = None
        self._override_until = 0
        self._last_interact = time.ticks_ms()
        self._last_energy_decay = time.ticks_ms()

    def set_battery(self, level, charging):
        self.hunger = min(100, max(0, level))
        self.charging = charging

    def set_mood(self, mood_val):
        self.mood = min(100, max(0, mood_val))

    def set_heartbeat(self, bpm):
        self.heartbeat_bpm = min(160, max(40, bpm))

    def set_accessory(self, acc):
        self.accessory = acc

    def set_nearby(self, dragon_ids):
        self.nearby_dragons = dragon_ids

    def on_interaction(self):
        """Called when user presses button or speaks."""
        self._last_interact = time.ticks_ms()
        self.energy = max(0, self.energy - 2)

    def on_petting(self):
        """IMU detected petting gesture."""
        self.energy = min(100, self.energy + 5)
        self.override_state(PETTING, 3000)

    def on_shake(self):
        """IMU detected shake."""
        if self.state == SLEEPY:
            self.energy = min(100, self.energy + 20)

    def override_state(self, state, duration_ms):
        self._override_state = state
        self._override_until = time.ticks_add(time.ticks_ms(), duration_ms)

    def update(self):
        """Tick the state machine. Call this every frame."""
        now = time.ticks_ms()

        # Energy decay over time (1 point per 60s of activity)
        if time.ticks_diff(now, self._last_energy_decay) > 60000:
            self._last_energy_decay = now
            self.energy = max(0, self.energy - 1)

        # Long idle -> energy slowly recovers
        idle_ms = time.ticks_diff(now, self._last_interact)
        if idle_ms > 120000:  # 2 min idle
            self.energy = min(100, self.energy + 0.1)

        # Check override (thinking, talking, petting, etc.)
        if self._override_state is not None:
            if time.ticks_diff(now, self._override_until) < 0:
                self.state = self._override_state
                return self.state
            else:
                self._override_state = None

        # Priority-based state resolution
        if self.charging:
            self.state = EATING
        elif len(self.nearby_dragons) > 0:
            self.state = EXCITED
        elif self.hunger < 20:
            self.state = HUNGRY
        elif self.energy < 25:
            self.state = SLEEPY
        elif self.mood > 70:
            self.state = HAPPY
        else:
            self.state = IDLE

        return self.state

    def to_dict(self):
        return {
            "hunger": int(self.hunger),
            "energy": int(self.energy),
            "mood": int(self.mood),
            "state": STATE_NAMES.get(self.state, "idle"),
            "charging": self.charging,
            "accessory": self.accessory,
            "bpm": self.heartbeat_bpm,
        }
