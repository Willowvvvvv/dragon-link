"""Dragon Link - Display renderer with vitality bar.

Uses M5.Display directly for maximum compatibility.
"""

import time

try:
    import M5
    _HAS_M5 = True
except ImportError:
    _HAS_M5 = False

from sprites import (
    PALETTE, BODY, BODY_W, BODY_H,
    EYE_OPEN, EYE_CLOSED, EYE_HAPPY, EYE_W, EYE_H,
    EYE_OFFSET_X, EYE_OFFSET_Y, EYE_R_OFFSET_X,
    MOUTH_CLOSED, MOUTH_OPEN, MOUTH_HAPPY, MOUTH_W, MOUTH_H,
    MOUTH_OFFSET_X, MOUTH_OFFSET_Y,
    ZZZ, ZZZ_W, ZZZ_H,
    HEART, HEART_W, HEART_H,
)
from dragon_core import IDLE, HAPPY, SLEEPY, HUNGRY, THINKING, TALKING, EATING, EXCITED, PETTING
from config import SCREEN_W, SCREEN_H, DRAGON_COLOR

SCALE = 3
BX = (SCREEN_W - BODY_W * SCALE) // 2
BY = 30


class DragonRenderer:
    def __init__(self):
        self._frame = 0
        self._text_msg = None
        self._text_until = 0
        self._recording = False
        self._need_full_redraw = True
        self._last_state = -1
        self._vitality = 100
        self._battery = 100
        self._charging = False
        self._last_vitality = -1

    def set_text(self, msg):
        self._text_msg = str(msg) if msg else None
        self._text_until = time.ticks_add(time.ticks_ms(), 4000)
        self._draw_text_area()

    def set_recording(self, active):
        self._recording = active
        self._rec_start = time.ticks_ms() if active else 0
        self._rec_max_ms = 30000

    def set_vitality(self, val, battery, charging):
        self._vitality = val
        self._battery = battery
        self._charging = charging

    def _draw_text_area(self):
        if not _HAS_M5:
            return
        d = M5.Display
        d.fillRect(0, SCREEN_H - 24, SCREEN_W, 24, 0x0000)
        if self._text_msg:
            d.setTextColor(0xFFE0)
            d.setTextSize(1)
            d.drawString(self._text_msg[:22], 4, SCREEN_H - 18)

    def _draw_sprite(self, d, data, w, h, x, y):
        for row in range(h):
            base = row * w
            for col in range(w):
                idx = data[base + col]
                if idx == 0:
                    continue
                d.fillRect(x + col * SCALE, y + row * SCALE, SCALE, SCALE, PALETTE[idx])

    def _draw_vitality_bar(self):
        if not _HAS_M5:
            return
        d = M5.Display
        bar_y = SCREEN_H - 36
        bar_w = SCREEN_W - 8
        d.fillRect(0, bar_y - 14, SCREEN_W, 26, 0x0000)

        v = self._vitality
        # Color based on vitality
        if v > 60:
            color = 0x07E0  # green
        elif v > 30:
            color = 0xFFE0  # yellow
        else:
            color = 0xF800  # red

        # Label: vitality + battery
        d.setTextColor(color)
        d.setTextSize(1)
        chg = " CHG" if self._charging else ""
        d.drawString(str(v) + "%", 4, bar_y - 12)
        d.setTextColor(0x528A)
        d.drawString(str(self._battery) + "%" + chg, 80, bar_y - 12)

        # Bar
        d.drawRect(4, bar_y, bar_w, 6, 0x4208)
        fill_w = max(0, int(bar_w * v / 100) - 2)
        if fill_w > 0:
            d.fillRect(5, bar_y + 1, fill_w, 4, color)

    def render(self, dragon_state):
        if not _HAS_M5:
            return

        self._frame += 1
        d = M5.Display
        state = dragon_state.state

        # Full redraw on state change or every 30 frames
        if self._need_full_redraw or self._frame % 30 == 0 or state != self._last_state:
            self._need_full_redraw = False
            self._last_state = state

            d.fillScreen(0x0000)

            self._draw_sprite(d, BODY, BODY_W, BODY_H, BX, BY)

            if state in (SLEEPY, PETTING, EATING):
                eye = EYE_CLOSED
            elif state in (HAPPY, EXCITED):
                eye = EYE_HAPPY
            else:
                eye = EYE_OPEN

            self._draw_sprite(d, eye, EYE_W, EYE_H, BX + EYE_OFFSET_X * SCALE, BY + EYE_OFFSET_Y * SCALE)
            self._draw_sprite(d, eye, EYE_W, EYE_H, BX + EYE_R_OFFSET_X * SCALE, BY + EYE_OFFSET_Y * SCALE)

            if state in (HAPPY, EXCITED):
                mouth = MOUTH_HAPPY
            elif state in (TALKING, EATING, HUNGRY):
                mouth = MOUTH_OPEN
            else:
                mouth = MOUTH_CLOSED
            self._draw_sprite(d, mouth, MOUTH_W, MOUTH_H, BX + MOUTH_OFFSET_X * SCALE, BY + MOUTH_OFFSET_Y * SCALE)

            if state == SLEEPY:
                self._draw_sprite(d, ZZZ, ZZZ_W, ZZZ_H, BX + BODY_W * SCALE - 4, BY - 10)
            elif state == PETTING:
                self._draw_sprite(d, HEART, HEART_W, HEART_H, BX + BODY_W * SCALE // 2, BY - 14)

            # Hint text
            d.setTextColor(0x39E7)
            d.setTextSize(1)
            d.drawString("A=talk  B=send", 16, SCREEN_H - 50)

            self._draw_vitality_bar()
            self._last_vitality = self._vitality

        # Update vitality bar if value changed
        elif self._vitality != self._last_vitality:
            self._draw_vitality_bar()
            self._last_vitality = self._vitality

        # Recording overlay
        if self._recording:
            elapsed = time.ticks_diff(time.ticks_ms(), self._rec_start)
            secs = elapsed // 1000
            remain = max(0, self._rec_max_ms - elapsed)
            pct = min(100, elapsed * 100 // self._rec_max_ms)

            # Red dot blink
            if (self._frame % 10) < 5:
                d.fillCircle(8, 8, 5, 0xF800)
            else:
                d.fillCircle(8, 8, 5, 0x4000)

            # Time display
            d.fillRect(18, 2, 60, 12, 0x0000)
            d.setTextColor(0xF800)
            d.setTextSize(1.5)
            d.drawString(str(secs) + "s/" + str(self._rec_max_ms // 1000) + "s", 18, 2)

            # Progress bar at top
            bar_w = SCREEN_W - 4
            d.fillRect(2, 16, bar_w, 4, 0x2104)
            fill = bar_w * pct // 100
            if fill > 0:
                color = 0x07E0 if pct < 70 else (0xFFE0 if pct < 90 else 0xF800)
                d.fillRect(2, 16, fill, 4, color)

        # Text timeout
        if self._text_msg and time.ticks_diff(self._text_until, time.ticks_ms()) <= 0:
            self._text_msg = None
            self._draw_text_area()
