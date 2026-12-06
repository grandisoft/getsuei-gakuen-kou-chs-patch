# -*- coding: utf-8 -*-
import os, sys, struct, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_baked as bb
from patch_tools import parse_fpac

GAME = os.path.dirname(HERE)
REL = "data/story/text/jpn"

for name in ["text_00_0-02", "text_10_1-01"]:
    raw = open(os.path.join(GAME, "_zh_patch_backup", REL, name + ".pac"), "rb").read()
    info = parse_fpac(raw)
    ob = {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}
    hip = ob["font.hip"]
    p = bb.tga_parts(hip)
    print("=== %s" % name)
    print("  tga: idlen=%d cmaptype=%d imgtype=%d first=%d len=%d esz=%d w=%d h=%d attr=0x%02x" %
          (p["idlen"], hip[1], p["typ"], p["first"], p["length"], p["esz"], p["w"], p["h"], p["attr"]))
    print("  palette bytes=%d" % len(p["pal"]))
    n = p["length"]
    pal = np.frombuffer(p["pal"], dtype=np.uint8).reshape(n, p["esz"]//8)
    # BGRA order assumed
    print("  pal[0:8] BGRA:")
    for i in range(min(8, n)):
        print("    %3d: %s" % (i, list(pal[i])))
    print("  alpha uniq:", np.unique(pal[:,3])[:20], "count", len(np.unique(pal[:,3])))
    img, pp = bb.tga_decode(hip)
    print("  img shape", img.shape, "idx max", img.max())
    vals, cnts = np.unique(img, return_counts=True)
    order = np.argsort(-cnts)
    print("  top used indices (idx:count -> BGRA):")
    for j in order[:12]:
        v = int(vals[j]); c = int(cnts[j])
        print("    %3d: %7d -> %s" % (v, c, list(pal[v]) if v < n else "OUT"))
