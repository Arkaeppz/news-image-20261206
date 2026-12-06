#!/usr/bin/env python3
"""Draw entry.png for the news-image-20261206 bounty: one drawn front
page that sums up Sunday 6 December 2026's world news.

Run:  python3 draw.py        (needs Pillow)
Writes entry.png (1024x1024, under 1 MiB) next to this file and prints
the counts the masthead states, computed from the same story data, so
the masthead can never disagree with the lists.

Design (v1, from the ni05 top-10 dissection + the ni05 v4 lesson):
navy masthead naming the day, a one-line real-UTC timeline directly
under it, a six-figure BY THE NUMBERS ribbon whose superscript links
run 1-6 in story order, a hero triptych with tall drawn scenes,
3-line briefs and a boxed WHY IT MATTERS on the heroes only, a 3x3
grid of cards each with a REGION · TOPIC kicker, a serif sentence-
case headline, a 2-line brief and 2-3 named sources, a numbered ALSO
list with a named source on every item, a saturated pin map, a
date-check box with named, day-tagged exclusions, and a region tally
in the footer. Cards are ordered by consequence and the layout says
so. Scene bands stay at field scale (heroes ~110px, cards ~55px):
ni05 v4 cut card bands to 34px and the real grade fell, so text
density is never funded by shrinking scenes. Every headline, brief
and timeline entry is measured in the fonts actually loaded here
(DejaVu Sans / Serif; the timeline in DejaVu Sans Bold) and the
script fails loudly if anything overflows its box.
"""

import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stories

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
NAVY = (10, 30, 60)
NAVY2 = (18, 58, 107)
INK = (20, 24, 31)
MUTED = (90, 98, 110)
PAPER = (255, 255, 255)
CARD_LINE = (205, 212, 220)
GOLD = (233, 163, 25)
RED = (211, 38, 61)
TEAL = (14, 124, 123)
SKY = (46, 111, 183)
FIRE = (228, 87, 46)
GREEN = (46, 125, 50)
PURPLE = (106, 76, 147)
AMBER_BG = (255, 243, 205)
LIGHT_BLUE = (219, 233, 247)
LIGHT_GREY = (240, 243, 246)
CORAL = (255, 158, 128)
WHY_BG = (253, 241, 236)
MAP_BG = (206, 226, 242)
LAND = (186, 158, 84)
LAND_LINE = (146, 124, 74)

BADGE_FILL = {
    "CONFIRMED": (27, 122, 61),
    "OFFICIAL": (20, 85, 160),
    "REPORTED": (154, 106, 0),
    "CLAIM": (179, 38, 30),
    "SCHEDULED": (51, 51, 51),
}

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SANS = str(Path(FONT_DIR) / "DejaVuSans.ttf")
SANSB = str(Path(FONT_DIR) / "DejaVuSans-Bold.ttf")
SERIF = str(Path(FONT_DIR) / "DejaVuSerif.ttf")
SERIFB = str(Path(FONT_DIR) / "DejaVuSerif-Bold.ttf")

_font_cache = {}


def font(size, bold=False, serif=False):
    key = (size, bold, serif)
    if key not in _font_cache:
        if serif:
            path = SERIFB if bold else SERIF
        else:
            path = SANSB if bold else SANS
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if text_w(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, max_w, max_lines):
    """Wrap text; raise if it needs more than max_lines lines."""
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) > max_lines:
        raise ValueError(
            f"text needs {len(lines)} lines (max {max_lines}): {text!r}")
    return lines


def draw_wrapped(draw, text, fnt, x, y, max_w, fill, max_lines=3,
                 leading=None):
    lines = fit_lines(draw, text, fnt, max_w, max_lines)
    lh = leading or int(fnt.size * 1.18)
    for i, line in enumerate(lines):
        draw.text((x, y + i * lh), line, font=fnt, fill=fill)
    return y + len(lines) * lh


def draw_badge(draw, x, y, label):
    """Status badge; returns the width it occupied."""
    fnt = font(9, bold=True)
    w = int(text_w(draw, f" {label} ", fnt)) + 8
    h = 14
    fill = BADGE_FILL[label]
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=fill)
    draw.text((x + 4, y + 2), label, font=fnt, fill=(255, 255, 255))
    return w


# ------------------------------------------------------------------- scenes
# Each painter draws a small flat pictogram scene into (x, y, w, h).
# Simple shapes, saturated colour, no text inside the scene except the
# figure chip draw_scene adds. Light scenes lead the top rows: no run
# of dark night bands across the hero row or card row 1.

def _sky(d, x, y, w, h, top, bottom):
    for i in range(h):
        t = i / max(h - 1, 1)
        r = int(top[0] + (bottom[0] - top[0]) * t)
        g = int(top[1] + (bottom[1] - top[1]) * t)
        b = int(top[2] + (bottom[2] - top[2]) * t)
        d.line([(x, y + i), (x + w, y + i)], fill=(r, g, b))


