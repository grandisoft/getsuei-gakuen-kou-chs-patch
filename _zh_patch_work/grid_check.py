# -*- coding: utf-8 -*-
"""Is the atlas rect derivable from gid alone (fixed grid)?"""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_baked as bb
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}

nm = sys.argv[1] if len(sys.argv) > 1 else "text_00_0-02"
o = blobs(os.path.join(GAME, "_zh_patch_backup", REL, nm + ".pac"))
f = bb.Font(o["font.abc"], o["font.hip"])
print("atlas %dx%d  he=%d rs=%d count=%d n=%d" % (f.aw, f.ah, f.he, f.rs, f.count, f.n))
refs = [g for g in sorted(f._refs()) if g > 0]
print("refs %d: %d..%d" % (len(refs), refs[0], refs[-1]))
rows = []
for g in refs[:24]:
    r = f._rect(g)
    rows.append((g, r))
for g, r in rows:
    print("gid %3d rect %-26s w=%3d h=%3d  x0=%d y0=%d" % (g, r, r[2]-r[0], r[3]-r[1], r[0], r[1]))
# try to fit y0 = (g // C) * P, x0 = (g % C) * P
best = None
for P in (40, 48, 49, 50, 64):
    for C in range(8, 40):
        ok = 0
        for g, r in ((g, f._rect(g)) for g in refs):
            if r[0] == (g % C) * P and r[1] == (g // C) * P: ok += 1
        if best is None or ok > best[0]: best = (ok, P, C)
print("grid fit best: %d/%d  pitch=%d cols=%d" % (best[0], len(refs), best[1], best[2]))
