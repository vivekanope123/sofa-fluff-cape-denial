"""Sofa Fluff Denial: pairwise image judge entry.

A family-friendly 1024x1024 cartoon rendered from scratch with the
standard library (no PIL in the grader image): a tiny row-painter
fills a bytearray canvas and a hand-rolled PNG encoder writes
/output/entry.png. Story in one frame: the cushion cover worn as a
cape, fluff earmuffs, eyes shut, whistling — while a trail of paw
prints in the spilled stuffing leads straight to the sofa.
"""

import os
import random
import struct
import zlib
from math import cos, hypot, pi, sin, sqrt

SIZE = 1024
rows = [bytearray(SIZE * 3) for _ in range(SIZE)]


def paint(y, xa, xb, colour):
    if 0 <= y < SIZE:
        xa, xb = max(0, int(xa)), min(SIZE - 1, int(xb))
        if xb >= xa:
            rows[y][xa * 3:(xb + 1) * 3] = bytes(colour) * (xb - xa + 1)


def oval(cx, cy, rx, ry, colour):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        ratio = (y - cy) / ry
        if -1 <= ratio <= 1:
            reach = rx * sqrt(1 - ratio * ratio)
            paint(y, cx - reach, cx + reach, colour)


def slab(xa, ya, xb, yb, colour):
    for y in range(int(ya), int(yb) + 1):
        paint(y, xa, xb, colour)


def soft_box(xa, ya, xb, yb, corner, colour):
    slab(xa + corner, ya, xb - corner, yb, colour)
    slab(xa, ya + corner, xb, yb - corner, colour)
    for cx in (xa + corner, xb - corner):
        for cy in (ya + corner, yb - corner):
            oval(cx, cy, corner, corner, colour)


def polygon(points, colour):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        hits = []
        for (xa, ya), (xb, yb) in zip(points, points[1:] + points[:1]):
            if ya != yb and min(ya, yb) <= y < max(ya, yb):
                hits.append(xa + (xb - xa) * (y - ya) / (yb - ya))
        if len(hits) >= 2:
            paint(y, min(hits), max(hits), colour)


def brush(a, b, thickness, colour):
    n = max(2, int(hypot(b[0] - a[0], b[1] - a[1]) / 3))
    for i in range(n + 1):
        f = i / n
        oval(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f,
             thickness, thickness, colour)


def curve(cx, cy, rx, ry, start, stop, thickness, colour):
    last = None
    for i in range(41):
        ang = start + (stop - start) * i / 40
        here = (cx + rx * cos(ang), cy + ry * sin(ang))
        if last is not None:
            brush(last, here, thickness, colour)
        last = here


WHITE = (255, 252, 246)
SHADE = (205, 222, 233)


def stuffing(cx, cy, spread, n, seed, biggest=32):
    dice = random.Random(seed)
    puffs = []
    for _ in range(n):
        puffs.append((cx + dice.uniform(-spread, spread),
                      cy + dice.uniform(-spread, spread) * 0.42,
                      dice.uniform(biggest * 0.4, biggest)))
    for x, y, r in puffs:
        oval(x, y + r * 0.3, r, r * 0.75, SHADE)
    for x, y, r in puffs:
        oval(x, y, r, r * 0.82, WHITE)


TEAL = (43, 128, 128)
TEAL_DARK = (30, 96, 100)
TEAL_PALE = (84, 160, 156)
GOLD = (226, 168, 92)
GOLD_DEEP = (188, 126, 56)
CREAM = (249, 231, 196)
INK = (54, 40, 34)


def backdrop():
    for y in range(SIZE):
        if y < 716:
            f = y / 716
            paint(y, 0, SIZE - 1,
                  (int(222 - 26 * f), int(238 - 24 * f), int(240 - 18 * f)))
        else:
            paint(y, 0, SIZE - 1, (196, 152, 108))
    slab(0, 708, SIZE, 722, (240, 246, 244))
    # window with one curtain pulled crooked by the explosion
    soft_box(66, 84, 300, 356, 14, (250, 250, 246))
    slab(84, 102, 282, 338, (178, 220, 238))
    oval(232, 158, 34, 34, (250, 214, 110))
    slab(176, 102, 190, 338, (250, 250, 246))
    slab(84, 212, 282, 226, (250, 250, 246))
    polygon([(66, 84), (150, 84), (118, 356), (66, 356)], (232, 120, 110))
    polygon([(300, 84), (252, 84), (286, 300), (300, 356)], (232, 120, 110))
    stuffing(183, 352, 70, 8, seed=7, biggest=20)
    # bunting sagging on the right wall
    curve(760, 96, 210, 66, 0.15, pi - 0.15, 3, (120, 110, 100))
    for i, colour in enumerate([(232, 120, 110), (250, 200, 90),
                                (84, 160, 156), (240, 150, 180),
                                (250, 200, 90), (232, 120, 110)]):
        bx = 612 + i * 62
        by = 132 + 34 * sin(pi * (i + 0.5) / 6)
        polygon([(bx, by), (bx + 44, by), (bx + 22, by + 52)], colour)


