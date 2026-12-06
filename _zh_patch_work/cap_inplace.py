# -*- coding: utf-8 -*-
"""Capacity analysis for an in-place (no growth, no append) rebuild.

Question: for every package, is the set of glyph slots that the translation
freed large enough to hold every Chinese character that needs a glyph, and do
the original cells have enough room for a 40 px glyph?
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

import numpy as np                                     # noqa: E402

import build_baked as bb                               # noqa: E402
from patch_tools import parse_fpac, is_clean_japanese   # noqa: E402

GAME = os.path.dirname(HERE)
REL = "data/story/text/jpn"
NAMES = ["text_00_0-02", "text_00_0-03", "text_00_0-04", "text_10_1-01",
         "text_10_1-02", "text_10_1-04", "text_10_1-08"]


def blobs(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}


for nm in NAMES:
    o = blobs(os.path.join(GAME, "_zh_patch_backup", REL, nm + ".pac"))
    z = blobs(os.path.join(HERE, "out", "zh_installed", nm + ".pac"))
    f = bb.Font(o["font.abc"], o["font.hip"])
    op = o["string.atf"].decode("utf-16le", "replace").split("\x00")
    zp = z["string.atf"].decode("utf-16le", "replace").split("\x00")
    shown = [k for k, s in enumerate(op) if len(s) > 1 and is_clean_japanese(s)]
    used_chars = set("".join(zp[k] for k in shown)) - set("\r\n")
    need = sorted(c for c in used_chars if ord(c) > 0x20 and not f.has(c))

    keep = set()
    for c in used_chars:
        cp = ord(c)
        if cp < f.n:
            g = int(f.table[cp])
            if g:
                keep.add(g)
    refs = sorted(f._refs())
    recyclable = [g for g in refs if g > 0 and g not in keep]

    widths = [f._rect(g)[2] - f._rect(g)[0] for g in recyclable if f._rect(g)]
    heights = [f._rect(g)[3] - f._rect(g)[1] for g in recyclable if f._rect(g)]
    free_recs = f.count - (max(refs) + 1)
    print("%-14s refs=%3d keep=%3d recycle=%3d need=%3d  margin=%+3d | cell w %d..%d h %s | free recs %d"
          % (nm, len(refs), len(keep), len(recyclable), len(need), len(recyclable) - len(need),
             min(widths), max(widths), sorted(set(heights)), free_recs))