def _sun(d, cx, cy, r, fill=(255, 214, 64)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    for a in range(0, 360, 30):
        x1 = cx + int((r + 2) * math.cos(math.radians(a)))
        y1 = cy + int((r + 2) * math.sin(math.radians(a)))
        x2 = cx + int((r + 8) * math.cos(math.radians(a)))
        y2 = cy + int((r + 8) * math.sin(math.radians(a)))
        d.line([(x1, y1), (x2, y2)], fill=fill, width=2)


def _buildings(d, x, y, w, h, fill=(30, 42, 66), lit=(255, 214, 64)):
    rnd = random.Random(7)
    bx = x
    while bx < x + w - 8:
        bw = rnd.randint(14, 26)
        bh = rnd.randint(int(h * 0.35), int(h * 0.8))
        d.rectangle([bx, y + h - bh, bx + bw, y + h], fill=fill)
        for wy in range(y + h - bh + 4, y + h - 4, 8):
            for wx in range(bx + 3, bx + bw - 3, 7):
                if rnd.random() < 0.4:
                    d.rectangle([wx, wy, wx + 3, wy + 4], fill=lit)
        bx += bw + 3


def _flame(d, cx, base, s, fill=(255, 120, 30)):
    d.polygon([(cx - s, base), (cx - s * 0.55, base - s * 1.1),
               (cx, base - s * 1.7), (cx + s * 0.5, base - s * 1.0),
               (cx + s, base)], fill=fill)
    d.polygon([(cx - s * 0.45, base), (cx - s * 0.2, base - s * 0.6),
               (cx, base - s * 0.9), (cx + s * 0.25, base - s * 0.5),
               (cx + s * 0.45, base)], fill=(255, 214, 64))


def scene_tankers(d, x, y, w, h):
    # Dawn over the Strait of Hormuz: a pale sky, a calm sea band, two
    # tankers, one with a fire and a smoke column. The pale sky keeps
    # this hero band light; the fire is the only dark note.
    _sky(d, x, y, w, h, (232, 222, 196), (244, 178, 120))
    _sun(d, x + w * 0.82, y + h * 0.26, 12, fill=(255, 236, 160))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(44, 96, 128))
    for i in range(3):
        wy = y + h * (0.70 + i * 0.10)
        for wx in range(0, int(w), 30):
            d.arc([x + wx, wy - 3, x + wx + 24, wy + 5], 180, 360,
                  fill=(200, 225, 240), width=2)
    # burning tanker, left; a second tanker steaming away, right
    hx, hy = x + w * 0.22, y + h * 0.48
    d.polygon([(hx, hy), (hx + w * 0.34, hy), (hx + w * 0.30, hy + 13),
               (hx + w * 0.04, hy + 13)], fill=(40, 50, 66))
    d.rectangle([hx + w * 0.14, hy - 13, hx + w * 0.18, hy],
                fill=(200, 60, 40))
    for fx in (0.28, 0.34, 0.40):
        _flame(d, x + w * fx, hy + 1, 10)
    # smoke column, banked grey puffs rising off the fire
    for cx, cy, r in [(0.30, 0.30, 12), (0.33, 0.20, 15), (0.37, 0.11, 12)]:
        d.ellipse([x + w * cx - r, y + h * cy - r * 0.6,
                   x + w * cx + r, y + h * cy + r * 0.6],
                  fill=(120, 122, 128))
    sx, sy = x + w * 0.68, y + h * 0.50
    d.polygon([(sx, sy), (sx + w * 0.22, sy), (sx + w * 0.19, sy + 11),
               (sx + w * 0.03, sy + 11)], fill=(90, 100, 116))
    d.rectangle([sx + w * 0.09, sy - 11, sx + w * 0.12, sy],
                fill=(240, 240, 240))


def scene_mine(d, x, y, w, h):
    # Open-pit mine: terraced benches, a headframe tower, a haul truck.
    _sky(d, x, y, w, h, (244, 214, 150), (228, 178, 110))
    _sun(d, x + w * 0.88, y + h * 0.24, 10)
    slabs = [(0.15, 0.42, 0.40, 0.56, (176, 128, 84)),
             (0.10, 0.56, 0.48, 0.72, (156, 106, 66)),
             (0.05, 0.72, 0.56, 1.00, (136, 88, 52))]
    for fx0, fy0, fx1, fy1, col in slabs:
        d.rectangle([x + w * fx0, y + h * fy0, x + w * fx1, y + h * fy1],
                    fill=col)
        d.line([(x + w * fx0, y + h * fy0), (x + w * fx1, y + h * fy0)],
               fill=(110, 70, 40), width=2)
    hx = x + w * 0.68
    d.line([(hx - 10, y + h), (hx, y + h * 0.22)], fill=(70, 60, 50),
           width=3)
    d.line([(hx + 14, y + h), (hx, y + h * 0.22)], fill=(70, 60, 50),
           width=3)
    d.line([(hx - 6, y + h * 0.55), (hx + 9, y + h * 0.55)],
           fill=(70, 60, 50), width=2)
    d.ellipse([hx - 6, y + h * 0.16, hx + 6, y + h * 0.16 + 12],
              outline=(70, 60, 50), width=2)
    tx, ty = x + w * 0.72, y + h * 0.78
    d.rectangle([tx, ty, tx + w * 0.10, ty + h * 0.12], fill=(233, 163, 25))
    d.rectangle([tx + w * 0.10, ty + h * 0.03, tx + w * 0.135,
                 ty + h * 0.12], fill=(200, 60, 40))
    for wx in (tx + w * 0.015, tx + w * 0.095):
        d.ellipse([wx, ty + h * 0.10, wx + 9, ty + h * 0.10 + 9],
                  fill=(30, 32, 38))


def scene_parliament(d, x, y, w, h):
    # A parliament house in daylight: pale sky, a domed hall with
    # columns, two flags, a forecourt. Light by design — a hero band.
    _sky(d, x, y, w, h, (214, 232, 244), (240, 242, 246))
    d.rectangle([x, y + h * 0.82, x + w, y + h], fill=(190, 196, 204))
    # domed hall
    bx0, bx1 = x + w * 0.28, x + w * 0.72
    d.rectangle([bx0, y + h * 0.42, bx1, y + h * 0.82],
                fill=(235, 238, 242))
    d.pieslice([bx0 + w * 0.06, y + h * 0.14, bx1 - w * 0.06,
                y + h * 0.52], 180, 360, fill=(46, 111, 183))
    d.rectangle([bx0 + w * 0.20, y + h * 0.10, bx0 + w * 0.24,
                 y + h * 0.18], fill=(233, 163, 25))
    for i in range(5):
        cx = x + w * (0.33 + i * 0.085)
        d.rectangle([cx - 5, y + h * 0.48, cx + 5, y + h * 0.82],
                    fill=(255, 255, 255), outline=(150, 158, 168))
    d.polygon([(bx0 - w * 0.02, y + h * 0.42), (x + w * 0.5, y + h * 0.34),
               (bx1 + w * 0.02, y + h * 0.42)], fill=(200, 208, 218))
    # side wings
    d.rectangle([x + w * 0.06, y + h * 0.58, bx0 - w * 0.02, y + h * 0.82],
                fill=(220, 226, 232))
    d.rectangle([bx1 + w * 0.02, y + h * 0.58, x + w * 0.94, y + h * 0.82],
                fill=(220, 226, 232))
    # two flags on poles
    for fx, col in [(0.10, (20, 85, 160)), (0.88, (211, 38, 61))]:
        px = x + w * fx
        d.line([(px, y + h * 0.18), (px, y + h * 0.82)], fill=(60, 60, 60),
               width=2)
        d.rectangle([px, y + h * 0.18, px + w * 0.07, y + h * 0.32],
                    fill=col)


