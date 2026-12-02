#!/usr/bin/env python3
"""The Daily World -- front page for Thursday 3 December 2026.

A newspaper front page drawn entirely in code for the make.fun
news-image-20261203 bounty ("Sum up 3 December's world news in one
image", $100 USDC shared by the top 50).

Pure Python standard library only: no Pillow, no numpy, no network, no
clock, no randomness. Running the program twice writes byte-identical
PNG bytes. Everything on the page is drawn by this file: a flat pixel
canvas, a hand-made 5x7 bitmap font, six code-drawn illustrations, and
a minimal PNG encoder built on zlib and struct.

Usage:
    MAKEFUN_OUTPUT_DIR=out python3 main.py
Writes out/entry.png (1024 x 1024). Without MAKEFUN_OUTPUT_DIR it
writes /output/entry.png, the path the harness reads.
"""

import os
import struct
import zlib

PAGE_W = 1024
PAGE_H = 1024

PAPER = (252, 248, 238)
INK = (18, 18, 18)
SOFT = (96, 92, 84)
RED = (176, 32, 32)
BLUE = (28, 68, 120)
NAVY = (24, 48, 88)
SKY = (214, 232, 240)
SEA = (38, 96, 140)
SEA_DARK = (22, 66, 104)
GREY = (118, 116, 108)
GREY_DARK = (74, 72, 66)
GREEN = (34, 110, 60)
GOLD = (198, 144, 44)
ORANGE = (216, 110, 32)
YELLOW = (238, 196, 64)
CREAM = (240, 228, 200)
BROWN = (122, 82, 44)
SKIN = (232, 196, 160)
HAIR = (210, 210, 208)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
CLOUD = (226, 230, 234)


# ---------------------------------------------------------------- font
# A hand-made 5x7 bitmap font. Each glyph is 7 rows of 5 pixels, "#" set.
# Only capitals, digits and common punctuation: the whole page is set in
# newspaper capitals, so no lowercase glyphs are needed.

FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}

CHAR_W = 5
CHAR_H = 7


def text_width(text, scale):
    """Pixel width of text at the given scale (6 px pitch per char)."""
    return len(text) * 6 * scale - scale


