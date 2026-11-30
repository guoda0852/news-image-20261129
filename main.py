#!/usr/bin/env python3
"""news-image-20261129 -- front page for Sunday 29 November 2026.

Standard library only. No Pillow, no matplotlib, no network, no random
numbers, no timestamps. The PNG is encoded by hand (8-bit RGB, zlib
compression, CRC32 checksums) and every letter is drawn from a 5x7
bitmap font defined in this file, so the output is byte-identical on
every run and on any machine with a Python 3 standard library.

Run:  python3 main.py
Out:  /output/entry.png   (1024 x 1024, under 1 MiB)
      MAKEFUN_OUTPUT_DIR stands in for /output outside the grader.

Facts: see VERIFICATION-20261129.md. Six stories, all reported
29 Nov 2026. Spain has no result yet at press time; Myanmar casualty
figures are attributed to residents, never stated as verified fact.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- colours
PAPER = (247, 243, 232)
INK = (22, 22, 22)
GREY = (110, 108, 100)
RED = (178, 34, 34)
NAVY = (31, 58, 95)
BLUE = (36, 84, 160)
TEAL = (14, 122, 110)
PURPLE = (110, 58, 150)
GREEN = (34, 110, 58)
WHITE = (255, 255, 255)
BLACK = (18, 18, 18)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph is 7 rows of 5 bits, "1" = ink. Uppercase letters, digits
# and common punctuation only; draw_text() uppercases its input, so
# every printable string in this program is covered by this table.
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
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
}

# ---------------------------------------------------------------- canvas
canvas = bytearray(W * H * 3)


def set_pixel(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        canvas[i] = color[0]
        canvas[i + 1] = color[1]
        canvas[i + 2] = color[2]


def fill_rect(x, y, w, h, color):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            set_pixel(xx, yy, color)


def fill_canvas(color):
    fill_rect(0, 0, W, H, color)


def draw_rect(x, y, w, h, color, thick=1):
    for t in range(thick):
        for xx in range(x, x + w):
            set_pixel(xx, y + t, color)
            set_pixel(xx, y + h - 1 - t, color)
        for yy in range(y, y + h):
            set_pixel(x + t, yy, color)
            set_pixel(x + w - 1 - t, yy, color)


def draw_line(x0, y0, x1, y1, color, thick=1):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        for tx in range(thick):
            for ty in range(thick):
                set_pixel(x + tx, y + ty, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def fill_circle(cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(r * r - dy * dy))
        for xx in range(cx - dx, cx + dx + 1):
            set_pixel(xx, cy + dy, color)


def draw_circle(cx, cy, r, color, thick=2):
    steps = 96
    for i in range(steps):
        a = 2.0 * math.pi * i / steps
        x = int(cx + r * math.cos(a))
        y = int(cy + r * math.sin(a))
        for tx in range(thick):
            for ty in range(thick):
                set_pixel(x + tx, y + ty, color)


# ------------------------------------------------------------------- text
def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(x, y, text, scale, color):
    """Draw text left-aligned at (x, y). Input is uppercased; any
    character missing from FONT falls back to '?'."""
    cx = x
    for ch in text.upper():
        glyph = FONT.get(ch, FONT["?"])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    fill_rect(cx + col * scale, y + row * scale,
                              scale, scale, color)
        cx += 6 * scale


def draw_text_centered(cx, y, text, scale, color):
    draw_text(cx - text_width(text, scale) // 2, y, text, scale, color)


def wrap_text(text, max_chars):
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split(" ")
        line = ""
        for word in words:
            trial = word if not line else line + " " + word
            if len(trial) <= max_chars:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


# ------------------------------------------------------------------ icons
# Small geometric pictograms, drawn with the primitives above.
# Each takes the centre (cx, cy) of a ~48x48 box and an accent colour.

def icon_ballot(cx, cy, color):
    draw_rect(cx - 20, cy - 8, 40, 28, color, 3)
    draw_line(cx - 20, cy - 8, cx + 20, cy - 8, color, 3)
    draw_line(cx - 8, cy + 4, cx - 2, cy + 12, color, 3)
    draw_line(cx - 2, cy + 12, cx + 14, cy - 12, color, 3)


def icon_talks(cx, cy, color):
    draw_circle(cx - 10, cy, 13, color, 3)
    draw_circle(cx + 10, cy, 13, color, 3)


def icon_burst(cx, cy, color):
    for i in range(12):
        a = 2.0 * math.pi * i / 12
        x1 = int(cx + 8 * math.cos(a))
        y1 = int(cy + 8 * math.sin(a))
        x2 = int(cx + 22 * math.cos(a))
        y2 = int(cy + 22 * math.sin(a))
        draw_line(x1, y1, x2, y2, color, 2)
    fill_circle(cx, cy, 5, color)


def icon_shield(cx, cy, color):
    draw_line(cx - 18, cy - 18, cx + 18, cy - 18, color, 3)
    draw_line(cx - 18, cy - 18, cx - 18, cy + 4, color, 3)
    draw_line(cx + 18, cy - 18, cx + 18, cy + 4, color, 3)
    draw_line(cx - 18, cy + 4, cx, cy + 22, color, 3)
    draw_line(cx + 18, cy + 4, cx, cy + 22, color, 3)
    # five-point star inside
    pts = []
    for i in range(5):
        a = -math.pi / 2 + 2.0 * math.pi * i / 5
        pts.append((int(cx + 9 * math.cos(a)), int(cy - 4 + 9 * math.sin(a))))
    for i in range(5):
        draw_line(pts[i][0], pts[i][1], pts[(i + 2) % 5][0],
                  pts[(i + 2) % 5][1], color, 2)


def icon_envelope(cx, cy, color):
    draw_rect(cx - 20, cy - 13, 40, 26, color, 3)
    draw_line(cx - 20, cy - 13, cx, cy + 3, color, 2)
    draw_line(cx + 20, cy - 13, cx, cy + 3, color, 2)


def icon_ship(cx, cy, color):
    # hull: three stacked bars, widest at the top
    fill_rect(cx - 22, cy + 2, 44, 6, color)
    fill_rect(cx - 16, cy + 8, 32, 6, color)
    fill_rect(cx - 9, cy + 14, 18, 5, color)
    # mast and flag
    draw_line(cx, cy + 2, cx, cy - 20, color, 3)
    fill_rect(cx + 1, cy - 20, 14, 8, color)


ICONS = {
    "ballot": icon_ballot,
    "talks": icon_talks,
    "burst": icon_burst,
    "shield": icon_shield,
    "envelope": icon_envelope,
    "ship": icon_ship,
}

# ------------------------------------------------------------------ cards
# (kicker, accent, headline, body, footer, icon)
CARDS = [
    ("POLITICS - MADRID", RED,
     "SPAIN VOTES IN SNAP ELECTION",
     "SANCHEZ CALLED THE VOTE AFTER MPS REJECTED HIS HOUSING LAWS. "
     "POLLS PUT HIS SOCIALISTS BEHIND A RIGHT-WING BLOC. NO RESULT YET.",
     "POLLS CLOSE 20:00 CET", "ballot"),
    ("DIPLOMACY - JERUSALEM", BLUE,
     "NETANYAHU AND EISENKOT HOLD UNITY TALKS",
     "THE CARETAKER PM MET HIS RIVAL ON SUNDAY TO BREAK ISRAEL'S "
     "ELECTION DEADLOCK AFTER A UNITY GOVERNMENT PROPOSAL.",
     "UNITY GOVT TALKS", "talks"),
    ("WAR - MYANMAR", NAVY,
     "MYANMAR STRIKES HIT WEDDING AND SCHOOL",
     "RESIDENTS SAY SATURDAY STRIKES KILLED DOZENS IN RAKHINE AND "
     "KAYAH. REUTERS COULD NOT VERIFY THE TOLLS.",
     "RESIDENTS SAY DOZENS KILLED", "burst"),
    ("DEFENCE - RIYADH", TEAL,
     "PAKISTAN SENDS TROOPS TO SAUDI ARABIA",
     "ISLAMABAD WILL BOLSTER SAUDI DEFENCES AMID HOUTHI ATTACKS, "
     "UNDER THE MECCA DEFENCE PACT.",
     "MECCA PACT - AUG 2026", "shield"),
    ("POLITICS - TAIPEI", PURPLE,
     "KMT HOLDS TAIPEI AS DPP GAINS GROUND",
     "CHIANG WAN-AN WON A SECOND TERM WITH 53.7%. BEIJING SAID ON "
     "SUNDAY REUNIFICATION CANNOT BE STOPPED.",
     "KMT 11 - DPP 10 MAYORS", "envelope"),
    ("DIPLOMACY - MANILA", GREEN,
     "PHILIPPINES CHALLENGES CHINESE SHIP",
     "THE COAST GUARD CHALLENGED RESEARCH SHIP TAN SUO ER HAO OFF "
     "ILOCOS NORTE, ACCUSING CHINA OF AN ILLEGAL SURVEY.",
     "IN THE PHILIPPINE EEZ", "ship"),
]


def draw_card(x, y, w, h, card):
    kicker, accent, headline, body, footer, icon = card
    draw_rect(x, y, w, h, INK, 2)
    # kicker bar
    kw = text_width(kicker, 2) + 20
    fill_rect(x + 14, y + 14, kw, 26, accent)
    draw_text(x + 24, y + 20, kicker, 2, WHITE)
    # headline, up to 2 lines at scale 3 (24 chars per line)
    hy = y + 52
    for i, line in enumerate(wrap_text(headline, 24)[:2]):
        draw_text(x + 14, hy + i * 25, line, 3, INK)
    # body, up to 4 lines at scale 2 (37 chars per line)
    by = hy + 2 * 25 + 8
    for i, line in enumerate(wrap_text(body, 37)[:4]):
        draw_text(x + 14, by + i * 17, line, 2, INK)
    # footer, bottom-left in the accent colour
    draw_text(x + 14, y + h - 32, footer, 2, accent)
    # geometric icon, bottom-right
    ICONS[icon](x + w - 40, y + h - 40, accent)


# -------------------------------------------------------------------- PNG
def png_chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def write_png(path):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)  # filter: none
        raw.extend(canvas[yy * W * 3:(yy + 1) * W * 3])
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n"
           + png_chunk(b"IHDR", ihdr)
           + png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + png_chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# -------------------------------------------------------------------- page
def main():
    fill_canvas(PAPER)
    draw_rect(16, 16, W - 32, H - 32, INK, 2)

    # top red rule + date line
    fill_rect(32, 28, W - 64, 6, RED)
    draw_text_centered(W // 2, 46, "SUNDAY - 29 NOVEMBER 2026", 3, RED)

    # masthead
    draw_text_centered(W // 2, 78, "WORLD NEWS IN ONE IMAGE", 7, INK)
    draw_text_centered(W // 2, 138, "SIX STORIES THAT DEFINED THE DAY", 2, GREY)

    # double rule under the masthead
    fill_rect(32, 164, W - 64, 3, INK)
    fill_rect(32, 171, W - 64, 1, INK)

    # black ticker bar
    fill_rect(32, 182, W - 64, 38, BLACK)
    draw_text_centered(
        W // 2, 194,
        "SPAIN VOTES | KMT HOLDS TAIPEI | PAKISTAN TROOPS | MYANMAR STRIKES",
        2, WHITE)

    # 2 x 3 grid of news cards
    grid_x, grid_y = 32, 236
    gap = 16
    card_w = (W - 64 - gap) // 2
    card_h = 222
    for i, card in enumerate(CARDS):
        cx = grid_x + (i % 2) * (card_w + gap)
        cy = grid_y + (i // 2) * (card_h + gap)
        draw_card(cx, cy, card_w, card_h, card)

    # footer: rule + sources
    fill_rect(32, 946, W - 64, 3, INK)
    draw_text_centered(W // 2, 960, "SOURCES: REUTERS - BBC - NPR", 2, INK)
    draw_text_centered(W // 2, 980,
                       "VERIFIED 29 NOV 2026 - DRAWN IN CODE, NO PHOTOS",
                       2, GREY)

    # Grader: the repo is read-only at /bot, output is writable /output.
    # MAKEFUN_OUTPUT_DIR stands in for /output outside the grader.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    size = write_png(out_path)
    print("wrote %s (%d bytes, %dx%d)" % (out_path, size, W, H))


if __name__ == "__main__":
    main()