def scene_marbles(d, x, y, w, h):
    # Gambia's marble vote: candidate drums with slotted lids, voters
    # queueing, one marble caught mid-drop, a notice board behind.
    _sky(d, x, y, w, h, (250, 226, 160), (244, 196, 110))
    d.rectangle([x, y + h * 0.80, x + w, y + h], fill=(196, 144, 84))
    bx0, by0 = x + w * 0.36, y + h * 0.08
    bx1, by1 = x + w * 0.64, y + h * 0.34
    for px in (bx0 + 8, bx1 - 11):
        d.line([(px, by1), (px, y + h * 0.62)], fill=(110, 78, 40), width=3)
    d.rectangle([bx0, by0, bx1, by1], fill=(248, 249, 251),
                outline=(30, 42, 66), width=2)
    d.rectangle([bx0 + 6, by0 + 6, bx1 - 6, by0 + 15], fill=(20, 85, 160))
    for i in range(3):
        d.rectangle([bx0 + 6, by0 + 20 + i * 6, bx1 - 14, by0 + 23 + i * 6],
                    fill=(190, 198, 208))
    drum_cols = [(211, 38, 61), (20, 85, 160), (46, 125, 50),
                 (233, 163, 25), (240, 243, 246)]
    for i, col in enumerate(drum_cols):
        cx = x + w * (0.10 + i * 0.115)
        top, bot = y + h * 0.52, y + h * 0.86
        d.rectangle([cx - 13, top, cx + 13, bot], fill=(120, 128, 140))
        d.rectangle([cx - 13, top + h * 0.13, cx + 13, top + h * 0.22],
                    fill=col)
        d.ellipse([cx - 13, top - 4, cx + 13, top + 4], fill=(90, 98, 110))
        d.rectangle([cx - 5, top - 2, cx + 5, top + 2], fill=(20, 24, 31))
    mx, my = x + w * 0.10 + 2 * w * 0.115, y + h * 0.40
    d.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill=(255, 255, 255),
              outline=(120, 90, 20), width=1)
    d.line([(mx, my - 12), (mx, my - 6)], fill=(120, 90, 20), width=2)
    for i in range(3):
        vx = x + w * (0.70 + i * 0.10)
        vy = y + h * 0.60
        d.ellipse([vx - 6, vy - 6, vx + 6, vy + 6], fill=(96, 62, 34))
        d.polygon([(vx - 8, y + h * 0.88), (vx - 4, vy + 6),
                   (vx + 4, vy + 6), (vx + 8, y + h * 0.88)],
                  fill=(150, 40, 60) if i % 2 else (30, 70, 130))
        if i == 0:
            d.line([(vx + 4, vy + 10), (vx + 14, vy - 2)],
                   fill=(96, 62, 34), width=3)
            d.ellipse([vx + 12, vy - 6, vx + 17, vy - 1],
                      fill=(255, 255, 255), outline=(120, 90, 20))


def scene_city_day(d, x, y, w, h):
    # A port city in daylight: pale sky, a pale skyline, one smoke
    # plume rising from a struck block. Light, not a night mosaic tile.
    _sky(d, x, y, w, h, (214, 230, 242), (238, 240, 244))
    _sun(d, x + w * 0.85, y + h * 0.22, 11, fill=(255, 226, 120))
    # skyline: flat pale towers with a few lit windows
    rnd = random.Random(11)
    bx = x
    while bx < x + w - 10:
        bw = rnd.randint(16, 28)
        bh = rnd.randint(int(h * 0.30), int(h * 0.62))
        d.rectangle([bx, y + h - bh, bx + bw, y + h],
                    fill=(150, 160, 175))
        for wy in range(y + h - bh + 5, y + h - 5, 9):
            for wx in range(bx + 4, bx + bw - 4, 8):
                if rnd.random() < 0.3:
                    d.rectangle([wx, wy, wx + 3, wy + 4],
                                fill=(255, 236, 160))
        bx += bw + 4
    # smoke plume over one block
    for cx, cy, r in [(0.42, 0.30, 13), (0.45, 0.20, 16), (0.48, 0.11, 12)]:
        d.ellipse([x + w * cx - r, y + h * cy - r * 0.6,
                   x + w * cx + r, y + h * cy + r * 0.6],
                  fill=(110, 114, 122))
    # a small fire glow at the plume's base
    _flame(d, x + w * 0.44, y + h * 0.52, 9)


def scene_rain(d, x, y, w, h):
    # Rain over a tent camp: grey sky, a cloud, rain streaks, tents.
    _sky(d, x, y, w, h, (70, 90, 120), (140, 160, 185))
    cx, cy = x + w * 0.5, y + h * 0.3
    for dx, dy, r in [(-18, 0, 12), (0, -6, 15), (18, 0, 12), (0, 4, 13)]:
        d.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r],
                  fill=(240, 243, 246))
    for i in range(8):
        rx = x + w * (0.1 + i * 0.11)
        d.line([(rx, y + h * 0.5), (rx - 4, y + h * 0.68)],
               fill=(200, 220, 240), width=2)
    for i, tx in enumerate((0.12, 0.45, 0.72)):
        bx = x + w * tx
        d.polygon([(bx, y + h * 0.92), (bx + 16, y + h * 0.72),
                   (bx + 32, y + h * 0.92)],
                  fill=(255, 255, 255) if i % 2 == 0 else (255, 214, 120))


def scene_flag(d, x, y, w, h):
    # A rally: pale sky, two waving flags on poles, a crowd of heads.
    _sky(d, x, y, w, h, (240, 243, 246), (205, 212, 220))
    px = x + w * 0.2
    d.line([(px, y + h * 0.12), (px, y + h * 0.9)], fill=(60, 60, 60),
           width=3)
    d.polygon([(px, y + h * 0.12), (px + w * 0.55, y + h * 0.2),
               (px + w * 0.5, y + h * 0.38), (px, y + h * 0.34)],
              fill=(211, 38, 61))
    d.ellipse([px - 3, y + h * 0.08, px + 3, y + h * 0.14],
              fill=(233, 163, 25))
    px2 = x + w * 0.62
    d.line([(px2, y + h * 0.3), (px2, y + h * 0.9)], fill=(60, 60, 60),
           width=3)
    d.polygon([(px2, y + h * 0.3), (px2 + w * 0.3, y + h * 0.36),
               (px2 + w * 0.27, y + h * 0.5), (px2, y + h * 0.46)],
              fill=(20, 85, 160))
    for i in range(9):
        cx = x + w * (0.08 + i * 0.10)
        cy = y + h * (0.78 + (i % 2) * 0.06)
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(60, 40, 20))
        d.rectangle([cx - 6, cy + 5, cx + 6, y + h],
                    fill=(40, 60, 110) if i % 2 else (150, 40, 60))


