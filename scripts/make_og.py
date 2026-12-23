#!/usr/bin/env python3
"""Original 1200x630 social preview with the exact game title and pixel art."""
import struct, zlib, pathlib

W, H = 1200, 630

# 5x7 glyphs, bit 4 is the left pixel.
FONT = {
    " ": [0, 0, 0, 0, 0, 0, 0],
    "A": [14, 17, 17, 31, 17, 17, 17],
    "B": [30, 17, 17, 30, 17, 17, 30],
    "C": [14, 17, 16, 16, 16, 17, 14],
    "D": [30, 17, 17, 17, 17, 17, 30],
    "E": [31, 16, 16, 30, 16, 16, 31],
    "F": [31, 16, 16, 30, 16, 16, 16],
    "G": [14, 17, 16, 23, 17, 17, 14],
    "H": [17, 17, 17, 31, 17, 17, 17],
    "I": [31, 4, 4, 4, 4, 4, 31],
    "J": [7, 2, 2, 2, 2, 18, 12],
    "K": [17, 18, 20, 24, 20, 18, 17],
    "L": [24, 24, 24, 24, 24, 24, 31],
    "M": [17, 27, 21, 21, 17, 17, 17],
    "N": [17, 25, 21, 19, 17, 17, 17],
    "O": [14, 17, 17, 17, 17, 17, 14],
    "P": [30, 17, 17, 30, 16, 16, 16],
    "Q": [14, 17, 17, 17, 21, 18, 13],
    "R": [30, 17, 17, 30, 20, 18, 17],
    "S": [15, 16, 16, 14, 1, 1, 30],
    "T": [31, 4, 4, 4, 4, 4, 4],
    "U": [17, 17, 17, 17, 17, 17, 14],
    "V": [17, 17, 17, 17, 17, 10, 4],
    "W": [17, 17, 17, 21, 21, 27, 17],
    "X": [17, 17, 10, 4, 10, 17, 17],
    "Y": [17, 17, 10, 4, 4, 4, 4],
    "Z": [31, 1, 2, 4, 8, 16, 31],
    "0": [14, 17, 19, 21, 25, 17, 14],
    "1": [4, 12, 4, 4, 4, 4, 14],
    "2": [14, 17, 1, 2, 4, 8, 31],
    "3": [31, 2, 4, 2, 1, 17, 14],
    "4": [2, 6, 10, 18, 31, 2, 2],
    "5": [31, 16, 30, 1, 1, 17, 14],
    "6": [6, 8, 16, 30, 17, 17, 14],
    "7": [31, 1, 2, 4, 8, 8, 8],
    "8": [14, 17, 17, 14, 17, 17, 14],
    "9": [14, 17, 17, 15, 1, 2, 12],
    ":": [0, 4, 4, 0, 4, 4, 0],
    ".": [0, 0, 0, 0, 0, 4, 4],
    "-": [0, 0, 0, 31, 0, 0, 0],
    "%": [25, 26, 4, 8, 19, 19, 0],
}

def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

pixels = bytearray(W * H * 3)

def put(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        pixels[i:i + 3] = bytes(rgb)

def rect(x, y, w, h, rgb):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            put(xx, yy, rgb)

def text(s, x, y, scale, rgb):
    cx = x
    for ch in s:
        rows = FONT.get(ch, FONT[" "])
        for row, bits in enumerate(rows):
            for col in range(5):
                if bits & (1 << (4 - col)):
                    rect(cx + col * scale, y + row * scale, scale, scale, rgb)
        cx += 6 * scale

BG = (18, 8, 12)
PINK = (255, 64, 112)
LIME = (198, 255, 64)
GOLD = (255, 206, 74)
INK = (244, 236, 220)
MUTED = (168, 140, 132)
PANEL = (36, 16, 24)
CARD = (52, 24, 34)

rect(0, 0, W, H, BG)
rect(0, 0, W, 16, PINK)
rect(0, H - 16, W, 16, LIME)

text("DESTROY YOUR", 64, 56, 8, PINK)
text("COMPANY", 64, 128, 10, LIME)
text("SPEEDRUN SIMULATOR", 64, 220, 5, GOLD)
text("A PARODY RUN", 64, 270, 4, MUTED)
text("REAL LIFE: 2H 02M 38S", 64, 330, 4, GOLD)
text("ANY%  100%  TUTORIAL", 64, 380, 4, INK)

# office scene
rect(700, 80, 430, 430, PANEL)
rect(700, 80, 430, 18, PINK)
text("HELIKEY HQ", 724, 118, 4, INK)
rect(740, 180, 160, 90, (10, 6, 8))
rect(756, 196, 128, 12, LIME)
rect(756, 220, 90, 12, GOLD)
rect(756, 244, 50, 12, PINK)
rect(740, 300, 220, 28, CARD)
rect(980, 250, 28, 70, LIME)
rect(968, 230, 52, 24, LIME)
rect(930, 340, 22, 28, (244, 232, 210))
rect(960, 340, 22, 28, (244, 232, 210))
rect(1040, 150, 18, 18, PINK)
text("0:00.000", 724, 430, 5, LIME)
text("COLLAPSE ANY%", 724, 480, 3, MUTED)

raw = b"".join(b"\x00" + bytes(pixels[y * W * 3:(y + 1) * W * 3]) for y in range(H))
png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(raw, 9))
png += chunk(b"IEND", b"")
out = pathlib.Path(__file__).resolve().parents[1] / "web" / "og.png"
out.write_bytes(png)
print(out, out.stat().st_size)
