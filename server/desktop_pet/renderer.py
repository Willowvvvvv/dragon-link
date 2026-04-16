"""Dragon Link - Desktop dragon renderer using QPainter.

Draws the pixel dragon at 4x scale (128x160) matching the firmware's sprite data.
"""

import sys
from pathlib import Path

from PySide6.QtCore import Qt, QRect
from PySide6.QtGui import QPainter, QColor, QImage

# Import firmware sprite data
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "firmware"))
from sprites import (
    PALETTE, BODY, BODY_W, BODY_H,
    EYE_OPEN, EYE_CLOSED, EYE_HAPPY, EYE_W, EYE_H, EYE_OFFSET_X, EYE_OFFSET_Y,
    MOUTH_CLOSED, MOUTH_OPEN, MOUTH_HAPPY, MOUTH_W, MOUTH_H, MOUTH_OFFSET_X, MOUTH_OFFSET_Y,
    TAIL_SWAY,
    ZZZ, ZZZ_W, ZZZ_H,
    HEART, HEART_W, HEART_H,
    BUBBLE, BUBBLE_W, BUBBLE_H,
    EXCL, EXCL_W, EXCL_H,
    BONE, BONE_W, BONE_H,
    HAT_DOCTOR, HAT_DOCTOR_W, HAT_DOCTOR_H,
    HORN_DEVIL, HORN_DEVIL_W, HORN_DEVIL_H,
)

SCALE = 4
CANVAS_W = BODY_W * SCALE
CANVAS_H = (BODY_H + 8) * SCALE  # extra space for accessories on top


def _rgb565_to_qcolor(c):
    r = ((c >> 11) & 0x1F) << 3
    g = ((c >> 5) & 0x3F) << 2
    b = (c & 0x1F) << 3
    return QColor(r, g, b)


QPALETTE = [_rgb565_to_qcolor(c) for c in PALETTE]
# index 0 is transparent
QPALETTE[0] = QColor(0, 0, 0, 0)


class DesktopDragonRenderer:
    """Renders the pixel dragon using QPainter for the desktop pet window."""

    def __init__(self):
        self.frame = 0
        self.state = "idle"
        self.mood = 60
        self.energy = 100
        self.hunger = 80
        self.accessory = None
        self.bpm = 60
        self._blink = False

    def render(self, painter: QPainter):
        """Draw the dragon onto the given QPainter."""
        self.frame += 1
        painter.setRenderHint(QPainter.Antialiasing, False)  # pixel art = no AA

        # Body sway
        sway_idx = self.frame % len(TAIL_SWAY)
        ox = TAIL_SWAY[sway_idx] * SCALE if self.state != "sleepy" else 0
        oy = 8 * SCALE  # offset for accessory headroom

        self._draw_sprite(painter, BODY, BODY_W, BODY_H, ox, oy)

        # Eye
        eye = self._get_eye()
        ex = ox + EYE_OFFSET_X * SCALE
        ey = oy + EYE_OFFSET_Y * SCALE
        self._draw_sprite(painter, eye, EYE_W, EYE_H, ex, ey)

        # Blink
        if self.frame % 80 == 0:
            self._blink = True
        if self.frame % 80 == 3:
            self._blink = False

        # Mouth
        mouth = self._get_mouth()
        mx = ox + MOUTH_OFFSET_X * SCALE
        my = oy + MOUTH_OFFSET_Y * SCALE
        self._draw_sprite(painter, mouth, MOUTH_W, MOUTH_H, mx, my)

        # Overlays
        if self.state == "sleepy":
            zx = ox + BODY_W * SCALE - 8
            zy = oy - 16 + (self.frame % 20) // 4
            self._draw_sprite(painter, ZZZ, ZZZ_W, ZZZ_H, zx, zy)

        elif self.state == "petting":
            hx = ox + BODY_W * SCALE // 2
            hy = oy - 10 - (self.frame % 10)
            self._draw_sprite(painter, HEART, HEART_W, HEART_H, hx, hy)

        elif self.state == "thinking":
            bx = ox - 10
            by = oy - 20
            self._draw_sprite(painter, BUBBLE, BUBBLE_W, BUBBLE_H, bx, by)

        elif self.state == "excited":
            ex2 = ox + BODY_W * SCALE + 4
            ey2 = oy
            self._draw_sprite(painter, EXCL, EXCL_W, EXCL_H, ex2, ey2)

        elif self.state == "eating":
            bx = ox + BODY_W * SCALE - 16
            by = oy + 24 + ((self.frame % 8) // 4) * 2
            self._draw_sprite(painter, BONE, BONE_W, BONE_H, bx, by)

        # Accessories
        if self.accessory == "doctor_hat":
            hx = ox + (BODY_W * SCALE - HAT_DOCTOR_W * SCALE) // 2
            hy = oy - HAT_DOCTOR_H * SCALE + 4
            self._draw_sprite(painter, HAT_DOCTOR, HAT_DOCTOR_W, HAT_DOCTOR_H, hx, hy)
        elif self.accessory == "devil_horn":
            hx = ox + (BODY_W * SCALE - HORN_DEVIL_W * SCALE) // 2
            hy = oy - HORN_DEVIL_H * SCALE + 6
            self._draw_sprite(painter, HORN_DEVIL, HORN_DEVIL_W, HORN_DEVIL_H, hx, hy)

    def _draw_sprite(self, painter, data, w, h, x, y):
        for row in range(h):
            for col in range(w):
                idx = data[row * w + col]
                if idx == 0:
                    continue
                color = QPALETTE[idx]
                painter.fillRect(
                    x + col * SCALE, y + row * SCALE,
                    SCALE, SCALE,
                    color,
                )

    def _get_eye(self):
        if self.state in ("sleepy", "petting", "eating"):
            return EYE_CLOSED
        if self.state in ("happy", "excited"):
            return EYE_HAPPY
        if self._blink:
            return EYE_CLOSED
        return EYE_OPEN

    def _get_mouth(self):
        if self.state in ("talking", "eating"):
            return MOUTH_OPEN if (self.frame % 6) < 3 else MOUTH_CLOSED
        if self.state in ("happy", "excited"):
            return MOUTH_HAPPY
        if self.state == "hungry":
            return MOUTH_OPEN
        return MOUTH_CLOSED

    def update_state(self, state_dict):
        self.mood = state_dict.get("mood", self.mood)
        self.energy = state_dict.get("energy", self.energy)
        self.hunger = state_dict.get("hunger", self.hunger)
        self.accessory = state_dict.get("accessory", self.accessory)
        self.bpm = state_dict.get("bpm", self.bpm)

        # Derive visual state from metrics
        if state_dict.get("charging"):
            self.state = "eating"
        elif self.hunger < 20:
            self.state = "hungry"
        elif self.energy < 25:
            self.state = "sleepy"
        elif self.mood > 70:
            self.state = "happy"
        else:
            self.state = "idle"
