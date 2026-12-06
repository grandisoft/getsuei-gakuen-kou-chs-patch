# -*- coding: utf-8 -*-
"""Draw real dialogue lines out of the built font, the way the engine would."""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import numpy as np
from PIL import Image
import build_baked as bb
import abcfile
from patch_tools import parse_fpac, is_clean_japanese

GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"
OUT = os.environ.get("OUTDIR", os.path.join(HERE, "out", "v7"))

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}

def pool(atf):
    a, b = struct.unpack_from("<II", atf, 48)
    return atf[a + b:]

def sheet(nm, count=5, width=780):
    o = blobs(os.path.join(GAME, "_zh_patch_backup", REL, nm + ".pac"))
    n = blobs(os.path.join(OUT, nm + ".pac"))
    img, p = bb.tga_decode(n["font.hip"])
    ah, aw = img.shape
    he, rs, k, nc = abcfile.parse(n["font.abc"], ah)
    table = struct.unpack_from("<%dH" % nc, n["font.abc"], 22)
    rect = [struct.unpack_from("<4i", n["font.abc"], rs + k * 24 + g * 32) for g in range(k)]
    op = o["string.atf"].decode("utf-16le", "replace").split("\x00")
    zp = pool(n["string.atf"]).decode("utf-16le", "replace").split("\x00")
    opa = pool(o["string.atf"]).decode("utf-16le", "replace").split("\x00")
    sel = [i for i, s in enumerate(opa) if len(s) > 3 and is_clean_japanese(s)][:count]
    H, W = 52, width
    canvas = np.zeros((H * len(sel), W), np.uint8)
    for r, i in enumerate(sel):
        x = 0
        for ch in zp[i].replace("\r\n", ""):
            cp = ord(ch)
            g = table[cp] if cp < nc else None
            if g is None or g >= k:
                x += 18
                continue
            x0, x1, y0, y1 = rect[g]
            sub = img[y0:y1, x0:x1]
            if x + sub.shape[1] <= W:
                canvas[r * H:r * H + sub.shape[0], x:x + sub.shape[1]] = sub
            x += sub.shape[1]
            if x >= W:
                break
    out = os.path.join(HERE, "v7_%s.png" % nm.replace("/", "_"))
    Image.fromarray(canvas).save(out)
    return out

for nm in (sys.argv[1:] or ["text_00_0-02"]):
    print(sheet(nm))
