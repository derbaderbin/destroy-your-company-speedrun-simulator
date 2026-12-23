#!/usr/bin/env python3
"""Write a simple original 1200x630 PNG social preview."""
import struct, zlib, pathlib

W, H = 1200, 630

def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

def pixel(x, y):
    # wine field, lime timer bar, pink slash
    r, g, b = 18, 8, 12
    if y < 18 or y > H - 19:
        r, g, b = 255, 64, 112
    if 80 < y < 150 and 80 < x < 1120:
        r, g, b = 198, 255, 64
    if 200 < y < 280 and 80 < x < 900:
        r, g, b = 255, 64, 112
    if 320 < y < 370 and 80 < x < 700:
        r, g, b = 255, 206, 74
    if 430 < y < 470 and 80 < x < 520:
        r, g, b = 244, 236, 220
    # scanlines
    if y % 4 == 0:
        r, g, b = r * 9 // 10, g * 9 // 10, b * 9 // 10
    return bytes((r, g, b))

raw = b"".join(b"\x00" + b"".join(pixel(x, y) for x in range(W)) for y in range(H))
png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(raw, 9))
png += chunk(b"IEND", b"")
out = pathlib.Path(__file__).resolve().parents[1] / "web" / "og.png"
out.write_bytes(png)
print(out, out.stat().st_size)
