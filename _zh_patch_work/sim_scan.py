# -*- coding: utf-8 -*-
"""Simulate the presumed engine scan: count consecutive valid float records."""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_baked as bb
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"
NAMES = ["text_00_0-02","text_00_0-03","text_00_0-04","text_10_1-01","text_10_1-02","text_10_1-04","text_10_1-08"]

def blobs(p):
    raw = open(p,"rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}

for nm in NAMES:
    o = blobs(os.path.join(GAME,"_zh_patch_backup",REL,nm+".pac"))
    n = blobs(os.path.join(HERE,"out","v6",nm+".pac"))
    fo = bb.Font(o["font.abc"], o["font.hip"])
    abc = n["font.abc"]
    ah, aw = bb.tga_decode(n["font.hip"])[0].shape
    rs = fo.rs
    k = (len(abc) - rs) // 56
    c = 0
    while True:
        off = rs + c * 24
        if off + 24 > len(abc): break
        x0, y0, x1, y1 = struct.unpack_from("<4f", abc, off)
        if not (0 <= x0 < x1 <= 1.0 and 0 <= y0 < y1 <= 1.0): break
        if abs((y1 - y0) * ah - 49) > 0.6: break
        c += 1
    print("%-14s k=%4d  scan=%4d  %s" % (nm, k, c, "OK" if c == k else "MISMATCH"))
