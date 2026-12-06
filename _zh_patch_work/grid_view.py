# -*- coding: utf-8 -*-
"""Render the glyph atlas as a 42px grid so glyph-id -> cell can be verified by eye."""
import os
import struct
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "patch_project"))
from patch_tools import parse_fpac  # noqa: E402

BASE = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"
TD = os.path.join(BASE, "data", "story", "text", "jpn")
OUT = os.path.dirname(os.path.abspath(__file__))
CELL = 42


def dec_tga(blob):
    idlen = blob[0]
    first, length, esz = struct.unpack("<HHB", blob[3:8])
    w, h = struct.unpack("<HH", blob[12:16])
    attr = blob[17]
    off = 18 + idlen
    pal = blob[off:off + length * esz // 8]
    off += length * esz // 8
    pix = bytearray()
    need = w * h
    while len(pix) < need and off < len(blob):
        p = blob[off]
        off += 1
        c = (p & 0x7F) + 1
        if p & 0x80:
            pix += blob[off:off + 1] * c
            off += 1
        else:
            pix += blob[off:off + c]
            off += c
    rgb = bytearray()
    for k in range(length):
        b, g, r = pal[k * (esz // 8):k * (esz // 8) + 3]
        rgb += bytes((r, g, b))
    im = Image.frombytes("P", (w, h), bytes(pix[:need]))
    im.putpalette(bytes(rgb) + bytes(768 - len(rgb)))
    im = im.convert("L")
    if not (attr & 0x20):
        im = im.transpose(Image.FLIP_TOP_BOTTOM)
    return im, (w, h)


def main(fn="text_10_1-01.pac", show=24):
    raw = open(os.path.join(TD, fn), "rb").read()
    info = parse_fpac(raw)
    b = {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}
    abc, hip = b["font.abc"], b["font.hip"]
    im, (w, h) = dec_tga(hip)
    cols, rows = w // CELL, h // CELL
    table = struct.unpack("<65536H", abc[42:42 + 131072])

    rev = {}
    for cp, g in enumerate(table):
        if g and g not in rev:
            rev[g] = cp

    print("atlas %dx%d -> grid %dx%d = %d cells" % (w, h, cols, rows, cols * rows))
    print("gid -> cell(x,y) preview:")
    for g in range(0, show):
        cp = rev.get(g)
        ch = chr(cp) if cp and 0x20 < cp < 0xFFFD else "-"
        print("  g%-3d %-4s cp=%s cell=(%d,%d)" % (
            g, ch, hex(cp) if cp else "None", (g % cols) * CELL, (g // cols) * CELL))

    scale = 3
    sheet = Image.new("L", (cols * (CELL * scale + 4) + 4, rows * (CELL * scale + 16) + 4), 40)
    dr = ImageDraw.Draw(sheet)
    for g in range(cols * rows):
        cx, cy = (g % cols) * CELL, (g // cols) * CELL
        cell = im.crop((cx, cy, cx + CELL, cy + CELL)).resize((CELL * scale, CELL * scale), Image.NEAREST)
        px = (g % cols) * (CELL * scale + 4) + 2
        py = (g // cols) * (CELL * scale + 16) + 2
        sheet.paste(cell, (px, py))
        dr.text((px + 2, py + CELL * scale + 1), "g%d" % g, fill=200)
    p = os.path.join(OUT, "grid_%s.png" % fn.replace(".pac", ""))
    sheet.save(p)
    print("saved", p)


if __name__ == "__main__":
    main()
