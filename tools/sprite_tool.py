"""Dragon Link - Sprite preview/debug tool.

Renders the pixel dragon sprites as a PNG preview using PIL.
Run: python tools/sprite_tool.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "firmware"))

from sprites import (
    PALETTE, BODY, BODY_W, BODY_H,
    EYE_OPEN, EYE_W, EYE_H, EYE_OFFSET_X, EYE_OFFSET_Y,
    MOUTH_CLOSED, MOUTH_W, MOUTH_H, MOUTH_OFFSET_X, MOUTH_OFFSET_Y,
    HEART, HEART_W, HEART_H,
    HAT_DOCTOR, HAT_DOCTOR_W, HAT_DOCTOR_H,
    BONE, BONE_W, BONE_H,
)


def rgb565_to_rgb888(c):
    r = ((c >> 11) & 0x1F) << 3
    g = ((c >> 5) & 0x3F) << 2
    b = (c & 0x1F) << 3
    return (r, g, b)


def render_preview():
    try:
        from PIL import Image
    except ImportError:
        print("pip install Pillow to use sprite preview")
        return

    scale = 4
    img_w = BODY_W * scale
    img_h = BODY_H * scale
    img = Image.new("RGBA", (img_w, img_h), (0, 0, 0, 0))

    # Draw body
    for row in range(BODY_H):
        for col in range(BODY_W):
            idx = BODY[row * BODY_W + col]
            if idx == 0:
                continue
            color = PALETTE[idx]
            r, g, b = rgb565_to_rgb888(color)
            for dy in range(scale):
                for dx in range(scale):
                    img.putpixel((col * scale + dx, row * scale + dy), (r, g, b, 255))

    # Draw eye
    for row in range(EYE_H):
        for col in range(EYE_W):
            idx = EYE_OPEN[row * EYE_W + col]
            if idx == 0:
                continue
            color = PALETTE[idx]
            r, g, b = rgb565_to_rgb888(color)
            px = (EYE_OFFSET_X + col) * scale
            py = (EYE_OFFSET_Y + row) * scale
            for dy in range(scale):
                for dx in range(scale):
                    if 0 <= px + dx < img_w and 0 <= py + dy < img_h:
                        img.putpixel((px + dx, py + dy), (r, g, b, 255))

    # Draw mouth
    for row in range(MOUTH_H):
        for col in range(MOUTH_W):
            idx = MOUTH_CLOSED[row * MOUTH_W + col]
            if idx == 0:
                continue
            color = PALETTE[idx]
            r, g, b = rgb565_to_rgb888(color)
            px = (MOUTH_OFFSET_X + col) * scale
            py = (MOUTH_OFFSET_Y + row) * scale
            for dy in range(scale):
                for dx in range(scale):
                    if 0 <= px + dx < img_w and 0 <= py + dy < img_h:
                        img.putpixel((px + dx, py + dy), (r, g, b, 255))

    out_path = Path(__file__).resolve().parent.parent / "assets" / "dragon_preview.png"
    out_path.parent.mkdir(exist_ok=True)
    img.save(str(out_path))
    print(f"Preview saved to: {out_path}")


if __name__ == "__main__":
    render_preview()
