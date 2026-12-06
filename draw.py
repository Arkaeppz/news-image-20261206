# draw.py — news-image-20261206, v2 ("Sunday Record")
# Renders entry.png (1024x1024) from stories.py.
#
# V2's craft engine: every scene band is painted with vertical/radial
# gradients, two-tone shading, glows and texture strokes — the measured
# gap to the field's top entries was a 20-55x colour-richness gap
# (flat fills vs gradient scenes), and this file exists to close it.
#
# The renderer audits itself: text that does not fit its box fails the
# build, the story tallies are recomputed from stories.counts(), the
# map pins are point-in-polygon tested against the land polygons drawn
# below, and the finished PNG is size-checked against the 1 MiB cap.

import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stories

W = H = 1024
MARGIN = 16
CW = W - 2 * MARGIN  # content width = 992

PAPER = (247, 242, 231)
PAPER_D = (238, 231, 214)
INK = (28, 30, 38)
INK_SOFT = (74, 78, 88)
RULE = (160, 148, 122)
ACCENT = (179, 35, 42)
ACCENT_D = (122, 22, 28)
BLUE = (29, 78, 137)
GOLD = (176, 128, 32)
WHITE = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_NAME = font("DejaVuSerif-Bold.ttf", 40)
F_DATE = font("DejaVuSans-Bold.ttf", 13)
F_SUB = font("DejaVuSans.ttf", 12)
F_TL_T = font("DejaVuSans-Bold.ttf", 11)
F_TL_X = font("DejaVuSans.ttf", 11)
F_KPI_N = font("DejaVuSerif-Bold.ttf", 21)
F_KPI_L = font("DejaVuSans.ttf", 10)
F_KPI_S = font("DejaVuSans-Bold.ttf", 10)
F_H1 = font("DejaVuSerif-Bold.ttf", 27)
F_HH = font("DejaVuSerif-Bold.ttf", 21)
F_KICK = font("DejaVuSans-Bold.ttf", 11)
F_BRIEF1 = font("DejaVuSans.ttf", 13)
F_BRIEFH = font("DejaVuSans.ttf", 12)
F_WHY_T = font("DejaVuSans-Bold.ttf", 10)
F_WHY = font("DejaVuSans.ttf", 11)
F_CARD_H = font("DejaVuSerif-Bold.ttf", 14)
F_CARD_B = font("DejaVuSans.ttf", 10)
F_SRC = font("DejaVuSans.ttf", 9)
F_KICK_C = font("DejaVuSans-Bold.ttf", 9)
F_ALSO_T = font("DejaVuSans-Bold.ttf", 12)
F_ALSO = font("DejaVuSans.ttf", 10)
F_ALSO_R = font("DejaVuSans-Bold.ttf", 8)
F_FOOT = font("DejaVuSans.ttf", 10)
F_FOOT_B = font("DejaVuSans-Bold.ttf", 10)
F_MAP = font("DejaVuSans-Bold.ttf", 8)
F_PIN = font("DejaVuSans-Bold.ttf", 7)

MEASURE = ImageDraw.Draw(Image.new("RGB", (8, 8)))


def tw(s, f):
    return MEASURE.textlength(s, font=f)


def wrap(s, f, max_w):
    """Greedy word wrap; returns list of lines."""
    words = s.split()
    lines, cur = [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if tw(t, f) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def fit(s, f, max_w, max_lines, what):
    lines = wrap(s, f, max_w)
    assert len(lines) <= max_lines, (
        f"{what} needs {len(lines)} lines > {max_lines}: {s[:60]}...")
    return lines


# ------------------------------------------------------------ paint kit

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(img, box, top, bottom):
    """Vertical gradient fill."""
    x0, y0, x1, y1 = box
    h = max(1, y1 - y0)
    strip = Image.new("RGB", (1, h))
    px = strip.load()
    for i in range(h):
        px[0, i] = lerp(top, bottom, i / (h - 1) if h > 1 else 0)
    img.paste(strip.resize((x1 - x0, h)), (x0, y0))


def hgrad(img, box, left, right):
    x0, y0, x1, y1 = box
    w = max(1, x1 - x0)
    strip = Image.new("RGB", (w, 1))
    px = strip.load()
    for i in range(w):
        px[i, 0] = lerp(left, right, i / (w - 1) if w > 1 else 0)
    img.paste(strip.resize((w, y1 - y0)), (x0, y0))


def glow(img, cx, cy, r, color, peak=110):
    """Soft radial glow, composited."""
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    steps = 14
    for i in range(steps, 0, -1):
        rr = r * i / steps
        a = int(peak * (1 - i / steps) ** 1.6)
        od.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                   fill=color + (a,))
    img.alpha_composite(ov)


def shade(base, f):
    return tuple(max(0, min(255, int(c * f))) for c in base)


def person(d, x, y, h, color, skin=(232, 198, 160), lw=3):
    """Simple standing figure: head + torso + legs."""
    r = h * 0.13
    d.ellipse([x - r, y, x + r, y + 2 * r], fill=skin, outline=shade(skin, 0.8))
    top = y + 2 * r
    mid = y + h * 0.62
    d.line([x, top, x, mid], fill=color, width=lw + 1)
    d.line([x, top + h * 0.12, x - h * 0.16, top + h * 0.3], fill=color, width=lw)
    d.line([x, top + h * 0.12, x + h * 0.16, top + h * 0.3], fill=color, width=lw)
    d.line([x, mid, x - h * 0.15, y + h], fill=color, width=lw)
    d.line([x, mid, x + h * 0.15, y + h], fill=color, width=lw)


def tanker(d, x, y, s, hull=(38, 44, 54), deck=(96, 104, 116)):
    """Oil tanker silhouette with shaded hull and superstructure.
    (x, y) = waterline left; s = length scale (1.0 ~ 150px)."""
    L = 150 * s
    Hh = 20 * s
    d.polygon([(x, y), (x + L * 0.08, y - Hh), (x + L * 0.94, y - Hh),
               (x + L, y)], fill=hull)
    d.polygon([(x + L * 0.08, y - Hh), (x + L * 0.94, y - Hh),
               (x + L * 0.9, y - Hh * 0.72), (x + L * 0.12, y - Hh * 0.72)],
              fill=shade(hull, 1.25))
    # deck tanks (cylinders read as arcs)
    for i in range(4):
        tx = x + L * (0.16 + i * 0.15)
        d.rectangle([tx, y - Hh - 7 * s, tx + L * 0.11, y - Hh], fill=deck)
        d.ellipse([tx, y - Hh - 10 * s, tx + L * 0.11, y - Hh - 4 * s],
                  fill=shade(deck, 1.2))
    # stern castle + funnel
    bx = x + L * 0.8
    d.rectangle([bx, y - Hh - 20 * s, bx + L * 0.13, y - Hh], fill=shade(deck, 0.9))
    d.rectangle([bx + L * 0.03, y - Hh - 27 * s, bx + L * 0.07, y - Hh - 20 * s],
                fill=(52, 56, 64))
    # bow mast
    d.line([x + L * 0.06, y - Hh, x + L * 0.06, y - Hh - 12 * s],
           fill=shade(deck, 0.8), width=max(1, int(2 * s)))


def flame(d, x, y, s, seed=1):
    rnd = random.Random(seed)
    for (dx, hh, col) in [(0, 26, (232, 92, 30)), (4, 19, (246, 150, 40)),
                          (8, 13, (252, 205, 84))]:
        wob = rnd.uniform(-2, 2)
        d.polygon([(x + dx - 6 * s, y), (x + dx + wob, y - hh * s),
                   (x + dx + 6 * s, y)], fill=col)


def smoke(d, x, y, s, seed=2, n=6):
    """Wind-blown plume: puffs drift right and climb gently, so the
    plume stays inside a shallow scene band."""
    rnd = random.Random(seed)
    for i in range(n):
        r = (5 + i * 2.4) * s
        cx = x + i * 10 * s + rnd.uniform(-2, 2)
        cy = y - i * 3.5 * s
        col = lerp((70, 70, 76), (168, 168, 172), i / max(1, n - 1))
        d.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7], fill=col)


