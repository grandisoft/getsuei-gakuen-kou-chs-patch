# -*- coding: utf-8 -*-
"""For every retail pack: how many 40 px glyphs can still be added?"""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import abcfile
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"
D = os.path.join(GAME, "_zh_patch_backup", REL)
PER_ROW = 22          # measured: ~22 full width chars fit in 1024 px at 40 px
MAX_H = 2048


def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return raw, info, {e["name"]: raw[e["offset"]:e["offset"] + e["size"]]
                       for e in info["entries"]}


rows = []
hip = []
for fn in sorted(x for x in os.listdir(D) if x.endswith(".pac")):
    raw, info, b = blobs(os.path.join(D, fn))
    if b["font.hip"][:3] == b"HIP":
        hip.append(fn); continue
    w, h = struct.unpack_from("<HH", b["font.hip"], 12)
    try:
        s = abcfile.split(b["font.abc"], h)
    except ValueError:
        hip.append(fn + "(abc)"); continue
    bottom = 0
    for g in range(s["k"]):
        r = abcfile.rect(s["rects"], g)
        if r and r[3] > bottom:
            bottom = r[3]
    used = -(-bottom // 50)
    free = MAX_H // 50 - used
    rows.append((free * PER_ROW, fn, s["k"], used, h))

rows.sort()
print("packs with TGA atlas: %d   HIP/other: %d" % (len(rows), len(hip)))
print("smallest headroom:")
for cap, fn, k, used, h in rows[:10]:
    print("   %-22s k=%4d rows_used=%2d/%d  cap~%3d" % (fn, k, used, h // 50, cap))
tot = sum(r[0] for r in rows)
print("median cap %d, min %d, total %d" % (rows[len(rows) // 2][0], rows[0][0], tot))
print("pack files in the same set:")
