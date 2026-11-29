#!/usr/bin/env python3
"""Draws the 29 November 2026 world-news front page (1024x1024 PNG).

One file, no network, no assets: every scene is painted with Pillow shapes.
Layout: navy top bar, serif masthead, red deck, region chips, UTC strip,
three picture heroes, a light numbers rail, ten pictured mediums, a 23-item
ALSO list, then a dotted world map beside a DATE CHECK box.
"""

import os
import sys
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 243, 234)
PAPER2 = (240, 233, 218)
NAVY = (20, 36, 62)
NAVY2 = (32, 54, 92)
RED = (172, 28, 28)
RED_DK = (140, 20, 20)
INK = (24, 24, 24)
GREY = (110, 104, 92)
GREY_LT = (150, 144, 130)
LINE = (200, 192, 172)
WHITE = (255, 255, 255)
BLACK = (12, 12, 12)
GOLD = (198, 148, 44)
SKY = (168, 205, 232)
SKY_DK = (120, 170, 210)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def load(name, size):
    """Load a DejaVu face, falling back to the default bitmap font."""
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    except OSError:
        return ImageFont.load_default()


def serif(size, bold=False, italic=False):
    if bold and italic:
        return load("DejaVuSerif-BoldItalic.ttf", size)
    if bold:
        return load("DejaVuSerif-Bold.ttf", size)
    if italic:
        return load("DejaVuSerif-Italic.ttf", size)
    return load("DejaVuSerif.ttf", size)


def sans(size, bold=False, italic=False):
    if bold and italic:
        return load("DejaVuSans-BoldOblique.ttf", size)
    if bold:
        return load("DejaVuSans-Bold.ttf", size)
    if italic:
        return load("DejaVuSans-Oblique.ttf", size)
    return load("DejaVuSans.ttf", size)


def text_w(draw, text, font):
    """Pixel width of a string under a font."""
    return draw.textlength(text, font=font)


