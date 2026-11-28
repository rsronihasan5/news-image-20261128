#!/usr/bin/env python3
"""The World in One Day -- Saturday 28 November 2026.

A light newsprint front page summing up 28 November 2026 world news:
3 big illustrated leads, 10 illustrated cards, a pinned world map,
a DATE CHECK box and a 24-item digest -- 37 stories in all.

Stdlib only. Deterministic: same input gives byte-identical output.
Writes entry.png (1024x1024, <= 1 MiB) to $MAKEFUN_OUTPUT_DIR
(default /output). Never deletes the output directory itself.
"""

import os
import struct
import sys
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap font. '#' = ink, '.' = blank. Lowercase maps to uppercase.
FONT = {
    'A': (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".....", "..#.."),
    ',': (".....", ".....", ".....", ".....", ".....", "..#..", ".#..."),
    ':': (".....", "..#..", ".....", ".....", ".....", "..#..", "....."),
    ';': (".....", "..#..", ".....", ".....", "..#..", "..#..", ".#..."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '(': ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ')': (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '%': ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    '$': ("..#..", ".####", "#.#.#", ".#.#.", "..###", "....#", ".###."),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '*': (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    '<': ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    '>': (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    '[': (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    ']': (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    '.': (".....", ".....", ".....", ".....", ".....", ".....", "..#.."),
}

# Palette
PAPER = (247, 243, 232)
INK = (26, 26, 26)
RED = (166, 30, 30)
BLUE = (31, 78, 121)
TEAL = (18, 110, 105)
GOLD = (176, 132, 24)
GREY = (110, 106, 96)
LIGHT = (232, 226, 210)
CARD = (255, 253, 247)
OCEAN = (198, 222, 232)
LAND = (214, 196, 150)
WHITE = (255, 255, 255)


def glyph(ch):
    if 'a' <= ch <= 'z':
        ch = ch.upper()
    return FONT.get(ch, FONT['?'])


def text_w(s, scale):
    return len(s) * (6 * scale) - scale if s else 0


def wrap(s, max_chars):
    """Greedy word wrap to a list of lines, each <= max_chars."""
    lines, cur = [], ""
    for word in s.split(" "):
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def fill(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            row = bytes(c) * (x1 - x0)
            self.px[base:base + (x1 - x0) * 3] = row

    def hline(self, x, y, w, c, t=1):
        self.fill(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill(x, y, t, h, c)

    def rect(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.put(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e = 2 * err
            if e > -dy:
                err -= dy
                x0 += sx
            if e < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, filled=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if filled:
                    if d <= r * r:
                        self.put(xx, yy, c)
                else:
                    if r * r - 2 * r <= d <= r * r:
                        self.put(xx, yy, c)

    def poly(self, pts, c):
        """Filled polygon (scanline)."""
        if not pts:
            return
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.hline(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), c)

    def text(self, x, y, s, scale=1, c=INK):
        cx = x
        for ch in s:
            g = glyph(ch)
            for r in range(7):
                row = g[r]
                for cc in range(5):
                    if row[cc] == '#':
                        self.fill(cx + cc * scale, y + r * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_c(self, cx, y, s, scale=1, c=INK):
        self.text(cx - text_w(s, scale) // 2, y, s, scale, c)

    def para(self, x, y, s, max_chars, scale=1, c=INK, lh=None):
        """Wrapped paragraph; returns y after last line."""
        if lh is None:
            lh = 9 * scale
        for ln in wrap(s, max_chars):
            self.text(x, y, ln, scale, c)
            y += lh
        return y

    def tag(self, x, y, s, c=RED):
        """Claim tag: small filled box with white text, scale 1."""
        w = text_w(s, 1) + 8
        self.fill(x, y, w, 11, c)
        self.text(x + 4, y + 2, s, 1, WHITE)
        return w


# ---------------------------------------------------------------- png
def png_bytes(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw.extend(cv.px[y * cv.w * 3:(y + 1) * cv.w * 3])
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))

# ---------------------------------------------------------------- scenes
# Small original drawings -- simple flat shapes, no fake photos, no flags.

def burst(cv, cx, cy, r, c):
    import math
    for k in range(12):
        a = k * 30.0 * 3.14159 / 180.0
        x2 = cx + int(r * math.cos(a))
        y2 = cy + int(r * math.sin(a))
        cv.line(cx, cy, x2, y2, c)
    cv.circle(cx, cy, max(2, r // 3), c)


def scene_school(cv, x, y, w, h):
    """Kunar: schoolhouse, mountains, blast burst above the roof."""
    sky = (222, 232, 238)
    cv.fill(x, y, w, h, sky)
    cv.poly([(x, y + h), (x + w // 4, y + h // 3),
             (x + w // 2, y + h), (x + w // 2, y + h)], (150, 160, 150))
    cv.poly([(x + w // 2, y + h), (x + 3 * w // 4, y + h // 4),
             (x + w, y + h), (x + w, y + h)], (140, 150, 140))
    # school building
    bx, by, bw, bh = x + w // 4, y + h // 2, w // 2, h // 2
    cv.fill(bx, by, bw, bh, (196, 164, 120))
    cv.poly([(bx - 6, by), (bx + bw // 2, by - 18), (bx + bw + 6, by)],
            RED)
    cv.fill(bx + bw // 2 - 6, by + bh - 22, 12, 22, (90, 60, 40))
    for wx in (bx + 10, bx + bw - 22):
        cv.fill(wx, by + 10, 12, 12, (240, 244, 248))
        cv.rect(wx, by + 10, 12, 12, INK, 1)
    burst(cv, bx + bw // 2, by - 26, 16, (220, 120, 20))
    cv.circle(bx + bw // 2, by - 26, 5, (255, 200, 60))


def scene_ballot(cv, x, y, w, h):
    """Taiwan: ballot box, slip and check mark."""
    cv.fill(x, y, w, h, (226, 236, 226))
    bx, by, bw, bh = x + w // 2 - 34, y + h // 2 - 6, 68, 44
    cv.fill(bx, by, bw, bh, TEAL)
    cv.fill(bx - 6, by - 8, bw + 12, 8, (14, 80, 76))
    cv.fill(bx + bw // 2 - 4, by - 8, 8, 8, INK)
    # ballot slip going in
    cv.fill(bx + 8, by - 34, 26, 28, WHITE)
    cv.rect(bx + 8, by - 34, 26, 28, INK, 1)
    cv.line(bx + 13, by - 18, bx + 18, by - 12, RED)
    cv.line(bx + 18, by - 12, bx + 30, by - 28, RED)
    # voters: simple heads
    for hx in (x + 26, x + w - 34):
        cv.circle(hx, y + h - 18, 9, (240, 200, 160))
        cv.fill(hx - 10, y + h - 9, 20, 9, BLUE)


def scene_drones(cv, x, y, w, h):
    """Ukraine: night sky, drone silhouettes, shield below."""
    cv.fill(x, y, w, h, (30, 38, 58))
    for sx, sy in ((x + 20, y + 12), (x + 90, y + 26), (x + 170, y + 10),
                   (x + 240, y + 30), (x + 290, y + 14)):
        cv.put(sx, sy, (255, 255, 200))
        cv.put(sx + 3, sy + 4, (255, 255, 200))
    for dx, dy in ((x + 70, y + 40), (x + 180, y + 55), (x + 260, y + 42)):
        cv.fill(dx - 10, dy - 2, 20, 4, (200, 205, 215))
        cv.fill(dx - 2, dy - 8, 4, 16, (200, 205, 215))
        cv.circle(dx - 12, dy - 4, 3, (220, 220, 220))
        cv.circle(dx + 12, dy - 4, 3, (220, 220, 220))
        cv.circle(dx, dy + 8, 2, RED)
    # shield
    sx, sy = x + w // 2 - 16, y + h - 46
    cv.poly([(sx, sy), (sx + 32, sy), (sx + 32, sy + 20),
             (sx + 16, sy + 34), (sx, sy + 20)], GOLD)
    cv.text(sx + 11, sy + 8, "U", 2, INK)


def scene_ship(cv, x, y, w, h):
    """Pacific Archer: tanker on waves, warning burst."""
    cv.fill(x, y, w, h, (206, 226, 234))
    for wy in (y + h - 22, y + h - 12):
        for xx in range(x, x + w, 16):
            cv.line(xx, wy, xx + 8, wy + 4, BLUE)
    cv.fill(x + w // 4, y + h // 2 - 6, w // 2, 20, (120, 60, 50))
    cv.fill(x + w // 4 + 8, y + h // 2 - 26, 30, 20, WHITE)
    cv.rect(x + w // 4 + 8, y + h // 2 - 26, 30, 20, INK, 1)
    cv.fill(x + w // 2 + 20, y + h // 2 - 18, 4, 12, INK)
    burst(cv, x + w - 22, y + 18, 10, RED)


def scene_parliament(cv, x, y, w, h):
    """Victoria: parliament house with columns."""
    cv.fill(x, y, w, h, (228, 222, 204))
    cv.fill(x + 8, y + 14, w - 16, 10, (150, 40, 40))
    cv.poly([(x + w // 2 - 26, y + 14), (x + w // 2, y - 2 + 14),
             (x + w // 2 + 26, y + 14)], (150, 40, 40))
    for i in range(5):
        cx = x + 16 + i * ((w - 32) // 4)
        cv.fill(cx, y + 24, 8, h - 24 - 8, WHITE)
        cv.rect(cx, y + 24, 8, h - 32, INK, 1)
    cv.fill(x, y + h - 8, w, 8, (150, 40, 40))


def scene_wedding(cv, x, y, w, h):
    """Myanmar: wedding hall, broken roof, smoke."""
    cv.fill(x, y, w, h, (238, 226, 214))
    cv.fill(x + 14, y + h // 2, w - 28, h // 2 - 8, (190, 150, 110))
    cv.poly([(x + 8, y + h // 2), (x + w // 2, y + 16),
             (x + w - 8, y + h // 2)], (140, 90, 60))
    cv.line(x + w // 2 - 12, y + 30, x + w // 2 + 10, y + 52, INK)
    for sx, sy, r in ((x + 30, y + 14, 8), (x + 46, y + 8, 10),
                      (x + w - 40, y + 18, 7)):
        cv.circle(sx, sy, r, (120, 120, 120))
    cv.fill(x + w // 2 - 8, y + h - 26, 16, 18, (250, 240, 220))


def scene_cross(cv, x, y, w, h):
    """Gaza MSF: clinic with medical cross."""
    cv.fill(x, y, w, h, (226, 236, 238))
    cv.fill(x + w // 4, y + 16, w // 2, h - 24, WHITE)
    cv.rect(x + w // 4, y + 16, w // 2, h - 24, INK, 1)
    cx, cy = x + w // 2, y + h // 2 - 4
    cv.fill(cx - 6, cy - 16, 12, 32, RED)
    cv.fill(cx - 16, cy - 6, 32, 12, RED)
    cv.fill(x + w // 4 + 8, y + h - 12, 12, 6, TEAL)
    cv.fill(x + 3 * w // 4 - 20, y + h - 12, 12, 6, TEAL)


def scene_rocket(cv, x, y, w, h):
    """Riyadh: missile intercepted, shield burst."""
    cv.fill(x, y, w, h, (24, 32, 52))
    cv.poly([(x + 40, y + h - 12), (x + 52, y + 20), (x + 64, y + h - 12)],
            (200, 200, 210))
    cv.poly([(x + 52, y + 20), (x + 58, y + 8), (x + 64, y + 20)], RED)
    burst(cv, x + w - 34, y + 26, 12, (255, 200, 60))
    cv.circle(x + w - 34, y + 26, 4, RED)
    cv.line(x + 30, y + h - 12, x + w - 10, y + h - 12, GOLD)


def scene_eu(cv, x, y, w, h):
    """EU: circle of stars, one gap (no deal)."""
    import math
    cv.fill(x, y, w, h, (30, 52, 96))
    cx, cy, r = x + w // 2, y + h // 2, min(w, h) // 2 - 12
    for k in range(12):
        if k == 3:
            continue
        a = k * 30.0 * 3.14159 / 180.0 - 3.14159 / 2
        sx = cx + int(r * math.cos(a))
        sy = cy + int(r * math.sin(a))
        cv.circle(sx, sy, 3, (255, 210, 60))
    a = 3 * 30.0 * 3.14159 / 180.0 - 3.14159 / 2
    sx = cx + int(r * math.cos(a))
    sy = cy + int(r * math.sin(a))
    cv.circle(sx, sy, 3, RED)
    cv.line(cx - 4, cy - 4, cx + 4, cy + 4, RED)
    cv.line(cx + 4, cy - 4, cx - 4, cy + 4, RED)


def scene_chart(cv, x, y, w, h):
    """Wall Street: rising bars and arrow."""
    cv.fill(x, y, w, h, (232, 240, 232))
    bars = [18, 26, 22, 34, 44]
    bw = (w - 20) // 5
    for i, bh in enumerate(bars):
        bx = x + 10 + i * bw
        cv.fill(bx, y + h - 8 - bh, bw - 4, bh, TEAL)
    cv.line(x + 10, y + h - 8 - 18, x + w - 12, y + 12, RED)
    cv.line(x + w - 12, y + 12, x + w - 26, y + 12, RED)
    cv.line(x + w - 12, y + 12, x + w - 12, y + 26, RED)


def scene_columns(cv, x, y, w, h):
    """Berlin: Bundestag columns and ballot tally."""
    cv.fill(x, y, w, h, (228, 226, 214))
    for i in range(4):
        cx = x + 14 + i * ((w - 28) // 3)
        cv.fill(cx, y + 18, 10, h - 30, (200, 190, 160))
        cv.rect(cx, y + 18, 10, h - 30, INK, 1)
    cv.fill(x + 6, y + 12, w - 12, 6, INK)
    cv.fill(x + 6, y + h - 12, w - 12, 6, INK)
    cv.text(x + 8, y + 2, "556BN", 1, RED)


def scene_gavel(cv, x, y, w, h):
    """Kenya: gavel and scales."""
    cv.fill(x, y, w, h, (236, 230, 216))
    cv.fill(x + 18, y + 18, 34, 12, (120, 80, 40))
    cv.line(x + 52, y + 24, x + 78, y + 44, (120, 80, 40))
    cv.line(x + 52, y + 24, x + 78, y + 44, (120, 80, 40))
    cv.fill(x + 70, y + h - 14, w - 80, 6, (120, 80, 40))
    cv.fill(x + w - 40, y + 20, 4, 26, GOLD)
    cv.fill(x + w - 52, y + 44, 28, 4, GOLD)


def scene_scales(cv, x, y, w, h):
    """Canada: scales of justice."""
    cv.fill(x, y, w, h, (228, 232, 240))
    cv.fill(x + w // 2 - 2, y + 12, 4, h - 30, INK)
    cv.fill(x + 14, y + 12, w - 28, 4, INK)
    for sx in (x + 22, x + w - 30):
        cv.line(sx, y + 16, sx + 8, y + 40, INK)
        cv.line(sx + 8, y + 16, sx, y + 40, INK)
        cv.fill(sx - 8, y + 40, 16, 3, GOLD)
    cv.fill(x + w // 2 - 14, y + h - 12, 28, 6, INK)


SCENES = {
    'school': scene_school, 'ballot': scene_ballot, 'drones': scene_drones,
    'ship': scene_ship, 'parliament': scene_parliament,
    'wedding': scene_wedding, 'cross': scene_cross, 'rocket': scene_rocket,
    'eu': scene_eu, 'chart': scene_chart, 'columns': scene_columns,
    'gavel': scene_gavel, 'scales': scene_scales,
}

# ---------------------------------------------------------------- stories
# 37 stories: 3 leads + 10 cards + 24 digest. Every story verified
# against two independent sources; see STORIES.md. Tags: CONFIRMED /
# OFFICIALS / REPORTED / FORECAST / CLAIM.

LEADS = [
    dict(n=1, scene='school', tag='CONFIRMED',
         head="BLAST BESIDE AFGHAN SCHOOL KILLS 10",
         deck="Mostly children hurt as a mining explosives depot blows up; about 110 wounded."),
    dict(n=2, scene='ballot', tag='CONFIRMED',
         head="TAIWAN VOTES AS CHINA SENDS WARPLANES",
         deck="KMT holds Taipei and New Taipei; ruling DPP gains seats in local polls."),
    dict(n=3, scene='drones', tag='CLAIM',
         head="RUSSIA CLAIMS 1,246 DRONES DOWNED",
         deck="Nine killed in Ukraine as Kyiv hits refineries; Black Sea truce proposed."),
]

CARDS = [
    dict(n=4, scene='ship', tag='CONFIRMED',
         head="US DISABLES SHIP AT IRAN BLOCKADE",
         deck="Pacific Archer hit in the Gulf of Oman."),
    dict(n=5, scene='parliament', tag='CONFIRMED',
         head="LABOR LOSES VICTORIA AFTER 12 YEARS",
         deck="Wilson to be first woman to win premiership."),
    dict(n=6, scene='wedding', tag='REPORTED',
         head="MYANMAR STRIKE HITS WEDDING: 20 DEAD",
         deck="Witnesses say children are among the dead."),
    dict(n=7, scene='cross', tag='CONFIRMED',
         head="ISRAELI STRIKE KILLS 2 MSF STAFF",
         deck="Clinic guards die in Gaza City."),
    dict(n=8, scene='rocket', tag='CONFIRMED',
         head="HOUTHI MISSILE AT RIYADH STOPPED",
         deck="Saudi jets hit Sanaa; 15 wounded."),
    dict(n=9, scene='eu', tag='CONFIRMED',
         head="EU BUDGET TALKS FAIL; UKRAINE LOAN STUCK",
         deck="Leaders split on the $64bn loan plan."),
    dict(n=10, scene='chart', tag='CONFIRMED',
         head="WALL ST REBOUNDS; S&P UP 1.6%",
         deck="Black Friday online sales $13.1bn."),
    dict(n=11, scene='columns', tag='REPORTED',
         head="GERMANY PASSES 556BN 2027 BUDGET",
         deck="Record defence spending; debt soars."),
    dict(n=12, scene='gavel', tag='CONFIRMED',
         head="CULT LEADER GUILTY OVER 123 DEATHS",
         deck="Mackenzie: manslaughter in Kenya."),
    dict(n=13, scene='scales', tag='CONFIRMED',
         head="CANADA COURT UPHOLDS QUEBEC SYMBOLS BAN",
         deck="Top court backs Bill 21, mostly."),
]

DIGEST = [
    "14 SPAIN - Spaniards vote Sunday; polls put PP ahead [FORECAST]",
    "15 BRAZIL - Lula names banker Trabuco finance minister [CONFIRMED]",
    "16 FALKLANDS - Tribunal rejects Argentina bid to halt drilling [CONFIRMED]",
    "17 KUWAIT - Italy says Iranian-made drone killed two Italians [CLAIM]",
    "18 KYIV - Zelensky calls Trump-Putin friendship 'strange' [CONFIRMED]",
    "19 ROME - UN: hunger to deepen in 16 countries in six months [OFFICIALS]",
    "20 LONDON - Take That album Dreamers tops UK chart; 10th No.1 [CONFIRMED]",
    "21 ENERGY - Brent crude near $91 as Houthi attacks tighten supply [CONFIRMED]",
    "22 MARKETS - Bitcoin falls to $59.2K; gold jumps 3.2% to $3,650 [CONFIRMED]",
    "23 TECH - OpenAI countersues Apple over trade secrets [REPORTED]",
    "24 TECH - US Air Force cloud platform reportedly hacked [REPORTED]",
    "25 CRYPTO - N. Korean hackers blamed for $6.3bn crypto laundering [REPORTED]",
    "26 PERU - Army helicopter crash kills eight in VRAEM valley [CONFIRMED]",
    "27 ANDES - El Nino floods kill 34 in Ecuador; 47,000 affected [CONFIRMED]",
    "28 CANARIES - Eight found dead on migrant boat off islands [CONFIRMED]",
    "29 CHINA - Denisovan remains and unknown lineage found [REPORTED]",
    "30 TOKYO - Malinin wins NHK Trophy with 305.31 points [CONFIRMED]",
    "31 TENNIS - Musetti sends Italy to Davis Cup final [CONFIRMED]",
    "32 FOOTBALL - Brentford stun Man Utd 3-0 at Old Trafford [CONFIRMED]",
    "33 CRICKET - Akash Deep takes five as India bowl NZ out for 356 [CONFIRMED]",
    "34 FOOTBALL - Matildas beat Colombia 3-1 in Catley's 150th [CONFIRMED]",
    "35 HEALTH - WHO: measles progress stalled; US loses status [OFFICIALS]",
    "36 UGANDA - Africa's first mRNA Ebola vaccine trial begins [CONFIRMED]",
    "37 DUBLIN - Actor PJ Gallagher dies aged 51 [CONFIRMED]",
]

NUMBERS = [
    ("37", "STORIES"), ("7+", "REGIONS"), ("12", "FIELDS"),
    ("1,246", "DRONES CLAIMED"), ("$59.2K", "BITCOIN"),
]

DATECHECK = [
    "IN: 37 stories, all 28 Nov 2026.",
    "OUT: BepiColombo arrival (21 Nov)",
    "OUT: UK net migration 77,000 (27 Nov)",
    "OUT: Norse Atlantic collapse (27 Nov)",
    "OUT: Forest 3-2 Chelsea (27 Nov)",
    "NOTE: Germany budget vote was 27 Nov;",
    "reported 28 Nov, tagged REPORTED.",
    "NOTE: OpenAI countersuit filed 27 Nov;",
    "reported 28 Nov, tagged REPORTED.",
]

# Map pins: (story number, x, y) in page coords.
PINS = [(1, 455, 700), (2, 508, 706), (3, 346, 682), (4, 522, 738),
        (5, 472, 708), (6, 336, 700), (7, 362, 708), (8, 314, 682),
        (9, 108, 700), (10, 326, 680)]
CONTINENTS = [
    [(40, 674), (120, 670), (170, 678), (180, 700), (150, 716),
     (100, 712), (55, 700), (38, 688)],                      # N America
    [(168, 722), (200, 718), (214, 736), (196, 752), (176, 744),
     (164, 730)],                                              # S America
    [(300, 676), (330, 672), (342, 682), (332, 692), (306, 690)],  # Europe
    [(300, 698), (340, 694), (352, 712), (340, 738), (318, 744),
     (304, 722)],                                              # Africa
    [(348, 674), (440, 670), (520, 676), (516, 700), (470, 714),
     (400, 712), (360, 700), (346, 686)],                      # Asia
    [(482, 730), (520, 726), (534, 738), (512, 748), (486, 742)],  # Australia
]


# ---------------------------------------------------------------- layout
def draw_page(cv):
    cv.fill(0, 0, W, H, PAPER)
    cv.hline(0, 6, W, INK, 3)

    # Masthead
    cv.text_c(W // 2, 14, "THE WORLD IN ONE DAY", 4, INK)
    cv.text_c(W // 2, 50, "SATURDAY 28 NOVEMBER 2026", 2, RED)
    cv.hline(16, 72, 992, INK, 2)

    # UTC timeline
    cv.text(16, 80, "UTC TIMELINE - 28 NOV 2026", 1, GREY)
    cv.hline(16, 100, 992, INK, 1)
    for h in (0, 6, 12, 18, 24):
        x = 16 + int(h / 24 * 992)
        cv.vline(x, 96, 8, INK, 1)
        cv.text(x - 6, 106, "%02d" % h, 1, GREY)
    for x, lab in ((200, "KUNAR BLAST"), (430, "TAIWAN VOTES"),
                   (660, "EU SUMMIT ENDS"), (880, "NHK TROPHY")):
        cv.text(x, 80, lab, 1, BLUE)

    # Numbers strip
    for i, (num, lab) in enumerate(NUMBERS):
        x = 16 + i * 200
        cv.rect(x, 122, 192, 36, INK, 1)
        cv.fill(x + 1, 123, 190, 34, CARD)
        cv.text(x + 10, 130, num, 2, RED)
        cv.text(x + 10 + text_w(num, 2) + 8, 136, lab, 1, INK)

    # Leads
    for i, lead in enumerate(LEADS):
        x = 16 + i * 328
        y, w, h = 166, 320, 162
        cv.rect(x, y, w, h, INK, 1)
        cv.fill(x + 1, y + 1, w - 2, h - 2, CARD)
        cv.tag(x + 8, y + 6, lead['tag'])
        cv.text(x + w - 30, y + 7, str(lead['n']), 1, GREY)
        SCENES[lead['scene']](cv, x + 8, y + 22, w - 16, 62)
        cv.para(x + 8, y + 90, lead['head'], 26, 2, INK, 18)
        cv.para(x + 8, y + 128, lead['deck'], 48, 1, INK, 10)

    # Cards: two rows of five
    for i, card in enumerate(CARDS):
        col, row = i % 5, i // 5
        x = 16 + col * 200
        y = 336 + row * 152
        w, h = 192, 144
        cv.rect(x, y, w, h, INK, 1)
        cv.fill(x + 1, y + 1, w - 2, h - 2, CARD)
        SCENES[card['scene']](cv, x + 6, y + 6, w - 12, 50)
        cv.para(x + 6, y + 60, card['head'], 30, 1, INK, 10)
        cv.para(x + 6, y + 92, card['deck'], 30, 1, GREY, 10)
        cv.tag(x + 6, y + h - 18, card['tag'])
        cv.text(x + w - 22, y + h - 17, str(card['n']), 1, GREY)

    # World map panel
    mx, my, mw, mh = 16, 644, 620, 142
    cv.rect(mx, my, mw, mh, INK, 1)
    cv.fill(mx + 1, my + 1, mw - 2, mh - 2, CARD)
    cv.text(mx + 8, my + 6, "THE WORLD, PINNED - SCHEMATIC MAP", 1, BLUE)
    cv.fill(mx + 8, my + 20, mw - 16, 92, OCEAN)
    for poly in CONTINENTS:
        cv.poly(poly, LAND)
        cv.poly(poly, LAND)
    for n, px, py in PINS:
        cv.circle(px, py, 8, RED)
        cv.text(px - 3, py - 3, str(n), 1, WHITE)
    cv.text(mx + 8, my + 118,
            "1 KUNAR  2 TAIWAN  3 KYIV  4 VICTORIA  5 MYANMAR", 1, INK)
    cv.text(mx + 8, my + 130,
            "6 GAZA  7 RIYADH  8 BRUSSELS  9 NEW YORK  10 BERLIN", 1, INK)

    # DATE CHECK box
    dx, dy, dw, dh = 644, 644, 364, 142
    cv.rect(dx, dy, dw, dh, RED, 2)
    cv.fill(dx + 2, dy + 2, dw - 4, dh - 4, (255, 246, 240))
    cv.text(dx + 8, dy + 8, "DATE CHECK - 28 NOV 2026 ONLY", 1, RED)
    cv.hline(dx + 8, dy + 22, dw - 16, RED, 1)
    yy = dy + 28
    for ln in DATECHECK:
        cv.text(dx + 8, yy, ln, 1, INK)
        yy += 12

    # Digest
    cv.text(16, 794, "THE REST OF THE DAY - 24 MORE STORIES", 1, BLUE)
    cv.hline(16, 808, 992, INK, 1)
    for i, ln in enumerate(DIGEST):
        col = i // 12
        row = i % 12
        cv.text(16 + col * 504, 816 + row * 13, ln, 1, INK)

    # Footer
    cv.hline(16, 972, 992, INK, 2)
    cv.text(16, 980,
            "SOURCES: AP, Reuters, BBC, Guardian, Al Jazeera, AFP, SCMP, "
            "France 24, CBC, Euronews, CNBC, UPI, IANS.", 1, GREY)
    cv.text(16, 992,
            "FULL DOSSIER: STORIES.md - TWO SOURCES PER STORY. ALL 37 STORIES "
            "HAPPENED OR WERE FIRST REPORTED ON 28 NOV 2026.", 1, GREY)
    cv.text(16, 1004, "DRAWINGS ARE ORIGINAL. NO PHOTOS USED. "
            "make.fun news-image-20261128", 1, GREY)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    # Clean only the contents of the output dir, never the dir itself.
    for name in os.listdir(outdir):
        p = os.path.join(outdir, name)
        if os.path.isdir(p) and not os.path.islink(p):
            import shutil
            shutil.rmtree(p)
        else:
            os.unlink(p)
    # Validate digest lines fit their columns at scale 1 (6 px/char).
    for ln in DIGEST:
        if text_w(ln, 1) > 488:
            raise SystemExit("digest line too long: %r" % ln)
    cv = Canvas(W, H, PAPER)
    draw_page(cv)
    data = png_bytes(cv)
    if len(data) > 1048576:
        raise SystemExit("entry.png too big: %d bytes" % len(data))
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    import hashlib
    print("wrote %s (%d bytes) sha256=%s"
          % (path, len(data), hashlib.sha256(data).hexdigest()))
    print("stories: %d (leads %d, cards %d, digest %d)"
          % (len(LEADS) + len(CARDS) + len(DIGEST),
             len(LEADS), len(CARDS), len(DIGEST)))


if __name__ == "__main__":
    main()
