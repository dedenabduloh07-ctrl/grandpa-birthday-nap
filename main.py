"""Grandpa napping through his own birthday surprise (revised after viewing a first render). Finisher pass: PNG verified 1024x1024.

Flat, bold illustration drawn deterministically with the standard
library only: a tiny raster canvas (rect / ellipse / polygon / thick
line) encoded as a 1024x1024 PNG via zlib. The joke in one glance:
grandpa asleep in his armchair, centre frame, while family, cake,
balloons and bunting burst around him.
"""
import os
import struct
import zlib
from math import cos, sin, pi
from pathlib import Path

W = H = 1024
INK = (43, 32, 48)


class Canvas:
    def __init__(self, bg):
        self.px = bytearray(bytes(bg) * (W * H))

    def _set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        x0, x1 = max(0, int(x0)), min(W, int(x1))
        row = bytes(c) * max(0, x1 - x0)
        for y in range(max(0, int(y0)), min(H, int(y1))):
            i = (y * W + x0) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = rx * (1 - t * t) ** 0.5
            self.rect(cx - dx, y, cx + dx, y + 1, c)

    def circle(self, cx, cy, r, c):
        self.ellipse(cx, cy, r, r, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            nodes = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for a, b in zip(nodes[::2], nodes[1::2]):
                self.rect(a, y, b, y + 1, c)

    def line(self, x0, y0, x1, y1, w, c):
        steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(steps + 1):
            t = i / steps
            self.circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2, c)

    def arc(self, cx, cy, r, a0, a1, w, c):
        steps = 60
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            p = (cx + r * cos(a), cy + r * sin(a))
            if prev:
                self.line(prev[0], prev[1], p[0], p[1], w, c)
            prev = p

    def png(self):
        raw = b"".join(b"\x00" + bytes(self.px[y * W * 3:(y + 1) * W * 3])
                       for y in range(H))

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
                + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def balloon(cv, x, y, c):
    cv.line(x, y + 70, x - 12, y + 190, 4, INK)
    cv.ellipse(x, y, 58, 72, INK)
    cv.ellipse(x, y, 52, 66, c)
    cv.ellipse(x - 18, y - 24, 14, 22, (255, 255, 255))


def person(cv, x, y, skin, shirt, hat, arm_up=True):
    # legs, body, head, party hat, one arm frozen mid-cheer
    cv.rect(x - 34, y + 150, x - 6, y + 300, (58, 62, 96))
    cv.rect(x + 8, y + 150, x + 36, y + 300, (58, 62, 96))
    cv.ellipse(x, y + 110, 58, 82, INK)
    cv.ellipse(x, y + 110, 52, 76, shirt)
    if arm_up:
        cv.line(x + 44, y + 80, x + 104, y - 30, 26, shirt)
        cv.circle(x + 108, y - 38, 17, skin)
    else:
        cv.line(x - 44, y + 80, x - 100, y + 150, 26, shirt)
        cv.circle(x - 104, y + 156, 17, skin)
    cv.circle(x, y, 46, INK)
    cv.circle(x, y, 41, skin)
    cv.poly([(x - 34, y - 34), (x + 34, y - 34), (x + 6, y - 118)], hat)
    cv.circle(x + 6, y - 122, 13, (255, 240, 180))
    # wide eyes, open shouting mouth
    cv.circle(x - 15, y - 6, 6, INK)
    cv.circle(x + 15, y - 6, 6, INK)
    cv.ellipse(x, y + 20, 13, 17, (120, 40, 48))


