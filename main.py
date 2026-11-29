#!/usr/bin/env python3
"""news-image-20261129 variant A: dense broadsheet front page "THE WORLD".

Pure Python 3 stdlib. Draws a 1024x1024 newspaper front page summing up
Sunday 29 November 2026 world news and writes it to /output/entry.png.
Deterministic: fixed layout, no randomness, no timestamps, no network.
"""
import os
import struct
import zlib

W, H = 1024, 1024
INK = (20, 20, 20)
PAPER = (250, 248, 240)
RED = (178, 34, 34)
GREY = (110, 110, 110)
WHITE = (255, 255, 255)
LIGHT = (232, 228, 218)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '1' = ink. All text is uppercased.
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
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
}

# ---------------------------------------------------------------- canvas
buf = bytearray(b'\xfa\xf8\xf0' * (W * H))  # paper background


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def rect(x, y, w, h, c):
    for yy in range(y, y + h):
        if 0 <= yy < H:
            xa = max(x, 0)
            xb = min(x + w, W)
            for xx in range(xa, xb):
                i = (yy * W + xx) * 3
                buf[i], buf[i + 1], buf[i + 2] = c


def hline(x0, x1, y, c, t=1):
    rect(x0, y, x1 - x0, t, c)


def vline(x, y0, y1, c, t=1):
    rect(x, y0, t, y1 - y0, c)


def line(x0, y0, x1, y1, c):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def circle(cx, cy, r, c, fill=False):
    if fill:
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    px(xx, yy, c)
    else:
        x, y, d = r, 0, 1 - r
        while x >= y:
            for a, b in ((x, y), (y, x), (-x, y), (-y, x),
                         (x, -y), (y, -x), (-x, -y), (-y, -x)):
                px(cx + a, cy + b, c)
            y += 1
            if d <= 0:
                d += 2 * y + 1
            else:
                x -= 1
                d += 2 * (y - x) + 1


def tri(x0, y0, x1, y1, x2, y2, c, fill=False):
    if fill:
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
        d = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / d
                b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / d
                if a >= 0 and b >= 0 and a + b <= 1:
                    px(xx, yy, c)
    else:
        line(x0, y0, x1, y1, c)
        line(x1, y1, x2, y2, c)
        line(x2, y2, x0, y0, c)


# ---------------------------------------------------------------- text
def text_w(s, scale):
    return len(s) * 6 * scale


def draw_text(s, x, y, scale=1, c=INK):
    s = s.upper()
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == '1':
                    rect(cx + col * scale, y + row * scale, scale, scale, c)
        cx += 6 * scale
    return cx


def center_text(s, y, scale=1, c=INK, x0=0, x1=W):
    w = text_w(s.upper(), scale)
    draw_text(s, x0 + (x1 - x0 - w) // 2, y, scale, c)


def wrap(s, maxchars):
    words = s.upper().split(' ')
    lines, cur = [], ''
    for wd in words:
        if cur and len(cur) + 1 + len(wd) > maxchars:
            lines.append(cur)
            cur = wd
        else:
            cur = (cur + ' ' + wd).strip()
    if cur:
        lines.append(cur)
    return lines


def para(s, x, y, maxchars, scale=1, c=INK, leading=None):
    lh = (leading if leading is not None else 9 * scale)
    for ln in wrap(s, maxchars):
        draw_text(ln, x, y, scale, c)
        y += lh
    return y

# ---------------------------------------------------------------- PNG encoder
def _chunk(typ, data):
    out = struct.pack('>I', len(data)) + typ + data
    return out + struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)


def encode_png():
    raw = b''.join(b'\x00' + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n' + _chunk(b'IHDR', ihdr)
            + _chunk(b'IDAT', zlib.compress(raw, 9)) + _chunk(b'IEND', b''))


