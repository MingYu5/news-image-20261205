#!/usr/bin/env python3
"""News poster for 5 December 2026 — make.fun news-image-20261205.

Renders a 1024x1024 newspaper front page summing up Saturday 5 December
2026 and writes it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).

Standard library only. No network, no clock, no randomness: two runs produce
byte-identical output. The PNG is encoded by hand (zlib) and all text is
drawn with a built-in 5x7 bitmap font.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 231)
INK = (16, 16, 16)
NAVY = (15, 36, 64)
RED = (166, 30, 34)
BLUE = (31, 93, 140)
TEAL = (18, 110, 105)
GOLD = (201, 162, 39)
LIGHT = (255, 255, 255)
GREY = (90, 90, 88)
SKY = (146, 190, 220)
SEA = (24, 84, 122)
SAND = (232, 214, 178)


# ------------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows of 5 characters ('#' = on).
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}

BLANK = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")


def text_width(text, scale):
    """Pixel width of text at the given scale (6 px advance per glyph)."""
    return len(text) * 6 * scale - scale


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.rect(x0 - thick // 2, y0 - thick // 2, thick, thick, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        """Fill a polygon with a scanline fill."""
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
                self.rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, c)

    def glyph(self, x, y, ch, scale, c):
        rows = FONT.get(ch, BLANK)
        for r, row in enumerate(rows):
            for col, bit in enumerate(row):
                if bit == '1':
                    self.rect(x + col * scale, y + r * scale, scale, scale, c)

    def text(self, x, y, s, scale, c):
        s = s.upper()
        for i, ch in enumerate(s):
            self.glyph(x + i * 6 * scale, y, ch, scale, c)
        return x + text_width(s, scale)

    def text_centred(self, cx, y, s, scale, c):
        self.text(cx - text_width(s.upper(), scale) // 2, y, s, scale, c)

    def wrap(self, x, y, s, scale, c, max_w, leading=None):
        """Word-wrap text into lines of at most max_w pixels. Returns next y."""
        if leading is None:
            leading = 9 * scale
        words = s.upper().split(' ')
        lines, cur = [], ''
        for wd in words:
            trial = (cur + ' ' + wd).strip()
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        for ln in lines:
            self.text(x, y, ln, scale, c)
            y += leading
        return y


# -------------------------------------------------------------- PNG writer
def write_png(path, cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        return out + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', comp)
    png += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------------ illustrations
def draw_jet_scene(cv, x, y, w, h):
    """F-16 over the Strait of Hormuz, with a drone rescue boat below."""
    # sky bands
    for i in range(6):
        cv.rect(x, y + i * (h // 3) // 6, w, (h // 3) // 6 + 1,
                (SKY[0] - i * 6, SKY[1] - i * 4, SKY[2] - i * 2))
    # sun
    cv.circle(x + w - 70, y + 52, 30, (255, 214, 120))
    cv.circle(x + w - 70, y + 52, 22, (255, 228, 150))
    # distant coast
    cv.poly([(x, y + h // 3), (x + 90, y + h // 3 - 26),
             (x + 210, y + h // 3 - 8), (x + w, y + h // 3 - 18),
             (x + w, y + h // 3), (x, y + h // 3)], (122, 116, 96))
    # sea
    cv.rect(x, y + h // 3, w, h - h // 3, SEA)
    for yy in range(y + h // 3 + 14, y + h - 8, 22):
        for xx in range(x + 12, x + w - 30, 64):
            cv.rect(xx, yy, 34, 3, (120, 180, 210))
    # jet silhouette (side view, nose right): slender dart fuselage,
    # swept delta wing below, small tail fin above the rear.
    jx, jy = x + 50, y + 46
    cv.poly([(jx, jy + 8), (jx + 168, jy), (jx + 208, jy + 8),
             (jx + 168, jy + 14), (jx, jy + 12)], (40, 44, 52))
    cv.poly([(jx + 92, jy + 12), (jx + 132, jy + 42), (jx + 148, jy + 12)],
            (40, 44, 52))
    cv.poly([(jx + 52, jy + 4), (jx + 74, jy - 18), (jx + 90, jy + 4)],
            (40, 44, 52))
    # smoke trail from the tail
    for i in range(5):
        cv.circle(jx - 8 - i * 16, jy + 12 + i * 2, 9 - i, (210, 210, 205))
    # drone boat
    bx, by = x + w // 2 - 60, y + h - 78
    cv.poly([(bx, by), (bx + 120, by), (bx + 104, by + 22),
             (bx + 16, by + 22)], (210, 60, 40))
    cv.rect(bx + 44, by - 16, 34, 16, (240, 240, 235))
    cv.rect(bx + 54, by - 26, 4, 10, (60, 60, 60))
    cv.circle(bx + 56, by - 30, 5, (60, 60, 60))
    # rescue ring + wake
    cv.circle(bx + 132, by + 34, 10, (255, 214, 120))
    cv.circle(bx + 132, by + 34, 6, SEA)
    cv.rect(bx - 40, by + 26, 200, 3, (200, 225, 240))
    cv.rect(bx - 24, by + 34, 168, 3, (170, 205, 225))


def draw_burst(cv, x, y, r, c):
    """Explosion starburst."""
    pts = []
    import math
    for i in range(16):
        ang = i * math.pi / 8
        rr = r if i % 2 == 0 else r // 2
        pts.append((x + int(rr * math.cos(ang)), y + int(rr * math.sin(ang))))
    cv.poly(pts, c)
    cv.circle(x, y, r // 3, (255, 220, 120))


def draw_chart(cv, x, y, w, h, c):
    """Falling market chart with axes."""
    cv.vline(x, y, h, INK)
    cv.hline(x, y + h - 1, w, INK)
    pts = [(x + 8, y + 12), (x + w // 3, y + 30), (x + w // 2, y + 26),
           (x + 2 * w // 3, y + 52), (x + w - 8, y + h - 14)]
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], c, 5)
    cv.line(pts[-1][0], pts[-1][1] - 12, pts[-1][0], pts[-1][1] + 12, c, 5)
    cv.line(pts[-1][0] - 12, pts[-1][1], pts[-1][0] + 12, pts[-1][1], c, 5)


def draw_gavel(cv, x, y, s, c):
    cv.rect(x, y, 34 * s // 10, 12 * s // 10, c)
    cv.rect(x + 4, y + 12 * s // 10, 6, 26 * s // 10, c)
    cv.rect(x - 6, y + 38 * s // 10, 44 * s // 10, 5, c)


def draw_scales(cv, x, y, s, c):
    # simple balance: post, crossbar, two hanging pans, base
    cv.rect(x + 20, y, 4, 44, c)
    cv.rect(x, y + 4, 44, 4, c)
    cv.line(x + 2, y + 8, x + 8, y + 26, c, 2)
    cv.line(x + 42, y + 8, x + 36, y + 26, c, 2)
    cv.rect(x - 2, y + 26, 20, 4, c)
    cv.rect(x + 26, y + 26, 20, 4, c)
    cv.rect(x + 2, y + 44, 40, 5, c)


def draw_ball(cv, x, y, r, c):
    cv.circle(x, y, r, (240, 240, 235))
    cv.circle(x, y, r, c)
    cv.circle(x, y, r - 3, (240, 240, 235))
    cv.poly([(x - 6, y - 8), (x + 6, y - 8), (x + 10, y + 2),
             (x, y + 10), (x - 10, y + 2)], (30, 30, 30))


# ------------------------------------------------------------------ layout
def panel(cv, x, y, w, h, kicker, head, body, accent):
    cv.rect(x, y, w, h, LIGHT)
    cv.rect(x, y, w, 3, accent)
    for xx in (x, x + w - 1):
        cv.vline(xx, y, h, (200, 196, 186))
    cv.hline(x, y + h - 1, w, (200, 196, 186))
    cv.text(x + 14, y + 14, kicker, 2, accent)
    yy = y + 14 + 18
    yy = cv.wrap(x + 14, yy, head, 3, INK, w - 28, leading=28)
    cv.wrap(x + 14, yy + 4, body, 2, (40, 40, 40), w - 28, leading=19)
    return yy


def build():
    cv = Canvas(W, H, PAPER)
    # masthead
    cv.rect(0, 0, W, 96, NAVY)
    cv.text_centred(W // 2, 22, "THE WORLD IN ONE DAY", 5, LIGHT)
    cv.text_centred(W // 2, 66, "MAKE.FUN DAILY NEWS POSTER", 2, GOLD)
    # date bar
    cv.rect(0, 96, W, 40, RED)
    cv.text_centred(W // 2, 107, "SATURDAY  5 DECEMBER 2026", 3, LIGHT)
    # ticker
    cv.text_centred(W // 2, 146,
                    "ALSO: HOUTHI MISSILE HITS SAUDI PORT - DOHA TALKS STALL - "
                    "UN WARNS OVER GAZA FLOODS", 2, RED)

    # ---- lead story
    lx, ly, lw, lh = 24, 176, 976, 330
    cv.rect(lx, ly, lw, lh, LIGHT)
    cv.rect(lx, ly, lw, 4, RED)
    cv.text(lx + 16, ly + 18, "LEAD STORY - GULF IN CRISIS", 2, RED)
    cv.wrap(lx + 16, ly + 44, "F-16 DOWN OVER THE STRAIT", 4, INK, 560,
            leading=38)
    cv.wrap(lx + 16, ly + 132,
            "US FIGHTER JET CRASHES NEAR HORMUZ. PILOT RESCUED BY DRONE "
            "BOAT AND IN GOOD SHAPE, TRUMP SAYS. IRAN CLAIMS FRIENDLY "
            "FIRE AS THE US-IRAN WAR ENTERS ITS 10TH MONTH.",
            2, (40, 40, 40), 560, leading=19)
    cv.wrap(lx + 16, ly + 246,
            "SAUDI ARABIA AND THE HOUTHIS TRADE STRIKES AS TALKS IN DOHA "
            "STALL.", 2, GREY, 560, leading=19)
    draw_jet_scene(cv, lx + 600, ly + 16, 360, 298)

    # ---- middle row: three stories
    my, mh = 522, 224
    mw = 312
    gap = 20
    x0 = 24
    panel(cv, x0, my, mw, mh, "WASHINGTON",
          "BOLTON JAILED",
          "EX-TRUMP ADVISER GETS 6 MONTHS IN PRISON FOR KEEPING "
          "CLASSIFIED FILES. FINED OVER $2M.", RED)
    draw_gavel(cv, x0 + mw - 66, my + mh - 62, 10, NAVY)
    panel(cv, x0 + (mw + gap), my, mw, mh, "TEXAS",
          "FIRST MILITARY EXECUTION IN 65 YEARS",
          "SUPREME COURT CLEARS FIRING-SQUAD EXECUTION OF NIDAL HASAN.",
          RED)
    draw_scales(cv, x0 + (mw + gap) + mw - 68, my + mh - 62, 1, NAVY)
    panel(cv, x0 + 2 * (mw + gap), my, mw, mh, "RUSSIA",
          "BLAST AT NUCLEAR CENTRE",
          "FIVE KILLED IN EXPLOSION AT A NUCLEAR WEAPONS RESEARCH "
          "SITE. OFFICIALS SAY NO THREAT.", RED)
    draw_burst(cv, x0 + 2 * (mw + gap) + mw - 52, my + mh - 52, 34, GOLD)

    # ---- bottom row: three stories
    by, bh = 762, 224
    panel(cv, x0, by, mw, bh, "MARKETS",
          "WALL ST SLIDES",
          "NVIDIA -7.8% ON FEARS ITS FILING MAY BE DELAYED. ORACLE "
          "-9.5% AS AI WORRIES SPREAD.", RED)
    draw_chart(cv, x0 + mw - 118, by + bh - 66, 100, 52, RED)
    panel(cv, x0 + (mw + gap), by, mw, bh, "ASIA",
          "INDIA LIFTS RATES",
          "RBI RAISES REPO RATE TO 6% TO FIGHT INFLATION. US JOBS: "
          "6,000 CUT IN NOVEMBER.", RED)
    cv.text(x0 + (mw + gap) + mw - 96, by + bh - 52, "6%", 5, TEAL)
    panel(cv, x0 + 2 * (mw + gap), by, mw, bh, "SPORT",
          "ARSENAL HELD AGAIN",
          "GUNNERS DRAW 1-1 AT BRENTFORD, A THIRD STRAIGHT DRAW. "
          "SOUTH AFRICA SWEEP INDIA.", RED)
    draw_ball(cv, x0 + 2 * (mw + gap) + mw - 34, by + bh - 38, 19, INK)

    # footer
    cv.rect(0, 1000, W, 24, NAVY)
    cv.text_centred(W // 2, 1006,
                    "SUMMARY OF THE DAY'S WORLD NEWS - 5 DECEMBER 2026",
                    2, LIGHT)
    return cv


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out_dir, exist_ok=True)
    cv = build()
    path = os.path.join(out_dir, 'entry.png')
    n = write_png(path, cv)
    print("wrote %s (%d bytes, %dx%d)" % (path, n, W, H))


if __name__ == '__main__':
    main()
