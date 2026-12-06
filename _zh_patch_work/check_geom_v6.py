# -*- coding: utf-8 -*-
"""Every glyph in the rebuilt abc must obey the retail geometry invariants."""
import os, sys, struct, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_baked as bb
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"
NAMES = ["text_00_0-02","text_00_0-03","text_00_0-04","text_10_1-01","text_10_1-02","text_10_1-04","text_10_1-08"]

def blobs(p):
    raw = open(p,"rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}

ok = True
for nm in NAMES:
    o = blobs(os.path.join(GAME,"_zh_patch_backup",REL,nm+".pac"))
    n = blobs(os.path.join(HERE,"out","v6",nm+".pac"))
    fo = bb.Font(o["font.abc"], o["font.hip"])
    abc = n["font.abc"]
    he, rs = fo.he, fo.rs
    k = (len(abc)-rs)//56
    hs = collections.Counter(); bad = []
    for g in range(k):
        x0,x1,y0,y1 = struct.unpack_from("<4i", abc, rs+k*24+g*32)
        hs[y1-y0] += 1
        if y1-y0 != 49 or (y0-1) % 50: bad.append((g,x0,x1,y0,y1))
    # quads must agree with rects
    nh = bb.tga_decode(n["font.hip"])[0].shape[0]
    dis = [g for g in range(k)
           if abs(struct.unpack_from("<f",abc,rs+g*24+12)[0]*nh - (struct.unpack_from("<4i",abc,rs+k*24+g*32)[3])) > 0.6]
    print("%-14s k=%4d heights=%s  bad_rects=%d  quad_disagree=%d"
          % (nm,k,dict(hs),len(bad),len(dis)))
    ok = ok and not bad and not dis
print("GEOM OK" if ok else "GEOM PROBLEM")