# ---------------------------------------------------------------- icons
def icon(kind, x, y, s=44, c=INK):
    """Small pictogram inside a s x s box at (x, y)."""
    if kind == 'ballot':  # ballot box + check
        rect(x + 4, y + 18, s - 8, s - 22, c)
        rect(x + 2, y + 14, s - 4, 5, c)
        rect(x + s // 2 - 6, y + 2, 12, 12, PAPER)
        rect(x + s // 2 - 6, y + 2, 12, 12, c)
        rect(x + s // 2 - 6, y + 2, 12, 3, PAPER)
        line(x + 8, y + 30, x + 16, y + 38, RED)
        line(x + 16, y + 38, x + 30, y + 22, RED)
    elif kind == 'vote':  # raised hand + ballot slip
        rect(x + 6, y + 6, 20, 26, c)
        rect(x + 9, y + 9, 14, 20, PAPER)
        line(x + 12, y + 24, x + 16, y + 28, RED)
        line(x + 16, y + 28, x + 23, y + 16, RED)
        rect(x + 28, y + 30, 10, 10, c)
    elif kind == 'ship':  # tanker on waves
        tri(x + 4, y + 10, x + 34, y + 10, x + 30, y + 26, c, fill=True)
        rect(x + 14, y + 2, 4, 10, c)
        rect(x + 24, y + 6, 4, 6, c)
        for yy in (32, 38):
            line(x + 2, yy, x + 12, yy, c)
            line(x + 16, yy, x + 26, yy, c)
            line(x + 30, yy, x + 40, yy, c)
    elif kind == 'blast':  # explosion starburst
        for ang in range(0, 360, 30):
            import math
            r1, r2 = 6, 20
            a = math.radians(ang)
            line(x + 22 + int(r1 * math.cos(a)), y + 22 + int(r1 * math.sin(a)),
                 x + 22 + int(r2 * math.cos(a)), y + 22 + int(r2 * math.sin(a)), c)
        circle(x + 22, y + 22, 7, RED, fill=True)
    elif kind == 'quake':  # zigzag crack
        line(x + 4, y + 8, x + 14, y + 20, c)
        line(x + 14, y + 20, x + 22, y + 10, c)
        line(x + 22, y + 10, x + 30, y + 26, c)
        line(x + 30, y + 26, x + 40, y + 16, c)
        rect(x + 6, y + 32, 32, 4, c)
        rect(x + 10, y + 38, 24, 3, c)
    elif kind == 'tennis':
        circle(x + 22, y + 22, 16, c)
        line(x + 10, y + 12, x + 18, y + 22, c)
        line(x + 18, y + 22, x + 10, y + 32, c)
        line(x + 34, y + 12, x + 26, y + 22, c)
        line(x + 26, y + 22, x + 34, y + 32, c)
    elif kind == 'chess':
        for r in range(4):
            for col in range(4):
                if (r + col) % 2 == 0:
                    rect(x + 4 + col * 9, y + 4 + r * 9, 9, 9, c)
        circle(x + 13, y + 13, 5, RED, fill=True)
    elif kind == 'flag':
        vline(x + 8, y + 4, y + 40, c, 3)
        tri(x + 11, y + 4, x + 38, y + 12, x + 11, y + 20, RED, fill=True)
    elif kind == 'cross':  # medical cross
        rect(x + 16, y + 4, 12, 36, RED)
        rect(x + 4, y + 16, 36, 12, RED)
    elif kind == 'rocket':
        tri(x + 22, y + 2, x + 30, y + 22, x + 14, y + 22, c, fill=True)
        tri(x + 14, y + 22, x + 8, y + 34, x + 18, y + 26, c, fill=True)
        tri(x + 30, y + 22, x + 36, y + 34, x + 26, y + 26, c, fill=True)
        line(x + 22, y + 34, x + 22, y + 42, RED)
    elif kind == 'chip':
        rect(x + 10, y + 10, 24, 24, c)
        rect(x + 16, y + 16, 12, 12, PAPER)
        for i in range(3):
            hline(x + 4, x + 10, y + 14 + i * 8, c, 2)
            hline(x + 34, x + 40, y + 14 + i * 8, c, 2)
    elif kind == 'shield':
        tri(x + 22, y + 4, x + 38, y + 10, x + 38, y + 26, c, fill=False)
        line(x + 38, y + 26, x + 22, y + 40, c)
        line(x + 22, y + 40, x + 6, y + 26, c)
        line(x + 6, y + 26, x + 6, y + 10, c)
        line(x + 6, y + 10, x + 22, y + 4, c)
        line(x + 16, y + 20, x + 21, y + 26, RED)
        line(x + 21, y + 26, x + 30, y + 14, RED)
    elif kind == 'parade':  # balloon
        circle(x + 22, y + 16, 13, RED)
        line(x + 22, y + 29, x + 22, y + 40, c)
        line(x + 18, y + 40, x + 26, y + 40, c)
    elif kind == 'people':
        circle(x + 14, y + 12, 7, c)
        circle(x + 30, y + 12, 7, c)
        tri(x + 5, y + 40, x + 14, y + 22, x + 23, y + 40, c, fill=True)
        tri(x + 21, y + 40, x + 30, y + 22, x + 39, y + 40, c, fill=True)
    elif kind == 'pact':  # two hands / clasped
        rect(x + 4, y + 14, 16, 16, c)
        rect(x + 24, y + 14, 16, 16, RED)
        line(x + 20, y + 22, x + 24, y + 22, c)
    elif kind == 'drill':  # mountain / landing craft
        tri(x + 4, y + 38, x + 22, y + 8, x + 40, y + 38, c, fill=True)
        tri(x + 22, y + 8, x + 26, y + 16, x + 18, y + 16, PAPER, fill=True)
        rect(x + 2, y + 38, 40, 3, c)
    elif kind == 'ban':
        circle(x + 22, y + 22, 17, c)
        line(x + 10, y + 34, x + 34, y + 10, RED)
    elif kind == 'oil':  # derrick
        line(x + 12, y + 40, x + 18, y + 6, c)
        line(x + 32, y + 40, x + 26, y + 6, c)
        line(x + 14, y + 30, x + 30, y + 30, c)
        line(x + 16, y + 18, x + 28, y + 18, c)
        line(x + 18, y + 6, x + 26, y + 6, c)
        circle(x + 22, y + 12, 3, RED, fill=True)
    elif kind == 'anchor':
        circle(x + 22, y + 8, 5, c)
        vline(x + 22, y + 13, y + 38, c, 3)
        hline(x + 10, x + 34, y + 18, c, 3)
        line(x + 8, y + 28, x + 22, y + 40, c)
        line(x + 36, y + 28, x + 22, y + 40, c)
    elif kind == 'drone':
        circle(x + 10, y + 10, 5, c)
        circle(x + 34, y + 10, 5, c)
        circle(x + 10, y + 34, 5, c)
        circle(x + 34, y + 34, 5, c)
        rect(x + 16, y + 16, 12, 12, RED)
        line(x + 14, y + 14, x + 18, y + 18, c)
        line(x + 30, y + 14, x + 26, y + 18, c)
        line(x + 14, y + 30, x + 18, y + 26, c)
        line(x + 30, y + 30, x + 26, y + 26, c)
    elif kind == 'target':
        circle(x + 22, y + 22, 17, c)
        circle(x + 22, y + 22, 10, PAPER)
        circle(x + 22, y + 22, 10, c)
        circle(x + 22, y + 22, 4, RED, fill=True)
    elif kind == 'money':
        circle(x + 22, y + 22, 17, c)
        circle(x + 22, y + 22, 13, PAPER)
        draw_text('$', x + 17, y + 13, 2, RED)
    elif kind == 'storm':
        circle(x + 16, y + 16, 9, c)
        circle(x + 28, y + 14, 11, c)
        rect(x + 8, y + 18, 28, 8, c)
        for xx in (12, 22, 32):
            line(xx, y + 30, xx - 3, y + 40, RED)
    elif kind == 'health':
        rect(x + 18, y + 6, 8, 32, RED)
        rect(x + 6, y + 18, 32, 8, RED)
        circle(x + 22, y + 22, 19, c)
    elif kind == 'ball':
        circle(x + 22, y + 22, 17, c)
        tri(x + 22, y + 16, x + 28, y + 22, x + 16, y + 22, c, fill=True)
        line(x + 22, y + 16, x + 22, y + 5, c)
        line(x + 28, y + 22, x + 38, y + 28, c)
        line(x + 16, y + 22, x + 6, y + 28, c)
    elif kind == 'crown':
        tri(x + 6, y + 34, x + 6, y + 14, x + 16, y + 24, c, fill=True)
        tri(x + 22, y + 34, x + 22, y + 8, x + 30, y + 24, c, fill=True)
        tri(x + 38, y + 34, x + 38, y + 14, x + 28, y + 24, c, fill=True)
        rect(x + 6, y + 34, 32, 5, RED)
    elif kind == 'plane':
        tri(x + 22, y + 6, x + 30, y + 26, x + 14, y + 26, c, fill=True)
        tri(x + 14, y + 26, x + 6, y + 38, x + 16, y + 30, c, fill=True)
        tri(x + 30, y + 26, x + 38, y + 38, x + 28, y + 30, c, fill=True)
    elif kind == 'globe':
        circle(x + 22, y + 22, 17, c)
        line(x + 5, y + 22, x + 39, y + 22, c)
        line(x + 22, y + 5, x + 22, y + 39, c)
        line(x + 9, y + 12, x + 35, y + 12, c)
        line(x + 9, y + 32, x + 35, y + 32, c)
    else:  # star / default
        for ang in range(0, 360, 36):
            import math
            r1, r2 = 5, 18
            a = math.radians(ang)
            line(x + 22 + int(r1 * math.cos(a)), y + 22 + int(r1 * math.sin(a)),
                 x + 22 + int(r2 * math.cos(a)), y + 22 + int(r2 * math.sin(a)), c)
        circle(x + 22, y + 22, 5, RED, fill=True)


# ---------------------------------------------------------------- layout helpers
MX = 16  # page margin


def rule(y, t=2, c=INK):
    hline(MX, W - MX, y, c, t)


def story_cell(x, y, w, h, ic, headline, summary):
    """One grid cell: icon left, headline scale 2, summary scale 1."""
    rect(x, y, w, h, PAPER)
    icon(ic, x + 4, y + 4, 40)
    tx = x + 50
    tw = w - 54
    maxch = max(8, tw // 12)
    hy = y + 6
    for ln in wrap(headline, maxch)[:2]:
        draw_text(ln, tx, hy, 2)
        hy += 16
    sy = y + 50
    maxch1 = max(10, (w - 10) // 6)
    for ln in wrap(summary, maxch1)[:2]:
        draw_text(ln, x + 6, sy, 1, INK)
        sy += 9
    return y + h


def brief_line(x, y, w, s):
    draw_text('-', x, y, 1, RED)
    for ln in wrap(s, max(10, (w - 14) // 6))[:1]:
        draw_text(ln, x + 12, y, 1)
    return y + 11

# ---------------------------------------------------------------- content
GRID_A = [
    ('blast', "MYANMAR: 60 KILLED IN AIR STRIKES",
     "Witnesses say three days of bombing hit a wedding in Moe Bye; 21 dead there, five of them children."),
    ('quake', "LA SHAKEN BY 5.0 QUAKE OFFSHORE",
     "Tremor off Manhattan Beach felt across Los Angeles; no major damage, smoke at El Segundo refinery."),
    ('tennis', "SPAIN REACH DAVIS CUP FINAL",
     "Jodar beats Norrie 6-2, 7-5; Alcaraz beats Fery 6-2, 6-1 as Spain sweep Britain 2-0 in Bologna."),
    ('chess', "GUKESH HELD IN GAME 4 IN GENEVA",
     "Sindarov draws with the world champion; the World Chess Championship is level at 2-2."),
    ('flag', "NETANYAHU OFFERS UNITY DEAL",
     "PM offers rival Eisenkot first turn as premier in a unity government; talks stall over rotation."),
    ('cross', "FUNERALS FOR SLAIN MSF WATCHMEN",
     "Two watchmen killed outside a Gaza City clinic are buried; 17 MSF staff have now died in Gaza."),
    ('drone', "KYIV: SEA-DRONE SINKING WAS SOLO",
     "Zelensky: the sea-drone sinking of the corvette Merkury off Benghazi was not coordinated with Europe."),
    ('rocket', "10 CIVILIANS KILLED IN DRONE RAIDS",
     "Russian drones kill at least 10, seven in Nizhyn; Moscow claims 1,246 Ukrainian drones downed."),
    ('shield', "TWO ITALIANS KILLED IN KUWAIT",
     "Technicians Saccoccio, 65, and Lo Russo, 36, die as debris from intercepted drones hits a site."),
    ('chip', "US AIR FORCE CLOUD HACKED",
     "Hackers breach Cloud One, the Air Force flagship cloud platform, Reuters reports."),
    ('rocket', "SAUDI INTERCEPTS HOUTHI MISSILES",
     "Riyadh says missiles were downed as Houthis claim strikes on the airport and energy sites."),
    ('parade', "MACY'S PARADE STEPS OFF AT LAST",
     "The 100th parade goes ahead a day late after a Thanksgiving storm of 66 mph gusts and record rain."),
]

GRID_B = [
    ('people', "UK NET MIGRATION LOWEST SINCE 1997",
     "Net migration falls to its lowest level in nearly three decades."),
    ('pact', "ERDOGAN SIGNS MECCA DEFENCE PACT",
     "Turkey approves the joint defence agreement with Pakistan and Saudi Arabia."),
    ('drill', "CHINA TESTS TAIWAN LANDING DRILLS",
     "Military practises new landing tactics in coastal exercises."),
    ('ban', "COSTA RICA BARS UN RAPPORTEUR",
     "Francesca Albanese held two nights at San Jose airport before flying to Mexico."),
    ('oil', "ARGENTINA LOSES OIL PROJECT BID",
     "Tribunal refuses to halt the Sea Lion oil project off the Falkland Islands."),
    ('anchor', "YEMEN SHIP HIJACK ENDS SAFELY",
     "Crew safe after armed men leave the vessel in the Gulf of Aden."),
    ('drone', "IRAN CLAIMS DRONE DOWNED",
     "Tehran says it shot down an enemy drone over the Strait of Hormuz; no independent confirmation."),
    ('target', "HAMAS: ISRAEL TRIED TO KILL HAYYA",
     "Hamas says Izz al-Din al-Hayya survived an attempt on his life in Gaza City with his family."),
    ('globe', "BRAZILIANS DUPED INTO RUSSIAN ARMY",
     "Men lured by high salaries were tricked into fighting for Russia, the NYT reports."),
]

BRIEF = [
    "FRANCE - FAR-RIGHT VIGILANTES INFLAME UNREST, OFFICIALS SAY",
    "INDIA - BEAT CHINA 3-1 TO WIN WOMEN'S ASIAN HOCKEY TITLE",
    "ENGLAND - BRENTFORD THRASH MAN UNITED 4-0 AT OLD TRAFFORD",
    "CHESS - VAZ AND SAVITHA SHRI WIN UNDER-20 WORLD TITLES",
    "USA - EAST COAST STORM FLOODS HOMES; 160,000 LOSE POWER",
    "AFGHANISTAN - KUNAR SCHOOL BLAST TOLL RISES TO 10 DEAD, 110 HURT",
    "HEALTH - WHO FLAGS MEASLES GAPS: 4.6M CASES IN SE ASIA IN 2025",
    "KENYA - RUTO AND TSHISEKEDI BURY THE HATCHET",
    "NIGERIA - LAGOS WEST SENATOR ADEBULE DIES AT 56",
    "INDIA - CENTRE PROPOSES FREEZE ON SEAT SHARES TO 2051",
    "TECH - AI FIRMS SIT ON MATHS CLAIMS THAT COULD UPEND ENCRYPTION",
    "AUSTRALIA - GRADUATES TO PAY $1,500 MORE TO STAY ONSHORE",
]

STRIP = ["TAIWAN 62% YES", "KMT 11-10", "SPAIN 350 SEATS",
         "LA QUAKE 5.0", "160,000 NO POWER"]


def draw_lead_illustration(x0, y0, x1, y1):
    rect(x0, y0, x1 - x0, y1 - y0, PAPER)
    # ballot box, left
    bx, by = x0 + 22, y0 + 34
    rect(bx + 6, by + 26, 96, 78, INK)          # box body
    rect(bx, by + 20, 108, 8, INK)             # lid
    rect(bx + 34, by, 40, 22, PAPER)           # ballot slip
    rect(bx + 34, by, 40, 22, INK)
    rect(bx + 38, by + 4, 32, 14, PAPER)
    line(bx + 42, by + 12, bx + 48, by + 18, RED)
    line(bx + 48, by + 18, bx + 66, by + 2, RED)
    draw_text("VOTE", bx + 28, by + 48, 2, WHITE)
    # referendum bars, right
    lx = x0 + 160
    draw_text("REFERENDUM", lx, y0 + 16, 2, INK)
    rect(lx, y0 + 44, 110, 18, RED)
    draw_text("YES 62%", lx + 116, y0 + 46, 2, RED)
    rect(lx, y0 + 70, 68, 18, INK)
    draw_text("NO 38%", lx + 74, y0 + 72, 2, INK)
    # rising sun
    circle(x1 - 62, y0 + 24, 12, RED)
    for a in range(0, 360, 45):
        import math
        r = math.radians(a)
        line(x1 - 62 + int(16 * math.cos(r)), y0 + 24 + int(16 * math.sin(r)),
             x1 - 62 + int(21 * math.cos(r)), y0 + 24 + int(21 * math.sin(r)), RED)
    # caption
    center_text("7,434,677 YES TO 4,557,768 NO", y1 - 22, 1, INK, x0, x1)
    rect(x0, y0, x1 - x0, 2, INK)
    rect(x0, y1 - 2, x1 - x0, 2, INK)


def draw_page():
    # top bar
    draw_text("EST. 2026", MX, 8, 1)
    center_text("ONE DAY - THE WHOLE WORLD", 8, 1)
    r = "SUNDAY EDITION"
    draw_text(r, W - MX - text_w(r, 1), 8, 1)
    rule(22)
    # masthead
    center_text("THE WORLD", 28, 11)
    rule(112, 3)
    center_text("SUNDAY 29 NOVEMBER 2026", 120, 3)
    rule(148, 2)
    # lead: Taiwan
    draw_text("TAIWAN VOTES - ELECTION AND REFERENDUM", MX, 158, 2, RED)
    draw_text("KMT WINS LOCAL POLLS;", MX, 180, 4)
    draw_text("NUCLEAR VOTE PASSES", MX, 210, 4)
    para("OPPOSITION TAKES 11 OF 22 MAYOR AND COUNTY POSTS AGAINST 10 FOR "
         "THE DPP. THE NUCLEAR REFERENDUM PASSES WITH 62% YES: 7,434,677 TO "
         "4,557,768.", MX, 242, 50, 2)
    hline(MX, 620, 296, INK, 1)
    # lead subheads: Spain / Hormuz
    draw_text("SPAIN VOTES TODAY", MX, 304, 2)
    para("38.7M ELIGIBLE; 350 SEATS, 176 FOR A MAJORITY. POLLS FAVOUR THE "
         "PEOPLE'S PARTY.", MX, 322, 48, 1)
    draw_text("TANKERS HIT BY MINES", 330, 304, 2)
    para("IRGC NAVY: TWO MORE TANKERS EXPLODED AND BURNED AFTER HITTING "
         "MINES NEAR KHASAB PORT.", 330, 322, 48, 1)
    # lead illustration, right
    vline(628, 156, 344, INK, 1)
    draw_lead_illustration(640, 156, W - MX, 344)
    # numbers strip
    rect(MX, 352, W - 2 * MX, 40, INK)
    xs = MX
    total = sum(text_w(s, 2) for s in STRIP)
    gap = (W - 2 * MX - total) // (len(STRIP) - 1)
    for s in STRIP:
        draw_text(s, xs, 364, 2, WHITE)
        xs += text_w(s, 2) + gap
    # grids
    cols = [MX, 349, 682]
    cw, ch, cg = 325, 70, 3
    y = 400
    for row in range(4):
        for c in range(3):
            ic, hd, sm = GRID_A[row * 3 + c]
            story_cell(cols[c], y, cw, ch, ic, hd, sm)
        y += ch + cg
    y += 3
    for row in range(3):
        for c in range(3):
            ic, hd, sm = GRID_B[row * 3 + c]
            story_cell(cols[c], y, cw, ch, ic, hd, sm)
        y += ch + cg
    # in brief
    y += 4
    draw_text("IN BRIEF", MX, y, 2, RED)
    rule(y + 16)
    y += 24
    for i, item in enumerate(BRIEF):
        colx = MX if i < 6 else 520
        rowy = y + (i % 6) * 9
        brief_line(colx, rowy, 480, item)
    # footer
    center_text("ALL 36 STORIES HAPPENED OR WERE FIRST REPORTED ON 29 NOVEMBER 2026",
                998, 1, GREY)


def main():
    draw_page()
    data = encode_png()
    os.makedirs('/output', exist_ok=True)
    with open('/output/entry.png', 'wb') as f:
        f.write(data)
    try:
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, 'entry.png'), 'wb') as f:
            f.write(data)
    except OSError:
        pass
    print("wrote /output/entry.png", len(data), "bytes")


if __name__ == '__main__':
    main()
