#!/usr/bin/env python3
"""news-image-20261129: draw one front-page image summing up the world news of
Sunday 29 November 2026 and write it to /output/entry.png.

Pure Python 3 standard library only (struct, zlib): no network, no files read
beyond this program, no randomness, no clock -- two runs write identical bytes.

The image is a newspaper front page: a masthead naming the day, one lead story
(Spain's snap general election) and five more panels, plus a footer strip of
three further stories, all drawn with a small embedded 5x7 bitmap font and
simple pictograms. Stories were checked against news reported on 29 Nov 2026.
"""

import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024
OUT_NAME = "entry.png"

# ---------------------------------------------------------------- font: 5x7 --
# Each glyph is 7 rows of 5 bits ("1" = ink). Only capitals, digits and the
# punctuation the page needs -- every label on the page is set in capitals.
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ",": ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    ";": ["00000", "01100", "01100", "00000", "01100", "00100", "01000"],
    "-": ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "%": ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "&": ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "?": ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
    "=": ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
    "*": ["00000", "10101", "01110", "11111", "01110", "10101", "00000"],
    "~": ["00000", "00000", "01001", "10110", "00000", "00000", "00000"],
}

# ------------------------------------------------------------- canvas ------
class Canvas:
    """An RGB pixel buffer with filled shapes and bitmap text."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = color

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                self.px[base + (xx - x0) * 3: base + (xx - x0) * 3 + 3] = color

    def hline(self, x, y, w, color):
        self.rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.rect(x, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.rect(x0, y0, thick, thick, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def disc(self, cx, cy, r, color):
        self.circle(cx, cy, r, color)

    def ring(self, cx, cy, r, color, thick=3):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - thick) ** 2 <= d <= r * r:
                    self.set(xx, yy, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
                c = 1 - a - b
                if a >= 0 and b >= 0 and c >= 0:
                    self.set(xx, yy, color)

    # -- text -------------------------------------------------------------
    def text_width(self, s, scale):
        return len(s) * 6 * scale - scale

    def draw_text(self, x, y, s, scale, color):
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT["?"])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def draw_text_centered(self, cx, y, s, scale, color):
        self.draw_text(cx - self.text_width(s, scale) // 2, y, s, scale, color)

    def draw_wrapped(self, x, y, s, scale, color, max_w, line_h):
        """Word-wrap s into lines no wider than max_w; returns y after last line."""
        words = s.split(" ")
        lines, cur = [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if self.text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        for ln in lines:
            self.draw_text(x, y, ln, scale, color)
            y += line_h
        return y


def _chunk(kind, data):
    crc = zlib.crc32(kind)
    crc = zlib.crc32(data, crc)
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", crc & 0xFFFFFFFF)


def encode_png(canvas):
    """Encode the canvas as a PNG (8-bit RGB, no filters, fixed level)."""
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for yy in range(canvas.h):
        raw.append(0)
        raw += canvas.px[yy * stride:(yy + 1) * stride]
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    return png


# ------------------------------------------------------------- palette -----
PAPER = bytes([247, 243, 232])
INK = bytes([20, 28, 46])
NAVY = bytes([18, 38, 74])
NAVY2 = bytes([28, 58, 108])
RED = bytes([178, 34, 34])
GOLD = bytes([255, 211, 77])
WHITE = bytes([255, 255, 255])
GREY = bytes([90, 96, 110])
LIGHT = bytes([232, 228, 216])
SKY = bytes([140, 190, 230])
GREEN = bytes([46, 125, 70])
ORANGE = bytes([230, 120, 30])
TEAL = bytes([0, 130, 130])

# ----------------------------------------------------------- pictograms -----
def starburst(c, cx, cy, r_outer, r_inner, color, points=8):
    import math
    pts = []
    for i in range(points * 2):
        r = r_outer if i % 2 == 0 else r_inner
        a = math.pi * i / points - math.pi / 2
        pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
    for i in range(len(pts)):
        x0, y0 = pts[i]
        x1, y1 = pts[(i + 1) % len(pts)]
        c.triangle(cx, cy, x0, y0, x1, y1, color)


def pict_ballot(c, x, y, s):
    """Ballot box with a ballot paper going in and a big tick."""
    c.rect(x, y + 55 * s // 10, 100 * s // 10, 60 * s // 10, RED)
    c.rect(x, y + 55 * s // 10, 100 * s // 10, 10 * s // 10, NAVY)
    c.rect(x + 35 * s // 10, y + 50 * s // 10, 30 * s // 10, 8 * s // 10, INK)
    c.rect(x + 38 * s // 10, y + 8 * s // 10, 24 * s // 10, 44 * s // 10, SKY)
    c.rect(x + 38 * s // 10, y + 8 * s // 10, 24 * s // 10, 3 * s // 10, INK)
    c.rect(x + 38 * s // 10, y + 8 * s // 10, 3 * s // 10, 44 * s // 10, INK)
    c.rect(x + 59 * s // 10, y + 8 * s // 10, 3 * s // 10, 44 * s // 10, INK)
    c.hline(x + 42 * s // 10, y + 18 * s // 10, 16 * s // 10, GREY)
    c.hline(x + 42 * s // 10, y + 28 * s // 10, 16 * s // 10, GREY)
    c.line(x + 8 * s // 10, y + 95 * s // 10, x + 30 * s // 10,
           y + 115 * s // 10, GOLD, 6)
    c.line(x + 30 * s // 10, y + 115 * s // 10, x + 78 * s // 10,
           y + 62 * s // 10, GOLD, 6)


def pict_island_vote(c, x, y, s):
    """Green island with a ballot tick above it."""
    c.disc(x + 55 * s // 10, y + 70 * s // 10, 42 * s // 10, GREEN)
    c.disc(x + 40 * s // 10, y + 62 * s // 10, 18 * s // 10, bytes([90, 170, 90]))
    c.disc(x + 72 * s // 10, y + 82 * s // 10, 12 * s // 10, bytes([90, 170, 90]))
    c.line(x + 18 * s // 10, y + 30 * s // 10, x + 42 * s // 10,
           y + 52 * s // 10, RED, 7)
    c.line(x + 42 * s // 10, y + 52 * s // 10, x + 95 * s // 10,
           y + 2 * s // 10, RED, 7)


def pict_school_blast(c, x, y, s):
    """Schoolhouse with a blast starburst behind its roof."""
    starburst(c, x + 55 * s // 10, y + 28 * s // 10, 34 * s // 10,
              14 * s // 10, ORANGE)
    c.disc(x + 55 * s // 10, y + 28 * s // 10, 10 * s // 10, GOLD)
    c.rect(x + 15 * s // 10, y + 62 * s // 10, 80 * s // 10, 52 * s // 10, NAVY2)
    c.triangle(x + 8 * s // 10, y + 64 * s // 10, x + 102 * s // 10,
               y + 64 * s // 10, x + 55 * s // 10, y + 30 * s // 10, RED)
    c.rect(x + 45 * s // 10, y + 88 * s // 10, 20 * s // 10, 26 * s // 10, GOLD)
    c.rect(x + 22 * s // 10, y + 72 * s // 10, 14 * s // 10, 12 * s // 10, SKY)
    c.rect(x + 74 * s // 10, y + 72 * s // 10, 14 * s // 10, 12 * s // 10, SKY)


def pict_wedding_blast(c, x, y, s):
    """Starburst over two small houses: a wedding venue hit by airstrikes."""
    starburst(c, x + 55 * s // 10, y + 30 * s // 10, 36 * s // 10,
              15 * s // 10, RED)
    c.disc(x + 55 * s // 10, y + 30 * s // 10, 11 * s // 10, GOLD)
    c.rect(x + 12 * s // 10, y + 78 * s // 10, 36 * s // 10, 36 * s // 10, TEAL)
    c.triangle(x + 8 * s // 10, y + 80 * s // 10, x + 52 * s // 10,
               y + 80 * s // 10, x + 30 * s // 10, y + 56 * s // 10, INK)
    c.rect(x + 62 * s // 10, y + 78 * s // 10, 36 * s // 10, 36 * s // 10, NAVY2)
    c.triangle(x + 58 * s // 10, y + 80 * s // 10, x + 102 * s // 10,
               y + 80 * s // 10, x + 80 * s // 10, y + 56 * s // 10, INK)
    c.disc(x + 30 * s // 10, y + 100 * s // 10, 5 * s // 10, GOLD)
    c.disc(x + 80 * s // 10, y + 100 * s // 10, 5 * s // 10, GOLD)


def pict_quake(c, x, y, s):
    """City towers on shaking ground, with seismic waves."""
    c.rect(x + 12 * s // 10, y + 52 * s // 10, 22 * s // 10, 62 * s // 10, NAVY2)
    c.rect(x + 42 * s // 10, y + 30 * s // 10, 26 * s // 10, 84 * s // 10, INK)
    c.rect(x + 76 * s // 10, y + 62 * s // 10, 22 * s // 10, 52 * s // 10, NAVY2)
    c.rect(x + 46 * s // 10, y + 38 * s // 10, 6 * s // 10, 6 * s // 10, GOLD)
    c.rect(x + 46 * s // 10, y + 52 * s // 10, 6 * s // 10, 6 * s // 10, GOLD)
    c.rect(x + 58 * s // 10, y + 66 * s // 10, 6 * s // 10, 6 * s // 10, GOLD)
    c.rect(x, y + 114 * s // 10, 110 * s // 10, 6 * s // 10, RED)
    c.line(x + 6 * s // 10, y + 14 * s // 10, x + 26 * s // 10, y + 14 * s // 10,
           RED, 4)
    c.line(x + 26 * s // 10, y + 14 * s // 10, x + 34 * s // 10, y + 2 * s // 10,
           RED, 4)
    c.line(x + 34 * s // 10, y + 2 * s // 10, x + 46 * s // 10, y + 24 * s // 10,
           RED, 4)
    c.line(x + 46 * s // 10, y + 24 * s // 10, x + 58 * s // 10, y + 8 * s // 10,
           RED, 4)
    c.line(x + 58 * s // 10, y + 8 * s // 10, x + 78 * s // 10, y + 14 * s // 10,
           RED, 4)


def pict_drones(c, x, y, s):
    """Sea and sky: a small warship hit by a drone strike, waves below."""
    c.rect(x + 8 * s // 10, y + 66 * s // 10, 94 * s // 10, 18 * s // 10, INK)
    c.rect(x + 30 * s // 10, y + 44 * s // 10, 34 * s // 10, 22 * s // 10, NAVY2)
    c.vline(x + 62 * s // 10, y + 26 * s // 10, 20 * s // 10, INK)
    starburst(c, x + 55 * s // 10, y + 30 * s // 10, 22 * s // 10, 9 * s // 10,
              ORANGE, points=6)
    c.line(x + 4 * s // 10, y + 96 * s // 10, x + 24 * s // 10, y + 90 * s // 10,
           SKY, 4)
    c.line(x + 24 * s // 10, y + 90 * s // 10, x + 44 * s // 10, y + 96 * s // 10,
           SKY, 4)
    c.line(x + 56 * s // 10, y + 96 * s // 10, x + 76 * s // 10, y + 90 * s // 10,
           SKY, 4)
    c.line(x + 76 * s // 10, y + 90 * s // 10, x + 104 * s // 10, y + 96 * s // 10,
           SKY, 4)


# -------------------------------------------------------------- layout -----
def panel(c, x, y, w, h, kicker, headline, body, pict, accent):
    c.rect(x, y, w, h, WHITE)
    c.rect(x, y, w, 6, accent)
    c.rect(x, y, 6, h, accent)
    c.rect(x + w - 6, y, 6, h, accent)
    c.rect(x, y + h - 6, w, 6, accent)
    c.draw_text(x + 18, y + 16, kicker, 2, accent)
    hy = y + 44
    hy = c.draw_wrapped(x + 18, hy, headline, 3, INK, w - 28, 30)
    pict(c, x + 18, y + h - 138, 11)
    bx = x + 150
    c.draw_wrapped(bx, y + h - 122, body, 2, INK, w - 150 - 18, 18)


def build():
    c = Canvas(WIDTH, HEIGHT, PAPER)
    # Masthead.
    c.rect(0, 0, WIDTH, 168, NAVY)
    c.rect(0, 168, WIDTH, 8, RED)
    c.draw_text_centered(WIDTH // 2, 22, "THE WORLD IN ONE DAY", 3, GOLD)
    c.draw_text_centered(WIDTH // 2, 62, "SUNDAY 29 NOVEMBER 2026", 5, WHITE)
    c.draw_text_centered(WIDTH // 2, 122,
                         "SIX STORIES THAT DEFINED THE DAY - IN ONE IMAGE", 2,
                         bytes([200, 210, 230]))
    # Lead story: Spain votes.
    c.rect(24, 196, 976, 252, WHITE)
    c.rect(24, 196, 976, 6, RED)
    c.rect(24, 196, 6, 252, RED)
    c.rect(24 + 976 - 6, 196, 6, 252, RED)
    c.rect(24, 196 + 252 - 6, 976, 6, RED)
    c.draw_text(48, 216, "LEAD STORY  -  EUROPE", 2, RED)
    c.draw_text(48, 246, "SPAIN VOTES TODAY", 4, INK)
    c.draw_wrapped(48, 292,
                   "SNAP GENERAL ELECTION: 38.7 MILLION VOTERS CHOOSE 350 SEATS. "
                   "POLLS PUT THE CONSERVATIVE PEOPLE'S PARTY AHEAD AS SPAIN "
                   "DECIDES ITS NEXT GOVERNMENT.", 2, INK, 620, 20)
    pict_ballot(c, 760, 216, 16)
    # Key-numbers strip along the bottom of the lead panel, so the space
    # under the body copy carries the election's figures at a glance.
    c.hline(48, 410, 928, RED)
    c.draw_text(48, 424,
                "38.7 MILLION VOTERS - 350 SEATS - POLLS 09:00-20:00 CET",
                2, RED)
    # 2 x 2 grid of further stories.
    gy = 468
    gh = 218
    panel(c, 24, gy, 484, gh, "ASIA - TAIWAN",
          "KMT WINS, NUCLEAR YES",
          "OPPOSITION KMT TAKES 11 OF 22 MAYOR AND COUNTY POSTS. THE NUCLEAR "
          "REFERENDUM PASSES 62% TO 38%: 7.4M YES, 4.6M NO.",
          pict_island_vote, GREEN)
    panel(c, 516, gy, 484, gh, "ASIA - AFGHANISTAN",
          "SCHOOL BLAST KILLS 10",
          "EXPLOSION AT A MINING-EXPLOSIVES DEPOT IN KUNAR WOUNDS 110, MOSTLY "
          "CHILDREN. THE TOLL IS STILL RISING.",
          pict_school_blast, ORANGE)
    panel(c, 24, gy + gh + 16, 484, gh, "ASIA - MYANMAR",
          "AIRSTRIKES KILL ABOUT 60",
          "THREE DAYS OF STRIKES HIT MOE BYE: 21 DEAD AT A WEDDING VENUE, "
          "INCLUDING FIVE CHILDREN, WITNESSES SAY.",
          pict_wedding_blast, RED)
    panel(c, 516, gy + gh + 16, 484, gh, "AMERICAS - CALIFORNIA",
          "M5.0 QUAKE SHAKES L.A.",
          "MAGNITUDE 5.0 EARTHQUAKE OFF MANHATTAN BEACH RATTLES THE CITY. NO "
          "MAJOR DAMAGE REPORTED.",
          pict_quake, TEAL)
    # Also-today strip: Ukraine, Gaza, Davis Cup.
    fy = 920
    c.rect(24, fy, 976, 80, NAVY)
    c.draw_text(44, fy + 12, "ALSO TODAY - 29 NOV 2026:", 2, GOLD)
    c.draw_text(44, fy + 40,
                "UKRAINE: RUSSIAN DRONES KILL 10 CIVILIANS, 7 IN NIZHYN.", 2,
                WHITE)
    c.draw_text(44, fy + 62,
                "DAVIS CUP: SPAIN INTO FINAL 2-0.  GAZA: FUNERALS FOR 2 MSF "
                "STAFF.", 2, WHITE)
    return c


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(build())
    path = os.path.join(out_dir, OUT_NAME)
    with open(path, "wb") as f:
        f.write(png)
    print(f"wrote {path} ({len(png)} bytes, {WIDTH}x{HEIGHT})")


if __name__ == "__main__":
    main()
