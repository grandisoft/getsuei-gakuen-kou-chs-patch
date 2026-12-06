# -*- coding: utf-8 -*-
"""Model: header | codepoint table(n*u16) | float records(k*24) | int32 rects(k*32)"""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_baked as bb
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}

names = sys.argv[1:]
if not names:
    names = sorted(os.path.splitext(x)[0] for x in os.listdir(os.path.join(GAME, "_zh_patch_backup", REL))
                   if x.startswith("text_"))
ok = True
for nm in names:
    o = blobs(os.path.join(GAME, "_zh_patch_backup", REL, nm + ".pac"))
    f = bb.Font(o["font.abc"], o["font.hip"]); abc = o["font.abc"]
    rest = len(abc) - f.rs
    k = rest // 56
    exact = (rest % 56 == 0)
    bad_f = bad_i = 0
    for g in range(k):
        r = f.quad(g)
        if r is None: bad_f += 1
    for g in range(k):
        off = f.rs + k * 24 + g * 32
        x0, x1, y0, y1 = struct.unpack_from("<4i", abc, off)
        if g < k - 0:
            fr = f._rect(g)
            if fr and (x0, y0, x1, y1) != tuple(fr): bad_i += 1
        z = struct.unpack_from("<4i", abc, off + 16)
        if z != (0, 0, 0, 0): bad_i += 1000000
    mx = int(f.table.max())
    print("%-14s rs=%6d rest=%6d k=%4d exact=%d floatbad=%d intbad=%d maxref=%d n=%d"
          % (nm, f.rs, rest, k, exact, bad_f, bad_i if bad_i < 1000000 else -1, mx, f.n))
    ok = ok and exact and bad_f == 0 and bad_i == 0 and mx <= k - 1
print("ALL OK" if ok else "PROBLEM")
