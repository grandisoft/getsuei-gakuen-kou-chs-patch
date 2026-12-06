# -*- coding: utf-8 -*-
"""Self-check: rebuild a sentence from a baked archive's own font data."""
import json
import os
import sys

import numpy as np
from PIL import Image

W = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, W)
sys.path.insert(0, os.path.join(W, "patch_project"))
import build_baked as bb  # noqa: E402
from patch_tools import parse_fpac  # noqa: E402


def check(pac, sentence, out_png):
    raw = open(pac, "rb").read()
    info = parse_fpac(raw)
    e = {x["name"]: x for x in info["entries"]}
    abc = raw[e["font.abc"]["offset"]:e["font.abc"]["offset"] + e["font.abc"]["size"]]
    hip = raw[e["font.hip"]["offset"]:e["font.hip"]["offset"] + e["font.hip"]["size"]]
    f = bb.Font(abc, hip)
    atf = raw[e["string.atf"]["offset"]:e["string.atf"]["offset"] + e["string.atf"]["size"]]
    txt = atf[:len(atf) // 2 * 2].decode("utf-16le", "replace")
    jp = sorted({c for c in txt if 0x3040 <= ord(c) <= 0x9FFF})
    f.calibrate(jp)
    img, _ = bb.tga_decode(hip)
    pal = f.p["pal"]
    n = len(pal) // 4
    al = np.array([pal[i * 4 + 3] for i in range(n)], dtype=np.int32)
    gray = (al * 255 // max(al.max(), 1)).astype(np.uint8)[img]

    pieces, miss = [], []
    for ch in sentence:
        g = f.gid(ch)
        q = f.quad(g) if 0 < g < f.count else None
        if not q:
            pieces.append(None)
            miss.append(ch)
            continue
        x0, y0, x1, y1 = q
        pieces.append(Image.fromarray(gray).crop(
            (int(x0 * f.aw), int(y0 * f.ah), int(x1 * f.aw), int(y1 * f.ah))))
    ws = sum((p.width if p else 16) + 2 for p in pieces)
    out = Image.new("L", (max(ws, 10), 56), 0)
    x = 2
    for p in pieces:
        if p:
            out.paste(p, (x, 2))
            x += p.width + 2
        else:
            x += 18
    out.save(out_png)
    return miss


if __name__ == "__main__":
    pac, sent, png = sys.argv[1], sys.argv[2], sys.argv[3]
    print("missing:", check(pac, sent, png))