def draw():
    cv = Canvas((252, 231, 196))
    cv.rect(0, 800, W, H, (196, 132, 92))          # floor
    cv.rect(0, 788, W, 806, (160, 100, 66))
    # bunting: two swags of pennants
    cols = [(232, 84, 84), (246, 178, 66), (84, 168, 196), (120, 196, 110), (196, 120, 220)]
    for swag, (x0, x1, dip) in enumerate([(0, 512, 150), (512, 1024, 150)]):
        prev = None
        for i in range(41):
            t = i / 40
            x = x0 + (x1 - x0) * t
            y = 30 + dip * 4 * t * (1 - t)
            if prev:
                cv.line(prev[0], prev[1], x, y, 5, INK)
            prev = (x, y)
        for i in range(8):
            t = (i + 0.5) / 8
            x = x0 + (x1 - x0) * t
            y = 30 + dip * 4 * t * (1 - t)
            cv.poly([(x - 30, y), (x + 30, y), (x, y + 66)], cols[(i + swag) % 5])
    balloon(cv, 92, 300, (232, 84, 84))
    balloon(cv, 196, 238, (84, 168, 196))
    balloon(cv, 932, 292, (246, 178, 66))
    balloon(cv, 836, 226, (196, 120, 220))
    # family frozen mid-surprise, both sides
    person(cv, 150, 560, (246, 196, 152), (84, 168, 196), (232, 84, 84), True)
    person(cv, 874, 560, (196, 132, 92), (120, 196, 110), (246, 178, 66), False)
    person(cv, 268, 612, (246, 196, 152), (232, 120, 160), (84, 168, 196), False)
    person(cv, 756, 612, (150, 96, 64), (246, 178, 66), (120, 196, 110), True)
    # armchair, centre
    cv.ellipse(512, 560, 196, 232, INK)
    cv.ellipse(512, 560, 186, 222, (168, 64, 78))
    cv.ellipse(512, 540, 150, 186, (190, 82, 96))
    cv.ellipse(348, 700, 62, 96, (168, 64, 78))     # arms
    cv.ellipse(676, 700, 62, 96, (168, 64, 78))
    cv.rect(372, 742, 652, 812, (150, 54, 68))      # seat front
    # grandpa: bald head, white side hair, glasses askew, asleep
    cv.circle(512, 452, 84, INK)
    cv.circle(512, 452, 78, (250, 206, 164))
    cv.ellipse(438, 452, 22, 44, (245, 245, 240))
    cv.ellipse(586, 452, 22, 44, (245, 245, 240))
    cv.ellipse(512, 522, 52, 34, (245, 245, 240))   # beard
    cv.arc(478, 448, 20, 0.15 * pi, 0.85 * pi, 6, INK)   # closed eyes
    cv.arc(546, 448, 20, 0.15 * pi, 0.85 * pi, 6, INK)
    cv.ellipse(512, 500, 15, 20, (140, 62, 62))     # open snoring mouth
    cv.circle(512, 478, 12, (240, 180, 140))        # nose
    cv.arc(512, 452, 62, 1.15 * pi, 1.85 * pi, 5, (90, 90, 110))  # glasses strap
    # party hat slipped over one ear
    cv.poly([(552, 392), (612, 420), (640, 322)], (84, 168, 196))
    cv.circle(642, 316, 15, (255, 240, 180))
    cv.arc(478, 424, 18, 1.1 * pi, 1.9 * pi, 7, (245, 245, 240))  # bushy brows
    cv.arc(546, 424, 18, 1.1 * pi, 1.9 * pi, 7, (245, 245, 240))
    # blanket over lap, slippers
    cv.poly([(404, 640), (620, 640), (656, 800), (368, 800)], (84, 140, 180))
    for i, c in enumerate([(246, 178, 66), (232, 84, 84), (120, 196, 110)]):
        cv.rect(392 + i * 8, 676 + i * 42, 632 - i * 8, 692 + i * 42, c)
    cv.circle(438, 668, 26, (250, 206, 164))  # hands folded on blanket
    cv.circle(586, 668, 26, (250, 206, 164))
    cv.ellipse(452, 852, 52, 24, (96, 64, 48))
    cv.ellipse(578, 852, 52, 24, (96, 64, 48))
    # Zzz drifting up
    for (x, y, s) in [(648, 372, 24), (692, 306, 32), (724, 226, 42)]:
        cv.line(x, y, x + s, y, 9, (90, 90, 160))
        cv.line(x + s, y, x, y + s, 9, (90, 90, 160))
        cv.line(x, y + s, x + s, y + s, 9, (90, 90, 160))
    # cake table in front, candles lit, nobody blowing
    cv.rect(392, 880, 632, 900, (120, 78, 52))
    cv.rect(420, 900, 444, 990, (100, 64, 42))
    cv.rect(580, 900, 604, 990, (100, 64, 42))
    cv.ellipse(512, 882, 118, 20, (240, 240, 235))
    cv.rect(424, 806, 600, 880, (252, 240, 220))
    cv.rect(424, 806, 600, 834, (232, 120, 160))
    for x in (462, 512, 562):
        cv.rect(x - 5, 752, x + 5, 806, (84, 168, 196))
        cv.ellipse(x, 738, 10, 18, (250, 190, 60))
        cv.ellipse(x, 742, 5, 10, (255, 240, 180))
    # confetti
    seed = 7
    for _ in range(90):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = seed % 1000 + 12
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = 180 + seed % 560
        if 330 < x < 700 and 340 < y < 830:
            continue
        cv.rect(x, y, x + 14, y + 6, cols[seed % 5])
    return cv


def main():
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    (out / "entry.png").write_bytes(draw().png())


if __name__ == "__main__":
    main()  # deterministic entrypoint
