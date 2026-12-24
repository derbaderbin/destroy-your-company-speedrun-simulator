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
    "a": [0, 0, 14, 1, 15, 17, 15],
    "c": [0, 0, 14, 16, 16, 17, 14],
    "d": [1, 1, 13, 19, 17, 19, 13],
    "e": [0, 0, 14, 17, 31, 16, 14],
    "i": [4, 0, 12, 4, 4, 4, 14],
    "l": [12, 4, 4, 4, 4, 4, 14],
    "m": [0, 0, 26, 21, 21, 17, 17],
    "n": [0, 0, 22, 25, 17, 17, 17],
    "o": [0, 0, 14, 17, 17, 17, 14],
    "p": [0, 0, 30, 17, 30, 16, 16],
    "r": [0, 0, 22, 25, 16, 16, 16],
    "s": [0, 0, 15, 16, 14, 1, 30],
    "t": [8, 8, 28, 8, 8, 9, 6],
    "u": [0, 0, 17, 17, 17, 19, 13],
    "y": [0, 0, 17, 17, 15, 1, 14],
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

text("Destroy your company Speedrun Simulator", 48, 36, 3, GOLD)
text("DESTROY YOUR", 48, 78, 7, PINK)
text("COMPANY", 48, 140, 9, LIME)
text("SPEEDRUN SIMULATOR", 48, 220, 4, GOLD)
text("REAL LIFE: 2H 02M 38S", 48, 280, 3, GOLD)
text("ANY%  100%  TUTORIAL", 48, 320, 3, INK)

# office scene
rect(620, 70, 530, 490, PANEL)
rect(620, 70, 530, 28, (10, 6, 8))
text("HELIKEY HQ", 640, 76, 3, INK)
rect(650, 120, 120, 80, (36, 48, 72))
rect(708, 120, 4, 80, CARD)
rect(650, 158, 120, 4, CARD)
rect(820, 118, 150, 28, LIME)
text("HELIKEY", 838, 124, 3, (10, 6, 8))
rect(1060, 130, 60, 280, (16, 12, 14))
for i, col in enumerate((LIME, GOLD, LIME, PINK, LIME)):
    rect(1072, 146 + i * 48, 36, 16, col)
rect(660, 400, 220, 28, (92, 52, 36))
rect(680, 350, 70, 50, (10, 6, 8))
rect(692, 362, 14, 22, LIME)
rect(712, 356, 14, 28, GOLD)
rect(732, 368, 14, 16, PINK)
rect(700, 368, 28, 32, (40, 70, 90))
rect(706, 348, 18, 20, (232, 196, 160))
rect(712, 354, 4, 4, (10, 6, 8))
rect(720, 354, 4, 4, (10, 6, 8))
rect(760, 372, 22, 28, GOLD)
rect(766, 356, 12, 14, (232, 196, 160))
rect(800, 372, 22, 28, PINK)
rect(806, 356, 12, 14, (232, 196, 160))
text("0:00.000", 650, 460, 4, LIME)
text("LAUNCH PARTY", 650, 510, 3, MUTED)

raw = b"".join(b"\x00" + bytes(pixels[y * W * 3:(y + 1) * W * 3]) for y in range(H))
png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(raw, 9))
png += chunk(b"IEND", b"")
out = pathlib.Path(__file__).resolve().parents[1] / "web" / "og.png"
out.write_bytes(png)
print(out, out.stat().st_size)
