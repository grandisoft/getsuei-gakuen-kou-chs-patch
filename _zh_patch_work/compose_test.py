# -*- coding: utf-8 -*-
"""Compose a sentence from a font.abc table + glyph records, to self-validate the mapping."""
import os
import struct
import sys

from PIL import Image

W = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work"
sys.path.insert(0, os.path.join(W, "patch_project"))
sys.path.insert(0, W)
from patch_tools import parse_fpac  # noqa: E402
from grid_view import dec_tga  # noqa: E402

TD = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data\story\text\jpn"


def local_font(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    b = {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}
    return b["font.abc"], b["font.hip"]


def make(fn, sentence):
    abc, hip = local_font(os.path.join(TD, fn))
    im, (aw, ah) = dec_tga(hip)
    # table length: find where 24-byte quad stream starts, then table = rest
    def f32(o):
        return struct.unpack("<f", abc[o:o + 4])[0]

    def isq(o):
        if o + 16 > len(abc):
            return False
        x0, y0, x1, y1 = (f32(o + k) for k in (0, 4, 8, 12))
        return (0 <= x0 < x1 <= 1.02) and (0 <= y0 < y1 <= 1.02)

    start = None
    for o in range(40, 200000, 2):
        if isq(o) and isq(o + 24) and isq(o + 48) and isq(o + 72) and isq(o + 96):
            start = o
            break
    n = (start - 42) // 2
    table = struct.unpack("<%dH" % n, abc[42:42 + 2 * n])
    print("%s table=%d entries records_start=%d rest=%d" % (fn, n, start, len(abc) - start))

    def quad(g):
        o = start + g * 24
        if o + 16 > len(abc):
            return None
        x0, y0, x1, y1 = (f32(o + k) for k in (0, 4, 8, 12))
        if not (0 <= x0 < x1 <= 1.02 and 0 <= y0 < y1 <= 1.02):
            return None
        return (int(x0 * aw), int(y0 * ah), int(x1 * aw), int(y1 * ah))

    pieces = []
    for ch in sentence:
        cp = ord(ch)
        g = table[cp] if cp < n else 0
        q = quad(g) if g < 600 else None
        if q and q[2] - q[0] > 0:
            pieces.append(im.crop(q))
        else:
            pieces.append(None)
    gap = 2
    total_w = sum((p.width if p else 14) + gap for p in pieces)
    out = Image.new("L", (max(total_w, 20), 56), 0)
    x = 0
    misses = 0
    for p in pieces:
        if p:
            out.paste(p, (x, 2))
            x += p.width + gap
        else:
            misses += 1
            x += 16
    print("   composed %d chars, %d unresolved" % (len(sentence), misses))
    return out


if __name__ == "__main__":
    tests = [
        ("text_00_0-02.pac", "夜の月英学園。その第一運動場。"),
        ("text_00_0-02.pac", "朝靄が立ちこめる桃生町の景色。"),
    ]
    imgs = [make(f, s) for f, s in tests]
    H = sum(i.height + 8 for i in imgs)
    Wd = max(i.width for i in imgs)
    sheet = Image.new("L", (Wd, H), 24)
    y = 0
    for i in imgs:
        sheet.paste(i, (0, y))
        y += i.height + 8
    sheet.save(os.path.join(W, "compose_test.png"))
    print("saved compose_test.png")