def scene_bitcoin(d, x, y, w, h):
    # A falling market: pale chart paper, a red falling line, a gold
    # coin resting on the chart. Light background, no night chart.
    d.rectangle([x, y, x + w, y + h], fill=(252, 247, 236))
    for gy in range(1, 4):
        gypos = y + h * gy / 4
        d.line([(x + 6, gypos), (x + w - 6, gypos)],
               fill=(225, 214, 196), width=1)
    d.line([(x + w * 0.08, y + h * 0.16), (x + w * 0.3, y + h * 0.3),
            (x + w * 0.48, y + h * 0.5), (x + w * 0.66, y + h * 0.42),
            (x + w * 0.92, y + h * 0.72)], fill=(211, 38, 61), width=3)
    d.polygon([(x + w * 0.88, y + h * 0.56), (x + w * 0.98, y + h * 0.74),
               (x + w * 0.86, y + h * 0.78)], fill=(211, 38, 61))
    cx, cy = x + w * 0.2, y + h * 0.58
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(233, 163, 25))
    d.text((cx - 7, cy - 9), "₿", font=font(18, bold=True), fill=(120, 80, 0))


def scene_doha(d, x, y, w, h):
    # Doha Forum: a pale sky, a modern glass tower and a low white
    # conference hall, flags along a plaza. Light by design.
    _sky(d, x, y, w, h, (218, 232, 242), (244, 246, 248))
    _sun(d, x + w * 0.8, y + h * 0.2, 9, fill=(255, 226, 120))
    # glass tower
    tx0, tx1 = x + w * 0.12, x + w * 0.34
    d.polygon([(tx0, y + h), (tx0, y + h * 0.2), (tx1, y + h * 0.08),
               (tx1, y + h)], fill=(70, 120, 170))
    for wy in range(int(y + h * 0.24), int(y + h * 0.9), 7):
        d.line([(tx0 + 2, wy), (tx1 - 2, wy)], fill=(200, 225, 240),
               width=1)
    # low white hall
    hx0, hx1 = x + w * 0.44, x + w * 0.88
    d.rectangle([hx0, y + h * 0.55, hx1, y + h * 0.9],
                fill=(248, 249, 251))
    d.polygon([(hx0, y + h * 0.55), (hx0 + w * 0.22, y + h * 0.42),
               (hx1, y + h * 0.55)], fill=(200, 208, 218))
    for i in range(4):
        cx = hx0 + w * (0.05 + i * 0.1)
        d.rectangle([cx, y + h * 0.62, cx + w * 0.05, y + h * 0.9],
                    fill=(150, 170, 190))
    # flags along the plaza
    for i in range(5):
        fx = x + w * (0.5 + i * 0.08)
        d.line([(fx, y + h * 0.62), (fx, y + h * 0.9)], fill=(60, 60, 60),
               width=2)
        d.rectangle([fx, y + h * 0.62, fx + w * 0.045, y + h * 0.72],
                    fill=(211, 38, 61) if i % 2 else (20, 85, 160))


def scene_heat(d, x, y, w, h):
    # Sydney heat: a blazing sun over a pale sky, a city edge, a
    # thermometer. Bright and light, no dark band.
    _sky(d, x, y, w, h, (255, 226, 150), (255, 244, 200))
    _sun(d, x + w * 0.7, y + h * 0.3, 16, fill=(255, 180, 40))
    # a pale city edge
    rnd = random.Random(5)
    bx = x
    while bx < x + w - 10:
        bw = rnd.randint(12, 22)
        bh = rnd.randint(int(h * 0.25), int(h * 0.45))
        d.rectangle([bx, y + h - bh, bx + bw, y + h], fill=(200, 190, 160))
        bx += bw + 3
    # thermometer
    tx, ty = x + w * 0.14, y + h * 0.3
    d.rounded_rectangle([tx, ty, tx + 12, ty + h * 0.5], radius=6,
                        fill=(255, 255, 255), outline=(120, 120, 120),
                        width=2)
    d.rectangle([tx + 3, ty + 12, tx + 9, ty + h * 0.5],
                fill=(211, 38, 61))
    d.ellipse([tx - 3, ty + h * 0.42, tx + 15, ty + h * 0.62],
              fill=(211, 38, 61))


def scene_pitch(d, x, y, w, h):
    # A floodlit pitch at dusk: green stripes, a white centre circle
    # and line, two players chasing a ball.
    for i in range(6):
        d.rectangle([x + w * i / 6, y, x + w * (i + 1) / 6, y + h],
                    fill=(60, 140, 70) if i % 2 == 0 else (50, 125, 62))
    cx, cy = x + w * 0.5, y + h * 0.5
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16],
              outline=(255, 255, 255), width=2)
    d.line([(cx, y), (cx, y + h)], fill=(255, 255, 255), width=2)
    for px, col in [(0.28, (200, 30, 50)), (0.62, (20, 60, 160))]:
        vx = x + w * px
        vy = y + h * 0.62
        d.ellipse([vx - 5, vy - 14, vx + 5, vy - 4], fill=(96, 62, 34))
        d.line([(vx, vy - 4), (vx, vy + 6)], fill=col, width=6)
        d.line([(vx, vy + 6), (vx - 8, vy + 16)], fill=(20, 24, 31),
               width=3)
        d.line([(vx, vy + 6), (vx + 8, vy + 14)], fill=(20, 24, 31),
               width=3)
    bx, by = x + w * 0.45, y + h * 0.8
    d.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=(255, 255, 255),
              outline=(120, 120, 120), width=1)


