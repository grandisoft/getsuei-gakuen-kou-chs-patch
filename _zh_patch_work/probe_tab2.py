# -*- coding: utf-8 -*-
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_baked as bb
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}

for nm in ("text_00_0-02", "text_10_1-01", "text_00_0-03"):
    o = blobs(os.path.join(GAME, "_zh_patch_backup", REL, nm + ".pac"))
    f = bb.Font(o["font.abc"], o["font.hip"]); abc = o["font.abc"]
    g = 0
    while f.quad(g) is not None and g < f.count: g += 1
    k = g
    A = k * 24
    rest = len(abc) - f.rs - A
    print("== %s  glyphs=%d A=%d rest=%d  rest/16=%.2f rest/32=%.2f" % (nm, k, A, rest, rest / 16.0, rest / 32.0))
    t1 = [struct.unpack_from("<4i", abc, f.rs + A + i * 16) for i in range(k)]
    bad1 = [(i, t1[i], f._rect(i)) for i in range(k) if (t1[i][0], t1[i][2], t1[i][1], t1[i][3]) != tuple(f._rect(i))]
    print("   table1 as (x0,x1,y0,y1) mismatches: %d  %s" % (len(bad1), bad1[:2]))
    if rest >= k * 32:
        t2 = [struct.unpack_from("<4i", abc, f.rs + A + k * 16 + i * 16) for i in range(k)]
        print("   table2 first=%s last=%s" % (t2[0], t2[-1]))
        print("   table2 sample:", t2[:6])
        d = [i for i in range(k) if t2[i] != t1[i]]
        print("   table2 == table1 for %d/%d" % (k - len(d), k))