def wrap(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            if len(cur) + 1 + len(w) <= max_chars:
                cur += " " + w
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Sheet:
    """A flat RGB canvas with small drawing primitives."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def put(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = color[0]
                self.px[i + 1] = color[1]
                self.px[i + 2] = color[2]

    def hline(self, x, y, w, color, t=1):
        for k in range(t):
            self.rect(x, y + k, w, 1, color)

    def vline(self, x, y, h, color, t=1):
        for k in range(t):
            self.rect(x + k, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        """Bresenham line, t pixels thick."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.rect(x - t // 2, y - t // 2, t, t, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, color):
        """Filled circle."""
        for yy in range(cy - r, cy + r + 1):
            half = int((r * r - (yy - cy) ** 2) ** 0.5)
            self.rect(cx - half, yy, half * 2 + 1, 1, color)

    def ring(self, cx, cy, r, color, t=3):
        """Circle outline, t pixels thick."""
        for k in range(t):
            rr = r - k
            for yy in range(cy - rr, cy + rr + 1):
                half = int((rr * rr - (yy - cy) ** 2) ** 0.5)
                self.put(cx - half, yy, color)
                self.put(cx + half, yy, color)
            for xx in range(cx - rr, cx + rr + 1):
                half = int((rr * rr - (xx - cx) ** 2) ** 0.5)
                self.put(xx, cy - half, color)
                self.put(xx, cy + half, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        """Filled triangle, scanline fill."""
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        for y in range(ay, cy + 1):
            if y < by:
                xa = ax + (bx - ax) * (y - ay) / max(1, by - ay)
                xb = ax + (cx - ax) * (y - ay) / max(1, cy - ay)
            else:
                xa = bx + (cx - bx) * (y - by) / max(1, cy - by)
                xb = ax + (cx - ax) * (y - ay) / max(1, cy - ay)
            self.rect(int(min(xa, xb)), y, int(abs(xb - xa)) + 1, 1, color)

    def starburst(self, cx, cy, r1, r2, spikes, color):
        """A spiky star: alternating outer/inner radius points."""
        import math

        pts = []
        for i in range(spikes * 2):
            ang = 3.141592653589793 * i / spikes - 3.141592653589793 / 2
            r = r1 if i % 2 == 0 else r2
            pts.append((cx + int(r * math.cos(ang)), cy + int(r * math.sin(ang))))
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            self.triangle(cx, cy, x0, y0, x1, y1, color)

    def frame(self, x, y, w, h, color, t=2):
        self.hline(x, y, w, color, t)
        self.hline(x, y + h - t, w, color, t)
        self.vline(x, y, h, color, t)
        self.vline(x + w - t, y, h, color, t)

    # ------------------------------------------------------------ text
    def glyph(self, x, y, ch, scale, color):
        rows = FONT.get(ch.upper(), FONT["?"])
        for r, row in enumerate(rows):
            for c, bit in enumerate(row):
                if bit == "1":
                    self.rect(x + c * scale, y + r * scale, scale, scale, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            self.glyph(cx, y, ch, scale, color)
            cx += 6 * scale
        return cx

    def text_center(self, x, y, w, s, scale, color):
        tw = text_width(s, scale)
        self.text(x + (w - tw) // 2, y, s, scale, color)

    def para(self, x, y, w, s, scale, color, leading=None):
        """Wrapped paragraph; returns the y just below the last line."""
        if leading is None:
            leading = 7 * scale + 3
        max_chars = max(1, w // (6 * scale))
        for line in wrap(s, max_chars):
            self.text(x, y, line, scale, color)
            y += leading
        return y


# ------------------------------------------------------------ pictograms
def draw_buffett(s, x, y, w, h):
    """Portrait bust of Warren Buffett over a rising Berkshire chart."""
    s.rect(x, y, w, h, NAVY)
    # faint rays from behind the head
    cx, cy = x + w // 2, y + h // 2 - 18
    for k in range(-4, 5):
        s.line(cx, cy, cx + k * 46, y - 10, (36, 68, 116), 2)
    bars = [18, 26, 22, 34, 30, 44, 40, 52]
    base = y + h - 26
    bw = (w - 40) // len(bars)
    # suit shoulders
    s.triangle(x + 62, y + h - 26, x + w - 62, y + h - 26,
               x + w // 2 + 78, y + 128, (16, 30, 58))
    s.triangle(x + 62, y + h - 26, x + w - 62, y + h - 26,
               x + w // 2 - 78, y + 128, (16, 30, 58))
    s.rect(x + w // 2 - 80, y + 128, 160, h - 128 - 26, (16, 30, 58))
    # shirt and tie
    s.triangle(x + w // 2 - 26, y + 130, x + w // 2 + 26, y + 130,
               x + w // 2, y + 168, WHITE)
    s.rect(x + w // 2 - 7, y + 148, 14, h - 148 - 26, RED)
    # chart strip redrawn in front of the suit's lower edge
    for i, bh in enumerate(bars):
        s.rect(x + 20 + i * bw, base - bh, bw - 6, bh, GOLD)
    s.hline(x + 14, base, w - 28, GOLD, 2)
    # head
    s.circle(cx, cy, 44, SKIN)
    # grey hair, swept back
    s.circle(cx - 6, cy - 34, 34, HAIR)
    s.rect(cx - 40, cy - 30, 80, 22, NAVY)
    s.circle(cx, cy - 8, 44, SKIN)
    s.rect(cx - 44, cy - 12, 88, 10, SKIN)
    # glasses
    s.ring(cx - 19, cy + 2, 13, INK, 2)
    s.ring(cx + 19, cy + 2, 13, INK, 2)
    s.hline(cx - 6, cy + 2, 12, INK, 2)
    # smile
    s.line(cx - 12, cy + 24, cx + 12, cy + 24, INK, 2)
    s.frame(x, y, w, h, INK, 2)


def draw_train(s, x, y, w, h):
    """Kim's armoured train rolling into Beijing, flags flying."""
    s.rect(x, y, w, h, SKY)
    # sun
    s.circle(x + w - 46, y + 30, 18, YELLOW)
    # distant wall / skyline
    s.rect(x, y + h - 58, w, 58, (196, 206, 214))
    for i in range(6):
        s.rect(x + 14 + i * 74, y + h - 84, 44, 26, (176, 188, 198))
    # flags on poles
    s.vline(x + 30, y + 14, 52, INK, 3)
    s.rect(x + 33, y + 14, 46, 30, RED)  # China
    for fx, fy in [(40, 22), (52, 20), (62, 24), (52, 30), (64, 32)]:
        s.circle(x + fx, y + fy, 2, YELLOW)
    s.vline(x + w - 82, y + 14, 52, INK, 3)
    s.rect(x + w - 79, y + 14, 46, 30, WHITE)  # North Korea (bands)
    s.rect(x + w - 79, y + 14, 46, 6, BLUE)
    s.rect(x + w - 79, y + 38, 46, 6, BLUE)
    s.rect(x + w - 79, y + 22, 46, 14, RED)
    s.circle(x + w - 56, y + 29, 6, WHITE)
    # train body
    ty = y + h - 96
    s.rect(x + 40, ty, w - 80, 52, (34, 84, 48))
    s.rect(x + 40, ty, w - 80, 8, GOLD)
    s.rect(x + 40, ty + 44, w - 80, 8, GOLD)
    for i in range(6):
        s.rect(x + 58 + i * 62, ty + 14, 40, 22, YELLOW)
        s.vline(x + 58 + i * 62 + 20, ty + 14, 22, (34, 84, 48), 2)
    # wheels and track
    for i in range(5):
        s.circle(x + 78 + i * 74, ty + 58, 10, INK)
        s.circle(x + 78 + i * 74, ty + 58, 4, GREY)
    s.hline(x + 10, ty + 70, w - 20, INK, 3)
    s.hline(x + 10, ty + 80, w - 20, INK, 2)
    s.frame(x, y, w, h, INK, 2)


def draw_satellite(s, x, y, w, h):
    """Satellite in low Earth orbit, weapon test flash on its path."""
    s.rect(x, y, w, h, (10, 16, 34))
    # fixed stars
    for sx, sy in [(24, 18), (70, 44), (130, 14), (200, 40), (260, 16),
                   (330, 48), (400, 20), (440, 60), (30, 80), (180, 70),
                   (300, 84), (420, 90), (90, 92), (240, 96)]:
        s.rect(x + sx, y + sy, 3, 3, WHITE)
    # orbit ellipse (parametric dots)
    import math

    cx, cy = x + w // 2, y + h // 2 + 8
    for deg in range(0, 360, 3):
        a = math.radians(deg)
        px = cx + int(200 * math.cos(a))
        py = cy + int(34 * math.sin(a))
        s.rect(px, py, 2, 2, (120, 160, 200))
    # earth cap: an arc clipped to the frame (circle centre below the
    # frame, only the chord rows inside the frame are drawn)
    ecx = x + w // 2
    ecy = y + h + 64
    for yy in range(y + h - 30, y + h):
        dy = yy - ecy
        half = int((96 * 96 - dy * dy) ** 0.5)
        s.rect(ecx - half, yy, half * 2 + 1, 1, SEA)
    s.frame(x, y, w, h, INK, 2)
    px, py = x + w // 2 - 108, y + 34
    s.rect(px, py, 74, 26, BLUE)
    s.rect(px + 142, py, 74, 26, BLUE)
    for i in range(1, 5):
        s.vline(px + i * 14, py, 26, (140, 180, 220), 1)
        s.vline(px + 142 + i * 14, py, 26, (140, 180, 220), 1)
    # satellite body
    s.rect(x + w // 2 - 34, y + 30, 68, 34, GOLD)
    s.rect(x + w // 2 - 34, y + 30, 68, 6, YELLOW)
    s.circle(x + w // 2, y + 30, 8, WHITE)
    # test flash
    fx, fy = x + w - 66, y + 26
    s.starburst(fx, fy, 22, 9, 8, YELLOW)
    s.starburst(fx, fy, 12, 5, 8, ORANGE)
    s.circle(fx, fy, 4, WHITE)
    s.frame(x, y, w, h, INK, 2)


def draw_boat(s, x, y, w, h):
    """Migrant boat on rough seas off Mauritania."""
    s.rect(x, y, w, h, SKY)
    # sun, low and pale
    s.circle(x + w - 40, y + 26, 16, (240, 220, 160))
    # sea
    s.rect(x, y + h - 46, w, 46, SEA)
    s.rect(x, y + h - 46, w, 4, SEA_DARK)
    for wx in range(0, w, 46):
        s.line(x + wx, y + h - 30, x + wx + 22, y + h - 22, WHITE, 2)
        s.line(x + wx + 12, y + h - 14, x + wx + 34, y + h - 8, WHITE, 2)
    # hull: a trapezoid with a slanted bow
    hx, hy = x + 34, y + h - 78
    s.rect(hx + 14, hy, w - 96, 30, BROWN)
    s.triangle(hx + 14, hy, hx + 14, hy + 30, hx - 2, hy + 30, BROWN)
    s.triangle(hx + w - 82, hy, hx + w - 82, hy + 30, hx + w - 66, hy + 30, BROWN)
    s.rect(hx + 14, hy, w - 96, 6, (90, 58, 30))
    # mast and sails, outlined so they read against the sky
    mx = x + w // 2
    s.vline(mx, y + 14, hy - 14, INK, 3)
    s.triangle(mx, y + 16, mx, hy - 2, mx + 78, hy - 8, WHITE)
    s.line(mx, y + 16, mx + 78, hy - 8, INK, 1)
    s.line(mx + 78, hy - 8, mx, hy - 2, INK, 1)
    s.triangle(mx, y + 16, mx, hy - 2, mx - 54, hy - 8, CREAM)
    s.line(mx, y + 16, mx - 54, hy - 8, INK, 1)
    s.line(mx - 54, hy - 8, mx, hy - 2, INK, 1)
    # people in the boat
    for i in range(5):
        s.circle(x + 66 + i * 40, hy - 8, 7, (200, 120, 90) if i % 2 else SKIN)
    # life ring floating beside the boat
    rx, ry = x + w - 52, y + h - 30
    s.ring(rx, ry, 13, ORANGE, 6)
    s.rect(rx - 15, ry - 3, 6, 6, WHITE)
    s.rect(rx + 9, ry - 3, 6, 6, WHITE)
    s.frame(x, y, w, h, INK, 2)


def draw_embassy(s, x, y, w, h):
    """German embassy in Kyiv: columns, flag, blast above the roof."""
    s.rect(x, y, w, h, (232, 226, 214))
    # smoke
    for sx, sy, sr in [(44, 26, 16), (70, 16, 20), (100, 28, 14)]:
        s.circle(x + sx, y + sy, sr, GREY)
    # blast starburst over the roof corner
    bx, by = x + w - 58, y + 34
    s.starburst(bx, by, 30, 12, 9, YELLOW)
    s.starburst(bx, by, 17, 7, 9, ORANGE)
    s.circle(bx, by, 6, RED)
    # building
    by0 = y + h - 78
    s.triangle(x + 30, by0, x + w - 30, by0, x + w // 2, by0 - 26, GREY_DARK)
    s.rect(x + 30, by0, w - 60, 78, (176, 170, 158))
    for i in range(5):
        cx = x + 52 + i * 52
        s.rect(cx, by0 + 8, 14, 70, WHITE)
        s.rect(cx - 3, by0 + 4, 20, 6, WHITE)
    s.rect(x + w // 2 - 16, by0 + 40, 32, 38, INK)
    # German flag on a pole
    s.vline(x + w - 34, y + h - 96, 96, INK, 3)
    s.rect(x + w - 31, y + h - 96, 30, 8, BLACK)
    s.rect(x + w - 31, y + h - 88, 30, 8, RED)
    s.rect(x + w - 31, y + h - 80, 30, 8, GOLD)
    # cracks from the blast
    s.line(x + w - 90, by0 + 6, x + w - 70, by0 + 30, INK, 2)
    s.line(x + w - 70, by0 + 30, x + w - 84, by0 + 52, INK, 2)
    s.frame(x, y, w, h, INK, 2)


def draw_storm(s, x, y, w, h):
    """Winter storm over Southern California: cloud, rain, flood."""
    s.rect(x, y, w, h, (200, 208, 216))
    # storm cloud
    for cx, cy, cr in [(70, 34, 26), (110, 24, 30), (150, 36, 26),
                       (200, 26, 28), (240, 38, 22)]:
        s.circle(x + cx, y + cy, cr, GREY_DARK)
    s.rect(x + 44, y + 40, 220, 22, GREY_DARK)
    # lightning bolt (kept inside the frame)
    lx, ly = x + 150, y + 52
    s.triangle(lx, ly, lx + 18, ly, lx + 6, ly + 20, YELLOW)
    s.triangle(lx + 6, ly + 20, lx + 22, ly + 20, lx + 2, ly + 38, YELLOW)
    # rain
    for i in range(12):
        rx = x + 16 + i * 24
        s.line(rx, y + 62, rx - 8, y + 88, SEA, 2)
    # flooded street
    s.rect(x, y + h - 34, w, 34, SEA)
    s.rect(x, y + h - 34, w, 4, SEA_DARK)
    for wx in range(0, w, 40):
        s.line(x + wx, y + h - 20, x + wx + 20, y + h - 14, WHITE, 2)
    # half-submerged house
    hx = x + 30
    s.rect(hx, y + h - 62, 74, 28, BROWN)
    s.triangle(hx - 6, y + h - 62, hx + 80, y + h - 62, hx + 37, y + h - 86, RED)
    s.rect(hx + 28, y + h - 50, 18, 16, YELLOW)
    # car roof poking out of the water
    s.rect(x + w - 96, y + h - 44, 66, 12, RED)
    s.rect(x + w - 84, y + h - 54, 40, 12, RED)
    s.frame(x, y, w, h, INK, 2)


# ---------------------------------------------------------------- page
def story(s, x, y, w, kicker, headline, body, head_scale, body_scale,
           pic=None, pic_h=0):
    """One story block. Returns the y below the block."""
    if pic is not None:
        pic(s, x, y, w, pic_h)
        y += pic_h + 10
    s.text(x, y, kicker, 1, RED)
    y += 12
    max_chars = max(1, w // (6 * head_scale))
    for line in wrap(headline, max_chars):
        s.text(x, y, line, head_scale, INK)
        y += 7 * head_scale + 4
    y += 2
    y = s.para(x, y, w, body, body_scale, INK)
    return y


def build_page():
    s = Sheet(PAGE_W, PAGE_H, PAPER)
    M = 24
    W = PAGE_W - 2 * M

    # ---- masthead ----
    s.hline(M, 14, W, INK, 3)
    s.text_center(M, 26, W, "THE DAILY WORLD", 7, INK)
    s.text_center(M, 82, W, "THURSDAY 3 DECEMBER 2026", 2, RED)
    s.hline(M, 106, W, INK, 2)
    s.hline(M, 110, W, INK, 1)
    s.text(M, 118, "THE WORLD'S NEWS IN ONE PAGE", 1, SOFT)
    right = "SIX STORIES - SIX CORNERS OF THE WORLD"
    s.text(PAGE_W - M - text_width(right, 1), 118, right, 1, SOFT)

    # ---- lead: Buffett ----
    y = 140
    s.text(M, y, "OBITUARY - BUSINESS", 1, RED)
    y += 13
    s.text(M, y, "BUFFETT DIES AT 96", 3, INK)
    y += 7 * 3 + 6
    y = s.para(M, y, 600,
               "WARREN BUFFETT, THE LEGENDARY INVESTOR WHO BUILT "
               "BERKSHIRE HATHAWAY INTO A GIANT, HAS DIED AT 96. "
               "LEADERS AND INVESTORS AROUND THE WORLD PAID TRIBUTE "
               "TO THE 'ORACLE OF OMAHA'.", 2, INK)
    s.text(M, y + 4, "TRIBUTES FROM OBAMA, CLINTON AND MARKETS WORLDWIDE",
           1, SOFT)
    draw_buffett(s, 660, 140, 340, 232)
    s.text_center(660, 378, 340, "THE ORACLE OF OMAHA, 1930-2026", 1, SOFT)

    s.hline(M, 392, W, INK, 2)

    # ---- row 2: Kim + space weapon ----
    y = 408
    col_w = (W - 24) // 2
    y2 = story(s, M, y, col_w, "ASIA - DIPLOMACY",
               "KIM IN BEIJING FOR FIRST STATE VISIT IN 15 YEARS",
               "NORTH KOREA'S KIM JONG UN ARRIVED BY ARMOURED TRAIN "
               "FOR A STATE VISIT AT XI JINPING'S INVITATION. THE TWO "
               "LEADERS PLEDGED CLOSER POLITICAL, ECONOMIC AND "
               "SECURITY TIES.",
               2, 1, pic=draw_train, pic_h=104)
    y2 = max(y2, story(s, M + col_w + 24, y, col_w, "SPACE - SECURITY",
                       "CHINA TESTED SPACE WEAPON IN ORBIT, PENTAGON SAYS",
                       "CHINA TESTED A NEW SPACE-BASED WEAPON IN LOW "
                       "EARTH ORBIT IN OCTOBER, REUTERS REPORTED, "
                       "CITING FOUR SOURCES. THE PENTAGON CONFIRMED "
                       "THE TEST.",
                       2, 1, pic=draw_satellite, pic_h=104))
    s.hline(M, 668, W, INK, 2)

    # ---- row 3: Mauritania, Ukraine, California ----
    y = 684
    col3 = (W - 40) // 3
    story(s, M, y, col3, "AFRICA - MIGRATION",
          "224 DEAD AS MIGRANT BOAT SINKS OFF MAURITANIA",
          "AT LEAST 224 PEOPLE DIED AFTER A BOAT CARRYING MIGRANTS "
          "CAPSIZED OFF THE MAURITANIAN COAST, ONE OF THE DEADLIEST "
          "MIGRANT DISASTERS OF THE YEAR.",
          2, 1, pic=draw_boat, pic_h=96)
    story(s, M + col3 + 20, y, col3, "EUROPE - WAR",
          "24 KILLED AS RUSSIA HITS KYIV; GERMAN EMBASSY DAMAGED",
          "RUSSIAN STRIKES ACROSS UKRAINE KILLED 24 PEOPLE, "
          "OFFICIALS SAID. A DRONE DAMAGED THE GERMAN EMBASSY IN "
          "KYIV; BERLIN SAID IT WILL KEEP BACKING UKRAINE.",
          2, 1, pic=draw_embassy, pic_h=96)
    story(s, M + 2 * (col3 + 20), y, col3, "AMERICA - WEATHER",
          "STORM FLOODS SOUTHERN CALIFORNIA; LA UNDER EMERGENCY",
          "A POWERFUL WINTER STORM BROUGHT LIFE-THREATENING FLASH "
          "FLOODS TO SOUTHERN CALIFORNIA. ONE MAN DIED IN VENTURA "
          "COUNTY; LOS ANGELES DECLARED AN EMERGENCY.",
          2, 1, pic=draw_storm, pic_h=96)

    # ---- footer ticker ----
    s.hline(M, 920, W, INK, 2)
    s.text(M, 932, "ALSO TODAY:", 2, RED)
    s.para(M, 932 + 26, W,
           "MICHAEL CAINE DIES AT 93 * NOVEMBER: FIRST MONTH MORE "
           "THAN 2C ABOVE PRE-INDUSTRIAL LEVELS * EPSTEIN FILES BILL "
           "HEADS TO TRUMP'S DESK AFTER SENATE PASSAGE * OXFORD WORD "
           "OF THE YEAR: 'SLOPAGANDA' * INDIA'S LOK SABHA PASSES "
           "DELIMITATION BILL, 850 SEATS",
           1, INK)
    s.hline(M, 1006, W, INK, 3)
    return s


# ---------------------------------------------------------------- PNG
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def encode_png(sheet):
    raw = bytearray()
    row = sheet.w * 3
    for yy in range(sheet.h):
        raw.append(0)  # filter: none
        start = yy * row
        raw += sheet.px[start:start + row]
    ihdr = struct.pack(">IIBBBBB", sheet.w, sheet.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    sheet = build_page()
    data = encode_png(sheet)
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), sheet.w, sheet.h))


if __name__ == "__main__":
    main()
