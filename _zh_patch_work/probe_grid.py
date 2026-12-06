# -*- coding: utf-8 -*-
"""Is rect(gid) a fixed grid?  Test across many retail packs."""
import os, sys, struct, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import abcfile
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"
D = os.path.join(GAME, "_zh_patch_backup", REL)

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}

files = sorted(x for x in os.listdir(D) if x.endswith(".pac"))
files = [f for f in files if blobs(os.path.join(D, f))["font.hip"][:3] != b"HIP"][:40]
for fn in files[:6]:
    b = blobs(os.path.join(D, fn))
    ah = struct.unpack_from("<H", b["font.hip"], 14)[0]
    aw = struct.unpack_from("<H", b["font.hip"], 12)[0]
    s = abcfile.split(b["font.abc"], ah)
    k = s["k"]
    rects = [abcfile.rect(s["rects"], g) for g in range(k)]
    xs = sorted({r[0] for r in rects}); ys = sorted({r[1] for r in rects})
    ws = collections.Counter(r[2] - r[0] for r in rects)
    print("== %-14s %dx%d k=%d  distinct x0=%d y0=%d  widths=%s" % (fn, aw, ah, k, len(xs), len(ys), ws.most_common(4)))
    print("   x0 first 12:", xs[:12])
    print("   x0 diffs   :", [b - a for a, b in zip(xs, xs[1:])][:12])
    print("   y0 first 12:", ys[:12])
    # is gid order row major? column count candidates
    for cols in (20, 21, 22, 24, 25, 26, 32):
        ok = sum(1 for g, r in enumerate(rects) if r[0] == (g % cols) * 50 and r[1] == (g // cols) * 50 + 1)
        print("      cols=%d -> %d/%d match" % (cols, ok, k))