def couch():
    slab(150, 806, 182, 866, (92, 64, 44))
    slab(842, 806, 874, 866, (92, 64, 44))
    soft_box(84, 302, 940, 640, 64, TEAL_DARK)
    soft_box(104, 320, 920, 622, 56, TEAL)
    soft_box(140, 348, 356, 596, 38, TEAL_PALE)   # surviving cushions
    soft_box(668, 348, 884, 596, 38, TEAL_PALE)
    soft_box(372, 348, 652, 596, 38, (24, 70, 74))  # the crater
    for cx in (248, 776):                          # cushion buttons
        oval(cx, 472, 12, 12, TEAL_DARK)
    soft_box(40, 452, 196, 824, 58, TEAL_DARK)     # arms, close crop
    soft_box(828, 452, 984, 824, 58, TEAL_DARK)
    soft_box(60, 472, 178, 640, 46, TEAL)
    soft_box(846, 472, 964, 640, 46, TEAL)
    slab(84, 640, 940, 824, TEAL_DARK)
    soft_box(84, 640, 940, 724, 34, TEAL)
    soft_box(196, 612, 392, 712, 32, TEAL_PALE)    # seats either side
    soft_box(632, 612, 828, 712, 32, TEAL_PALE)
    oval(512, 668, 128, 58, (16, 52, 56))
    # ripped seam stitching around the crater
    for i in range(13):
        ang = pi * i / 12
        x, y = 512 + 138 * cos(ang), 600 - 96 * sin(ang)
        brush((x - 9, y - 9), (x + 9, y + 9), 3, (240, 240, 230))
    for a, b, c in (((404, 620), (330, 540), (438, 566)),
                    ((620, 620), (694, 540), (586, 566))):
        polygon([a, b, c], (250, 200, 90))         # torn lining flaps
    stuffing(512, 656, 168, 30, seed=17, biggest=40)
    stuffing(250, 664, 84, 12, seed=18, biggest=28)
    stuffing(778, 664, 84, 12, seed=19, biggest=28)
    stuffing(118, 486, 46, 9, seed=20, biggest=24)
    stuffing(906, 486, 46, 9, seed=21, biggest=24)


