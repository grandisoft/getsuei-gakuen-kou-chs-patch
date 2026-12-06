# -*- coding: utf-8 -*-
import os, sys, struct
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_baked as bb, build_v8 as v8, abcfile
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"
OUT = os.path.join(HERE, "out", "v8")
def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}
for nm in ["text_00_0-02","text_00_0-03"]:
    o = blobs(os.path.join(GAME, "_zh_patch_backup", REL, nm+".pac"))
    n = blobs(os.path.join(OUT, nm+".pac"))
    fo, fp = bb.tga_decode(o["font.hip"]); fn, npal = bb.tga_decode(n["font.hip"])
    ho, ro, ko, nco = abcfile.parse(o["font.abc"], fo.shape[0])
    hn, rn, kn, ncn = abcfile.parse(n["font.abc"], fn.shape[0])
    luts = v8.palette_luts(npal)
    gi = luts[3]; black = int(gi[0]); nw = set(int(x) for x in gi[-4:])
    ab = struct.unpack_from("<%dH" % ncn, n["font.abc"], 22)
    rects = [struct.unpack_from("<4i", n["font.abc"], rn + kn*24 + g*32) for g in range(kn)]
    # reverse map gid -> char
    g2c = {}
    for cp in range(ncn):
        g = ab[cp]
        if g: g2c.setdefault(g, chr(cp))
    print("=== %s" % nm)
    for g in range(ko, kn):
        x0,x1,y0,y1 = rects[g]
        sub = fn[y0:y1, x0:x1]
        if sub.size == 0: continue
        ink = sub != 0
        if not ink.any(): continue
        m = float(np.mean(sub))
        wp = np.isin(sub, list(nw)).sum() / max(1, ink.sum())
        if m < 30 or wp < 0.15:
            print("  gid=%d %r mean=%.1f white_frac=%.0f%% ink=%d"
                  % (g, g2c.get(g, "?"), m, 100*wp, ink.sum()))