def wrap(draw, text, font, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if text_w(draw, trial, font) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def block(draw, x, y, lines, font, fill, leading=None, align="left", width=None):
    """Draw lines of text; returns the y just below the last line."""
    lh = leading if leading is not None else int(font.size * 1.22)
    for line in lines:
        if align == "center":
            lx = x + (width - text_w(draw, line, font)) / 2 if width else x
        elif align == "right":
            lx = x + width - text_w(draw, line, font) if width else x
        else:
            lx = x
        draw.text((lx, y), line, font=font, fill=fill)
        y += lh
    return y


def hline(draw, x0, x1, y, fill=LINE, width=1):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def vline(draw, x, y0, y1, fill=LINE, width=1):
    draw.line([(x, y0), (x, y1)], fill=fill, width=width)


def chip(draw, x, y, text, font, fg, bg=None, outline=None, pad_x=7, pad_y=3):
    """A small labelled chip; returns its right edge."""
    tw = text_w(draw, text, font)
    w = int(tw + 2 * pad_x)
    h = font.size + 2 * pad_y
    if bg is not None:
        draw.rectangle([x, y, x + w, y + h], fill=bg)
    if outline is not None:
        draw.rectangle([x, y, x + w, y + h], outline=outline, width=1)
    draw.text((x + pad_x, y + pad_y - 1), text, font=font, fill=fg)
    return x + w


def badge(draw, x, y, label):
    """Right-aligned status badge (REPORTED / CLAIM / ONGOING / FORECAST)."""
    f = sans(9, bold=True)
    tw = text_w(draw, label, f)
    w = int(tw + 12)
    h = 15
    fill = RED if label in ("REPORTED", "ONGOING") else NAVY
    if label == "CLAIM":
        fill = (176, 96, 0)
    draw.rectangle([x - w, y, x, y + h], fill=fill)
    draw.text((x - w + 6, y + 2), label, font=f, fill=WHITE)
    return x - w


def sky(d, x0, y0, x1, y1, top, bottom):
    """Vertical sky gradient in bands (deterministic, no noise)."""
    steps = 24
    for i in range(steps):
        t = i / (steps - 1)
        col = tuple(int(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        ya = y0 + (y1 - y0) * i // steps
        yb = y0 + (y1 - y0) * (i + 1) // steps
        d.rectangle([x0, ya, x1, yb], fill=col)


def sun(d, cx, cy, r, col=GOLD):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    for a in range(0, 360, 45):
        import math
        x0 = cx + int((r + 3) * math.cos(math.radians(a)))
        y0 = cy + int((r + 3) * math.sin(math.radians(a)))
        x1 = cx + int((r + 9) * math.cos(math.radians(a)))
        y1 = cy + int((r + 9) * math.sin(math.radians(a)))
        d.line([(x0, y0), (x1, y1)], fill=col, width=2)


# ---------------------------------------------------------------- scenes ---
# Each painter fills the box (x0, y0, x1, y1) with one grounded scene built
# around a single focal object. Coordinates are relative to the box.

def scene_taiwan(d, x0, y0, x1, y1):
    """Taipei 101 tower behind a ballot box; a ballot drops into the slot."""
    sky(d, x0, y0, x1, y1, (176, 210, 235), (232, 240, 246))
    sun(d, x1 - 34, y0 + 26, 13)
    # Taipei 101: stacked, tapering tiers
    cx = x0 + 52
    base = y1 - 18
    for i, (w, h) in enumerate([(46, 16), (40, 14), (34, 14), (28, 13), (22, 12), (16, 11)]):
        ya = base - sum(hh for _, hh in [(46, 16), (40, 14), (34, 14), (28, 13), (22, 12), (16, 11)][: i + 1])
        d.rectangle([cx - w // 2, ya, cx + w // 2, ya + h], fill=(58, 84, 112))
        d.rectangle([cx - w // 2, ya, cx + w // 2, ya + 3], fill=(96, 128, 158))
    d.rectangle([cx - 2, base - 92, cx + 2, base - 84], fill=(58, 84, 112))
    # low city blocks
    for bx, bw, bh in [(x0 + 96, 34, 26), (x0 + 136, 26, 34), (x0 + 166, 30, 22)]:
        d.rectangle([bx, y1 - 18 - bh, bx + bw, y1 - 18], fill=(140, 158, 176))
    # ground
    d.rectangle([x0, y1 - 18, x1, y1], fill=(196, 188, 168))
    d.line([(x0, y1 - 18), (x1, y1 - 18)], fill=(150, 142, 122), width=2)
    # ballot box (focal, right side)
    bx0, by0 = x1 - 118, y1 - 96
    d.rectangle([bx0, by0, bx0 + 84, y1 - 18], fill=(250, 248, 242))
    d.rectangle([bx0, by0, bx0 + 84, y1 - 18], outline=(60, 60, 60), width=2)
    d.rectangle([bx0 + 22, by0 + 8, bx0 + 62, by0 + 14], fill=(30, 30, 30))
    d.rectangle([bx0 + 30, by0 - 26, bx0 + 54, by0 + 8], fill=(255, 255, 255), outline=(60, 60, 60), width=1)
    d.line([(bx0 + 36, by0 - 18), (bx0 + 42, by0 - 10), (bx0 + 50, by0 - 22)], fill=RED, width=3)
    d.text((bx0 + 12, by0 + 30), "VOTE", font=sans(13, bold=True), fill=RED_DK)
    d.text((bx0 + 12, by0 + 48), "62% YES", font=sans(11, bold=True), fill=NAVY)


def scene_spain(d, x0, y0, x1, y1):
    """A Spanish flag on a pole beside a ballot box; crowd dots below."""
    sky(d, x0, y0, x1, y1, (182, 212, 236), (238, 242, 246))
    sun(d, x0 + 36, y0 + 24, 12)
    # flag pole + waving flag (red-yellow-red)
    px = x0 + 118
    d.rectangle([px, y0 + 14, px + 5, y1 - 20], fill=(90, 84, 74))
    d.ellipse([px - 3, y0 + 8, px + 8, y0 + 18], fill=GOLD)
    fx0, fy0 = px + 5, y0 + 16
    d.polygon([(fx0, fy0), (fx0 + 118, fy0 + 6), (fx0 + 118, fy0 + 52), (fx0, fy0 + 46)], fill=(198, 24, 24))
    d.polygon([(fx0, fy0 + 12), (fx0 + 118, fy0 + 18), (fx0 + 118, fy0 + 40), (fx0, fy0 + 34)], fill=(246, 196, 24))
    # ground + crowd
    d.rectangle([x0, y1 - 20, x1, y1], fill=(196, 188, 168))
    for i, cx in enumerate(range(x0 + 16, x1 - 16, 18)):
        col = (NAVY if i % 3 == 0 else (RED if i % 3 == 1 else (70, 110, 70)))
        d.ellipse([cx, y1 - 34, cx + 9, y1 - 25], fill=col)
        d.rectangle([cx - 1, y1 - 25, cx + 10, y1 - 20], fill=col)
    # ballot box (focal, front left)
    bx0, by0 = x0 + 18, y1 - 92
    d.rectangle([bx0, by0, bx0 + 76, y1 - 20], fill=(250, 248, 242))
    d.rectangle([bx0, by0, bx0 + 76, y1 - 20], outline=(60, 60, 60), width=2)
    d.rectangle([bx0 + 20, by0 + 7, bx0 + 56, by0 + 12], fill=(30, 30, 30))
    d.text((bx0 + 10, by0 + 26), "38.7M", font=sans(14, bold=True), fill=RED_DK)
    d.text((bx0 + 10, by0 + 46), "VOTERS", font=sans(11, bold=True), fill=NAVY)


def scene_kunar(d, x0, y0, x1, y1):
    """A schoolhouse in the mountains with an ambulance in front."""
    sky(d, x0, y0, x1, y1, (190, 206, 224), (238, 240, 242))
    # mountains
    d.polygon([(x0, y1 - 40), (x0 + 70, y0 + 22), (x0 + 150, y1 - 40)], fill=(150, 164, 182))
    d.polygon([(x0 + 110, y1 - 40), (x0 + 210, y0 + 34), (x0 + 300, y1 - 40)], fill=(132, 148, 168))
    d.polygon([(x0 + 58, y0 + 34), (x0 + 70, y0 + 22), (x0 + 84, y0 + 36), (x0 + 70, y0 + 42)], fill=WHITE)
    # schoolhouse (focal)
    sx0, sy0 = x0 + 118, y0 + 58
    d.rectangle([sx0, sy0, sx0 + 120, y1 - 22], fill=(238, 224, 188))
    d.rectangle([sx0, sy0, sx0 + 120, y1 - 22], outline=(90, 78, 60), width=2)
    d.polygon([(sx0 - 10, sy0), (sx0 + 60, sy0 - 24), (sx0 + 130, sy0)], fill=(172, 52, 40))
    for wx in (sx0 + 14, sx0 + 52, sx0 + 90):
        d.rectangle([wx, sy0 + 16, wx + 16, sy0 + 34], fill=(90, 130, 170))
        d.line([(wx + 8, sy0 + 16), (wx + 8, sy0 + 34)], fill=WHITE, width=1)
    d.rectangle([sx0 + 50, y1 - 52, sx0 + 70, y1 - 22], fill=(110, 74, 40))
    # flag on the school
    d.rectangle([sx0 + 58, sy0 - 40, sx0 + 60, sy0 - 24], fill=(90, 84, 74))
    d.polygon([(sx0 + 60, sy0 - 40), (sx0 + 82, sy0 - 34), (sx0 + 60, sy0 - 28)], fill=RED)
    # ambulance
    ax0, ay0 = x0 + 16, y1 - 52
    d.rectangle([ax0, ay0, ax0 + 74, y1 - 22], fill=WHITE)
    d.rectangle([ax0, ay0, ax0 + 74, y1 - 22], outline=(60, 60, 60), width=2)
    d.rectangle([ax0 + 26, ay0 + 8, ax0 + 48, ay0 + 22], fill=RED)
    d.rectangle([ax0 + 33, ay0 + 2, ax0 + 41, ay0 + 28], fill=RED)
    d.ellipse([ax0 + 10, y1 - 26, ax0 + 22, y1 - 14], fill=BLACK)
    d.ellipse([ax0 + 54, y1 - 26, ax0 + 66, y1 - 14], fill=BLACK)
    # backpacks left on the ground
    for i, (bx, col) in enumerate([(x0 + 252, RED), (x0 + 272, NAVY2), (x0 + 292, (70, 110, 70))]):
        d.rounded_rectangle([bx, y1 - 34, bx + 18, y1 - 20], radius=4, fill=col)
        d.arc([bx + 3, y1 - 38, bx + 15, y1 - 28], 180, 360, fill=col, width=2)
    d.rectangle([x0, y1 - 22, x1, y1], fill=(188, 178, 152))


def scene_hormuz(d, x0, y0, x1, y1):
    sky(d, x0, y0, x1, y1, (150, 190, 220), (210, 228, 238))
    d.rectangle([x0, y0 + 34, x1, y1], fill=(52, 96, 138))
    d.rectangle([x0, y0 + 40, x1, y0 + 44], fill=(120, 170, 205))
    # tanker (focal)
    d.rectangle([x0 + 22, y0 + 26, x0 + 150, y0 + 46], fill=(40, 44, 52))
    d.rectangle([x0 + 30, y0 + 14, x0 + 62, y0 + 26], fill=(200, 60, 40))
    d.rectangle([x0 + 66, y0 + 18, x0 + 98, y0 + 26], fill=(220, 180, 60))
    d.rectangle([x0 + 102, y0 + 16, x0 + 134, y0 + 26], fill=(230, 230, 230))
    d.rectangle([x0 + 140, y0 + 10, x0 + 150, y0 + 26], fill=(240, 240, 240))
    # mine + blast
    mx, my = x0 + 168, y0 + 38
    d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=BLACK)
    for a in range(0, 360, 45):
        import math
        d.line([(mx + int(7 * math.cos(math.radians(a))), my + int(7 * math.sin(math.radians(a)))),
                (mx + int(12 * math.cos(math.radians(a))), my + int(12 * math.sin(math.radians(a))))], fill=BLACK, width=2)
    d.polygon([(x0 + 176, y0 + 8), (x0 + 184, y0 + 20), (x0 + 192, y0 + 8), (x0 + 186, y0 + 22), (x0 + 196, y0 + 26), (x0 + 182, y0 + 30), (x0 + 186, y0 + 42), (x0 + 178, y0 + 30), (x0 + 166, y0 + 34), (x0 + 174, y0 + 22), (x0 + 164, y0 + 16), (x0 + 176, y0 + 18)], fill=(246, 196, 24))


def scene_riyadh(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(16, 26, 48))
    for sx, sy in [(x0 + 20, y0 + 10), (x0 + 60, y0 + 18), (x0 + 110, y0 + 8), (x0 + 150, y0 + 16), (x0 + 180, y0 + 10)]:
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)
    # Kingdom Centre tower (focal)
    tx0 = x0 + 118
    d.rectangle([tx0, y0 + 12, tx0 + 34, y1 - 10], fill=(120, 140, 168))
    d.polygon([(tx0, y0 + 12), (tx0 + 17, y0 + 30), (tx0 + 34, y0 + 12)], fill=(16, 26, 48))
    for wy in range(y0 + 34, y1 - 12, 8):
        d.rectangle([tx0 + 5, wy, tx0 + 12, wy + 4], fill=(246, 220, 120))
        d.rectangle([tx0 + 22, wy, tx0 + 29, wy + 4], fill=(246, 220, 120))
    # city blocks
    for bx, bw, bh in [(x0 + 8, 26, 18), (x0 + 40, 30, 26), (x0 + 76, 26, 14), (x0 + 158, 26, 22)]:
        d.rectangle([bx, y1 - 10 - bh, bx + bw, y1 - 10], fill=(48, 62, 88))
    # interceptor streaks
    d.line([(x0 + 30, y0 + 52), (x0 + 66, y0 + 18)], fill=(255, 220, 120), width=3)
    d.line([(x0 + 66, y0 + 18), (x0 + 74, y0 + 12)], fill=WHITE, width=2)
    d.line([(x0 + 170, y0 + 56), (x0 + 148, y0 + 26)], fill=(255, 220, 120), width=3)
    d.ellipse([x0 + 70, y0 + 10, x0 + 78, y0 + 18], fill=(255, 240, 160))


def scene_kyiv(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(24, 34, 54))
    for sx, sy in [(x0 + 16, y0 + 8), (x0 + 90, y0 + 14), (x0 + 150, y0 + 8), (x0 + 178, y0 + 20)]:
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)
    # drone (focal, top right)
    dx, dy = x0 + 148, y0 + 16
    d.rectangle([dx - 12, dy - 3, dx + 12, dy + 3], fill=(200, 200, 200))
    d.ellipse([dx - 22, dy - 8, dx - 10, dy - 2], fill=(160, 160, 160))
    d.ellipse([dx + 10, dy - 8, dx + 22, dy - 2], fill=(160, 160, 160))
    d.ellipse([dx - 3, dy + 2, dx + 3, dy + 8], fill=(220, 220, 220))
    # defence streaks
    d.line([(x0 + 24, y0 + 58), (x0 + 52, y0 + 24)], fill=(255, 220, 120), width=2)
    d.line([(x0 + 84, y0 + 58), (x0 + 108, y0 + 30)], fill=(255, 220, 120), width=2)
    # damaged building
    bx0 = x0 + 18
    d.polygon([(bx0, y1 - 8), (bx0, y0 + 34), (bx0 + 20, y0 + 28), (bx0 + 34, y0 + 38), (bx0 + 52, y0 + 30), (bx0 + 70, y0 + 36), (bx0 + 70, y1 - 8)], fill=(70, 78, 92))
    for wy in range(y0 + 42, y1 - 12, 9):
        d.rectangle([bx0 + 8, wy, bx0 + 16, wy + 5], fill=(246, 220, 120))
        d.rectangle([bx0 + 46, wy, bx0 + 54, wy + 5], fill=(246, 220, 120))
    # small fire glow
    d.polygon([(bx0 + 26, y0 + 36), (bx0 + 32, y0 + 24), (bx0 + 38, y0 + 36)], fill=(246, 140, 40))
    d.rectangle([x0, y1 - 8, x1, y1], fill=(40, 42, 48))


def scene_myanmar(d, x0, y0, x1, y1):
    sky(d, x0, y0, x1, y1, (196, 214, 228), (240, 236, 224))
    # smoke plume
    for cx, cy, r in [(x0 + 160, y0 + 12, 12), (x0 + 172, y0 + 20, 15), (x0 + 156, y0 + 26, 10)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(150, 150, 148))
    # wedding arch (focal)
    ax0 = x0 + 52
    d.rectangle([ax0, y0 + 22, ax0 + 8, y1 - 12], fill=(240, 238, 230))
    d.rectangle([ax0 + 80, y0 + 22, ax0 + 88, y1 - 12], fill=(240, 238, 230))
    d.arc([ax0, y0 + 8, ax0 + 88, y0 + 44], 180, 360, fill=(240, 238, 230), width=8)
    for fx, fy in [(ax0 + 10, y0 + 16), (ax0 + 44, y0 + 8), (ax0 + 78, y0 + 16)]:
        d.ellipse([fx - 5, fy - 5, fx + 5, fy + 5], fill=(214, 120, 140))
        d.ellipse([fx - 2, fy - 2, fx + 2, fy + 2], fill=(246, 220, 120))
    # fallen chairs
    for cx in (x0 + 18, x0 + 34):
        d.rectangle([cx, y1 - 22, cx + 14, y1 - 18], fill=(120, 90, 60))
        d.rectangle([cx + 3, y1 - 30, cx + 5, y1 - 22], fill=(120, 90, 60))
    d.rectangle([x0, y1 - 12, x1, y1], fill=(196, 182, 150))


def scene_la(d, x0, y0, x1, y1):
    sky(d, x0, y0, x1, y1, (170, 205, 232), (236, 240, 244))
    sun(d, x1 - 26, y0 + 16, 11)
    # shaking building (focal, tilted)
    bx0, by0 = x0 + 58, y0 + 14
    d.polygon([(bx0, by0 + 30), (bx0 + 66, by0), (bx0 + 72, by0 + 34), (bx0 + 6, by0 + 40)], fill=(150, 162, 178))
    for wy in range(by0 + 8, by0 + 34, 8):
        d.rectangle([bx0 + 12, wy, bx0 + 24, wy + 4], fill=(246, 220, 120))
        d.rectangle([bx0 + 40, wy - 2, bx0 + 52, wy + 2], fill=(246, 220, 120))
    # crack lines in the ground
    d.line([(x0 + 20, y1 - 16), (x0 + 60, y1 - 22), (x0 + 96, y1 - 14)], fill=(90, 80, 66), width=2)
    d.line([(x0 + 120, y1 - 14), (x0 + 160, y1 - 20), (x0 + 188, y1 - 15)], fill=(90, 80, 66), width=2)
    # seismograph zigzag
    pts = [(x0 + 8, y0 + 52)]
    for i, dy in enumerate([0, -10, 8, -14, 10, -6, 4, -2, 0]):
        pts.append((x0 + 8 + (i + 1) * 20, y0 + 52 + dy))
    d.line(pts, fill=RED, width=2)
    d.rectangle([x0, y1 - 12, x1, y1], fill=(190, 182, 160))


def scene_gaza(d, x0, y0, x1, y1):
    sky(d, x0, y0, x1, y1, (200, 214, 228), (240, 238, 230))
    # clinic (focal)
    cx0, cy0 = x0 + 56, y0 + 16
    d.rectangle([cx0, cy0, cx0 + 84, y1 - 16], fill=(244, 242, 236))
    d.rectangle([cx0, cy0, cx0 + 84, y1 - 16], outline=(90, 88, 80), width=2)
    d.rectangle([cx0 + 30, cy0 + 6, cx0 + 54, cy0 + 20], fill=WHITE, outline=RED, width=1)
    d.rectangle([cx0 + 38, cy0 + 8, cx0 + 46, cy0 + 18], fill=RED)
    d.rectangle([cx0 + 34, cy0 + 11, cx0 + 50, cy0 + 15], fill=RED)
    for wx in (cx0 + 10, cx0 + 64):
        d.rectangle([wx, cy0 + 26, wx + 10, cy0 + 38], fill=(90, 130, 170))
    d.rectangle([cx0 + 34, y1 - 34, cx0 + 50, y1 - 16], fill=(110, 90, 70))
    # funeral procession silhouettes
    for i, fx in enumerate(range(x0 + 12, x0 + 52, 12)):
        d.ellipse([fx, y1 - 30, fx + 7, y1 - 23], fill=(40, 40, 44))
        d.rectangle([fx - 1, y1 - 23, fx + 8, y1 - 14], fill=(40, 40, 44))
    for i, fx in enumerate(range(x0 + 148, x1 - 8, 12)):
        d.ellipse([fx, y1 - 30, fx + 7, y1 - 23], fill=(40, 40, 44))
        d.rectangle([fx - 1, y1 - 23, fx + 8, y1 - 14], fill=(40, 40, 44))
    d.rectangle([x0, y1 - 14, x1, y1], fill=(196, 186, 162))


def scene_davis(d, x0, y0, x1, y1):
    sky(d, x0, y0, x1, y1, (150, 190, 225), (215, 230, 240))
    # court
    d.rectangle([x0, y0 + 34, x1, y1], fill=(70, 140, 90))
    d.rectangle([x0, y0 + 34, x1, y0 + 40], fill=(120, 170, 130))
    d.line([(x0 + 95, y0 + 40), (x0 + 95, y1)], fill=WHITE, width=2)
    # net
    d.line([(x0, y0 + 46), (x1, y0 + 46)], fill=WHITE, width=2)
    # trophy (focal)
    tx, ty = x0 + 88, y0 + 8
    d.polygon([(tx, ty), (tx + 16, ty), (tx + 14, ty + 12), (tx + 2, ty + 12)], fill=GOLD)
    d.arc([tx - 6, ty + 2, tx + 4, ty + 12], 90, 270, fill=GOLD, width=3)
    d.arc([tx + 12, ty + 2, tx + 22, ty + 12], 270, 90, fill=GOLD, width=3)
    d.rectangle([tx + 5, ty + 12, tx + 11, ty + 18], fill=GOLD)
    d.rectangle([tx + 2, ty + 18, tx + 14, ty + 21], fill=GOLD)
    # flags: Italy left, Spain right
    for fx, cols in [(x0 + 18, [(0, 140, 70), WHITE, (200, 40, 40)]), (x0 + 158, [(198, 24, 24), (246, 196, 24), (198, 24, 24)])]:
        d.rectangle([fx, y0 + 6, fx + 2, y0 + 30], fill=(90, 84, 74))
        d.rectangle([fx + 2, y0 + 6, fx + 10, y0 + 18], fill=cols[0])
        d.rectangle([fx + 10, y0 + 6, fx + 18, y0 + 18], fill=cols[1])
        d.rectangle([fx + 18, y0 + 6, fx + 26, y0 + 18], fill=cols[2])


def scene_india(d, x0, y0, x1, y1):
    sky(d, x0, y0, x1, y1, (196, 214, 232), (240, 238, 228))
    # parliament (focal): sandstone colonnade
    px0, py0 = x0 + 22, y0 + 20
    d.rectangle([px0, py0, px0 + 108, y1 - 14], fill=(214, 186, 140))
    d.rectangle([px0, py0, px0 + 108, py0 + 6], fill=(180, 148, 100))
    for cx in range(px0 + 8, px0 + 104, 16):
        d.rectangle([cx, py0 + 8, cx + 6, y1 - 14], fill=(236, 214, 170))
    d.rectangle([px0 + 44, y1 - 32, px0 + 64, y1 - 14], fill=(110, 84, 56))
    # rising seats chart
    for i, h in enumerate([8, 14, 20, 28]):
        bx = x0 + 142 + i * 12
        d.rectangle([bx, y1 - 14 - h, bx + 8, y1 - 14], fill=RED if i == 3 else NAVY2)
    d.line([(x0 + 140, y1 - 16), (x0 + 140, y1 - 44)], fill=GREY, width=1)
    d.rectangle([x0, y1 - 14, x1, y1], fill=(196, 186, 158))


def scene_qatar(d, x0, y0, x1, y1):
    d.rectangle([x0, y0, x1, y1], fill=(18, 28, 52))
    # floodlight cones
    for fx in (x0 + 24, x0 + 168):
        d.polygon([(fx, y0 + 6), (fx - 18, y0 + 44), (fx + 18, y0 + 44)], fill=(60, 72, 100))
        d.rectangle([fx - 1, y0 + 6, fx + 1, y0 + 12], fill=(220, 220, 220))
    # track
    d.rectangle([x0, y0 + 44, x1, y1], fill=(52, 56, 62))
    d.line([(x0, y0 + 44), (x1, y0 + 44)], fill=WHITE, width=2)
    # F1 car (focal, side profile)
    cx0, cy0 = x0 + 52, y0 + 30
    d.polygon([(cx0, cy0 + 8), (cx0 + 24, cy0), (cx0 + 78, cy0 + 2), (cx0 + 88, cy0 + 8), (cx0 + 84, cy0 + 12), (cx0, cy0 + 12)], fill=(200, 30, 30))
    d.polygon([(cx0 + 30, cy0), (cx0 + 52, cy0 - 8), (cx0 + 62, cy0)], fill=(160, 20, 20))
    d.rectangle([cx0 - 6, cy0 - 2, cx0 + 2, cy0 + 10], fill=(40, 40, 44))
    d.ellipse([cx0 + 12, cy0 + 8, cx0 + 28, cy0 + 22], fill=BLACK)
    d.ellipse([cx0 + 62, cy0 + 8, cx0 + 78, cy0 + 22], fill=BLACK)
    d.ellipse([cx0 + 17, cy0 + 12, cx0 + 23, cy0 + 18], fill=(120, 120, 120))
    d.ellipse([cx0 + 67, cy0 + 12, cx0 + 73, cy0 + 18], fill=(120, 120, 120))
    # checkered flag
    fx0, fy0 = x0 + 150, y0 + 8
    d.rectangle([fx0, fy0, fx0 + 2, fy0 + 22], fill=(200, 200, 200))
    for r in range(2):
        for c in range(4):
            d.rectangle([fx0 + 2 + c * 6, fy0 + r * 6, fx0 + 8 + c * 6, fy0 + 6 + r * 6], fill=BLACK if (r + c) % 2 == 0 else WHITE)


def scene_jerusalem(d, x0, y0, x1, y1):
    sky(d, x0, y0, x1, y1, (190, 208, 228), (240, 238, 230))
    # Knesset (focal)
    kx0, ky0 = x0 + 40, y0 + 18
    d.rectangle([kx0, ky0, kx0 + 110, y1 - 14], fill=(216, 202, 168))
    d.rectangle([kx0, ky0, kx0 + 110, ky0 + 6], fill=(180, 162, 122))
    for cx in range(kx0 + 10, kx0 + 106, 18):
        d.rectangle([cx, ky0 + 8, cx + 7, y1 - 14], fill=(238, 226, 192))
    d.rectangle([kx0 + 46, y1 - 30, kx0 + 64, y1 - 14], fill=(110, 90, 60))
    # handshake figures
    for fx, col in [(x0 + 12, NAVY), (x0 + 168, (70, 110, 70))]:
        d.ellipse([fx, y0 + 34, fx + 8, y0 + 42], fill=col)
        d.rectangle([fx - 1, y0 + 42, fx + 9, y1 - 14], fill=col)
    d.line([(x0 + 20, y0 + 48), (x0 + 168, y0 + 48)], fill=GREY, width=1)
    d.rectangle([x0, y1 - 14, x1, y1], fill=(196, 186, 158))


# ------------------------------------------------------------------- map ---
# Stylised dotted world: land as (row, col_start, col_end) ranges on a
# 48 x 17 grid. Row 0 is the far north, row 16 the far south.
LAND = [
    (0, 8, 12), (0, 36, 44),
    (1, 4, 16), (1, 32, 46),
    (2, 5, 15), (2, 20, 22), (2, 28, 46),
    (3, 5, 15), (3, 24, 28), (3, 30, 46),
    (4, 6, 14), (4, 24, 28), (4, 30, 44),
    (5, 6, 14), (5, 24, 29), (5, 30, 36), (5, 38, 44),
    (6, 8, 13), (6, 24, 31), (6, 33, 40), (6, 42, 44),
    (7, 10, 12), (7, 24, 31), (7, 37, 39), (7, 41, 43),
    (8, 12, 15), (8, 25, 30), (8, 40, 44),
    (9, 12, 16), (9, 25, 30), (9, 41, 45),
    (10, 13, 16), (10, 25, 29), (10, 41, 45),
    (11, 13, 16), (11, 25, 29), (11, 41, 45),
    (12, 13, 15), (12, 26, 29), (12, 42, 44),
    (13, 13, 15), (13, 26, 28), (13, 42, 44),
    (14, 13, 14), (14, 26, 28), (14, 45, 46),
    (15, 13, 14),
    (16, 13, 13),
]
GRID_COLS, GRID_ROWS = 48, 17

# (lon, lat) of the 13 pictured stories, in picture order.
PLACES = [
    (121.5, 25.0),    # 1 Taipei
    (-3.7, 40.4),     # 2 Madrid
    (71.0, 34.8),     # 3 Kunar
    (56.5, 26.5),     # 4 Hormuz
    (46.7, 24.7),     # 5 Riyadh
    (30.5, 50.4),     # 6 Kyiv
    (97.0, 19.7),     # 7 Moe Bye, Myanmar
    (-118.4, 34.0),   # 8 Los Angeles
    (34.5, 31.5),     # 9 Gaza
    (11.3, 44.5),     # 10 Bologna
    (77.2, 28.6),     # 11 New Delhi
    (51.5, 25.4),     # 12 Lusail
    (35.2, 31.8),     # 13 Jerusalem
]


def draw_map(d, x0, y0, x1, y1):
    """Dark-navy dotted world with red dots for the 13 pictured stories."""
    d.rectangle([x0, y0, x1, y1], fill=NAVY)
    d.text((x0 + 8, y0 + 6), "WHERE IT HAPPENED — 13 PLACES",
           font=sans(9, bold=True), fill=WHITE)
    mx0, my0 = x0 + 6, y0 + 22
    mw, mh = x1 - x0 - 12, y1 - y0 - 28
    step_x = mw / GRID_COLS
    step_y = mh / GRID_ROWS
    for row, c0, c1 in LAND:
        for c in range(c0, c1 + 1):
            cx = mx0 + (c + 0.5) * step_x
            cy = my0 + (row + 0.5) * step_y
            d.ellipse([cx - 1.4, cy - 1.4, cx + 1.4, cy + 1.4], fill=(120, 140, 175))
    for i, (lon, lat) in enumerate(PLACES):
        px = mx0 + (lon + 180) / 360 * mw
        py = my0 + (90 - lat) / 180 * mh
        if i < 3:
            d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED)
            d.ellipse([px - 7, py - 7, px + 7, py + 7], outline=WHITE, width=1)
            t = str(i + 1)
            d.text((px - text_w(d, t, sans(8, bold=True)) / 2, py - 5),
                   t, font=sans(8, bold=True), fill=WHITE)
        else:
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(246, 90, 60))
            d.ellipse([px - 3, py - 3, px + 3, py + 3], outline=WHITE, width=1)


def pin_number(d, x, y, n):
    """Small navy circle with a white number, top-left of a picture."""
    d.ellipse([x, y, x + 17, y + 17], fill=NAVY)
    d.ellipse([x, y, x + 17, y + 17], outline=WHITE, width=1)
    t = str(n)
    d.text((x + 8.5 - text_w(d, t, sans(10, bold=True)) / 2, y + 3),
           t, font=sans(10, bold=True), fill=WHITE)


def place_chip(d, x, y, label):
    """Black place label sitting on a picture's bottom-left corner."""
    f = sans(9, bold=True)
    tw = text_w(d, label, f)
    d.rectangle([x, y, x + tw + 12, y + 15], fill=BLACK)
    d.text((x + 6, y + 2), label, font=f, fill=WHITE)


# ------------------------------------------------------------------ data ---
HEROES = [
    dict(num=1, scene=scene_taiwan, place="TAIPEI · TAIWAN",
         head="Taiwan votes nuclear back; KMT takes 11 of 22",
         deck="Referendum passes 62%: 7,434,677 yes to 4,557,768 no. Chiang Wan-an "
              "re-elected Taipei mayor with 53.72%. Final count confirmed overnight.",
         why="Why it matters: ends the “nuclear-free homeland” policy — and a DPP rout "
             "in its own backyard.",
         src="Taiwan CEC · Taipei Times", badge="REPORTED"),
    dict(num=2, scene=scene_spain, place="MADRID · SPAIN",
         head="Spain votes today; the right is tipped to win",
         deck="38.7 million voters choose 350 seats; 176 for a majority. Final polls: "
              "PP ~31.5%, PSOE ~29%, Vox ~18%. Polls 09:00–20:00 CET.",
         why="Why it matters: a PP–Vox win puts the far right in government for the "
             "first time since Franco.",
         src="El País · Reuters", badge="ONGOING"),
    dict(num=3, scene=scene_kunar, place="ASADABAD · KUNAR",
         head="Blast at school kills 10, hurts 110",
         deck="A mining-explosives depot blew up beside a primary and middle school on "
              "Saturday morning. Most of the victims are children; 15 are still in hospital.",
         why="Why it matters: the deadliest school blast in Afghanistan this year — "
             "blamed on negligence.",
         src="AP · BBC", badge="REPORTED"),
]

MEDIUMS = [
    dict(num=4, scene=scene_hormuz, place="HORMUZ", badge="CLAIM",
         head="Iran claims two more tankers hit mines",
         deck="IRGC says two tankers exploded off Khasab. No proof; US calls it a fake.",
         src="IRGC · Reuters"),
    dict(num=5, scene=scene_riyadh, place="RIYADH", badge="REPORTED",
         head="Saudi stops Houthi missiles at Riyadh",
         deck="Air defences stop missiles aimed at Riyadh; Houthis claim airport hits.",
         src="Reuters · Al Jazeera"),
    dict(num=6, scene=scene_kyiv, place="KYIV", badge="REPORTED",
         head="Russian drones kill 10+ across Ukraine",
         deck="162 launched overnight, 141 downed; a woman killed in Kyiv.",
         src="AP · Ukraine AF"),
    dict(num=7, scene=scene_myanmar, place="MOE BYE", badge="REPORTED",
         head="Airstrikes kill 21 at a wedding",
         deck="21 killed incl. 5 children, 40+ hurt; ~60 dead in three days of strikes.",
         src="AFP · BBC"),
    dict(num=8, scene=scene_la, place="LOS ANGELES", badge="REPORTED",
         head="M5.0 quake rattles Los Angeles",
         deck="09:30 PT off Manhattan Beach; 40+ aftershocks; no major damage.",
         src="USGS · CNN"),
    dict(num=9, scene=scene_gaza, place="GAZA CITY", badge="REPORTED",
         head="Funerals for two slain MSF watchmen",
         deck="MSF toll now 17; Israel claims, without evidence, they were Hamas.",
         src="MSF · AP"),
    dict(num=10, scene=scene_davis, place="BOLOGNA", badge="FORECAST",
         head="Davis Cup final: Italy v Spain today",
         deck="15:00 CET, Bologna. Spain beat Britain 2–0; Italy chase 4th title.",
         src="ATP · daviscup.com"),
    dict(num=11, scene=scene_india, place="NEW DELHI", badge="REPORTED",
         head="DMK backs delimitation bill",
         deck="50% more Lok Sabha seats, 307 new; freeze till 2051; taken up Mon.",
         src="PTI · NDTV"),
    dict(num=12, scene=scene_qatar, place="LUSAIL", badge="REPORTED",
         head="Russell takes Qatar pole",
         deck="1:21.695, +0.128 on Antonelli; Mercedes 1–2; race tonight 19:00.",
         src="Reuters"),
    dict(num=13, scene=scene_jerusalem, place="JERUSALEM", badge="REPORTED",
         head="Netanyahu offers rival first turn as PM",
         deck="Unity talks: Eisenkot would serve first in a rotation deal.",
         src="Reuters · BBC"),
]

RAIL = [
    ("38.7M", "SPAIN VOTERS TODAY"),
    ("7,434,677", "TAIWAN YES VOTES · 62%"),
    ("1,246", "DRONES RUSSIA CLAIMS DOWNED"),
    ("10 / 110", "KUNAR KILLED / HURT"),
    ("21", "KILLED AT MYANMAR WEDDING"),
    ("5.0", "LA QUAKE MAGNITUDE"),
]

REGIONS = [
    ("EUROPE", 12), ("MIDDLE EAST", 7), ("S. ASIA", 3), ("E. ASIA", 2),
    ("SE ASIA", 1), ("N. AMERICA", 2), ("LATIN AMERICA", 4), ("AFRICA", 1),
    ("OCEANIA", 2), ("WORLD", 2),
]

UTC_STRIP = ("SAT 05:30 UTC Kunar blast  ·  SAT 16:20 Taiwan count final  ·  "
             "SAT 17:30 LA quake  ·  SUN 08:00 Spain polls open  ·  "
             "SUN 14:00 Davis Cup final  ·  SUN 16:00 Qatar GP")

ALSO = [
    "Chess: Gukesh–Sindarov Game 4 drawn; match level 2–2",
    "Victoria: Coalition wins; Jess Wilson, 36, premier-elect",
    "NZ: coalition one seat short; Luxon courts Opportunity",
    "Costa Rica bars UN rapporteur Albanese; held 2 nights",
    "Peru: El Niño floods swamp cities; 8 die in Mi-17 crash",
    "UK net migration 77,000 — lowest since 1997 (Thu)",
    "France: far-right vigilantes inflame unrest, officials say",
    "Canary boat toll rises to 14; record 2,100 arrivals in a day",
    "Switzerland votes today on VAT rise to fund 13th pension",
    "Karachi collapse toll rises to 11; 8 still missing",
    "Macy's 100th parade steps off after first postponement",
    "UK pensions dept confirms deliberate cyber attack",
    "OPEC+ meets today on 2027 supply",
    "Brentford stun Man Utd 4–0; first win there since 1937",
    "Japan plans ¥56.3tn defence spend over five years (Fri)",
    "Falklands: tribunal rejects bid to halt Sea Lion oil",
    "Brazil: men lured by pay duped into fighting for Russia",
    "AI maths 'bombshell': rumours AI cracked old cryptography",
    "Nizhyn rescue ends; 7 dead, one survivor pulled alive",
    "Saudi strikes hit Sanaa; Houthis say 15 hurt",
    "Kenya convicts cult leader over 123 starved followers",
    "Le Pen launches presidential bid in Orléans",
    "Hamas: Israel tried to kill al-Hayya's son; he survived",
]

DATE_CHECK = (
    "Every story here happened, or was first reported, on Sunday, 29 November 2026. "
    "Taiwan voted Sat 28; its final count was confirmed overnight. Left out: Hormuz "
    "tanker blasts (Thu 26 Nov) — today's story is the new Saturday mine claim; "
    "Zelensky's warning (Thu 26 Nov); NZ count, Japan defence plan, US Air Force cloud "
    "breach (Fri 27 Nov); Sudan strikes, 19 killed (Tue 24 Nov); ICJ Myanmar ruling "
    "(19 Nov). Russia's 1,246 is its own CLAIM; Ukraine counts 162 drones launched "
    "Fri night, 141 downed."
)

FOOTER = ("Sources: Reuters · AP · BBC · AFP · Al Jazeera · The Guardian · El País · "
          "The Hindu · NYT · USGS · UKMTO · Taiwan CEC · MSF · FIDE · ATP — Scenes are "
          "drawn illustrations, not photographs.")


# ----------------------------------------------------------------- build ---
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 14  # side margin

    # --- top bar ------------------------------------------------------
    d.rectangle([0, 0, W, 24], fill=NAVY)
    f_top = sans(10, bold=True)
    d.text((M, 7), "THE WORLD IN ONE DAY", font=f_top, fill=WHITE)
    mid = "36 STORIES · 10 REGIONS · ALL FROM THIS ONE DAY"
    d.text(((W - text_w(d, mid, f_top)) / 2, 7), mid, font=f_top, fill=(200, 210, 225))
    right = "WIRES TO 09:00 WIB"
    d.text((W - M - text_w(d, right, f_top), 7), right, font=f_top, fill=WHITE)

    # --- masthead + deck ----------------------------------------------
    f_mast = serif(48, bold=True)
    title = "Sunday 29 November 2026"
    d.text(((W - text_w(d, title, f_mast)) / 2, 28), title, font=f_mast, fill=INK)
    hline(d, M, W - M, 88, fill=RED, width=2)
    f_deck = serif(17, italic=True)
    deck = "Taiwan votes nuclear back · Spain votes today · School blast kills 10 children"
    d.text(((W - text_w(d, deck, f_deck)) / 2, 94), deck, font=f_deck, fill=RED_DK)

    # --- region chips ---------------------------------------------------
    f_chip = sans(10, bold=True)
    widths = [text_w(d, f"{n} {c}", f_chip) + 16 for n, c in REGIONS]
    total = sum(widths) + 6 * (len(REGIONS) - 1)
    x = (W - total) / 2
    for (name, count), w in zip(REGIONS, widths):
        d.rectangle([x, 114, x + w, 134], outline=NAVY, width=1)
        d.text((x + 8, 119), f"{name} {count}", font=f_chip, fill=NAVY)
        x += w + 6

    # --- UTC strip ------------------------------------------------------
    d.rectangle([M, 138, W - M, 156], fill=PAPER2)
    f_utc = sans(10)
    d.text(((W - text_w(d, UTC_STRIP, f_utc)) / 2, 142), UTC_STRIP, font=f_utc, fill=INK)

    # --- heroes ---------------------------------------------------------
    hx = [M, 350, 686]
    for i, hero in enumerate(HEROES):
        x0 = hx[i]
        x1 = x0 + 322
        hero["scene"](d, x0, 160, x1, 292)
        pin_number(d, x0 + 6, 166, hero["num"])
        d.rectangle([x0, 160, x1, 292], outline=(120, 112, 96), width=1)
        y = 296
        d.text((x0, y), hero["place"], font=sans(12, bold=True), fill=RED_DK)
        y = 310
        y = block(d, x0, y, wrap(d, hero["head"], serif(21, bold=True), 322),
                  serif(21, bold=True), INK, leading=23)
        y += 2
        y = block(d, x0, y, wrap(d, hero["deck"], sans(12), 322),
                  sans(12), (60, 58, 52), leading=14)
        y += 2
        block(d, x0, y, wrap(d, hero["why"], sans(11, italic=True), 322),
              sans(11, italic=True), GREY, leading=13)
        d.text((x0, 436), hero["src"], font=sans(9), fill=GREY)
        badge(d, x1, 436, hero["badge"])

    # --- numbers rail ---------------------------------------------------
    hline(d, M, W - M, 456, fill=RED, width=2)
    cell_w = (W - 2 * M) / 6
    for i, (num, label) in enumerate(RAIL):
        cx = M + i * cell_w
        f_num = serif(26, bold=True)
        d.text((cx + (cell_w - text_w(d, num, f_num)) / 2, 462), num, font=f_num, fill=RED)
        f_lab = sans(9, bold=True)
        for j, ln in enumerate(wrap(d, label, f_lab, cell_w - 8)):
            d.text((cx + (cell_w - text_w(d, ln, f_lab)) / 2, 492 + j * 11),
                   ln, font=f_lab, fill=NAVY)
        if i:
            vline(d, cx, 462, 512, fill=LINE, width=1)
    hline(d, M, W - M, 518, fill=RED, width=2)

    # --- mediums --------------------------------------------------------
    f_sec = sans(13, bold=True)
    d.text((M, 524), "THE DAY IN TEN", font=f_sec, fill=NAVY)
    hline(d, M + text_w(d, "THE DAY IN TEN", f_sec) + 10, W - M, 531, fill=LINE, width=1)
    mx = [M, 220, 426, 632, 838]
    my = [540, 676]
    for idx, med in enumerate(MEDIUMS):
        x0 = mx[idx % 5]
        y0 = my[idx // 5]
        x1 = x0 + 191
        med["scene"](d, x0, y0, x1, y0 + 62)
        place_chip(d, x0, y0 + 47, med["place"])
        d.rectangle([x0, y0, x1, y0 + 62], outline=(120, 112, 96), width=1)
        y = y0 + 66
        y = block(d, x0, y, wrap(d, med["head"], serif(12, bold=True), 191),
                  serif(12, bold=True), INK, leading=14)
        y = block(d, x0, y, wrap(d, med["deck"], sans(10), 191),
                  sans(10), (60, 58, 52), leading=12)
        d.text((x0, y0 + 120), med["src"], font=sans(8), fill=GREY)
        badge(d, x1, y0 + 119, med["badge"])

    # --- ALSO -----------------------------------------------------------
    d.text((M, 810), "ALSO TODAY — 23 MORE STORIES", font=f_sec, fill=NAVY)
    hline(d, M + text_w(d, "ALSO TODAY — 23 MORE STORIES", f_sec) + 10, W - M, 817, fill=LINE, width=1)
    f_also = sans(10)
    cols = [ALSO[i::3] for i in range(3)]
    col_x = [M, 354, 694]
    for ci, items in enumerate(cols):
        for ri, item in enumerate(items):
            y = 828 + ri * 11
            d.rectangle([col_x[ci], y + 3, col_x[ci] + 5, y + 8], fill=RED)
            d.text((col_x[ci] + 10, y), item, font=f_also, fill=INK)

    # --- bottom: map + DATE CHECK ---------------------------------------
    draw_map(d, M, 922, 330, 1010)
    d.rectangle([344, 922, W - M, 1010], outline=RED, width=2)
    d.text((354, 928), "DATE CHECK — READ THIS FIRST", font=sans(11, bold=True), fill=RED_DK)
    block(d, 354, 944, wrap(d, DATE_CHECK, sans(10), 646),
          sans(10), INK, leading=12)

    # --- footer -----------------------------------------------------------
    f_foot = sans(8)
    d.text(((W - text_w(d, FOOTER, f_foot)) / 2, 1014), FOOTER, font=f_foot, fill=GREY)
    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    img = build()
    img.save(out, format="PNG", optimize=True)
    size = os.path.getsize(out)
    print(f"wrote {out}: {size} bytes, {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
