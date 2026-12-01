#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy — v3 (rebuilt from 0).

A tiny round robot barista proudly serves a steaming cup of coffee to
its best buddy: a little cup with a face of its own. Everything is drawn
programmatically with Pillow — no copied art, no raster assets.

Output: one square PNG, 1024x1024, written to
$MAKEFUN_OUTPUT_DIR/entry.png (falling back to /output/entry.png).
Deterministic: same bytes on every run.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

SIZE = 1024
SS = 2  # supersample factor for smooth edges
W = SIZE * SS

# ---------------------------------------------------------------- palette
CREAM = (255, 244, 224)
CREAM_DARK = (247, 226, 196)
WALL = (255, 236, 208)
PEACH = (255, 196, 140)
ORANGE = (255, 158, 96)
SUN = (255, 214, 120)
SUN_CORE = (255, 232, 160)
SKY_TOP = (255, 205, 150)
SKY_BOT = (255, 238, 205)
HILL = (232, 178, 120)
HILL2 = (214, 156, 104)
WOOD = (176, 118, 66)
WOOD_DARK = (146, 94, 50)
WOOD_LIGHT = (205, 148, 92)
COUNTER_TOP = (222, 168, 108)
BROWN = (94, 58, 32)
BROWN_SOFT = (122, 80, 48)
ROBOT_BODY = (250, 243, 230)
ROBOT_SHADE = (228, 214, 192)
COPPER = (198, 124, 62)
COPPER_DARK = (168, 98, 44)
TEAL = (64, 158, 150)
TEAL_DARK = (42, 122, 116)
RED = (224, 82, 72)
PINK = (255, 150, 160)
LATTE = (244, 222, 186)
COFFEE = (110, 66, 32)
CUP = (255, 250, 242)
INK = (74, 44, 24)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(size, bold=True):
    path = FONT_BOLD if bold else FONT_REG
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def heart(d, cx, cy, s, fill, outline=None, width=1, sy=1.0):
    """A plump heart centred at (cx, cy), size s (width); sy squashes it vertically."""
    pts = []
    for i in range(101):
        t = i / 100.0 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x / 16.0 * s * 0.5, cy - y / 16.0 * s * 0.5 * sy))
    d.polygon(pts, fill=fill)
    if outline:
        d.line(pts + [pts[0]], fill=outline, width=width, joint="curve")