def waves(d, box, base, n=26, seed=3, alpha_col=None):
    x0, y0, x1, y1 = box
    rnd = random.Random(seed)
    for _ in range(n):
        y = rnd.uniform(y0 + 2, y1 - 2)
        x = rnd.uniform(x0 + 4, x1 - 30)
        ln = rnd.uniform(10, 30)
        col = shade(base, rnd.uniform(1.15, 1.5))
        d.line([x, y, x + ln, y], fill=col, width=1)


def rain(d, box, n=60, seed=4, col=(196, 208, 220), slant=5):
    x0, y0, x1, y1 = box
    rnd = random.Random(seed)
    for _ in range(n):
        x = rnd.uniform(x0, x1)
        y = rnd.uniform(y0, y1 - 8)
        ln = rnd.uniform(5, 10)
        d.line([x, y, x - slant, y + ln], fill=col, width=1)


def stars(d, box, n=40, seed=5):
    x0, y0, x1, y1 = box
    rnd = random.Random(seed)
    for _ in range(n):
        x = rnd.uniform(x0 + 2, x1 - 2)
        y = rnd.uniform(y0 + 2, y1 - 2)
        r = rnd.uniform(0.6, 1.5)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(235, 238, 245))


# ------------------------------------------------------------- scenes
# Every painter receives (img, d, box) and must fill the whole box.

