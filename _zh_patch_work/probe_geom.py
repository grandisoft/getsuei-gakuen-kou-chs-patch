# -*- coding: utf-8 -*-
"""Invariants of retail glyph geometry across every pack."""
import os, sys, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_baked as bb
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"
D = os.path.join(GAME, "_zh_patch_backup", REL)

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}

hs = collections.Counter(); ys = collections.Counter(); adv = collections.Counter()
pitch = collections.Counter()
files = sorted(x for x in os.listdir(D) if x.endswith(".pac"))
bad = 0
for fn in files:
    o = blobs(os.path.join(D, fn))
    try:
        f = bb.Font(o["font.abc"], o["font.hip"])
    except Exception as e:
        bad += 1; continue
    k = (len(o["font.abc"]) - f.rs) // 56
    for g in range(k):
        r = f._rect(g)
        if not r: continue
        hs[r[3]-r[1]] += 1
        ys[r[1]] += 1
        t = f._tail(g) if hasattr(f, "_tail") else None
    # row pitch from y0 values
    y0s = sorted({f._rect(g)[1] for g in range(k) if f._rect(g)})
    if len(y0s) > 1:
        ds = [b-a for a, b in zip(y0s, y0s[1:])]
        pitch[collections.Counter(ds).most_common(1)[0][0]] += 1
print("packs=%d  unparsed=%d" % (len(files), bad))
print("glyph heights:", hs.most_common(6))
print("y0 values:", ys.most_common(6))
print("row pitch:", pitch.most_common(6))