def scene_stadium(d, x, y, w, h):
    # A derby under lights: a pale dusk sky, a packed stand bowl, a
    # green pitch strip with a centre line.
    _sky(d, x, y, w, h, (200, 215, 235), (240, 242, 246))
    d.rectangle([x, y + h * 0.45, x + w, y + h * 0.85],
                fill=(40, 60, 110))
    # crowd dots
    rnd = random.Random(9)
    for i in range(60):
        cx = x + rnd.uniform(4, w - 4)
        cy = y + h * rnd.uniform(0.48, 0.82)
        col = rnd.choice([(255, 255, 255), (233, 163, 25),
                          (211, 38, 61), (240, 240, 240)])
        d.ellipse([cx - 1.5, cy - 1.5, cx + 1.5, cy + 1.5], fill=col)
    # pitch strip
    d.rectangle([x, y + h * 0.85, x + w, y + h], fill=(60, 140, 70))
    d.line([(x + w * 0.5, y + h * 0.85), (x + w * 0.5, y + h)],
           fill=(255, 255, 255), width=2)
    # floodlight pylons
    for fx in (0.12, 0.88):
        px = x + w * fx
        d.line([(px, y + h * 0.1), (px, y + h * 0.45)], fill=(60, 60, 60),
               width=3)
        d.ellipse([px - 8, y + h * 0.04, px + 8, y + h * 0.16],
                  fill=(255, 236, 160))


SCENES = {
    "tankers": scene_tankers,
    "mine": scene_mine,
    "parliament": scene_parliament,
    "marbles": scene_marbles,
    "city_day": scene_city_day,
    "rain": scene_rain,
    "flag": scene_flag,
    "bitcoin": scene_bitcoin,
    "doha": scene_doha,
    "heat": scene_heat,
    "pitch": scene_pitch,
    "stadium": scene_stadium,
}

# ------------------------------------------------------------------ layout
# Vertical bands, top to bottom (top margin 10; the footer ends exactly
# at y=1024). The ALSO list and the map share ONE band; the date-check
# box gets its own full-width band under them.
MARGIN = 10
GUT = 8
COL_W = (W - 2 * MARGIN - 2 * GUT) // 3
MAST_H = 94
TIME_H = 22
KPI_H = 66
HERO_H = 234
CARD_H = 118
ALSO_HDR_H = 22
ALSO_PITCH = 11
ALSO_H = 140
ZONE_H = 122
DC_H = 66
FOOT_H = 38
MAP_W = 360

HERO_SCENE_H = 110
CARD_SCENE_H = 55


def assert_total():
    also_rows = (len(stories.ALSO) + 1) // 2
    also_h = ALSO_HDR_H + also_rows * ALSO_PITCH
    if also_h > ALSO_H:
        raise ValueError(f"ALSO list needs {also_h}px, band is {ALSO_H}px")
    total = (MARGIN + MAST_H + TIME_H + KPI_H + HERO_H + 3 * CARD_H
             + ALSO_H + DC_H + FOOT_H)
    if total != H:
        raise ValueError(f"layout totals {total}px, expected {H}")


def draw_scene(d, x, y, w, h, name, figure):
    painter = SCENES[name]
    d.rectangle([x, y, x + w, y + h], fill=(240, 243, 246))
    painter(d, x, y, w, h)
    if figure:
        # top-right, so it never collides with the source chip or the
        # status badge that share the scene's bottom edge
        d.rounded_rectangle([x + w - 34, y + 4, x + w - 4, y + 24],
                            radius=4, fill=(10, 30, 60))
        fnt = font(11, bold=True)
        tw = text_w(d, figure, fnt)
        d.text((x + w - 19 - tw / 2, y + 6), figure, font=fnt,
               fill=(255, 255, 255))


def draw_source_chip(d, x, y, source, w):
    """Small white source tag pinned to the scene's bottom-left."""
    fnt = font(9, bold=True)
    text = source.upper()
    tw = text_w(d, text, fnt)
    chip_w = int(tw) + 8
    d.rectangle([x, y, x + chip_w, y + 15], fill=(255, 255, 255))
    d.text((x + 4, y + 3), text, font=fnt, fill=(20, 85, 160))
    return chip_w


def draw_kicker(d, x, y, region, field):
    d.text((x, y), f"{region.upper()} · {field.upper()}",
           font=font(9, bold=True), fill=(211, 38, 61))


def draw_hero(d, x, y, w, story, n):
    d.rectangle([x, y, x + w, y + HERO_H], fill=PAPER,
                outline=CARD_LINE, width=1)
    draw_scene(d, x + 1, y + 1, w - 2, HERO_SCENE_H, story["scene"],
               story["figure"])
    draw_source_chip(d, x + 1, y + 1 + HERO_SCENE_H - 15,
                     story["source"], w)
    draw_kicker(d, x + 7, y + HERO_SCENE_H + 5, story["region"],
                story["field"])
    d.text((x + 7, y + HERO_SCENE_H + 19),
           f"{n}.", font=font(17, bold=True, serif=True), fill=INK)
    head_x = x + 7 + 20
    head_w = w - 14 - 20
    fnt = font(17, bold=True, serif=True)
    draw_wrapped(d, story["headline"], fnt, head_x, y + HERO_SCENE_H + 19,
                 head_w, INK, max_lines=2, leading=18)
    brief_y = y + HERO_SCENE_H + 56
    draw_wrapped(d, story["brief"], font(11), x + 7, brief_y, w - 14,
                 INK, max_lines=3, leading=13)
    # boxed WHY IT MATTERS, heroes only
    why_y = y + HERO_H - 26
    d.rectangle([x + 6, why_y, x + w - 6, why_y + 21], fill=WHY_BG,
                outline=(200, 120, 110), width=1)
    why = f"WHY IT MATTERS: {story['why']}"
    wlines = fit_lines(d, why, font(9, bold=True), w - 22, 2)
    for i, line in enumerate(wlines):
        d.text((x + 11, why_y + 2 + i * 10), line, font=font(9, bold=True),
               fill=(120, 30, 20))
    bw = draw_badge(d, x + w - 82, y + HERO_SCENE_H - 15, story["badge"])
    _ = bw


