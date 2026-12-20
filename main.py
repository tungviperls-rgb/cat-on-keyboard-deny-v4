#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard (v4).

Draws a single 1024x1024 PNG with only the Python standard library.
A tuxedo cat wearing a tilted halo looks innocently at the viewer while
one white paw is still pressed on a giant red BUY key.  The monitor
behind it announces the consequence in thumbnail-sized type:
ORDER CONFIRMED! / 999 TUNA CANS / $4,999, plus the gibberish the cat
typed.  The scene is rendered at 2x and box-downsampled for smooth
edges; the output is fully deterministic.
"""

import math
import os
import struct
import zlib

W = H = 1024
SS = 2  # supersampling factor
RW, RH = W * SS, H * SS

# ---------------------------------------------------------------- palette
NAVY = (24, 34, 64)
TEAL = (18, 92, 96)
DESK = (96, 62, 44)
DESK_DARK = (74, 46, 32)
CHARCOAL = (34, 38, 48)
SCREEN = (250, 246, 236)
RED = (214, 40, 48)
RED_DARK = (168, 26, 36)
INK = (30, 36, 58)
GREY = (120, 126, 140)
KEY = (226, 230, 238)
KEY_DARK = (52, 58, 74)
BLACK = (38, 40, 52)
BLACK_SOFT = (56, 58, 74)
WHITE = (252, 252, 250)
PINK = (244, 140, 160)
GREEN = (64, 178, 110)
GOLD = (250, 196, 64)
BLUE_DROP = (96, 180, 240)
TUNA = (64, 140, 190)

canvas = bytearray(RW * RH * 3)


def _set(x, y, color):
    if 0 <= x < RW and 0 <= y < RH:
        i = (y * RW + x) * 3
        canvas[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    x0, y0, x1, y1 = int(x0 * SS), int(y0 * SS), int(x1 * SS), int(y1 * SS)
    row = bytes(color) * max(0, x1 - x0)
    for y in range(max(0, y0), min(RH, y1)):
        i = (y * RW + max(0, x0)) * 3
        canvas[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if not 0 <= y < RH:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        x0, x1 = max(0, int(cx - dx)), min(RW, int(cx + dx) + 1)
        i = (y * RW + x0) * 3
        canvas[i:i + (x1 - x0) * 3] = bytes(color) * (x1 - x0)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def polygon(points, color):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(RH, int(max(ys)) + 1)):
        nodes = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for a, b in zip(nodes[::2], nodes[1::2]):
            x0, x1 = max(0, int(a)), min(RW, int(b) + 1)
            i = (y * RW + x0) * 3
            canvas[i:i + (x1 - x0) * 3] = bytes(color) * (x1 - x0)


def line(x0, y0, x1, y1, width, color):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * SS))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color)


def rounded_rect(x0, y0, x1, y1, r, color):
    rect(x0 + r, y0, x1 - r, y1, color)
    rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, color)


def ellipse_ring(cx, cy, rx, ry, width, color, tilt=0.0):
    steps = 220
    for i in range(steps + 1):
        a = 2 * math.pi * i / steps
        x, y = rx * math.cos(a), ry * math.sin(a)
        xr = x * math.cos(tilt) - y * math.sin(tilt)
        yr = x * math.sin(tilt) + y * math.cos(tilt)
        circle(cx + xr, cy + yr, width / 2, color)


# ------------------------------------------------------------- bitmap font
FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "D": "11100 10010 10001 10001 10001 10010 11100",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01111",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "01110 00100 00100 00100 00100 00100 01110",
    "J": "00111 00010 00010 00010 10010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 10101 01010",
    "X": "10001 01010 00100 00100 00100 01010 10001",
    "Y": "10001 01010 00100 00100 00100 00100 00100",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110",
    "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00110 01000 10000 11111",
    "3": "11111 00010 00100 00010 00001 10001 01110",
    "4": "00010 00110 01010 10010 11111 00010 00010",
    "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110",
    "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110",
    "9": "01110 10001 10001 01111 00001 00010 01100",
    "$": "00100 01111 10100 01110 00101 11110 00100",
    ",": "00000 00000 00000 00000 00100 00100 01000",
    "!": "00100 00100 00100 00100 00100 00000 00100",
    ".": "00000 00000 00000 00000 00000 00000 00100",
    ";": "00000 00100 00000 00000 00100 00100 01000",
    ":": "00000 00100 00000 00000 00000 00100 00000",
    "-": "00000 00000 00000 01110 00000 00000 00000",
    "/": "00001 00010 00010 00100 01000 01000 10000",
    "?": "01110 10001 00001 00110 00100 00000 00100",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(s, x, y, scale, color):
    """Draw uppercase bitmap text; (x, y) is the top-left corner."""
    for ci, ch in enumerate(s.upper()):
        glyph = FONT.get(ch, FONT["?"]).split()
        gx = x + ci * 6 * scale
        for row_i, row in enumerate(glyph):
            for col_i, bit in enumerate(row):
                if bit == "1":
                    rect(gx + col_i * scale, y + row_i * scale,
                         gx + (col_i + 1) * scale, y + (row_i + 1) * scale,
                         color)


def draw_text_centered(s, cx, y, scale, color):
    draw_text(s, cx - text_width(s, scale) / 2, y, scale, color)


# ------------------------------------------------------------------- scene
def draw_background():
    for y in range(H):
        t = y / H
        color = tuple(int(NAVY[i] + (TEAL[i] - NAVY[i]) * t) for i in range(3))
        rect(0, y, W, y + 1, color)
    # faint wall dots
    for i in range(48):
        x = (i * 173) % W
        y = (i * 97) % 760
        circle(x, y, 3, (52, 84, 104))
    rect(0, 800, W, H, DESK)
    rect(0, 800, W, 822, DESK_DARK)
    for i in range(6):
        line(0, 856 + i * 30, W, 846 + i * 30, 3, DESK_DARK)


def draw_tuna_can(cx, cy):
    # little tuna can icon beside the headline numbers
    ellipse(cx, cy + 52, 58, 16, (40, 100, 140))
    rect(cx - 58, cy - 46, cx + 58, cy + 52, TUNA)
    ellipse(cx, cy - 46, 58, 16, (170, 210, 232))
    ellipse(cx, cy - 46, 40, 10, (210, 232, 246))
    rect(cx - 58, cy - 6, cx + 58, cy + 34, WHITE)
    # fish silhouette on the label
    ellipse(cx - 4, cy + 14, 30, 13, TUNA)
    polygon([(cx + 22, cy + 14), (cx + 44, cy + 2), (cx + 44, cy + 26)], TUNA)
    circle(cx - 20, cy + 10, 4, WHITE)


def draw_monitor():
    rounded_rect(64, 40, 960, 592, 26, CHARCOAL)
    rect(92, 68, 932, 540, SCREEN)
    # red alert banner
    rect(92, 68, 932, 162, RED)
    draw_text_centered("ORDER CONFIRMED!", 512, 88, 8, WHITE)
    # headline consequence, kept clear of the cat's head (lower left)
    draw_tuna_can(196, 268)
    draw_text("999 TUNA", 292, 196, 11, INK)
    draw_text("CANS", 292, 286, 11, INK)
    draw_text("$4,999", 578, 292, 10, RED)
    # delivery pill, shifted right so the head and halo cannot hide it
    rounded_rect(548, 402, 916, 456, 27, TEAL)
    draw_text_centered("DELIVERY: TOMORROW", 732, 420, 3, WHITE)
    # the gibberish the cat typed, in a fake input field
    rounded_rect(548, 474, 916, 522, 10, (238, 234, 222))
    draw_text_centered("ASDFGHJKL;LKJHGFD", 732, 488, 3, GREY)
    # stand (mostly hidden behind the cat)
    polygon([(462, 592), (562, 592), (580, 652), (444, 652)], CHARCOAL)
    rounded_rect(402, 644, 560, 672, 14, CHARCOAL)


def draw_keyboard():
    polygon([(452, 828), (992, 796), (1006, 1006), (486, 1024)], KEY_DARK)
    rows = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
    for r, letters in enumerate(rows):
        y = 830 + r * 46
        x_start = 520 + r * 26
        for i, ch in enumerate(letters):
            x = x_start + i * 47
            if x > 940:
                continue
            rounded_rect(x, y, x + 40, y + 36, 7, KEY)
            draw_text(ch, x + 13, y + 8, 3, INK)
    # giant red BUY key, bottom right; label left, paw lands on the right
    rounded_rect(648, 956, 986, 1014, 12, RED_DARK)
    rounded_rect(648, 948, 986, 1006, 12, RED)
    draw_text("BUY", 664, 966, 4, WHITE)


def draw_cat():
    # tail curling up on the left, tip clear of the whiskers
    line(150, 960, 84, 836, 44, BLACK)
    line(84, 836, 92, 768, 40, BLACK)
    circle(94, 760, 25, WHITE)
    # body
    ellipse(348, 922, 262, 196, BLACK)
    ellipse(348, 952, 128, 140, WHITE)  # tuxedo chest
    # ears
    polygon([(196, 566), (168, 398), (318, 486)], BLACK)
    polygon([(500, 566), (528, 398), (378, 486)], BLACK)
    polygon([(208, 532), (196, 442), (282, 496)], PINK)
    polygon([(488, 532), (500, 442), (414, 496)], PINK)
    # head
    ellipse(348, 656, 238, 198, BLACK)
    # white muzzle blaze
    ellipse(348, 742, 118, 82, WHITE)
    polygon([(348, 560), (306, 700), (390, 700)], WHITE)
    # huge innocent eyes, glancing sideways toward the BUY key
    for ex in (262, 434):
        ellipse(ex, 646, 56, 66, WHITE)
        ellipse(ex + 22, 650, 36, 50, GREEN)
        ellipse(ex + 27, 652, 19, 34, (16, 20, 28))
        circle(ex + 12, 626, 12, WHITE)
        circle(ex + 38, 676, 6, WHITE)
    # raised worried brows
    line(212, 552, 300, 532, 11, WHITE)
    line(396, 532, 484, 552, 11, WHITE)
    # nose + tiny guilty mouth
    polygon([(326, 716), (370, 716), (348, 740)], PINK)
    line(348, 740, 348, 756, 6, INK)
    line(348, 756, 326, 768, 6, INK)
    line(348, 756, 370, 768, 6, INK)
    # blush
    ellipse(196, 724, 34, 18, (120, 74, 92))
    ellipse(500, 724, 34, 18, (120, 74, 92))
    # whiskers
    for dy, tilt in ((-16, -14), (0, 0), (16, 14)):
        line(238, 730 + dy, 96, 716 + dy + tilt, 5, WHITE)
        line(458, 730 + dy, 600, 716 + dy + tilt, 5, WHITE)
    # tilted halo: pure innocence, obviously
    ellipse_ring(348, 420, 104, 30, 15, GOLD, tilt=-0.16)
    # sweat drop of denial
    polygon([(612, 540), (584, 606), (640, 606)], BLUE_DROP)
    circle(612, 606, 28, BLUE_DROP)
    circle(600, 596, 8, WHITE)
    # left paw resting innocently on the desk
    ellipse(168, 986, 74, 40, WHITE)
    for dx in (-34, 0, 34):
        line(168 + dx, 962, 168 + dx, 984, 5, GREY)
    # right arm reaching out, paw still pressed on the BUY key
    line(520, 866, 824, 964, 66, BLACK)
    ellipse(862, 974, 70, 42, WHITE)
    for dx in (-34, 0, 34):
        line(862 + dx, 948, 862 + dx, 970, 5, GREY)


def render():
    draw_background()
    draw_monitor()
    draw_keyboard()
    draw_cat()
    # box-downsample 2x -> 1024x1024
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            i = (y * W + x) * 3
            j = ((2 * y) * RW + 2 * x) * 3
            for c in range(3):
                out[i + c] = (canvas[j + c] + canvas[j + 3 + c]
                              + canvas[j + RW * 3 + c]
                              + canvas[j + RW * 3 + 3 + c]) // 4
    return bytes(out)


def write_png(path, rgb):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + rgb[y * W * 3:(y + 1) * W * 3]
                   for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.getcwd()
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    write_png(path, render())
    print(path)


if __name__ == "__main__":
    main()