def bean(d, cx, cy, rx, ry, angle, fill, dark):
    """A coffee bean: ellipse with a curved centre split."""
    tmp = Image.new("RGBA", (rx * 4, ry * 4), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp)
    td.ellipse([rx, ry, rx * 3, ry * 3], fill=fill + (255,))
    td.arc([rx * 1.2, ry * 1.1, rx * 2.8, ry * 2.9], 200, 340, fill=dark + (255,), width=max(3, rx // 4))
    tmp = tmp.rotate(angle, resample=Image.BICUBIC, center=(rx * 2, ry * 2))
    d._image.paste(tmp, (int(cx - rx * 2), int(cy - ry * 2)), tmp)


def steam(d, x, y, h, amp, color, width):
    """A rising wavy steam curl, drawn as a smooth polyline."""
    pts = []
    steps = 40
    for i in range(steps + 1):
        t = i / steps
        xx = x + math.sin(t * math.pi * 2.2) * amp * (0.4 + t)
        yy = y - t * h
        pts.append((xx, yy))
    d.line(pts, fill=color, width=width, joint="curve")


def star(d, cx, cy, r, fill):
    pts = []
    for i in range(8):
        ang = math.pi / 2 + i * math.pi / 4
        rr = r if i % 2 == 0 else r * 0.38
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill)


# ---------------------------------------------------------------- scene
def draw_scene():
    img = Image.new("RGB", (W, W), WALL)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- wall: soft vertical warmth + vignette glow
    for y in range(0, W, 4):
        t = y / W
        d.line([(0, y), (W, y)], fill=lerp((255, 240, 214), (255, 224, 182), t))
    # soft sun-glow circle behind the window
    glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for r in range(900, 0, -12):
        a = int(10 * (1 - r / 900))
        gd.ellipse([W // 2 - r, 300 * SS - r, W // 2 + r, 300 * SS + r],
                   fill=(255, 210, 140, max(0, a)))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- arched window (sunrise) -------------------------------------
    wx0, wx1 = 90 * SS, W - 90 * SS
    wy0, wy1 = 120 * SS, 640 * SS
    arch_r = (wx1 - wx0) // 2
    # frame
    d.rounded_rectangle([wx0 - 26 * SS, wy0 - 26 * SS, wx1 + 26 * SS, wy1 + 26 * SS],
                        radius=arch_r + 26 * SS, fill=WOOD_DARK)
    d.rounded_rectangle([wx0 - 14 * SS, wy0 - 14 * SS, wx1 + 14 * SS, wy1 + 14 * SS],
                        radius=arch_r + 14 * SS, fill=CREAM)
    # sky inside the arch
    sky = Image.new("RGB", (wx1 - wx0, wy1 - wy0), SKY_TOP)
    sd = ImageDraw.Draw(sky)
    for y in range(0, wy1 - wy0, 2):
        sd.line([(0, y), (wx1 - wx0, y)], fill=lerp(SKY_TOP, SKY_BOT, y / (wy1 - wy0)))
    mask = Image.new("L", (wx1 - wx0, wy1 - wy0), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, wx1 - wx0, wy1 - wy0], radius=arch_r, fill=255)
    img.paste(sky, (wx0, wy0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    # sun
    sx, sy, sr = W // 2, 300 * SS, 105 * SS
    d.ellipse([sx - sr - 26 * SS, sy - sr - 26 * SS, sx + sr + 26 * SS, sy + sr + 26 * SS],
              fill=SUN + (70,))
    d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=SUN)
    d.ellipse([sx - sr + 22 * SS, sy - sr + 22 * SS, sx + sr - 22 * SS, sy + sr - 22 * SS],
              fill=SUN_CORE)
    # sun rays
    for k in range(12):
        ang = k * math.pi / 6
        x0 = sx + math.cos(ang) * (sr + 34 * SS)
        y0 = sy + math.sin(ang) * (sr + 34 * SS)
        x1 = sx + math.cos(ang) * (sr + 62 * SS)
        y1 = sy + math.sin(ang) * (sr + 62 * SS)
        d.line([(x0, y0), (x1, y1)], fill=(255, 190, 100, 160), width=10 * SS)
    # hills
    d.ellipse([-220 * SS, 480 * SS, 620 * SS, 760 * SS], fill=HILL)
    d.ellipse([430 * SS, 500 * SS, 1260 * SS, 780 * SS], fill=HILL2)
    # tiny birds
    for bx, by, bs in [(330, 210, 26), (700, 180, 20), (770, 230, 15)]:
        bx, by, bs = bx * SS, by * SS, bs * SS
        d.arc([bx - bs, by - bs // 2, bx, by + bs // 2], 200, 340, fill=BROWN, width=5 * SS)
        d.arc([bx, by - bs // 2, bx + bs, by + bs // 2], 200, 340, fill=BROWN, width=5 * SS)
    # window crossbars
    d.rectangle([W // 2 - 7 * SS, wy0, W // 2 + 7 * SS, wy1], fill=WOOD)
    d.rectangle([wx0, 380 * SS, wx1, 380 * SS + 14 * SS], fill=WOOD)

    # ---- string lights across the top --------------------------------
    for i in range(9):
        t = i / 8.0
        x = int(70 * SS + (W - 140 * SS) * t)
        y = int(64 * SS + math.sin(t * math.pi) * 34 * SS)
        col = [(255, 150, 120), (255, 210, 110), (140, 220, 190), (150, 190, 255)][i % 4]
        d.line([(x - 26 * SS, y - 30 * SS), (x, y)], fill=(150, 110, 70, 120), width=3 * SS)
        d.ellipse([x - 11 * SS, y - 4 * SS, x + 11 * SS, y + 22 * SS], fill=col)
        d.ellipse([x - 5 * SS, y + 2 * SS, x + 5 * SS, y + 12 * SS], fill=(255, 255, 255, 180))

    # ---- hanging plant, top-left --------------------------------------
    px, py = 150 * SS, 150 * SS
    d.line([(px, 60 * SS), (px, py)], fill=BROWN_SOFT, width=5 * SS)
    d.polygon([(px - 34 * SS, py), (px + 34 * SS, py), (px + 22 * SS, py + 52 * SS),
               (px - 22 * SS, py + 52 * SS)], fill=TEAL)
    for ang, ln in [(-50, 74), (-25, 88), (0, 96), (25, 88), (50, 74)]:
        a = math.radians(ang - 90)
        x1 = px + math.cos(a) * ln * SS
        y1 = py + math.sin(a) * ln * SS
        d.line([(px, py + 6 * SS), (x1, y1)], fill=(58, 140, 96), width=9 * SS)
        d.ellipse([x1 - 13 * SS, y1 - 13 * SS, x1 + 13 * SS, y1 + 13 * SS],
                  fill=(86, 178, 120))

    # ---- wooden counter ------------------------------------------------
    cy0 = 690 * SS
    d.rectangle([0, cy0, W, W], fill=WOOD)
    d.rectangle([0, cy0, W, cy0 + 16 * SS], fill=COUNTER_TOP)
    for gy in (760 * SS, 850 * SS, 940 * SS):
        d.line([(0, gy), (W, gy)], fill=WOOD_DARK, width=4 * SS)
    for gx in (180 * SS, 480 * SS, 800 * SS):
        d.line([(gx, cy0 + 16 * SS), (gx, W)], fill=WOOD_DARK, width=3 * SS)
    # checkered tile strip on the counter front edge
    for i in range(16):
        x = i * 64 * SS
        d.rectangle([x, cy0 + 16 * SS, x + 64 * SS, cy0 + 44 * SS],
                    fill=CREAM if i % 2 == 0 else TEAL)

    # ---- ground shadows ------------------------------------------------
    d.ellipse([180 * SS, 880 * SS, 560 * SS, 930 * SS], fill=(60, 30, 10, 60))
    d.ellipse([600 * SS, 900 * SS, 940 * SS, 940 * SS], fill=(60, 30, 10, 60))

    # ---- robot barista (left) ------------------------------------------
    rx, ry = 380 * SS, 660 * SS  # body centre
    # antenna with heart
    d.line([(rx, ry - 168 * SS), (rx, ry - 218 * SS)], fill=COPPER_DARK, width=10 * SS)
    d.ellipse([rx - 9 * SS, ry - 226 * SS, rx + 9 * SS, ry - 208 * SS], fill=COPPER)
    heart(d, rx, ry - 248 * SS, 52 * SS, RED)
    # ears / side knobs
    d.ellipse([rx - 196 * SS, ry - 60 * SS, rx - 158 * SS, ry - 22 * SS], fill=COPPER)
    d.ellipse([rx + 158 * SS, ry - 60 * SS, rx + 196 * SS, ry - 22 * SS], fill=COPPER)
    # arms: left waving up, right holding tray toward the cup
    d.line([(rx - 150 * SS, ry + 10 * SS), (rx - 224 * SS, ry - 96 * SS)],
           fill=COPPER_DARK, width=22 * SS)
    d.ellipse([rx - 246 * SS, ry - 128 * SS, rx - 202 * SS, ry - 84 * SS], fill=ROBOT_BODY)
    d.line([(rx + 150 * SS, ry + 20 * SS), (rx + 226 * SS, ry - 30 * SS)],
           fill=COPPER_DARK, width=22 * SS)
    # body
    d.rounded_rectangle([rx - 160 * SS, ry - 150 * SS, rx + 160 * SS, ry + 150 * SS],
                        radius=130 * SS, fill=ROBOT_BODY, outline=COPPER_DARK, width=6 * SS)
    d.rounded_rectangle([rx - 160 * SS, ry + 60 * SS, rx + 160 * SS, ry + 150 * SS],
                        radius=60 * SS, fill=ROBOT_SHADE)
    # belly panel: little gauge + heart
    d.rounded_rectangle([rx - 74 * SS, ry + 18 * SS, rx + 74 * SS, ry + 118 * SS],
                        radius=28 * SS, fill=(255, 252, 246), outline=COPPER, width=5 * SS)
    heart(d, rx, ry + 68 * SS, 58 * SS, RED)
    # apron
    d.polygon([(rx - 96 * SS, ry + 128 * SS), (rx + 96 * SS, ry + 128 * SS),
               (rx + 70 * SS, ry + 196 * SS), (rx - 70 * SS, ry + 196 * SS)],
              fill=TEAL)
    d.polygon([(rx - 96 * SS, ry + 128 * SS), (rx + 96 * SS, ry + 128 * SS),
               (rx + 88 * SS, ry + 150 * SS), (rx - 88 * SS, ry + 150 * SS)],
              fill=TEAL_DARK)
    heart(d, rx, ry + 168 * SS, 34 * SS, (255, 255, 255))
    # bow tie
    d.polygon([(rx, ry - 108 * SS), (rx - 34 * SS, ry - 128 * SS), (rx - 34 * SS, ry - 88 * SS)],
              fill=RED)
    d.polygon([(rx, ry - 108 * SS), (rx + 34 * SS, ry - 128 * SS), (rx + 34 * SS, ry - 88 * SS)],
              fill=RED)
    d.ellipse([rx - 10 * SS, ry - 118 * SS, rx + 10 * SS, ry - 98 * SS], fill=(180, 50, 44))
    # eyes: big, one winking happily
    ex, ey = rx - 62 * SS, ry - 78 * SS
    d.ellipse([ex - 40 * SS, ey - 48 * SS, ex + 40 * SS, ey + 48 * SS], fill=(255, 255, 255),
              outline=BROWN, width=5 * SS)
    d.ellipse([ex - 20 * SS, ey - 26 * SS, ex + 20 * SS, ey + 26 * SS], fill=(52, 84, 120))
    d.ellipse([ex - 10 * SS, ey - 16 * SS, ex + 10 * SS, ey + 16 * SS], fill=(20, 30, 44))
    d.ellipse([ex - 14 * SS, ey - 30 * SS, ex + 2 * SS, ey - 14 * SS], fill=(255, 255, 255))
    ex2 = rx + 62 * SS
    d.arc([ex2 - 34 * SS, ey - 20 * SS, ex2 + 34 * SS, ey + 30 * SS], 200, 340,
          fill=BROWN, width=9 * SS)
    # cheeks + smile
    d.ellipse([rx - 128 * SS, ry - 28 * SS, rx - 84 * SS, ry + 2 * SS], fill=PINK)
    d.ellipse([rx + 84 * SS, ry - 28 * SS, rx + 128 * SS, ry + 2 * SS], fill=PINK)
    d.arc([rx - 42 * SS, ry - 34 * SS, rx + 42 * SS, ry + 34 * SS], 15, 165,
          fill=BROWN, width=9 * SS)
    # feet
    d.rounded_rectangle([rx - 118 * SS, ry + 186 * SS, rx - 34 * SS, ry + 224 * SS],
                        radius=18 * SS, fill=COPPER_DARK)
    d.rounded_rectangle([rx + 34 * SS, ry + 186 * SS, rx + 118 * SS, ry + 224 * SS],
                        radius=18 * SS, fill=COPPER_DARK)

    # ---- serving tray in robot's right hand -----------------------------
    tx, ty = 646 * SS, 626 * SS
    d.ellipse([tx - 96 * SS, ty - 8 * SS, tx + 96 * SS, ty + 22 * SS], fill=COPPER)
    d.ellipse([tx - 96 * SS, ty - 14 * SS, tx + 96 * SS, ty + 12 * SS], fill=(232, 164, 96))
    # tiny cup on the tray
    d.rounded_rectangle([tx - 34 * SS, ty - 62 * SS, tx + 34 * SS, ty - 12 * SS],
                        radius=10 * SS, fill=CUP, outline=BROWN, width=4 * SS)
    d.ellipse([tx - 34 * SS, ty - 66 * SS, tx + 34 * SS, ty - 44 * SS], fill=LATTE)
    heart(d, tx, ty - 54 * SS, 20 * SS, COFFEE)
    steam(d, tx - 10 * SS, ty - 70 * SS, 44 * SS, 8 * SS, (255, 255, 255, 200), 6 * SS)
    steam(d, tx + 12 * SS, ty - 70 * SS, 38 * SS, 7 * SS, (255, 255, 255, 200), 6 * SS)

    # ---- big cup buddy (right) ------------------------------------------
    cx, cy = 800 * SS, 700 * SS  # cup centre
    # saucer
    d.ellipse([cx - 150 * SS, cy + 108 * SS, cx + 150 * SS, cy + 148 * SS], fill=TEAL)
    d.ellipse([cx - 128 * SS, cy + 100 * SS, cx + 128 * SS, cy + 132 * SS], fill=(255, 255, 255))
    # handle (drawn first so its ends tuck behind the cup body)
    d.ellipse([cx + 92 * SS, cy - 34 * SS, cx + 186 * SS, cy + 74 * SS],
              outline=CUP, width=22 * SS)
    d.ellipse([cx + 92 * SS, cy - 34 * SS, cx + 186 * SS, cy + 74 * SS],
              outline=(210, 190, 168), width=4 * SS)
    # cup body
    d.polygon([(cx - 118 * SS, cy - 66 * SS), (cx + 118 * SS, cy - 66 * SS),
               (cx + 92 * SS, cy + 116 * SS), (cx - 92 * SS, cy + 116 * SS)], fill=CUP)
    d.polygon([(cx - 118 * SS, cy - 66 * SS), (cx + 118 * SS, cy - 66 * SS),
               (cx + 112 * SS, cy - 40 * SS), (cx - 112 * SS, cy - 40 * SS)], fill=(255, 255, 255))
    d.arc([cx - 118 * SS, cy - 66 * SS, cx + 118 * SS, cy + 116 * SS], 0, 180,
          fill=(210, 190, 168), width=4 * SS)
    # latte top + heart art (flattened so it reads as art ON the coffee)
    d.ellipse([cx - 118 * SS, cy - 84 * SS, cx + 118 * SS, cy - 48 * SS], fill=LATTE)
    d.ellipse([cx - 104 * SS, cy - 80 * SS, cx + 104 * SS, cy - 54 * SS], fill=(232, 202, 158))
    heart(d, cx, cy - 62 * SS, 66 * SS, (255, 255, 255), sy=0.55)
    heart(d, cx, cy - 60 * SS, 40 * SS, COFFEE, sy=0.55)
    # cup face: happy closed eyes, smile, blush
    fex, fey = cx - 44 * SS, cy + 18 * SS
    d.arc([fex - 22 * SS, fey - 12 * SS, fex + 22 * SS, fey + 16 * SS], 200, 340,
          fill=BROWN, width=8 * SS)
    fex2 = cx + 44 * SS
    d.arc([fex2 - 22 * SS, fey - 12 * SS, fex2 + 22 * SS, fey + 16 * SS], 200, 340,
          fill=BROWN, width=8 * SS)
    d.arc([cx - 26 * SS, cy + 34 * SS, cx + 26 * SS, cy + 74 * SS], 15, 165,
          fill=BROWN, width=8 * SS)
    d.ellipse([cx - 96 * SS, cy + 30 * SS, cx - 62 * SS, cy + 54 * SS], fill=PINK)
    d.ellipse([cx + 62 * SS, cy + 30 * SS, cx + 96 * SS, cy + 54 * SS], fill=PINK)
    # tiny arms on the cup, waving at the robot
    d.line([(cx - 108 * SS, cy + 40 * SS), (cx - 158 * SS, cy - 6 * SS)],
           fill=BROWN, width=10 * SS)
    d.ellipse([cx - 172 * SS, cy - 22 * SS, cx - 144 * SS, cy + 6 * SS], fill=CUP)
    # steam curls above the big cup
    steam(d, cx - 44 * SS, cy - 96 * SS, 90 * SS, 16 * SS, (255, 255, 255, 220), 9 * SS)
    steam(d, cx + 6 * SS, cy - 96 * SS, 110 * SS, 18 * SS, (255, 255, 255, 220), 9 * SS)
    steam(d, cx + 56 * SS, cy - 96 * SS, 84 * SS, 14 * SS, (255, 255, 255, 200), 9 * SS)

    # ---- pastries + beans on the counter --------------------------------
    # croissant plate (left of cup)
    px, py = 620 * SS, 872 * SS
    d.ellipse([px - 84 * SS, py - 6 * SS, px + 84 * SS, py + 22 * SS], fill=(255, 255, 255))
    for i, (ox, oy, r) in enumerate([(-38, -14, 26), (0, -22, 30), (38, -14, 26)]):
        d.ellipse([px + ox * SS - r * SS, py + oy * SS - r * SS,
                   px + ox * SS + r * SS, py + oy * SS + r * SS],
                  fill=(232, 172, 92), outline=(190, 128, 58), width=4 * SS)
    # coffee beans scattered
    bean(d, 250 * SS, 920 * SS, 26 * SS, 18 * SS, 30, (94, 58, 32), (60, 34, 18))
    bean(d, 300 * SS, 950 * SS, 24 * SS, 17 * SS, -40, (110, 70, 40), (70, 40, 20))
    bean(d, 940 * SS, 940 * SS, 26 * SS, 18 * SS, 75, (94, 58, 32), (60, 34, 18))
    bean(d, 900 * SS, 880 * SS, 22 * SS, 15 * SS, -15, (110, 70, 40), (70, 40, 20))
    bean(d, 700 * SS, 950 * SS, 20 * SS, 14 * SS, 50, (94, 58, 32), (60, 34, 18))
    # sugar cubes
    d.rounded_rectangle([880 * SS, 850 * SS, 922 * SS, 892 * SS], radius=8 * SS,
                        fill=(255, 255, 255), outline=(210, 200, 185), width=4 * SS)
    d.rounded_rectangle([916 * SS, 868 * SS, 950 * SS, 902 * SS], radius=8 * SS,
                        fill=(250, 248, 242), outline=(210, 200, 185), width=4 * SS)

    # ---- floating hearts + sparkles --------------------------------------
    heart(d, 250 * SS, 330 * SS, 44 * SS, RED)
    heart(d, 830 * SS, 300 * SS, 36 * SS, PINK)
    heart(d, 920 * SS, 430 * SS, 28 * SS, RED)
    heart(d, 150 * SS, 470 * SS, 28 * SS, PINK)
    star(d, 560 * SS, 300 * SS, 18 * SS, (255, 214, 120))
    star(d, 700 * SS, 380 * SS, 14 * SS, (255, 214, 120))
    star(d, 320 * SS, 420 * SS, 12 * SS, (255, 255, 255))
    star(d, 880 * SS, 540 * SS, 14 * SS, (255, 214, 120))

    # ---- title ------------------------------------------------------------
    title = "BEST BUDDIES"
    sub = "freshly brewed with love"
    tf = font(64 * SS, bold=True)
    tw = d.textlength(title, font=tf)
    # pill behind the title
    d.rounded_rectangle([W // 2 - tw // 2 - 34 * SS, 26 * SS,
                         W // 2 + tw // 2 + 34 * SS, 26 * SS + 96 * SS],
                        radius=48 * SS, fill=(255, 252, 244))
    d.rounded_rectangle([W // 2 - tw // 2 - 34 * SS, 26 * SS,
                         W // 2 + tw // 2 + 34 * SS, 26 * SS + 96 * SS],
                        radius=48 * SS, outline=COPPER, width=5 * SS)
    d.text((W // 2 - tw / 2, 34 * SS), title, font=tf, fill=BROWN)
    sf = font(30 * SS, bold=False)
    sw = d.textlength(sub, font=sf)
    d.text((W // 2 - sw / 2, 128 * SS), sub, font=sf, fill=BROWN_SOFT)

    return img.resize((SIZE, SIZE), Image.LANCZOS)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    img = draw_scene()
    path = os.path.join(out_dir, "entry.png")
    img.save(path, format="PNG", optimize=True)
    os.chmod(path, 0o644)
    print(f"wrote {path} {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