def draw_card(d, x, y, w, story, n):
    d.rectangle([x, y, x + w, y + CARD_H], fill=PAPER,
                outline=CARD_LINE, width=1)
    draw_scene(d, x + 1, y + 1, w - 2, CARD_SCENE_H, story["scene"],
               story["figure"])
    draw_source_chip(d, x + 1, y + 1 + CARD_SCENE_H - 15,
                     story["source"], w)
    draw_kicker(d, x + 6, y + CARD_SCENE_H + 4, story["region"],
                story["field"])
    d.text((x + 6, y + CARD_SCENE_H + 17),
           f"{n}.", font=font(13, bold=True, serif=True), fill=INK)
    head_x = x + 6 + 17
    head_w = w - 12 - 17
    fnt = font(13, bold=True, serif=True)
    lines = fit_lines(d, story["headline"], fnt, head_w, 1)
    d.text((head_x, y + CARD_SCENE_H + 17), lines[0], font=fnt, fill=INK)
    brief_y = y + CARD_SCENE_H + 34
    draw_wrapped(d, story["brief"], font(10), x + 6, brief_y, w - 12,
                 INK, max_lines=2, leading=11)
    bw = draw_badge(d, x + w - 82, y + CARD_SCENE_H - 15, story["badge"])
    _ = bw


def draw_masthead(d, y, counts):
    d.rectangle([MARGIN, y, W - MARGIN, y + MAST_H], fill=NAVY)
    d.rectangle([MARGIN, y + MAST_H - 4, W - MARGIN, y + MAST_H],
                fill=GOLD)
    d.text((MARGIN + 14, y + 6), "THE WORLD IN ONE DAY",
           font=font(11, bold=True), fill=(255, 214, 64))
    d.text((MARGIN + 14, y + 20), "SUNDAY 6 DECEMBER 2026",
           font=font(33, bold=True, serif=True), fill=(255, 255, 255))
    d.text((MARGIN + 14, y + 62),
           "Five tankers burn in Hormuz · Eight killed as Reko Diq siege "
           "ends · Eisenkot's midnight deadline",
           font=font(12, serif=True), fill=(200, 220, 240))
    rx = W - MARGIN - 14
    d.text((rx - text_w(d, f"{counts['stories']} STORIES · "
                        f"{counts['regions']} REGIONS · "
                        f"{counts['fields']} FIELDS",
                        font(11, bold=True)), y + 8),
           f"{counts['stories']} STORIES · {counts['regions']} REGIONS · "
           f"{counts['fields']} FIELDS", font=font(11, bold=True),
           fill=(255, 214, 64))
    for i, line in enumerate(("Cards ordered by consequence — the day's "
                              "biggest stories lead.",
                              "Every story dated 6 December 2026.")):
        d.text((rx - text_w(d, line, font(10)), y + 28 + i * 16), line,
               font=font(10), fill=(200, 220, 240))


def draw_timeline(d, y):
    fnt = font(10, bold=True)
    parts = []
    for e in stories.TIMELINE:
        parts.append(f"{e['time']} {e['text']}")
    text = "  ·  ".join(parts)
    if text_w(d, text, fnt) > W - 2 * MARGIN - 90:
        raise ValueError(f"timeline too wide: {text_w(d, text, fnt):.0f}px")
    d.text((MARGIN + 76, y + 4), text, font=fnt, fill=INK)
    d.text((MARGIN, y + 4), "TIMELINE", font=font(10, bold=True),
           fill=(211, 38, 61))


def draw_kpis(d, y):
    cell_w = (W - 2 * MARGIN) // 6
    d.rectangle([MARGIN, y, W - MARGIN, y + KPI_H], fill=(245, 247, 249),
                outline=CARD_LINE, width=1)
    for i, kpi in enumerate(stories.KPIS):
        x = MARGIN + i * cell_w
        if i:
            d.line([(x, y + 6), (x, y + KPI_H - 6)], fill=CARD_LINE,
                   width=1)
        fnt = font(26, bold=True)
        num = kpi["num"]
        tw = text_w(d, num, fnt)
        sup = font(11, bold=True)
        sw = text_w(d, str(kpi["story"]), sup)
        total = tw + sw + 2
        nx = x + (cell_w - total) / 2
        d.text((nx, y + 12), num, font=fnt, fill=NAVY)
        d.text((nx + tw + 2, y + 13), str(kpi["story"]), font=sup,
               fill=RED)
        lab = kpi["label"]
        llines = fit_lines(d, lab, font(9), cell_w - 12, 2)
        ly = y + 44
        for line in llines:
            lw = text_w(d, line, font(9))
            d.text((x + (cell_w - lw) / 2, ly), line, font=font(9),
                   fill=MUTED)
            ly += 10


def draw_also(d, x, y, w):
    d.text((x, y), "ALSO ON SUNDAY",
           font=font(11, bold=True), fill=INK)
    d.line([(x, y + 16), (x + w, y + 16)], fill=CARD_LINE, width=1)
    col_w = (w - 12) // 2
    for i, item in enumerate(stories.ALSO):
        col = i % 2
        row = i // 2
        ix = x + col * (col_w + 12)
        iy = y + ALSO_HDR_H + row * ALSO_PITCH
        n = len(stories.HEROES) + len(stories.CARDS) + i + 1
        text = f"{n}. {item['text']} — {item['source']}"
        fnt = font(9)
        if text_w(d, text, fnt) > col_w:
            raise ValueError(f"ALSO item too wide ({text_w(d, text, fnt):.0f}px "
                             f"> {col_w}px): {text!r}")
        d.text((ix, iy), text, font=fnt, fill=INK)


