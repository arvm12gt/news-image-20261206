#!/usr/bin/env python3
"""news-image-20261206: draws a 1024x1024 newspaper front page summing up
Sunday 6 December 2026 world news. Pure standard library only (zlib,
struct, math, os). No network, no randomness, no timestamps: two runs
write identical bytes to /output/entry.png (or $MAKEFUN_OUTPUT_DIR).
"""
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font 5x7
# Each glyph: 7 rows of 5 cells, '#' = ink, '.' = blank. Hand-written.
FONT = {
    'A': ("#####", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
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
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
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
    '0': (".###.", "#..##", "#.#.#", "#.#.#", "##..#", "#...#", ".###."),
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
    '.': (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '-': (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '(': ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ')': ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '+': (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    '*': (".....", ".#.#.", "..#..", ".###.", "..#..", ".#.#.", "....."),
    '#': (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    '@': (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    '_': (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
}

# ---------------------------------------------------------------- colours
PAPER = (246, 241, 227)
INK = (20, 20, 20)
WHITE = (255, 255, 255)
RED = (166, 25, 46)
NAVY = (16, 36, 62)
BLUE = (29, 78, 137)
GREEN = (30, 107, 58)
GOLD = (176, 124, 0)
GREY = (107, 107, 107)
LGREY = (214, 208, 192)
PANEL = (255, 255, 255)
PURPLE = (94, 53, 130)


class Canvas:
    """1024x1024 RGB framebuffer with tiny vector primitives."""

    def __init__(self):
        self.px = bytearray(PAPER * (W * H))

    def _set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(W, x + w)
        y1 = min(H, y + h)
        for yy in range(y0, y1):
            base = (yy * W + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = c[0]
                self.px[i + 1] = c[1]
                self.px[i + 2] = c[2]

    def hline(self, x, y, w, c, t=1):
        for k in range(t):
            self.rect(x, y + k, w, 1, c)

    def vline(self, x, y, h, c, t=1):
        for k in range(t):
            self.rect(x + k, y, 1, h, c)

    def box(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for a in range(t):
                for b in range(t):
                    self._set(x0 + a, y0 + b, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self._set(xx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for k in range(t):
            rr = r - k
            for a in range(0, 360, 2):
                import math as _m
                self._set(cx + int(rr * _m.cos(_m.radians(a))),
                          cy + int(rr * _m.sin(_m.radians(a))), c)

    def tri(self, x0, y0, x1, y1, x2, y2, c):
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
                cc = 1 - a - b
                if a >= 0 and b >= 0 and cc >= 0:
                    self._set(xx, yy, c)

    def text(self, x, y, s, scale, c):
        """Draw uppercase-friendly text; unknown chars become spaces."""
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT.get(ch.upper(), FONT[' ']))
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '#':
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def wrap(self, s, scale, maxw):
        """Greedy word wrap; returns list of lines fitting maxw pixels."""
        words = s.split(' ')
        lines = []
        cur = ''
        for wd in words:
            trial = wd if not cur else cur + ' ' + wd
            if self.text_w(trial, scale) <= maxw:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def png_bytes(cv):
    """Encode the canvas as a deterministic PNG (filter 0, zlib level 9)."""
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        out += struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) +
            chunk(b'IDAT', comp) + chunk(b'IEND', b''))


# ---------------------------------------------------------------- helpers
BADGE_FILL = {'CONFIRMED': GREEN, 'OFFICIAL': NAVY, 'REPORTED': GOLD,
              'CLAIM': RED}


def badge(cv, x, y, kind, scale=1):
    """Credibility badge: filled tag with the kind word, top-right of panel."""
    w = cv.text_w(kind, scale) + 8
    h = 7 * scale + 6
    cv.rect(x - w, y, w, h, BADGE_FILL[kind])
    cv.text(x - w + 4, y + 3, kind, scale, WHITE)
    return w


def panel_frame(cv, x, y, w, h, accent):
    cv.rect(x, y, w, h, PANEL)
    cv.box(x, y, w, h, INK, 2)
    cv.rect(x, y, w, 5, accent)


def scene_title(cv, x, y, w, num, title, accent, scale=2):
    """Panel number + title, wrapped to 2 lines max."""
    cv.text(x, y, str(num) + '.', scale, accent)
    tw = cv.text_w(str(num) + '. ', scale)
    lines = cv.wrap(title, scale, w - tw - 4)
    for i, ln in enumerate(lines[:2]):
        cv.text(x + tw, y + i * (7 * scale + 3), ln, scale, INK)


def big_number(cv, x, y, s, accent, scale=3):
    cv.text(x, y, s, scale, accent)


def source_line(cv, x, y, s, w):
    cv.text(x, y, 'SOURCE: ' + s, 1, GREY)
    return y + 10


def draw_chart(cv, x, y, w, h, pts, lo, hi, colour):
    """Line chart of (label, value) points with a baseline and value tags."""
    cv.rect(x, y, w, h, WHITE)
    cv.box(x, y, w, h, INK, 1)
    # gridlines (no value labels: point tags carry the numbers)
    for val in (40000, 50000, 60000):
        gy = y + h - 16 - int((val - lo) / (hi - lo) * (h - 30))
        cv.hline(x + 2, gy, w - 4, LGREY, 1)
    n = len(pts)
    px = []
    for i, (lab, val) in enumerate(pts):
        cx = x + 30 + int(i * (w - 60) / max(1, n - 1))
        cy = y + h - 16 - int((val - lo) / (hi - lo) * (h - 30))
        px.append((cx, cy, lab, val))
    for i in range(n - 1):
        cv.line(px[i][0], px[i][1], px[i + 1][0], px[i + 1][1], colour, 3)
    for i, (cx, cy, lab, val) in enumerate(px):
        cv.disc(cx, cy, 5, colour)
        cv.disc(cx, cy, 2, WHITE)
        # first point's tag goes below the point (it sits at the top edge)
        ly = cy + 8 if i == 0 else cy - 20
        tag = '$' + format(val, ',')
        cv.rect(cx - 16, ly - 1, len(tag) * 6 + 4, 9, WHITE)
        cv.text(cx - 14, ly, tag, 1, INK)
        cv.text(cx - 10, y + h - 12, lab, 1, GREY)


def draw_map(cv, x, y, w, h, pins):
    """Stylised world map: rough continent blobs + numbered pins."""
    cv.rect(x, y, w, h, (216, 232, 240))
    cv.box(x, y, w, h, INK, 2)
    land = (58, 122, 80)
    # North America
    cv.rect(x + 30, y + 14, 150, 22, land)
    cv.rect(x + 60, y + 34, 90, 14, land)
    # South America
    cv.rect(x + 120, y + 48, 55, 20, land)
    # Europe
    cv.rect(x + 380, y + 12, 70, 16, land)
    # Africa
    cv.rect(x + 390, y + 30, 80, 34, land)
    # Asia
    cv.rect(x + 480, y + 10, 200, 28, land)
    cv.rect(x + 500, y + 38, 100, 16, land)
    # Australia
    cv.rect(x + 700, y + 54, 85, 14, land)
    # graticule
    for gx in range(x + 100, x + w, 100):
        cv.vline(gx, y, h, (190, 205, 218), 1)
    cv.hline(x, y + 36, w, (190, 205, 218), 1)
    cv.text(x + 8, y + 4, 'WORLD MAP - 12 STORIES PINNED', 1, NAVY)
    for num, px, py, lab in pins:
        cv.disc(x + px, y + py, 8, RED)
        cv.text(x + px - 3, y + py - 3, str(num), 1, WHITE)
        if not lab:
            continue
        lx = x + px + 11
        if lx + len(lab) * 6 > x + w - 4:
            lx = x + px - 11 - len(lab) * 6
        cv.text(lx, y + py - 3, lab, 1, INK)


# ------------------------------------------------------- scene pictograms
def pict_tanker(cv, x, y, w, h, c):
    cv.rect(x, y + h - 18, w, 14, NAVY)
    cv.rect(x + 6, y + h - 34, 22, 16, c)
    cv.rect(x + w - 28, y + h - 34, 22, 16, c)
    cv.tri(x + w // 2 - 8, y + 6, x + w // 2 + 8, y + 6,
           x + w // 2, y + h - 36, RED)
    cv.line(x + 2, y + h - 4, x + w - 2, y + h - 4, BLUE, 2)


def pict_jet(cv, x, y, w, h, c):
    cv.tri(x + 4, y + h // 2, x + w - 8, y + 4, x + w - 8, y + h - 4, c)
    cv.line(x + w // 2, y + h // 2 - 8, x + w // 2, y + h // 2 + 14, c, 3)
    cv.line(x + 4, y + h - 8, x + w - 4, y + h - 8, BLUE, 2)
    cv.line(x + 10, y + h - 2, x + w - 10, y + h - 2, BLUE, 2)


def pict_missile(cv, x, y, w, h, c):
    cv.line(x + 6, y + h - 6, x + w - 10, y + 6, c, 3)
    cv.tri(x + w - 16, y + 2, x + w - 2, y + 10, x + w - 14, y + 16, RED)
    cv.disc(x + w // 2, y + h - 16, 10, GOLD)
    cv.text(x + w // 2 - 3, y + h - 19, 'X', 1, WHITE)


def pict_flag(cv, x, y, w, h, c):
    for i in range(6):
        cv.rect(x, y + i * (h // 6), w, h // 6, RED if i % 2 == 0 else WHITE)
    cv.rect(x, y, w // 2, h // 2, NAVY)
    cv.disc(x + w // 4, y + h // 4, 5, WHITE)


def pict_tunnel(cv, x, y, w, h, c):
    cv.rect(x + 6, y + 10, w - 12, h - 10, GREY)
    cv.rect(x + 16, y + h - 30, w - 32, 30, INK)
    cv.tri(x + w // 2 - 10, y + 2, x + w // 2 + 10, y + 2,
           x + w // 2, y + h - 32, RED)
    cv.disc(x + w // 2, y + h - 16, 4, GOLD)


def pict_mine(cv, x, y, w, h, c):
    cv.tri(x + 4, y + h - 6, x + w // 2, y + 6, x + w - 4, y + h - 6, GREY)
    cv.tri(x + w // 2 + 6, y + h - 6, x + w - 20, y + 20,
           x + w - 2, y + h - 6, (140, 140, 140))
    cv.disc(x + w // 2, y + h - 22, 6, GOLD)


def pict_bars(cv, x, y, w, h, c):
    vals = (0.45, 0.7, 0.55, 1.0)
    bw = w // 5
    for i, v in enumerate(vals):
        bh = int((h - 8) * v)
        cv.rect(x + 6 + i * bw, y + h - bh, bw - 6, bh, c)


def pict_tent(cv, x, y, w, h, c):
    cv.tri(x + 6, y + h - 6, x + w // 2, y + 8, x + w - 6, y + h - 6, c)
    cv.tri(x + w // 2 - 8, y + h - 6, x + w // 2, y + h - 26,
           x + w // 2 + 8, y + h - 6, WHITE)
    for i in range(4):
        cv.line(x + 8 + i * 10, y + 4, x + 6 + i * 10, y + 12, BLUE, 2)


def pict_podium(cv, x, y, w, h, c):
    cv.rect(x + w // 2 - 16, y + h - 34, 32, 34, NAVY)
    cv.rect(x + w // 2 - 22, y + h - 42, 44, 8, c)
    cv.disc(x + w // 2, y + 14, 9, c)
    cv.rect(x + w // 2 - 7, y + 24, 14, 14, INK)


def pict_house(cv, x, y, w, h, c):
    cv.tri(x + 4, y + h // 2, x + w // 2, y + 4, x + w - 4, y + h // 2, c)
    cv.rect(x + 10, y + h // 2, w - 20, h // 2, NAVY)
    cv.rect(x + w // 2 - 7, y + h - 16, 14, 16, GOLD)


def pict_henna(cv, x, y, w, h, c):
    cv.disc(x + w // 2, y + h // 2, 18, c)
    cv.ring(x + w // 2, y + h // 2, 12, GOLD, 2)
    cv.disc(x + w // 2, y + h // 2, 4, WHITE)
    cv.line(x + 6, y + h - 6, x + w - 6, y + 6, RED, 2)


def pict_crane(cv, x, y, w, h, c):
    cv.vline(x + 12, y + 4, h - 4, c, 3)
    cv.hline(x + 12, y + 6, w - 20, c, 3)
    cv.line(x + w - 10, y + 6, x + w - 10, y + 26, c, 2)
    cv.rect(x + w - 18, y + 26, 16, 12, GOLD)
    cv.rect(x + 24, y + h - 12, w - 36, 12, GREY)


# ---------------------------------------------------------------- content
# Story 1 = headline (BTC crash). Stories 2-13 = drawn panels below.
# Stories 14-44 = briefs. Total 44.
PANELS = [
    # (num, title, big number, badge, accent, pict, source)
    (2, 'F-16 DOWN', '1 JET', 'CONFIRMED', NAVY, pict_jet,
     'AP'),
    (3, '5 TANKERS ABLAZE', '5 TANKERS', 'REPORTED', RED, pict_tanker,
     'IRAN REPORTS'),
    (4, 'RIYADH MISSILE', '1 DOWNED', 'CONFIRMED', GREEN, pict_missile,
     'SAUDI COALITION'),
    (5, 'HASAN EXECUTED', '13 KILLED', 'CONFIRMED', BLUE, pict_flag,
     'AP'),
    (6, 'TUNNEL FIRE', '26 KILLED', 'CONFIRMED', RED, pict_tunnel,
     'AFP'),
    (7, 'REKO DIQ ATTACK', '8 DEAD', 'CONFIRMED', NAVY, pict_mine,
     'PAKISTAN PM'),
    (8, 'RUSSIAN LOSSES', '600,000+', 'REPORTED', PURPLE, pict_bars,
     'UK SPY CHIEF'),
    (9, 'GAZA FLOODING', '4X CASES', 'REPORTED', BLUE, pict_tent,
     'UN NEWS / AP'),
    (10, 'WALTZ PRESS SEC', 'JAN 2027', 'OFFICIAL', NAVY, pict_podium,
     'WHITE HOUSE'),
    (11, 'JAPAN AID', '$18.8B', 'REPORTED', GREEN, pict_house,
     'REUTERS'),
    (12, 'HENNA HERITAGE', '17 TOTAL', 'OFFICIAL', GOLD, pict_henna,
     'UNESCO'),
    (13, 'INDONESIA PIPELINE', '$194B', 'OFFICIAL', GREEN, pict_crane,
     'NEW ASIA FORUM'),
]

BRIEFS = [
    (14, 'Guterres condemns West Bank church attacks. - UN'),
    (15, 'First Ebola vaccine trial doses given. - UN BRIEF'),
    (16, 'Yemen water crisis deepens as aid runs dry. - UN BRIEF'),
    (17, 'Corgis in Christmas jumpers stroll London for late Queen Elizabeth II.'),
    (18, 'US immigration agent critically injures man in Texas shooting. - AP'),
    (19, 'Saudi-led coalition launches response as Houthis threaten Riyadh.'),
    (20, 'Democrats seek leverage over Iran war in shutdown talks. - AP'),
    (21, 'Reuters: China tested satellite-based missile interception.'),
    (22, 'UN chief: Hormuz could reopen if US respects Iran nuclear rights.'),
    (23, 'India, Canada review trade pact progress ahead of Modi visit Dec 11-12.'),
    (24, 'FBI warns AI helping hackers automate cyberattacks on US targets.'),
    (25, 'SpiceJet flight operations uncertain amid financial strain.'),
    (26, 'India secures 52nd in first India-chaired governance index.'),
    (27, 'Modi attends 61st DGP/IGP conference in Tirupati.'),
    (28, 'Supreme Court to hear CEC/EC pleas on Dec 8, five-judge bench.'),
    (29, 'KL Rahul named India ODI vice-captain for Sri Lanka series.'),
    (30, 'Gukesh draws 8th game vs Sindarov, World Chess Championship.'),
    (31, 'Brazil court allows Discord livestreams after teen-death suspension.'),
    (32, 'Judge allows Trump to close, not demolish, Kennedy Center.'),
    (33, '4 Texas deputies wounded, suspect dead in Houston-area standoff. - AP'),
    (34, 'Flu surging across US, fueled by shopping and holiday gatherings. - AP'),
    (35, '5 dead at Russian nuclear centre after munitions blast.'),
    (36, 'Ukraine hit as Russia criticizes UK, France.'),
    (37, 'Kim returns to North Korea after China trip.'),
    (38, 'Europe calls to strengthen cybersecurity against AI.'),
    (39, 'Many nuns, friars abused by superiors - Vatican report.'),
    (40, 'Trump: Putin unlikely at Florida G20, Russia to send top official.'),
    (41, 'Pentagon may spend $1B to plug into Musk network.'),
    (42, 'UK picks Quantinuum to advance fault-tolerant quantum computing.'),
    (43, 'Somalia cholera cases surge as El Nino floods deepen crisis.'),
    (44, 'After 134 years, 6 Indigenous people from Paris human zoo head home.'),
]

PINS = [
    # (num, px, py, label) - label None means: named in the right legend
    (2, 500, 26, None),
    (3, 545, 52, None),
    (4, 490, 52, None),
    (5, 100, 40, 'TEXAS'),
    (6, 645, 24, 'CHINA'),
    (7, 580, 28, None),
    (8, 560, 12, 'RUSSIA'),
    (9, 460, 35, None),
    (10, 140, 20, 'USA'),
    (11, 705, 20, 'JAPAN'),
    (12, 600, 54, 'INDIA'),
    (13, 680, 54, 'INDO'),
]

# Middle-East cluster pins, named in the right-side legend with leaders
LEGEND = [
    (2, 500, 26, 'F-16 DOWN'),
    (3, 545, 52, 'TANKERS ABLAZE'),
    (4, 490, 52, 'RIYADH MISSILE'),
    (7, 580, 28, 'REKO DIQ'),
    (9, 460, 35, 'GAZA FLOODING'),
]

BIG_NUMBERS = [
    ('$41,000', 'BTC LOW DEC 5'),
    ('$3.6BN', 'LIQUIDATED 24H'),
    ('497,000', 'TRADERS WIPED OUT'),
    ('9/100', 'FEAR + GREED INDEX'),
    ('600,000+', 'RUSSIAN TROOPS KILLED'),
    ('26', 'KILLED, CHINA TUNNEL FIRE'),
]

TIMELINE = [
    'BTC $43,168',
    'F-16 DOWN',
    'TANKERS ABLAZE',
    'HASAN EXECUTED',
    'RIYADH MISSILE',
    'WALTZ NAMED',
]


def draw_panel(cv, x, y, w, h, num, title, bignum, kind, accent, pict, src):
    panel_frame(cv, x, y, w, h, accent)
    bw = badge(cv, x + w - 4, y + 6, kind)
    tw = cv.text_w(str(num) + '. ', 2)
    cv.text(x + 8, y + 10, str(num) + '.', 2, accent)
    lines = cv.wrap(title, 2, w - bw - tw - 20)
    for i, ln in enumerate(lines[:2]):
        cv.text(x + 8 + tw, y + 10 + i * 17, ln, 2, INK)
    cv.text(x + 8, y + 48, bignum, 3, accent)
    pict(cv, x + w - 68, y + 44, 58, 40, accent)
    cv.text(x + 8, y + h - 14, 'SOURCE: ' + src, 1, GREY)


def render():
    cv = Canvas()
    # ---- masthead
    cv.rect(0, 0, W, 64, NAVY)
    cv.text(12, 10, 'THE WORLD IN ONE PAGE', 4, WHITE)
    cv.text(1016 - cv.text_w('SUNDAY 6 DECEMBER 2026', 3), 12,
            'SUNDAY 6 DECEMBER 2026', 3, (255, 214, 90))
    cv.text(12, 42, '44 STORIES - 13 DRAWN SCENES - ALL TIMES UTC', 2,
            (200, 210, 225))
    cv.text(1016 - cv.text_w('NO. 13 IN THE SERIES', 2), 42,
            'NO. 13 IN THE SERIES', 2, (200, 210, 225))
    # ---- big-number strip
    cv.rect(0, 64, W, 46, WHITE)
    cv.hline(0, 64, W, INK, 2)
    cv.hline(0, 109, W, INK, 2)
    for i, (num, lab) in enumerate(BIG_NUMBERS):
        cx = 8 + i * 168
        if i:
            cv.vline(cx - 4, 66, 42, LGREY, 1)
        cv.text(cx, 70, num, 3, RED if i < 4 else NAVY)
        cv.text(cx, 94, lab, 1, GREY)
    # ---- headline zone
    cv.text(8, 118, '1. MARKETS - THE CRASH', 2, RED)
    cv.text(8, 140, 'BITCOIN CRASHES', 5, INK)
    cv.text(8, 178, 'TO $41,000', 5, RED)
    sub = ('DOWN 30% FROM THE DEC 3 HIGH OF $59,642 AS $3.6BN OF LEVERAGED '
           'BETS ARE WIPED OUT IN 24 HOURS')
    for i, ln in enumerate(cv.wrap(sub, 2, 656)):
        cv.text(8, 218 + i * 17, ln, 2, INK)
    # ---- right column: WHY IT FELL + DATE CHECK
    cv.rect(672, 110, 344, 92, WHITE)
    cv.box(672, 110, 344, 92, INK, 2)
    cv.text(680, 116, 'WHY IT FELL', 2, RED)
    why = ['DEC 2: US WARNS OF QUANTUM THREAT TO CRYPTO',
           'DEC 5: OPENAI + ANTHROPIC CONFIRM THE RISK',
           'DEC 4: $715M FLEES SPOT BTC ETFS IN ONE DAY']
    for i, ln in enumerate(why):
        for j, l2 in enumerate(cv.wrap(ln, 1, 328)):
            cv.text(680, 138 + i * 20 + j * 9, l2, 1, INK)
    cv.rect(672, 208, 344, 100, (255, 243, 205))
    cv.box(672, 208, 344, 100, RED, 2)
    cv.text(680, 214, 'DATE CHECK - EXCLUDED', 2, RED)
    for i, ln in enumerate([
            'KYIV STRIKE KILLED 2 - DEC 4',
            'INDIA 850-SEAT BILL - DEC 3',
            'NVIDIA CONTROL FAILURES - DEC 5',
            'JAPAN MARRIAGE RULING - DEC 5']):
        cv.text(680, 236 + i * 14, ln, 1, INK)
    cv.text(680, 294, 'NOT DEC 6 NEWS - LEFT OUT ON PURPOSE', 1, GREY)
    # ---- headline chart (DEC 3 high to DEC 6 live price)
    draw_chart(cv, 8, 252, 656, 56,
               [('DEC 3', 59642), ('DEC 4', 42000),
                ('DEC 5', 40907), ('DEC 6', 43168)],
               40000, 60000, RED)
    # ---- timeline strip
    cv.rect(0, 312, W, 28, (232, 226, 210))
    cv.hline(0, 312, W, INK, 1)
    cv.hline(0, 339, W, INK, 1)
    cv.text(12, 320, 'THE DAY IN UTC - IN ORDER:', 2, NAVY)
    for i, lab in enumerate(TIMELINE):
        dx = 330 + i * 115
        cv.disc(dx, 326, 5, RED)
        cv.text(dx + 10, 322, lab, 1, INK)
    # ---- scene panels: 3 rows x 4 cols
    for i, p in enumerate(PANELS):
        num, title, bignum, kind, accent, pict, src = p
        px = 8 + (i % 4) * 254
        py = 340 + (i // 4) * 100
        draw_panel(cv, px, py, 246, 94, num, title, bignum, kind, accent,
                   pict, src)
    # ---- world map strip
    draw_map(cv, 8, 640, 1008, 72, PINS)
    # leader legend for the Middle-East cluster (labels live over the Pacific)
    for i, (num, px, py, lab) in enumerate(LEGEND):
        ly = 646 + i * 11
        cv.line(8 + px + 8, 640 + py, 876, ly + 3, GREY, 1)
        cv.text(880, ly, str(num) + ' ' + lab, 1, INK)
    # ---- briefs
    cv.text(8, 718, 'THE DAY IN BRIEF - STORIES 14 TO 44', 2, NAVY)
    cv.text(1016 - cv.text_w('ALL TIMES UTC', 1), 722, 'ALL TIMES UTC', 1,
            GREY)
    cv.hline(8, 738, 1008, INK, 2)
    for i, (num, txt) in enumerate(BRIEFS):
        col = 0 if i < 16 else 1
        row = i if i < 16 else i - 16
        bx = 8 if col == 0 else 520
        by = 744 + row * 17
        cv.text(bx, by, str(num) + '.', 1, NAVY)
        tw = cv.text_w(str(num) + '. ', 1)
        lines = cv.wrap(txt, 1, 496 - tw - 4)
        for j, ln in enumerate(lines[:2]):
            cv.text(bx + tw, by + j * 9, ln, 1, INK)
    # ---- footer
    cv.hline(8, 1012, 1008, INK, 1)
    cv.text(8, 1015, 'SOURCES: AP, AFP, REUTERS, UN NEWS, LOKMAT TIMES, '
            'MANILA TIMES, JAGRAN, NEW ASIA FORUM', 1, GREY)
    return cv


def main():
    outdir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(outdir, exist_ok=True)
    data = png_bytes(render())
    with open(os.path.join(outdir, 'entry.png'), 'wb') as f:
        f.write(data)


if __name__ == '__main__':
    main()
