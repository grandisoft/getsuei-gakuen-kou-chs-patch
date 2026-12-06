# -*- coding: utf-8 -*-
"""Decide whether font.abc's first block is a plain Unicode -> glyph-id table.

Renders the glyph each character maps to and lays them out in a labelled sheet,
so the mapping can be verified by eye instead of by guesswork.
"""
import os
import struct
import collections

from PIL import Image, ImageDraw, ImageFont

import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "patch_project"))
from patch_tools import parse_fpac  # noqa: E402

BASE = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"
TEXT_DIR = os.path.join(BASE, "data", "story", "text", "jpn")
OUT = os.path.dirname(os.path.abspath(__file__))

HEADER = 42
TABLE_ENTRIES = 65536
RECORD_SIZE = 40


def load(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}


def decode_tga(blob):
    """Minimal uncompressed/RLE TGA decoder (8bpp + palette)."""
    idlen, cmap, typ = blob[0], blob[1], blob[2]
    first, length, esz = struct.unpack("<HHB", blob[3:8])
    x0, y0, w, h = struct.unpack("<HHHH", blob[8:16])
    depth, attr = blob[16], blob[17]
    off = 18 + idlen
    pal_bytes = blob[off:off + length * esz // 8]
    off += length * esz // 8
    if depth != 8:
        raise ValueError("unexpected depth %d" % depth)
    pix = bytearray()
    need = w * h
    while len(pix) < need and off < len(blob):
        pkt = blob[off]
        off += 1
        cnt = (pkt & 0x7F) + 1
        if pkt & 0x80:
            pix += blob[off:off + 1] * cnt
            off += 1
        else:
            pix += blob[off:off + cnt]
            off += cnt
    rgb = bytearray()
    for k in range(length):
        b, g, r = pal_bytes[k * (esz // 8):k * (esz // 8) + 3]
        rgb += bytes((r, g, b))
    img = Image.frombytes("P", (w, h), bytes(pix[:need]))
    img.putpalette(bytes(rgb) + bytes(768 - len(rgb)))
    rgba = img.convert("RGBA")
    if not (attr & 0x20):  # origin bottom-left
        rgba = rgba.transpose(Image.FLIP_TOP_BOTTOM)
    return rgba, (w, h)


def f32(bs):
    lo, hi = struct.unpack("<HH", bs[:4])
    return struct.unpack("<f", struct.pack("<HH", hi, lo))[0]


def analyse(fn, want=16):
    blobs = load(os.path.join(TEXT_DIR, fn))
    abc, hip, atf = blobs["font.abc"], blobs["font.hip"], blobs["string.atf"]
    n = (len(abc) - HEADER - TABLE_ENTRIES * 2) // RECORD_SIZE
    table = struct.unpack("<%dH" % TABLE_ENTRIES, abc[HEADER:HEADER + TABLE_ENTRIES * 2])
    recs = abc[HEADER + TABLE_ENTRIES * 2:]

    nz = [v for v in table if v]
    vals = set(nz)
    print("==", fn)
    print("   abc=%d  N=%d  table_nonzero=%d  distinct=%d  max_gid=%d  permutation=%s"
          % (len(abc), n, len(nz), len(vals), max(nz), vals == set(range(n))))

    img, (w, h) = decode_tga(hip)
    print("   atlas=%dx%d mode=%s" % (w, h, img.mode))

    text = atf[:len(atf) // 2 * 2].decode("utf-16le", errors="replace")
    cnt = collections.Counter(c for c in text if 0x3000 <= ord(c) <= 0x9fff)
    picks = [c for c, _ in cnt.most_common(60) if table[ord(c)]][:want]

    cell = 42
    cols = 8
    rows = (len(picks) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (cell + 26), rows * (cell + 30)), (24, 24, 28))
    dr = ImageDraw.Draw(sheet)
    try:
        fnt = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 14)
    except Exception:
        fnt = ImageFont.load_default()
    misses = 0
    for i, ch in enumerate(picks):
        gid = table[ord(ch)]
        o = gid * RECORD_SIZE
        u, v = f32(recs[o:o + 4]), f32(recs[o + 4:o + 8])
        x, y = int(round(u * w)), int(round(v * h))
        box = (x, y, x + cell, y + cell)
        c = i % cols
        r = i // cols
        px = c * (cell + 26) + 2
        py = r * (cell + 30) + 2
        if 0 <= x and 0 <= y and x + cell <= w and y + cell <= h:
            crop = img.crop(box)
            bg = Image.new("RGBA", crop.size, (255, 255, 255, 255))
            bg.alpha_composite(crop)
            sheet.paste(bg.convert("RGB").resize((cell, cell)), (px, py))
        else:
            misses += 1
        dr.text((px, py + cell + 2), "%s g%d" % (ch, gid), fill=(200, 200, 210), font=fnt)
    out = os.path.join(OUT, "sheet_%s.png" % fn.replace(".pac", ""))
    sheet.save(out)
    print("   picks=%s misses=%d -> %s" % ("".join(picks), misses, os.path.basename(out)))
    return out


if __name__ == "__main__":
    for fn in ("text_00_0-02.pac", "text_00_0-03.pac", "text_10_1-01.pac"):
        analyse(fn)