# --------------------------------------------------------------------- map
LAT_TOP, LAT_BOT = 85, -62
LAND_POLYS = [
    # North America
    [(-168, 66), (-165, 60), (-158, 58), (-150, 60), (-140, 60),
     (-135, 58), (-130, 54), (-125, 49), (-124, 42), (-120, 34),
     (-114, 29), (-110, 24), (-105, 20), (-97, 16), (-94, 17),
     (-90, 14), (-86, 13), (-83, 9), (-79, 9), (-77, 7), (-81, 13),
     (-84, 16), (-88, 18), (-90, 21), (-97, 26), (-93, 30), (-89, 30),
     (-84, 30), (-81, 25), (-80, 32), (-76, 35), (-74, 39), (-70, 42),
     (-68, 44), (-65, 44), (-60, 46), (-55, 47), (-53, 50), (-56, 52),
     (-60, 55), (-65, 58), (-68, 58), (-72, 62), (-78, 62), (-85, 66),
     (-92, 66), (-95, 69), (-110, 68), (-125, 70), (-140, 70),
     (-155, 71), (-165, 68)],
    # South America
    [(-77, 7), (-75, 10), (-72, 12), (-64, 10), (-60, 8), (-52, 5),
     (-51, 0), (-44, -3), (-35, -8), (-35, -15), (-39, -17), (-40, -22),
     (-48, -27), (-53, -33), (-58, -38), (-62, -41), (-66, -46),
     (-68, -50), (-70, -54), (-73, -54), (-73, -45), (-73, -37),
     (-71, -30), (-70, -23), (-70, -18), (-75, -15), (-77, -12),
     (-80, -6), (-81, 0), (-80, 4)],
    # Eurasia (Arabia solid — the Gulf is ~3px at this scale; the
    # Levant edge is drawn true so Gaza/Beirut sit on the coast)
    [(-10, 36), (-9, 43), (-2, 43), (-1, 46), (-4, 48), (-1, 50),
     (3, 53), (8, 55), (8, 57), (10, 59), (5, 60), (12, 62), (18, 69),
     (25, 71), (32, 70), (40, 68), (50, 69), (60, 69), (70, 72),
     (80, 73), (90, 75), (100, 77), (110, 74), (120, 73), (130, 72),
     (140, 72), (150, 70), (158, 69), (162, 66), (170, 66), (178, 65),
     (178, 62), (170, 60), (162, 60), (158, 52), (150, 59), (142, 55),
     (141, 50), (140, 45), (135, 43), (130, 42), (127, 40), (122, 38),
     (120, 33), (115, 23), (109, 20), (105, 10), (103, 7), (100, 8),
     (98, 12), (94, 16), (92, 21), (89, 22), (86, 20), (82, 17),
     (80, 15), (77, 8), (75, 12), (72, 20), (70, 23), (66, 25),
     (61, 25), (57, 27), (59.5, 22.5), (58, 19), (55, 17), (52, 15),
     (48, 14), (45, 12.5), (43, 11.8), (39, 15), (38, 18), (37, 22),
     (35, 28), (34.4, 31.3), (35.5, 33.3), (36, 36.5), (36, 36),
     (33, 36), (30, 36), (27, 37), (26, 38), (23, 36), (22, 37),
     (19, 40), (16, 38), (15, 44), (12, 44), (10, 44), (8, 44),
     (6, 43), (3, 43), (0, 40), (-2, 37), (-6, 36)],
    # United Kingdom
    [(-5.2, 50.2), (-3.5, 53.3), (-4.8, 55.3), (-3, 56.5), (-5.5, 58.6),
     (-2.5, 58.6), (0, 57.6), (-0.5, 53.5), (0.5, 54), (1.4, 52.8),
     (1.3, 51.2), (0, 50.7), (-2, 50.6), (-4, 50.2)],
    # Italy (rough boot)
    [(7, 44), (10, 44), (12, 45), (14, 42), (16, 40), (16, 38),
     (15, 40), (12, 41), (10, 44)],
    # Japan (rough)
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 36), (140, 38),
     (141, 41), (142, 44), (145, 44), (143, 42), (140, 39), (137, 37),
     (134, 35), (131, 33)],
    # Africa (Mediterranean coast back to Gibraltar closes it)
    [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-16.8, 11),
     (-13, 8), (-8, 5), (-4, 5), (1, 6), (6, 4), (9, 4), (9, -1),
     (12, -5), (13, -12), (12, -17), (14, -22), (16, -28), (19, -34),
     (26, -34), (28, -32), (32, -29), (35, -24), (36, -20), (40, -16),
     (40, -10), (41, -4), (43, -2), (46, 1), (48, 2), (51, 10),
     (51, 12), (48, 11), (44, 11), (43, 12), (40, 15), (38, 18),
     (37, 22), (35, 28), (34, 31), (32, 31), (30, 31), (25, 32),
     (20, 32), (15, 32), (11, 34), (10, 37), (6, 37), (0, 36)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (44, -25),
     (43, -20)],
    # Indonesia (rough archipelago blob)
    [(95, 5), (98, 3), (100, 0), (103, -2), (106, -6), (110, -7),
     (114, -8), (118, -9), (120, -10), (124, -10), (128, -8), (131, -3),
     (134, -2), (137, -2), (141, -4), (141, -8), (136, -6), (132, -4),
     (128, -3), (124, -1), (120, 1), (117, 0), (114, 1), (111, 2),
     (108, 0), (105, 3), (102, 4), (98, 5)],
    # Australia
    [(113, -22), (114, -30), (115, -33), (118, -35), (124, -33),
     (129, -32), (132, -32), (135, -35), (137, -35), (138, -35.5),
     (139.5, -37), (141, -38.3), (144, -38.2), (147, -39), (150, -37),
     (151.9, -33.2), (153, -30.5), (153, -27), (151, -24), (146, -19),
     (142, -15), (142, -11), (137, -12), (136, -15), (135, -12),
     (132, -12), (130, -13), (126, -14), (122, -17), (118, -20),
     (114, -22)],
    # New Zealand (rough)
    [(167, -45), (170, -42), (173, -41), (175, -38), (178, -37),
     (176, -40), (174, -41), (171, -43), (168, -46)],
]

# Pixel nudges for pins whose true city sits on a coastline or within
# a few px of another pin. The Gulf/Levant cluster (pins 1, 2, 3, 5, 6,
# 7, 9) packs seven stories into a ~25x20px box, so those pins are
# parked on nearby land with a leader line back to the true city —
# standard callout practice at this scale; the audit checks the parked
# point, and draw_pins draws the leader back to the true point.
PIN_NUDGES = {
    1: (0, -15),   # Hormuz -> N Iran (true point 5px from Reko Diq)
    2: (10, -13),  # Reko Diq -> Kyrgyzstan steppe
    3: (-9, -9),   # Jerusalem -> Bulgaria
    4: (2, 0),     # Banjul: coast is ~0.1 deg away
    5: (6, -4),    # Mukalla -> Oman coast, away from Doha
    6: (1, 0),     # Gaza: the Levant edge runs through the city
    7: (4, -10),   # Beirut -> Caucasus
    9: (-8, 8),    # Doha -> W Saudi Arabia
    11: (-8, -8),  # Melbourne: 6px from Sydney at this scale
}


def map_transform(x, y):
    scale = min(MAP_W / 360.0, ZONE_H / (LAT_TOP - LAT_BOT))
    mw = 360 * scale
    mh = (LAT_TOP - LAT_BOT) * scale
    ox = x + (MAP_W - mw) / 2
    oy = y + (ZONE_H - mh) / 2
    return scale, ox, oy


