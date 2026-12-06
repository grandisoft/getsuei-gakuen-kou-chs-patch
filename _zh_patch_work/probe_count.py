# -*- coding: utf-8 -*-
"""Law: header u16 @+20 = table entries; then 6-byte trailer (k-1, k, 0); then quads/rects."""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"
D = os.path.join(GAME, "_zh_patch_backup", REL)

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}

ok = bad = skip = 0
for fn in sorted(os.listdir(D)):
    if not fn.endswith(".pac"): continue
    b = blobs(os.path.join(D, fn))
    if b["font.hip"][:3] == b"HIP":
        skip += 1; continue
    abc = b["font.abc"]
    nc = struct.unpack_from("<H", abc, 20)[0]
    rs = 22 + nc * 2 + 6
    rest = len(abc) - rs
    if rest % 56:
        bad += 1; print("STRIDE", fn, nc, rest, rest % 56); continue
    k = rest // 56
    t = struct.unpack_from("<3H", abc, rs - 6)
    good = (t[0] == k - 1 and t[1] == k and t[2] == 0)
    if good: ok += 1
    else:
        bad += 1
        if bad <= 8: print("MISMATCH %-20s nc=%d rs=%d k=%d trailer=%s" % (fn, nc, rs, k, t))
print("ok=%d bad=%d hip_skipped=%d" % (ok, bad, skip))