def retriever():
    # cushion-cover cape, mustard with polka dots, tied at the neck
    polygon([(512, 452), (252, 796), (772, 796)], (250, 200, 90))
    polygon([(512, 452), (252, 796), (392, 796)], (238, 182, 74))
    dice = random.Random(5)
    for _ in range(34):
        y = dice.uniform(540, 772)
        half = (y - 452) * 0.76
        oval(512 + dice.uniform(-half, half), y, 12, 12, (232, 120, 110))
    curve(676, 736, 74, 48, -0.5, 2.4, 18, GOLD_DEEP)  # tail over cape
    stuffing(738, 700, 15, 5, seed=27, biggest=17)
    oval(512, 700, 170, 104, GOLD_DEEP)            # haunches
    oval(512, 692, 158, 96, GOLD)
    oval(512, 574, 124, 146, GOLD)                 # body
    oval(512, 600, 78, 108, CREAM)
    # left paw raised onto the surviving cushion, very casual
    brush((452, 590), (386, 636), 30, GOLD_DEEP)
    brush((452, 586), (390, 630), 25, GOLD)
    oval(372, 642, 42, 25, GOLD_DEEP)
    oval(372, 636, 38, 22, GOLD)
    for toe in (-14, 0, 14):
        brush((372 + toe, 626), (372 + toe, 640), 3, GOLD_DEEP)
    soft_box(538, 616, 590, 790, 24, GOLD_DEEP)    # right leg planted
    soft_box(544, 620, 584, 784, 20, GOLD)
    oval(564, 792, 40, 19, GOLD_DEEP)
    oval(564, 788, 36, 16, GOLD)
    oval(388, 440, 48, 98, GOLD_DEEP)              # ears
    oval(636, 440, 48, 98, GOLD_DEEP)
    oval(512, 398, 128, 112, GOLD)                 # head, chin up
    oval(512, 452, 68, 47, CREAM)
    oval(512, 428, 27, 19, INK)
    oval(503, 421, 8, 5, (130, 110, 98))
    oval(536, 470, 13, 16, INK)                    # whistling mouth
    oval(536, 470, 7, 10, (150, 80, 80))
    for ex in (458, 566):                          # eyes shut, smug
        curve(ex, 386, 27, 18, pi * 1.08, pi * 1.92, 7, INK)
        curve(ex, 348, 28, 15, pi * 1.15, pi * 1.85, 6, GOLD_DEEP)
    oval(422, 440, 21, 13, (240, 182, 140))
    oval(602, 440, 21, 13, (240, 182, 140))
    stuffing(362, 356, 26, 10, seed=28, biggest=25)  # fluff earmuffs
    stuffing(662, 356, 26, 10, seed=29, biggest=25)
    stuffing(512, 300, 52, 10, seed=30, biggest=24)  # small tuft on top
    # cape knot bow under the chin
    polygon([(512, 502), (462, 478), (466, 526)], (232, 120, 110))
    polygon([(512, 502), (562, 478), (558, 526)], (232, 120, 110))
    oval(512, 502, 15, 15, (206, 92, 84))
    # whistled notes drifting up to the right
    for nx, ny, s in ((668, 428, 1.0), (726, 366, 1.25), (796, 296, 1.5)):
        oval(nx, ny, 15 * s, 11 * s, INK)
        brush((nx + 13 * s, ny), (nx + 13 * s, ny - 52 * s), 4, INK)
        polygon([(nx + 13 * s, ny - 52 * s), (nx + 40 * s, ny - 40 * s),
                 (nx + 13 * s, ny - 28 * s)], INK)


def evidence():
    for sx, flip in ((352, 1), (672, -1)):         # springs by his sides
        pts = [(sx + flip * (22 if i % 2 else -22), 668 - i * 28)
               for i in range(5)]
        for a, b in zip(pts, pts[1:]):
            brush(a, b, 6, (128, 134, 142))
        stuffing(pts[-1][0], pts[-1][1] - 10, 14, 4, seed=sx, biggest=17)
    stuffing(512, 902, 330, 30, seed=37, biggest=38)  # floor drift
    stuffing(196, 842, 110, 14, seed=38, biggest=30)
    stuffing(828, 848, 110, 14, seed=39, biggest=30)
    # paw prints pressed into the drift, leading to the sofa
    for i, (px, py) in enumerate(((250, 972), (330, 928), (292, 884),
                                  (384, 856), (356, 818))):
        oval(px, py, 17, 12, (196, 212, 224))
        for toe in (-13, -4, 5, 14):
            oval(px + toe, py - 15 - (6 if abs(toe) < 8 else 0),
                 6, 8, (196, 212, 224))
    oval(884, 918, 42, 42, (206, 64, 58))          # untouched red ball
    curve(884, 918, 42, 42, 2.6, 4.4, 6, (240, 150, 140))
    stuffing(884, 882, 26, 5, seed=40, biggest=16)
    dice = random.Random(41)                       # fluff still falling
    for _ in range(80):
        x, y, r = dice.uniform(40, 984), dice.uniform(50, 680), dice.uniform(3, 9)
        oval(x, y, r, r * 0.8, WHITE)


def encode(path):
    body = b"".join(b"\x00" + bytes(row) for row in rows)

    def block(tag, payload):
        return (struct.pack(">I", len(payload)) + tag + payload
                + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF))

    data = (b"\x89PNG\r\n\x1a\n"
            + block(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
            + block(b"IDAT", zlib.compress(body, 9))
            + block(b"IEND", b""))
    assert len(data) <= 1048576, len(data)
    with open(path, "wb") as handle:
        handle.write(data)
    return len(data)


def main():
    backdrop()
    couch()
    retriever()
    evidence()
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(folder, exist_ok=True)
    print("entry.png", SIZE, "x", SIZE, encode(os.path.join(folder, "entry.png")), "bytes")


if __name__ == "__main__":
    main()