def map_xy(lon, lat, scale, ox, oy):
    return ox + (lon + 180) * scale, oy + (LAT_TOP - lat) * scale


def point_in_poly(px, py, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > py) != (y2 > py):
            xinters = x1 + (py - y1) * (x2 - x1) / (y2 - y1)
            if px < xinters:
                inside = not inside
    return inside


def draw_map(d, x, y):
    scale, ox, oy = map_transform(x, y)
    d.rectangle([x, y, x + MAP_W, y + ZONE_H], fill=MAP_BG)
    for poly in LAND_POLYS:
        pts = [map_xy(lon, lat, scale, ox, oy) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
    pins = []
    for pin in stories.PINS:
        tx, ty = map_xy(pin["lon"], pin["lat"], scale, ox, oy)
        dx, dy = PIN_NUDGES.get(pin["n"], (0, 0))
        pins.append((pin["n"], tx + dx, ty + dy, tx, ty))
    return pins


def audit_pins(pins, scale, ox, oy):
    """Every pin centre must sit on land; no two pins closer than 12px.
    Pins are (n, px, py, tx, ty): parked point + true projected point."""
    for n, px, py, _tx, _ty in pins:
        lon = (px - ox) / scale - 180
        lat = LAT_TOP - (py - oy) / scale
        on_land = any(point_in_poly(lon, lat, poly) for poly in LAND_POLYS)
        if not on_land:
            raise ValueError(f"pin {n} at ({lon:.2f}, {lat:.2f}) is not "
                             f"on land")
    for i in range(len(pins)):
        for j in range(i + 1, len(pins)):
            n1, x1, y1, _, _ = pins[i]
            n2, x2, y2, _, _ = pins[j]
            dist = math.hypot(x1 - x2, y1 - y2)
            if dist < 12:
                raise ValueError(f"pins {n1} and {n2} only {dist:.1f}px "
                                 f"apart")


def draw_pins(d, pins):
    for n, px, py, tx, ty in pins:
        if math.hypot(px - tx, py - ty) >= 4:
            # leader line from the parked pin back to the true city
            d.line([(px, py), (tx, ty)], fill=(120, 90, 40), width=1)
            d.ellipse([tx - 2, ty - 2, tx + 2, ty + 2],
                      fill=(120, 90, 40))
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED,
                  outline=(255, 255, 255), width=1)
        fnt = font(8, bold=True)
        label = str(n)
        tw = text_w(d, label, fnt)
        d.text((px - tw / 2, py - 6), label, font=fnt, fill=(255, 255, 255))


def draw_also_band(d, y):
    """ALSO list (left) and map (right) share one band."""
    zone_w = W - 2 * MARGIN - MAP_W - GUT
    draw_also(d, MARGIN, y, zone_w)
    map_y = y + (ALSO_H - ZONE_H) // 2
    pins = draw_map(d, W - MARGIN - MAP_W, map_y)
    scale, ox, oy = map_transform(W - MARGIN - MAP_W, map_y)
    audit_pins(pins, scale, ox, oy)
    draw_pins(d, pins)
    return pins


def draw_datecheck_band(d, y):
    """Full-width date-check box; every line measured in the font used."""
    fnt = font(10)
    max_w = W - 2 * MARGIN - 8
    for raw in stories.DATECHECK:
        if text_w(d, raw, fnt) > max_w:
            raise ValueError(f"date-check line too wide "
                             f"({text_w(d, raw, fnt):.0f}px > {max_w}px): "
                             f"{raw!r}")
    d.rectangle([MARGIN, y + 2, W - MARGIN, y + DC_H - 2], fill=AMBER_BG,
                outline=(200, 170, 60), width=1)
    d.text((MARGIN + 4, y + 6), "NOT SUNDAY — DATE CHECK",
           font=font(9, bold=True), fill=(120, 80, 0))
    for i, line in enumerate(stories.DATECHECK):
        d.text((MARGIN + 4, y + 20 + i * 13), line, font=fnt,
               fill=(60, 50, 20))


def draw_footer(d, y):
    d.rectangle([MARGIN, y, W - MARGIN, y + FOOT_H], fill=NAVY)
    tally = " · ".join(
        f"{region}: {n}" for region, n in stories.REGION_TALLY.items())
    d.text((MARGIN + 10, y + 12), tally, font=font(10, bold=True),
           fill=(255, 255, 255))
    right = "Sources: Al Jazeera · BBC · CNN · AP · Reuters · BoM · F1"
    d.text((W - MARGIN - 10 - text_w(d, right, font(10)), y + 12), right,
           font=font(10), fill=(200, 220, 240))


# ------------------------------------------------------------------- build
def build():
    counts = stories.counts()
    assert_total()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = MARGIN
    draw_masthead(d, y, counts)
    y += MAST_H
    draw_timeline(d, y)
    y += TIME_H
    draw_kpis(d, y)
    y += KPI_H
    for i, story in enumerate(stories.HEROES):
        x = MARGIN + i * (COL_W + GUT)
        draw_hero(d, x, y, COL_W, story, i + 1)
    y += HERO_H
    for row in range(3):
        for col in range(3):
            i = row * 3 + col
            story = stories.CARDS[i]
            x = MARGIN + col * (COL_W + GUT)
            draw_card(d, x, y, COL_W, story, 4 + i)
        y += CARD_H
    draw_also_band(d, y)
    y += ALSO_H
    draw_datecheck_band(d, y)
    y += DC_H
    draw_footer(d, y)
    y += FOOT_H
    if y != H:
        raise ValueError(f"final y={y}, expected {H}")
    return img, counts


def main():
    img, counts = build()
    out = Path(__file__).resolve().parent / "entry.png"
    img.save(out, optimize=True)
    size = out.stat().st_size
    print(f"wrote {out} {img.size[0]}x{img.size[1]} {size} bytes")
    print(f"stories={counts['stories']} regions={counts['regions']} "
          f"fields={counts['fields']} carded={counts['scenes']} "
          f"also={counts['also']}")
    print("region tally:", stories.REGION_TALLY)
    if size > 1_048_576:
        raise SystemExit("entry.png exceeds 1 MiB")
    if img.size != (1024, 1024):
        raise SystemExit("entry.png is not 1024x1024")


if __name__ == "__main__":
    main()
