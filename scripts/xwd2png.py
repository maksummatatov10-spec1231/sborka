#!/usr/bin/env python3
"""Minimal XWD -> PNG converter (no ImageMagick / PIL needed).

Used as the last-resort screenshot backend on the CI runner: `xwd -root` always
works under Xvfb, while `import` / `convert` depend on the ImageMagick policy set.
Supports the common TrueColor 24/32-bit dumps that Xvfb produces.
"""
from __future__ import annotations

import struct
import sys
import zlib

HDR_FIELDS = 25


def read_xwd(path: str):
    data = open(path, "rb").read()
    hdr = struct.unpack(">25I", data[:100])
    header_size, _version, _format, _depth = hdr[0:4]
    width, height, _xoff, byte_order = hdr[4:8]
    bpp, bytes_per_line = hdr[11], hdr[12]
    rmask, gmask, bmask = hdr[14], hdr[15], hdr[16]
    ncolors = hdr[19]
    offset = header_size + ncolors * 12
    order = "big" if byte_order == 1 else "little"   # MSBFirst / LSBFirst
    step = bpp // 8

    def shift(mask: int) -> int:
        return (mask & -mask).bit_length() - 1 if mask else 0
    rows = []
    for y in range(height):
        line = data[offset + y * bytes_per_line: offset + (y + 1) * bytes_per_line]
        row = bytearray()
        for x in range(0, width * step, step):
            pixel = int.from_bytes(line[x:x + step], order) if step > 1 else line[x]
            r = (pixel & rmask) >> shift(rmask) if rmask else 0
            g = (pixel & gmask) >> shift(gmask) if gmask else 0
            b = (pixel & bmask) >> shift(bmask) if bmask else 0
            row += bytes((r & 0xFF, g & 0xFF, b & 0xFF))
        rows.append(bytes(row))
    return width, height, rows


def write_png(path: str, width: int, height: int, rows: list[bytes]) -> None:
    raw = b"".join(b"\x00" + r for r in rows)

    def chunk(tag: bytes, payload: bytes) -> bytes:
        return (struct.pack(">I", len(payload)) + tag + payload
                + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
           + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))
    open(path, "wb").write(png)


def main() -> int:
    if len(sys.argv) != 3:
        print("usage: xwd2png.py in.xwd out.png", file=sys.stderr)
        return 2
    w, h, rows = read_xwd(sys.argv[1])
    write_png(sys.argv[2], w, h, rows)
    print(f"{sys.argv[2]}: {w}x{h}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