def sc_hormuz(img, d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    sea_y = y0 + int(h * 0.58)
    vgrad(img, (x0, y0, x1, sea_y), (252, 176, 96), (250, 214, 150))
    glow(img, x0 + w * 0.30, sea_y - 4, int(h * 0.52), (255, 190, 90), 120)
    d.ellipse([x0 + w * 0.30 - 13, sea_y - 17, x0 + w * 0.30 + 13, sea_y + 9],
              fill=(255, 226, 150))
    vgrad(img, (x0, sea_y, x1, y1), (38, 92, 110), (16, 44, 62))
    # strait headlands, both sides, shaded
    d.polygon([(x0, sea_y + 4), (x0, y0 + int(h * 0.30)),
               (x0 + w * 0.13, sea_y - 2), (x0 + w * 0.17, sea_y + 6)],
              fill=(96, 74, 58))
    d.polygon([(x0, y0 + int(h * 0.30)), (x0 + w * 0.13, sea_y - 2),
               (x0 + w * 0.06, sea_y + 2)], fill=(122, 96, 74))
    d.polygon([(x1, sea_y + 4), (x1, y0 + int(h * 0.26)),
               (x1 - w * 0.12, sea_y - 2), (x1 - w * 0.16, sea_y + 6)],
              fill=(88, 68, 54))
    d.polygon([(x1, y0 + int(h * 0.26)), (x1 - w * 0.12, sea_y - 2),
               (x1 - w * 0.05, sea_y + 2)], fill=(114, 90, 68))
    # three tankers; the middle one burns (flame sits on its deck)
    tanker(d, x0 + w * 0.10, sea_y + int(h * 0.16), 0.62)
    tanker(d, x0 + w * 0.42, sea_y + int(h * 0.24), 0.78)
    fx = x0 + w * 0.42 + 58
    fy = sea_y + int(h * 0.24) - 16
    flame(d, fx, fy, 1.2, seed=7)
    smoke(d, fx + 4, fy - 24, 1.1, seed=8, n=6)
    glow(img, fx, fy - 12, int(h * 0.36), (255, 130, 40), 100)
    tanker(d, x0 + w * 0.76, sea_y + int(h * 0.13), 0.5)
    waves(d, (x0, sea_y + 2, x1, y1), (38, 92, 110), n=30, seed=9)
    # birds
    for (bx, by) in [(0.55, 0.16), (0.62, 0.10), (0.70, 0.20)]:
        cx, cy = x0 + w * bx, y0 + h * by
        d.arc([cx - 5, cy - 3, cx, cy + 3], 200, 330, fill=(60, 50, 44), width=1)
        d.arc([cx, cy - 3, cx + 5, cy + 3], 210, 340, fill=(60, 50, 44), width=1)


def sc_gambia(img, d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    ground_y = y0 + int(h * 0.66)
    vgrad(img, (x0, y0, x1, ground_y), (140, 196, 232), (214, 236, 246))
    glow(img, x0 + w * 0.82, y0 + int(h * 0.2), int(h * 0.4), (255, 226, 130), 100)
    d.ellipse([x0 + w * 0.82 - 11, y0 + int(h * 0.2) - 11,
               x0 + w * 0.82 + 11, y0 + int(h * 0.2) + 11], fill=(255, 232, 140))
    vgrad(img, (x0, ground_y, x1, y1), (196, 158, 104), (168, 128, 78))
    # polling table
    tx = x0 + w * 0.30
    d.rectangle([tx, ground_y - 16, tx + w * 0.34, ground_y - 10], fill=(110, 78, 50))
    d.rectangle([tx + 4, ground_y - 10, tx + 9, ground_y + 14], fill=(88, 62, 40))
    d.rectangle([tx + w * 0.34 - 9, ground_y - 10, tx + w * 0.34 - 4, ground_y + 14],
                fill=(88, 62, 40))
    # three marble drums on the table (coloured metal cylinders)
    for i, col in enumerate([(196, 48, 48), (44, 84, 168), (52, 148, 74)]):
        dx = tx + 12 + i * int(w * 0.105)
        d.rectangle([dx, ground_y - 34, dx + 20, ground_y - 16], fill=col)
        d.rectangle([dx, ground_y - 34, dx + 6, ground_y - 16], fill=shade(col, 1.3))
        d.ellipse([dx, ground_y - 38, dx + 20, ground_y - 30], fill=shade(col, 1.25))
        d.ellipse([dx + 7, ground_y - 36, dx + 13, ground_y - 32], fill=(30, 30, 34))
    # an official behind the table, a voter dropping a marble
    person(d, tx + w * 0.17, ground_y - 40, 34, (52, 60, 120))
    person(d, tx + w * 0.40, ground_y - 34, 40, (168, 60, 40))
    d.ellipse([tx + w * 0.40 + 4, ground_y - 52, tx + w * 0.40 + 9, ground_y - 47],
              fill=(240, 240, 240), outline=(120, 120, 120))
    # queue of voters
    cols = [(44, 110, 70), (150, 90, 160), (70, 120, 180), (190, 130, 40),
            (120, 70, 50), (60, 150, 150)]
    for i, col in enumerate(cols):
        person(d, x0 + w * (0.06 + i * 0.038), ground_y - 26 + (i % 2) * 3,
               34, col)
    # Gambian flag on a pole at right
    fx = x0 + w * 0.90
    d.line([fx, y0 + 6, fx, ground_y + 8], fill=(70, 70, 74), width=2)
    fw, fh = 34, 22
    fy = y0 + 8
    d.rectangle([fx, fy, fx + fw, fy + fh // 3], fill=(206, 44, 44))
    d.rectangle([fx, fy + fh // 3 + 2, fx + fw, fy + 2 * fh // 3 - 2],
                fill=(44, 84, 168))
    d.rectangle([fx, fy + 2 * fh // 3, fx + fw, fy + fh], fill=(52, 148, 74))


def sc_eisenkot(img, d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    vgrad(img, box, (238, 240, 246), (206, 212, 226))
    cx, cy = x0 + w // 2, y0 + int(h * 0.94)
    R = int(min(w * 0.40, h * 0.76))
    glow(img, cx, cy - int(R * 0.35), R, (196, 208, 236), 65)
    # floor shading under the arc
    d.ellipse([cx - R - 14, cy - 7, cx + R + 14, cy + 9], fill=(188, 196, 212))
    d.ellipse([cx - R - 6, cy - 5, cx + R + 6, cy + 6], fill=(200, 207, 220))
    # seat arc: 120 seats — Eisenkot 48 (blue), Arab-led 19 (green),
    # Netanyahu 53 (dark red), drawn as dots on concentric arcs.
    groups = [(48, (36, 84, 168)), (19, (52, 148, 96)), (53, (158, 44, 44))]
    seats = []
    for count, col in groups:
        seats += [(col)] * count
    idx = 0
    jrnd = random.Random(31)
    rows = [(R, 30), (R - 15, 30), (R - 30, 30), (R - 45, 30)]
    for r, per in rows:
        for i in range(per):
            if idx >= len(seats):
                break
            ang = math.pi * (i + 0.5) / per
            sx = cx + r * math.cos(ang)
            sy = cy - r * math.sin(ang)
            col = shade(seats[idx], jrnd.uniform(0.88, 1.12))
            d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=col,
                      outline=shade(col, 0.75))
            idx += 1
    # podium silhouette
    d.rectangle([cx - 26, cy - 6, cx + 26, cy + 4], fill=(44, 48, 60))
    d.polygon([(cx - 26, cy - 6), (cx + 26, cy - 6), (cx + 18, cy - 22),
               (cx - 18, cy - 22)], fill=(58, 63, 78))
    # legend — split to the lower corners, clear of arc and podium
    ly = y0 + int(h * 0.55)
    lx = x0 + 8
    for label, col in [("EISENKOT 48", (36, 84, 168)),
                       ("ARAB-LED 19", (52, 148, 96))]:
        d.ellipse([lx, ly + 1, lx + 8, ly + 9], fill=col)
        d.text((lx + 12, ly), label, font=F_MAP, fill=INK)
        lx += int(tw(label, F_MAP)) + 18
    label, col = ("NETANYAHU 53", (158, 44, 44))
    lx = x1 - 10 - int(tw(label, F_MAP)) - 12
    d.ellipse([lx, ly + 1, lx + 8, ly + 9], fill=col)
    d.text((lx + 12, ly), label, font=F_MAP, fill=INK)
    d.text((x1 - int(tw("61 TO GOVERN", F_MAP)) - 10, y0 + 6),
           "61 TO GOVERN", font=F_MAP, fill=ACCENT_D)


def sc_riyadh(img, d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    vgrad(img, box, (14, 20, 48), (52, 44, 84))
    stars(d, (x0, y0, x1, y0 + int(h * 0.55)), n=34, seed=11)
    # crescent moon
    mx, my = x0 + w * 0.86, y0 + h * 0.2
    d.ellipse([mx - 9, my - 9, mx + 9, my + 9], fill=(238, 240, 220))
    d.ellipse([mx - 3, my - 10, mx + 12, my + 8], fill=(20, 26, 56))
    # skyline
    base = y1
    rnd = random.Random(12)
    bx = x0
    while bx < x1:
        bw = rnd.randint(12, 26)
        bh = rnd.randint(int(h * 0.25), int(h * 0.55))
        col = (16, 20, 34)
        d.rectangle([bx, base - bh, bx + bw, base], fill=col)
        for _ in range(4):
            wx = rnd.uniform(bx + 2, bx + bw - 4)
            wy = rnd.uniform(base - bh + 3, base - 5)
            d.rectangle([wx, wy, wx + 2, wy + 3], fill=(250, 214, 120))
        bx += bw + rnd.randint(1, 4)
    # missile trail + intercept burst
    sx, sy = x0 + w * 0.16, y1 - 4
    ex, ey = x0 + w * 0.58, y0 + h * 0.30
    for t in [i / 22 for i in range(23)]:
        px = sx + (ex - sx) * t
        py = sy + (ey - sy) * t - math.sin(t * math.pi) * h * 0.22
        d.ellipse([px - 1.6, py - 1.6, px + 1.6, py + 1.6], fill=(255, 190, 90))
    glow(img, ex, ey, int(h * 0.34), (255, 170, 60), 110)
    for a in range(0, 360, 30):
        r1, r2 = 4, 13 + (a % 60 == 0) * 5
        d.line([ex + r1 * math.cos(math.radians(a)), ey + r1 * math.sin(math.radians(a)),
                ex + r2 * math.cos(math.radians(a)), ey + r2 * math.sin(math.radians(a))],
               fill=(255, 226, 140), width=2)
    d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(255, 244, 200))


def sc_gaza(img, d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    vgrad(img, box, (96, 110, 128), (168, 178, 188))
    # storm clouds
    for (cx, cy, r) in [(0.16, 0.10, 30), (0.42, 0.06, 38), (0.70, 0.10, 34),
                        (0.92, 0.05, 26)]:
        d.ellipse([x0 + w * cx - r, y0 + h * cy - r * 0.5,
                   x0 + w * cx + r, y0 + h * cy + r * 0.5], fill=(74, 84, 98))
        d.ellipse([x0 + w * cx - r, y0 + h * cy - r * 0.5,
                   x0 + w * cx + r, y0 + h * cy + r * 0.5], outline=(60, 70, 84))
    ground = y0 + int(h * 0.62)
    vgrad(img, (x0, ground, x1, y1), (104, 96, 84), (78, 70, 60))
    # tent rows (two-tone triangles), some sagging/flooded
    rnd = random.Random(13)
    for row, (ty, s) in enumerate([(0.60, 0.9), (0.76, 1.1), (0.90, 1.3)]):
        n = 7 - row
        for i in range(n):
            tx = x0 + w * (0.04 + i * (0.92 / n)) + rnd.uniform(-2, 2)
            tw_ = w * 0.10 * s
            th = h * 0.20 * s
            base_y = y0 + h * ty + th
            col = [(196, 188, 168), (168, 176, 184), (188, 172, 150)][(i + row) % 3]
            d.polygon([(tx, base_y), (tx + tw_ / 2, base_y - th),
                       (tx + tw_, base_y)], fill=col)
            d.polygon([(tx + tw_ / 2, base_y - th), (tx + tw_, base_y),
                       (tx + tw_ / 2, base_y)], fill=shade(col, 0.78))
            d.line([tx + tw_ / 2, base_y - th, tx + tw_ / 2, base_y],
                   fill=shade(col, 0.6), width=1)
    rain(d, (x0, y0 + int(h * 0.2), x1, y1), n=70, seed=14)
    # puddles
    for (px, py, pr) in [(0.2, 0.93, 22), (0.55, 0.96, 30), (0.85, 0.92, 20)]:
        d.ellipse([x0 + w * px - pr, y0 + h * py - 3, x0 + w * px + pr,
                   y0 + h * py + 3], fill=(150, 168, 184))


def sc_reko(img, d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    vgrad(img, (x0, y0, x1, y0 + int(h * 0.6)), (250, 208, 140), (244, 226, 180))
    glow(img, x0 + w * 0.14, y0 + h * 0.16, int(h * 0.4), (255, 220, 140), 90)
    # rocky hills
    d.polygon([(x0, y0 + h * 0.55), (x0 + w * 0.25, y0 + h * 0.34),
               (x0 + w * 0.5, y0 + h * 0.55)], fill=(176, 138, 96))
    d.polygon([(x0 + w * 0.45, y0 + h * 0.55), (x0 + w * 0.72, y0 + h * 0.30),
               (x1, y0 + h * 0.55)], fill=(160, 122, 84))
    vgrad(img, (x0, y0 + int(h * 0.55), x1, y1), (222, 188, 132), (196, 158, 104))
    gy = y0 + int(h * 0.78)
    # camp: containers + tents + gate
    for i, col in enumerate([(178, 92, 60), (84, 110, 140), (120, 140, 96)]):
        cx = x0 + w * (0.10 + i * 0.16)
        d.rectangle([cx, gy - 14, cx + w * 0.13, gy], fill=col)
        d.rectangle([cx, gy - 14, cx + w * 0.13, gy - 10], fill=shade(col, 1.18))
    for i in range(3):
        tx = x0 + w * (0.60 + i * 0.12)
        d.polygon([(tx, gy), (tx + w * 0.05, gy - 13), (tx + w * 0.10, gy)],
                  fill=(226, 218, 196))
        d.polygon([(tx + w * 0.05, gy - 13), (tx + w * 0.10, gy),
                   (tx + w * 0.05, gy)], fill=(198, 188, 164))
    # helicopter silhouette
    hx, hy = x0 + w * 0.68, y0 + h * 0.22
    d.ellipse([hx - 13, hy - 5, hx + 13, hy + 5], fill=(40, 42, 48))
    d.polygon([(hx + 10, hy - 2), (hx + 30, hy - 6), (hx + 30, hy - 1),
               (hx + 11, hy + 2)], fill=(40, 42, 48))
    d.line([hx - 18, hy - 9, hx + 18, hy - 9], fill=(40, 42, 48), width=2)
    d.line([hx + 30, hy - 10, hx + 30, hy - 2], fill=(40, 42, 48), width=2)
    # dust plume at the gate
    for i in range(5):
        r = 4 + i * 2.2
        d.ellipse([x0 + w * 0.52 + i * 5 - r, gy - 8 - i * 4 - r * 0.6,
                   x0 + w * 0.52 + i * 5 + r, gy - 8 - i * 4 + r * 0.6],
                  fill=lerp((206, 178, 138), (232, 210, 170), i / 4))


def sc_mi6(img, d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    vgrad(img, (x0, y0, x1, y0 + int(h * 0.7)), (58, 62, 96), (196, 120, 92))
    glow(img, x0 + w * 0.7, y0 + h * 0.55, int(h * 0.4), (240, 150, 90), 70)
    base = y0 + int(h * 0.78)
    col = (24, 26, 38)
    # Thames
    vgrad(img, (x0, base, x1, y1), (40, 62, 92), (26, 42, 64))
    # skyline: clock tower, dome, wheel, blocks
    d.rectangle([x0 + w * 0.10, base - h * 0.52, x0 + w * 0.16, base], fill=col)
    d.polygon([(x0 + w * 0.10, base - h * 0.52), (x0 + w * 0.13, base - h * 0.62),
               (x0 + w * 0.16, base - h * 0.52)], fill=col)
    d.rectangle([x0 + w * 0.115, base - h * 0.47, x0 + w * 0.145, base - h * 0.40],
                fill=(250, 226, 150))
    d.pieslice([x0 + w * 0.30, base - h * 0.44, x0 + w * 0.46, base - h * 0.10],
               180, 360, fill=col)
    d.rectangle([x0 + w * 0.36, base - h * 0.48, x0 + w * 0.40, base - h * 0.40],
                fill=col)
    wx, wy, wr = x0 + w * 0.60, base - h * 0.30, int(h * 0.26)
    d.ellipse([wx - wr, wy - wr, wx + wr, wy + wr], outline=(30, 32, 44), width=3)
    for a in range(0, 180, 30):
        d.line([wx, wy, wx + wr * math.cos(math.radians(a)),
                wy - wr * math.sin(math.radians(a))], fill=(30, 32, 44), width=1)
        d.line([wx, wy, wx - wr * math.cos(math.radians(a)),
                wy - wr * math.sin(math.radians(a))], fill=(30, 32, 44), width=1)
    d.rectangle([wx - 2, wy, wx + 2, base], fill=col)
    bx = x0 + w * 0.78
    rnd = random.Random(15)
    while bx < x1 - 8:
        bw = rnd.randint(10, 18)
        bh = rnd.randint(int(h * 0.2), int(h * 0.42))
        d.rectangle([bx, base - bh, bx + bw, base], fill=col)
        for _ in range(3):
            wx = rnd.uniform(bx + 2, bx + bw - 4)
            wy = rnd.uniform(base - bh + 2, base - 6)
            d.rectangle([wx, wy, wx + 2, wy + 3], fill=(250, 214, 120))
        bx += bw + 3
    waves(d, (x0, base + 2, x1, y1), (40, 62, 92), n=12, seed=16)


def sc_finland(img, d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    vgrad(img, (x0, y0, x1, y0 + int(h * 0.55)), (52, 72, 110), (120, 148, 186))
    stars(d, (x0, y0, x1, y0 + int(h * 0.4)), n=22, seed=17)
    vgrad(img, (x0, y0 + int(h * 0.55), x1, y1), (226, 234, 244), (198, 210, 226))
    gy = y1
    # palace block
    px = x0 + w * 0.34
    d.rectangle([px, gy - h * 0.52, px + w * 0.32, gy], fill=(226, 220, 204))
    d.rectangle([px, gy - h * 0.52, px + w * 0.32, gy - h * 0.46],
                fill=(206, 198, 180))
    d.polygon([(px - 4, gy - h * 0.52), (px + w * 0.16, gy - h * 0.64),
               (px + w * 0.32 + 4, gy - h * 0.52)], fill=(90, 96, 110))
    rnd = random.Random(18)
    for r in range(2):
        for c in range(5):
            wx = px + 8 + c * (w * 0.32 - 14) / 4
            wy = gy - h * 0.42 + r * h * 0.16
            d.rectangle([wx, wy, wx + 6, wy + 8], fill=(250, 216, 130))
    # flag pole + Finnish flag
    fx = x0 + w * 0.16
    d.line([fx, gy - h * 0.78, fx, gy], fill=(60, 64, 72), width=2)
    d.rectangle([fx, gy - h * 0.78, fx + 30, gy - h * 0.78 + 19], fill=(245, 245, 248))
    d.rectangle([fx + 8, gy - h * 0.78, fx + 13, gy - h * 0.78 + 19],
                fill=(36, 72, 150))
    d.rectangle([fx, gy - h * 0.78 + 7, fx + 30, gy - h * 0.78 + 12],
                fill=(36, 72, 150))
    # pines + candle dots
    for (tx, s) in [(0.06, 0.5), (0.78, 0.62), (0.88, 0.44)]:
        cx = x0 + w * tx
        for i in range(3):
            ww = (16 - i * 4) * s + 6
            ty = gy - (10 + i * 9) * s - 4
            d.polygon([(cx - ww, ty), (cx + ww, ty), (cx, ty - 12 * s - 4)],
                      fill=(38, 74, 56))
        d.rectangle([cx - 1, gy - 6, cx + 1, gy], fill=(80, 62, 44))
    for i in range(6):
        cx = x0 + w * (0.24 + i * 0.11)
        glow(img, cx, gy - 3, 7, (255, 190, 90), 70)
        d.ellipse([cx - 1, gy - 5, cx + 1, gy - 1], fill=(255, 214, 120))


def sc_forthood(img, d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    vgrad(img, (x0, y0, x1, y0 + int(h * 0.62)), (240, 168, 104), (246, 214, 164))
    glow(img, x0 + w * 0.5, y0 + h * 0.5, int(h * 0.45), (255, 200, 110), 80)
    gy = y0 + int(h * 0.86)
    vgrad(img, (x0, gy - int(h * 0.1), x1, y1), (150, 132, 96), (128, 110, 80))
    # garrison building (long, low, shaded roof)
    bx = x0 + w * 0.08
    d.rectangle([bx, gy - h * 0.34, bx + w * 0.52, gy], fill=(196, 178, 152))
    d.polygon([(bx - 4, gy - h * 0.34), (bx + w * 0.26, gy - h * 0.46),
               (bx + w * 0.52 + 4, gy - h * 0.34)], fill=(120, 88, 66))
    rnd = random.Random(19)
    for c in range(6):
        wx = bx + 8 + c * (w * 0.52 - 16) / 5
        d.rectangle([wx, gy - h * 0.26, wx + 7, gy - h * 0.12],
                    fill=(70, 74, 84))
    d.rectangle([bx + w * 0.24, gy - h * 0.20, bx + w * 0.28, gy],
                fill=(88, 70, 54))
    # flag pole, flag at half-mast
    fx = x0 + w * 0.76
    d.line([fx, y0 + 4, fx, gy + 2], fill=(70, 70, 74), width=2)
    fy = y0 + h * 0.30
    fw, fh = 30, 17
    for i in range(5):
        col = (178, 44, 52) if i % 2 == 0 else (240, 240, 240)
        d.rectangle([fx, fy + i * fh / 5, fx + fw, fy + (i + 1) * fh / 5], fill=col)
    d.rectangle([fx, fy, fx + 13, fy + fh * 0.55], fill=(44, 56, 110))
    # trees
    for tx in [x0 + w * 0.66, x0 + w * 0.90]:
        d.ellipse([tx - 10, gy - h * 0.30, tx + 10, gy - h * 0.08],
                  fill=(74, 96, 58))
        d.rectangle([tx - 1, gy - h * 0.10, tx + 1, gy], fill=(90, 70, 50))


def sc_wallstreet(img, d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    vgrad(img, box, (10, 16, 40), (30, 44, 84))
    stars(d, (x0, y0, x1, y0 + int(h * 0.3)), n=16, seed=20)
    rnd = random.Random(21)
    bx = x0
    while bx < x1:
        bw = rnd.randint(13, 24)
        bh = rnd.randint(int(h * 0.35), int(h * 0.8))
        d.rectangle([bx, y1 - bh, bx + bw, y1], fill=(18, 24, 44))
        for _ in range(7):
            wx = rnd.uniform(bx + 2, bx + bw - 4)
            wy = rnd.uniform(y1 - bh + 3, y1 - 5)
            col = (250, 214, 120) if rnd.random() < 0.7 else (170, 210, 250)
            d.rectangle([wx, wy, wx + 2, wy + 3], fill=col)
        bx += bw + rnd.randint(1, 3)
    # the 23/5 clock
    cx, cy, r = x0 + w * 0.72, y0 + h * 0.36, int(h * 0.30)
    glow(img, cx, cy, r + 12, (120, 180, 255), 60)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(16, 26, 52),
              outline=(240, 240, 240), width=2)
    for a in range(0, 360, 30):
        x_ = cx + (r - 4) * math.cos(math.radians(a))
        y_ = cy + (r - 4) * math.sin(math.radians(a))
        d.ellipse([x_ - 1, y_ - 1, x_ + 1, y_ + 1], fill=(240, 240, 240))
    d.line([cx, cy, cx + r * 0.45, cy - r * 0.4], fill=(240, 240, 240), width=2)
    d.line([cx, cy, cx - r * 0.2, cy + r * 0.55], fill=(250, 120, 120), width=2)
    label = "23/5"
    d.text((x0 + w * 0.06, y0 + h * 0.10), label, font=F_H1, fill=(255, 255, 255))
    d.text((x0 + w * 0.06, y0 + h * 0.10 + 32), "HOURS A DAY",
           font=F_MAP, fill=(190, 205, 235))


def sc_ecuador(img, d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    vgrad(img, (x0, y0, x1, y0 + int(h * 0.5)), (120, 138, 152), (168, 178, 182))
    # mountain slope
    d.polygon([(x0, y1), (x0, y0 + h * 0.30), (x0 + w * 0.55, y0 + h * 0.12),
               (x1, y0 + h * 0.42), (x1, y1)], fill=(88, 108, 76))
    d.polygon([(x0, y0 + h * 0.30), (x0 + w * 0.55, y0 + h * 0.12),
               (x0 + w * 0.3, y0 + h * 0.5)], fill=(104, 124, 90))
    # mudflow wedge
    d.polygon([(x0 + w * 0.38, y0 + h * 0.30), (x0 + w * 0.52, y0 + h * 0.28),
               (x0 + w * 0.72, y1), (x0 + w * 0.44, y1)], fill=(128, 94, 62))
    d.polygon([(x0 + w * 0.44, y0 + h * 0.30), (x0 + w * 0.52, y0 + h * 0.28),
               (x0 + w * 0.66, y1), (x0 + w * 0.52, y1)], fill=(146, 110, 74))
    # houses on the slope, two tilted by the slide
    for (hx, hy, tilt) in [(0.16, 0.52, 0), (0.24, 0.62, 0), (0.60, 0.60, 6),
                            (0.80, 0.55, 0)]:
        cx, cy = x0 + w * hx, y0 + h * hy
        d.rectangle([cx, cy, cx + 16, cy + 11], fill=(226, 220, 204))
        d.polygon([(cx - 2, cy), (cx + 8, cy - 7 + tilt), (cx + 18, cy)],
                  fill=(168, 70, 54))
        d.rectangle([cx + 6, cy + 4, cx + 10, cy + 11], fill=(90, 70, 54))
    # river at the foot
    vgrad(img, (x0, y0 + int(h * 0.88), x1, y1), (96, 120, 128), (70, 94, 106))
    rain(d, box, n=54, seed=22, col=(206, 216, 226))


def sc_australia(img, d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    vgrad(img, box, (252, 168, 62), (238, 96, 44))
    glow(img, x0 + w * 0.30, y0 + h * 0.34, int(h * 0.55), (255, 210, 110), 120)
    d.ellipse([x0 + w * 0.30 - 15, y0 + h * 0.34 - 15, x0 + w * 0.30 + 15,
               y0 + h * 0.34 + 15], fill=(255, 236, 170))
    # heat shimmer lines
    rnd = random.Random(23)
    for _ in range(9):
        sx = rnd.uniform(x0 + 6, x1 - 26)
        sy = rnd.uniform(y0 + h * 0.55, y0 + h * 0.8)
        pts = [(sx + i * 3, sy - i * 2 + (2 if i % 2 else -2)) for i in range(7)]
        d.line(pts, fill=(255, 214, 150), width=1)
    gy = y0 + int(h * 0.84)
    vgrad(img, (x0, gy, x1, y1), (172, 84, 44), (140, 62, 34))
    # dry bush silhouettes
    for (tx, s) in [(0.10, 1.0), (0.55, 0.7), (0.86, 0.9)]:
        cx = x0 + w * tx
        d.line([cx, gy + 4, cx, gy - 12 * s], fill=(70, 44, 30), width=3)
        for a in (-0.7, -0.25, 0.2, 0.65):
            ex = cx + math.sin(a) * 15 * s
            ey = gy - 12 * s - math.cos(a) * 9 * s
            d.line([cx, gy - 12 * s, ex, ey], fill=(70, 44, 30), width=2)
            d.ellipse([ex - 4 * s, ey - 3 * s, ex + 4 * s, ey + 3 * s],
                      fill=(96, 58, 34))
    # thermometer
    tx = x0 + w * 0.68
    d.rounded_rectangle([tx, y0 + h * 0.10, tx + 9, y0 + h * 0.62], 4,
                        fill=(246, 240, 230), outline=(120, 60, 40))
    d.rectangle([tx + 3, y0 + h * 0.16, tx + 6, y0 + h * 0.58], fill=(214, 48, 40))
    d.ellipse([tx - 3, y0 + h * 0.56, tx + 12, y0 + h * 0.56 + 15],
              fill=(214, 48, 40))
    d.text((tx + 14, y0 + h * 0.12), "47\u00b0", font=F_KPI_S, fill=(255, 255, 255))


def sc_f1(img, d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    vgrad(img, (x0, y0, x1, y0 + int(h * 0.55)), (30, 34, 74), (104, 70, 110))
    stars(d, (x0, y0, x1, y0 + int(h * 0.3)), n=14, seed=24)
    # floodlight poles with glow cones
    for fx in [x0 + w * 0.12, x0 + w * 0.88]:
        d.line([fx, y1, fx, y0 + h * 0.16], fill=(24, 26, 36), width=3)
        d.rectangle([fx - 9, y0 + h * 0.10, fx + 9, y0 + h * 0.17],
                    fill=(24, 26, 36))
        glow(img, fx, y0 + h * 0.15, int(h * 0.3), (230, 236, 255), 60)
        for i in range(3):
            d.ellipse([fx - 7 + i * 6, y0 + h * 0.115, fx - 3 + i * 6,
                       y0 + h * 0.155], fill=(250, 250, 255))
    # track: sweeping dark band with lit edges
    ty = y0 + int(h * 0.62)
    d.polygon([(x0, y1), (x0, ty + 10), (x0 + w * 0.5, ty - 8), (x1, ty + 6),
               (x1, y1)], fill=(26, 28, 36))
    d.line([(x0, ty + 10), (x0 + w * 0.5, ty - 8), (x1, ty + 6)],
           fill=(240, 240, 240), width=2)
    d.line([(x0, ty + 22), (x0 + w * 0.5, ty + 4), (x1, ty + 18)],
           fill=(214, 48, 52), width=2)
    # car silhouette mid-track
    cx, cy = x0 + w * 0.44, ty + 2
    d.polygon([(cx - 34, cy), (cx - 20, cy - 7), (cx + 4, cy - 8),
               (cx + 26, cy - 3), (cx + 36, cy)], fill=(16, 16, 22))
    d.polygon([(cx - 36, cy - 4), (cx - 28, cy - 4), (cx - 28, cy),
               (cx - 36, cy)], fill=(16, 16, 22))
    d.polygon([(cx + 24, cy - 10), (cx + 36, cy - 10), (cx + 36, cy - 2),
               (cx + 26, cy - 2)], fill=(16, 16, 22))
    for wx in (cx - 22, cx + 20):
        d.ellipse([wx - 6, cy - 6, wx + 6, cy + 6], fill=(8, 8, 12))
        d.ellipse([wx - 2, cy - 2, wx + 2, cy + 2], fill=(90, 90, 100))
    glow(img, cx, cy - 4, 26, (255, 120, 90), 40)
    # chequered flag, top right area
    fx, fy = x0 + w * 0.60, y0 + h * 0.08
    d.line([fx, fy, fx, fy + 22], fill=(220, 220, 220), width=2)
    for r in range(3):
        for c in range(4):
            col = (240, 240, 240) if (r + c) % 2 == 0 else (20, 20, 24)
            d.rectangle([fx + c * 5, fy + r * 4, fx + (c + 1) * 5,
                         fy + (r + 1) * 4], fill=col)


def sc_chess(img, d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    vgrad(img, box, (64, 52, 44), (34, 28, 24))
    glow(img, x0 + w * 0.5, y0 + h * 0.3, int(h * 0.6), (220, 170, 100), 50)
    # board in perspective
    bx0, by0 = x0 + w * 0.16, y0 + h * 0.52
    bx1, by1 = x0 + w * 0.84, y1 - 2
    top_w = (bx1 - bx0) * 0.62
    tx0 = x0 + w * 0.5 - top_w / 2
    tx1 = x0 + w * 0.5 + top_w / 2
    ty = y0 + h * 0.30
    for r in range(4):
        t0 = r / 4
        t1 = (r + 1) / 4
        ya = ty + (by1 - ty) * t0 * t0 * 0.4 + (by0 - ty) * 0  # front rows lower
        ya = ty + (by1 - ty) * (t0 ** 1.4)
        yb = ty + (by1 - ty) * (t1 ** 1.4)
        xa0 = tx0 + (bx0 - tx0) * (t0 ** 1.4)
        xa1 = tx1 + (bx1 - tx1) * (t0 ** 1.4)
        xb0 = tx0 + (bx0 - tx0) * (t1 ** 1.4)
        xb1 = tx1 + (bx1 - tx1) * (t1 ** 1.4)
        for c in range(6):
            fx0 = xa0 + (xa1 - xa0) * c / 6
            fx1 = xa0 + (xa1 - xa0) * (c + 1) / 6
            gx0 = xb0 + (xb1 - xb0) * c / 6
            gx1 = xb0 + (xb1 - xb0) * (c + 1) / 6
            col = (232, 214, 178) if (r + c) % 2 == 0 else (110, 76, 50)
            d.polygon([(fx0, ya), (fx1, ya), (gx1, yb), (gx0, yb)], fill=col)
    # two kings: light (left) and dark (right)
    def king(cx, base_y, s, body, trim):
        d.polygon([(cx - 10 * s, base_y), (cx - 6 * s, base_y - 22 * s),
                   (cx + 6 * s, base_y - 22 * s), (cx + 10 * s, base_y)],
                  fill=body)
        d.rectangle([cx - 7 * s, base_y - 26 * s, cx + 7 * s, base_y - 22 * s],
                    fill=trim)
        d.rectangle([cx - 1.6 * s, base_y - 34 * s, cx + 1.6 * s,
                     base_y - 26 * s], fill=body)
        d.rectangle([cx - 4 * s, base_y - 31 * s, cx + 4 * s,
                     base_y - 28.4 * s], fill=body)
    king(x0 + w * 0.34, y0 + h * 0.60, 1.0, (238, 230, 214), (176, 128, 32))
    king(x0 + w * 0.66, y0 + h * 0.60, 1.0, (26, 24, 28), (150, 150, 160))


SCENES = {
    "hormuz": sc_hormuz, "gambia": sc_gambia, "eisenkot": sc_eisenkot,
    "riyadh": sc_riyadh, "gaza": sc_gaza, "reko": sc_reko, "mi6": sc_mi6,
    "finland": sc_finland, "forthood": sc_forthood,
    "wallstreet": sc_wallstreet, "ecuador": sc_ecuador,
    "australia": sc_australia, "f1": sc_f1, "chess": sc_chess,
}


def paint(img, key, box, amp=0.10):
    """Draw one scene, grain it, and CLIP it to its box: painters work
    on the full canvas (glows, plumes, track lines), so anything that
    spills outside the box is restored from the pre-scene snapshot —
    a scene can never bleed into a neighbouring strip."""
    snap = img.copy()
    SCENES[key](img, ImageDraw.Draw(img), box)
    region = img.crop(box).convert("RGB")
    noise = Image.effect_noise((box[2] - box[0], box[3] - box[1]),
                               30).convert("RGB")
    region = Image.blend(region, noise, amp)
    img.paste(snap, (0, 0))
    img.paste(region, (box[0], box[1]))

# ------------------------------------------------------------------ map
# Simplified continent polygons in map-cell coordinates (unit space,
# x: 0..1 west->east, y: 0..1 north->south). Pins are audited against
# these very polygons, so a pin can never sit in the ocean we draw.

LAND = [
    # North America
    [(0.02, 0.30), (0.10, 0.16), (0.20, 0.10), (0.28, 0.16), (0.27, 0.26),
     (0.22, 0.30), (0.23, 0.38), (0.19, 0.44), (0.15, 0.40), (0.10, 0.42),
     (0.05, 0.38)],
    # South America
    [(0.24, 0.52), (0.31, 0.50), (0.34, 0.60), (0.31, 0.74), (0.27, 0.86),
     (0.24, 0.74), (0.22, 0.60)],
    # Africa
    [(0.44, 0.34), (0.52, 0.30), (0.58, 0.36), (0.57, 0.50), (0.53, 0.66),
     (0.48, 0.72), (0.45, 0.58), (0.43, 0.44)],
    # Europe
    [(0.44, 0.14), (0.50, 0.08), (0.56, 0.12), (0.55, 0.20), (0.50, 0.24),
     (0.45, 0.22)],
    # Asia (incl. Middle East shoulder and SE Asia)
    [(0.56, 0.10), (0.68, 0.06), (0.82, 0.10), (0.90, 0.20), (0.86, 0.30),
     (0.80, 0.32), (0.79, 0.44), (0.75, 0.50), (0.72, 0.40), (0.66, 0.38),
     (0.64, 0.48), (0.60, 0.40), (0.575, 0.32), (0.548, 0.25), (0.552, 0.20)],
    # Indonesia / Papua smear
    [(0.74, 0.56), (0.82, 0.54), (0.88, 0.58), (0.82, 0.62), (0.75, 0.60)],
    # Australia
    [(0.80, 0.68), (0.90, 0.66), (0.94, 0.74), (0.90, 0.84), (0.82, 0.82),
     (0.79, 0.74)],
    # Japan
    [(0.90, 0.16), (0.93, 0.20), (0.91, 0.26), (0.88, 0.21)],
]

# story number -> TRUE location (x, y) in unit space; audited on land.
PINS = {
    1: (0.615, 0.335),   # Hormuz
    2: (0.455, 0.375),   # Gambia
    3: (0.575, 0.235),   # Israel
    4: (0.60, 0.315),    # Riyadh
    5: (0.568, 0.25),    # Gaza
    6: (0.655, 0.36),    # Reko Diq, Pakistan
    7: (0.475, 0.185),   # London
    8: (0.515, 0.115),   # Finland
    9: (0.155, 0.335),   # Fort Hood, Texas
    10: (0.235, 0.27),   # Wall Street
    11: (0.245, 0.545),  # Ecuador
    12: (0.865, 0.75),   # Australia
    13: (0.608, 0.348),  # Abu Dhabi
    14: (0.545, 0.20),   # Cyprus (chess final) — island dot
}

# Where pins are DRAWN when the true spots cluster too tightly to
# label (the Levant / Gulf cluster): the pin is parked nearby and a
# leader line runs back to the true city. Same device the field's
# own maps use.
DISPLAY = {
    1: (0.640, 0.316),
    3: (0.570, 0.212),
    4: (0.578, 0.308),
    5: (0.512, 0.278),
    6: (0.678, 0.356),
    7: (0.466, 0.180),
    8: (0.520, 0.098),
    13: (0.612, 0.386),
    14: (0.530, 0.190),
}


def point_in_poly(x, y, poly):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > y) != (yj > y)) and (
                x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def pin_on_land(x, y):
    if any(point_in_poly(x, y, p) for p in LAND):
        return True
    # Cyprus is drawn as an island dot, not a polygon
    return (x - 0.545) ** 2 + (y - 0.20) ** 2 < 0.012 ** 2


def sc_map(img, d, box):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    vgrad(img, box, (38, 96, 148), (22, 62, 104))
    # graticule
    for i in range(1, 6):
        gx = x0 + w * i / 6
        d.line([gx, y0, gx, y1], fill=(52, 112, 164), width=1)
    for i in range(1, 4):
        gy = y0 + h * i / 4
        d.line([x0, gy, x1, gy], fill=(52, 112, 164), width=1)
    land_col = (96, 158, 92)
    for poly in LAND:
        pts = [(x0 + px * w, y0 + py * h) for px, py in poly]
        d.polygon(pts, fill=land_col, outline=shade(land_col, 0.7))
    # Cyprus island dot
    d.ellipse([x0 + 0.545 * w - 3, y0 + 0.20 * h - 3, x0 + 0.545 * w + 3,
               y0 + 0.20 * h + 3], fill=land_col)
    # pins: leader lines first (for parked cluster pins), then discs
    for n, (px, py) in PINS.items():
        dx, dy = DISPLAY.get(n, (px, py))
        if (dx, dy) != (px, py):
            d.line([x0 + dx * w, y0 + dy * h, x0 + px * w, y0 + py * h],
                   fill=(235, 240, 245), width=1)
            d.ellipse([x0 + px * w - 1.5, y0 + py * h - 1.5,
                       x0 + px * w + 1.5, y0 + py * h + 1.5],
                      fill=(235, 240, 245))
    for n, (px, py) in PINS.items():
        dx, dy = DISPLAY.get(n, (px, py))
        cx, cy = x0 + dx * w, y0 + dy * h
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=ACCENT,
                  outline=WHITE, width=1)
        label = str(n)
        d.text((cx - tw(label, F_PIN) / 2, cy - 3.5), label, font=F_PIN,
               fill=WHITE)
    d.text((x0 + 5, y1 - 12), "WHERE THE STORIES ARE \u2014 PINS 1\u201314",
           font=F_MAP, fill=(220, 236, 250))


# ------------------------------------------------------------ page layout

def rule(d, y, x0=MARGIN, x1=W - MARGIN, col=RULE, wdt=1):
    d.line([x0, y, x1, y], fill=col, width=wdt)


def draw_text_block(d, lines, x, y, f, lh, col=INK):
    for i, ln in enumerate(lines):
        d.text((x, y + i * lh), ln, font=f, fill=col)
    return y + len(lines) * lh


def kicker_line(d, s, x, y, col=ACCENT_D):
    label = f"{s['n']} \u00b7 {s['region']} \u00b7 {s['topic']}"
    d.text((x, y), label, font=F_KICK, fill=col)
    src = s["sources"]
    d.text((W - MARGIN - tw(src, F_SRC) if x == MARGIN else
            x + 492 - tw(src, F_SRC), y + 1), src, font=F_SRC, fill=INK_SOFT)


def build():
    img = Image.new("RGBA", (W, H), PAPER + (255,))
    d = ImageDraw.Draw(img)

    # ---- masthead
    d.text((MARGIN, 4), stories.PAPER_NAME, font=F_NAME, fill=INK)
    d.text((MARGIN + 2, 46), "One drawn page \u00b7 Every story checked "
           "against the wires", font=F_SUB, fill=INK_SOFT)
    dr = stories.DAY_LINE
    d.text((W - MARGIN - tw(dr, F_DATE), 10), dr, font=F_DATE, fill=ACCENT_D)
    ps = stories.PAPER_SUB
    d.text((W - MARGIN - tw(ps, F_SUB), 30), ps, font=F_SUB, fill=INK_SOFT)
    rule(d, 58, col=INK, wdt=3)
    rule(d, 62, col=INK, wdt=1)

    # ---- timeline (directly under the masthead)
    ty = 68
    d.text((MARGIN, ty), "SUNDAY IN UTC", font=F_TL_T, fill=ACCENT_D)
    tx = MARGIN + tw("SUNDAY IN UTC", F_TL_T) + 14
    entries = stories.TIMELINE
    widths = [tw(t, F_TL_T) + 4 + tw(x, F_TL_X) for t, x in entries]
    total = sum(widths) + 18 * (len(entries) - 1)
    avail = W - MARGIN - tx
    assert total <= avail, f"timeline too wide: {total} > {avail}"
    gap = (avail - sum(widths)) / (len(entries) - 1)
    cx = tx
    for (t, x), wdt in zip(entries, widths):
        d.text((cx, ty), t, font=F_TL_T, fill=INK)
        d.text((cx + tw(t, F_TL_T) + 4, ty), x, font=F_TL_X, fill=INK_SOFT)
        cx += wdt + gap
    rule(d, 86)

    # ---- KPI strip (superscripts 1-6, story order)
    ky = 92
    cell_w = CW / 6
    for i, (sup, fig, label) in enumerate(stories.KPIS):
        x = MARGIN + i * cell_w
        if i:
            d.line([x - 8, ky + 2, x - 8, ky + 34], fill=RULE, width=1)
        d.text((x, ky), sup, font=F_KPI_S, fill=ACCENT)
        d.text((x + 11, ky - 3), fig, font=F_KPI_N, fill=INK)
        lab = fit(label, F_KPI_L, cell_w - 18, 1, f"KPI {sup} label")
        draw_text_block(d, lab, x + 11, ky + 23, F_KPI_L, 10, INK_SOFT)
    rule(d, 136)

    # ---- hero 1 (full width)
    h1 = stories.HEROES[0]
    paint(img, h1["scene"], (MARGIN, 140, W - MARGIN, 230))
    d = ImageDraw.Draw(img)
    d.rectangle([MARGIN, 140, W - MARGIN, 230], outline=shade(PAPER, 0.6))
    kicker_line(d, h1, MARGIN, 236)
    d.text((MARGIN, 248), h1["headline"], font=F_H1, fill=INK)
    brief = fit(h1["brief"], F_BRIEFH, 620, 4, "hero1 brief")
    draw_text_block(d, brief, MARGIN, 284, F_BRIEFH, 14)
    # WHY box, right of the brief
    wx = MARGIN + 640
    d.rectangle([wx, 282, W - MARGIN, 340], fill=PAPER_D)
    d.rectangle([wx, 282, wx + 4, 340], fill=ACCENT)
    d.text((wx + 12, 287), "WHY IT MATTERS", font=F_WHY_T, fill=ACCENT_D)
    why = fit(h1["why"], F_WHY, W - MARGIN - wx - 24, 3, "hero1 why")
    draw_text_block(d, why, wx + 12, 301, F_WHY, 13)
    rule(d, 346)

    # ---- heroes 2 and 3 (side by side)
    col_w = (CW - 8) // 2
    for j, hero in enumerate(stories.HEROES[1:]):
        x = MARGIN + j * (col_w + 8)
        paint(img, hero["scene"], (x, 352, x + col_w, 414))
        d = ImageDraw.Draw(img)
        d.rectangle([x, 352, x + col_w, 414], outline=shade(PAPER, 0.6))
        label = f"{hero['n']} \u00b7 {hero['region']} \u00b7 {hero['topic']}"
        d.text((x, 419), label, font=F_KICK, fill=ACCENT_D)
        src = hero["sources"]
        d.text((x + col_w - tw(src, F_SRC), 420), src, font=F_SRC,
               fill=INK_SOFT)
        hl = fit(hero["headline"], F_HH, col_w, 1, f"hero{hero['n']} headline")
        d.text((x, 431), hl[0], font=F_HH, fill=INK)
        brief = fit(hero["brief"], F_BRIEFH, col_w, 2, f"hero{hero['n']} brief")
        draw_text_block(d, brief, x, 459, F_BRIEFH, 13)
        # WHY strip: tint + accent bar (label lives in hero 1's box)
        d.rectangle([x, 489, x + col_w, 513], fill=PAPER_D)
        d.rectangle([x, 489, x + 4, 513], fill=ACCENT)
        why = fit(hero["why"], F_WHY, col_w - 24, 2, f"hero{hero['n']} why")
        draw_text_block(d, why, x + 12, 494, F_WHY, 11)
    rule(d, 519)

    # ---- cards grid: 11 cards + map, 4 cols x 3 rows
    cw_, ch_ = 243, 112
    cells = stories.CARDS + [None]  # last cell = map
    for idx, card in enumerate(cells):
        r, c = divmod(idx, 4)
        x = MARGIN + c * (cw_ + 6)
        y = 525 + r * (ch_ + 3)
        if card is None:
            snap = img.copy()
            sc_map(img, ImageDraw.Draw(img), (x, y, x + cw_, y + ch_))
            region = img.crop((x, y, x + cw_, y + ch_)).convert("RGB")
            noise = Image.effect_noise((cw_, ch_), 30).convert("RGB")
            region = Image.blend(region, noise, 0.05)
            img.paste(snap, (0, 0))
            img.paste(region, (x, y))
            d = ImageDraw.Draw(img)
            d.rectangle([x, y, x + cw_, y + ch_], outline=shade(PAPER, 0.6))
            continue
        paint(img, card["scene"], (x, y, x + cw_, y + 38))
        d = ImageDraw.Draw(img)
        d.rectangle([x, y, x + cw_, y + 38], outline=shade(PAPER, 0.6))
        lab = f"{card['n']} \u00b7 {card['region']} \u00b7 {card['topic']}"
        d.text((x, y + 41), lab, font=F_KICK_C, fill=ACCENT_D)
        src = card["sources"]
        d.text((x + cw_ - tw(src, F_SRC), y + 41), src, font=F_SRC,
               fill=INK_SOFT)
        hl = fit(card["headline"], F_CARD_H, cw_, 2, f"card{card['n']} headline")
        draw_text_block(d, hl, x, y + 52, F_CARD_H, 14)
        br = fit(card["brief"], F_CARD_B, cw_, 3, f"card{card['n']} brief")
        draw_text_block(d, br, x, y + 82, F_CARD_B, 10)
    rule(d, 873)

    # ---- ALSO block
    ay = 879
    d.text((MARGIN, ay), "ALSO TODAY", font=F_ALSO_T, fill=INK)
    c = stories.counts()
    tally = "IN FULL BY REGION: " + " \u00b7 ".join(
        f"{k} {v}" for k, v in c["regions"].items()) + f" = {c['carded']}"
    d.text((W - MARGIN - tw(tally, F_KPI_L), ay + 2), tally,
           font=F_KPI_L, fill=INK_SOFT)
    colw = (CW - 12) // 2
    for i, (region, text) in enumerate(stories.ALSO):
        col = i // 8
        row = i % 8
        x = MARGIN + col * (colw + 12)
        y = ay + 16 + row * 11
        num = f"{15 + i}"
        d.text((x, y), num, font=F_ALSO_R, fill=ACCENT)
        d.text((x + 16, y), region, font=F_ALSO_R, fill=BLUE)
        txoff = 16 + tw(region, F_ALSO_R) + 6
        line = fit(text, F_ALSO, colw - txoff, 1, f"also {15 + i}")[0]
        d.text((x + txoff, y - 1), line, font=F_ALSO, fill=INK)
    rule(d, 986)

    # ---- date-check footer
    fy = 991
    d.text((MARGIN, fy), "DATE CHECK", font=F_FOOT_B, fill=ACCENT_D)
    d.text((MARGIN, fy + 11), "NOT SUNDAY:", font=F_FOOT_B, fill=INK)
    items = stories.DATE_CHECK + [
        f"Tallies: {c['carded']} in full + {c['also']} also = {c['stories']}"]
    colw3 = (CW - 110) // 4
    for i, item in enumerate(items):
        col = i // 2
        row = i % 2
        x = MARGIN + 110 + col * colw3
        y = fy + row * 11
        line = fit(item, F_FOOT, colw3 - 8, 1, f"datecheck {i}")[0]
        d.text((x, y), line, font=F_FOOT, fill=INK_SOFT)

    return img


def audits(img):
    c = stories.counts()
    assert c["stories"] == 30 and c["carded"] == 14 and c["also"] == 16, c
    assert sum(c["regions"].values()) == 14, c
    assert c["n_regions"] == 9, c
    # pin audit: every TRUE pin on drawn land; every DRAWN pin clear
    # of the others (>= 9.8px apart in a 243x112 cell, discs r=5)
    for n, (px, py) in PINS.items():
        assert pin_on_land(px, py), f"pin {n} in the sea at {(px, py)}"
    pts = {n: (DISPLAY.get(n, p)[0] * 243, DISPLAY.get(n, p)[1] * 112)
           for n, p in PINS.items()}
    ns = sorted(pts)
    for i in range(len(ns)):
        for j in range(i + 1, len(ns)):
            (ax, ay), (bx, by) = pts[ns[i]], pts[ns[j]]
            dist = math.hypot(ax - bx, ay - by)
            assert dist >= 9.8, f"pins {ns[i]} and {ns[j]} overlap: {dist:.1f}px"
    # richness audit: hero bands must carry gradient-level colour counts
    rgb = img.convert("RGB")
    for (name, box) in [("hormuz", (16, 140, 1008, 230)),
                        ("gambia", (16, 352, 508, 414)),
                        ("eisenkot", (516, 352, 1008, 414))]:
        crop = rgb.crop(box)
        colours = len(crop.getcolors(1 << 24) or [])
        assert colours > 1500, f"{name} band too flat: {colours} colours"
    return c


def main():
    img = build()
    c = audits(img)
    out = img.convert("RGB")
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    out.save(path, optimize=True)
    size = os.path.getsize(path)
    assert size <= 1_048_576, f"entry.png over the 1 MiB cap: {size}"
    print(f"entry.png {size} bytes | stories={c['stories']} "
          f"carded={c['carded']} also={c['also']} regions={c['n_regions']} "
          f"tallies={c['regions']}")
    print("audits passed: tallies, pins on land, no pin overlaps, "
          "hero-band richness > 1500 colours")


if __name__ == "__main__":
    main()
