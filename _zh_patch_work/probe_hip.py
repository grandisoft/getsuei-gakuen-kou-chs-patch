# -*- coding: utf-8 -*-
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_baked as bb, abcfile
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE)
BK = os.path.join(GAME, "_zh_patch_backup", "data/story/text/jpn")
def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}
for nm in ["text_10_2-08", "text_14_04_rr", "text_15_01_st", "text_17_2-03_ky"]:
    o = blobs(os.path.join(BK, nm + ".pac"))
    hip = o["font.hip"]; abc = o["font.abc"]
    print("=== %s  hip=%d abc=%d" % (nm, len(hip), len(abc)))
    print("  head:", " ".join("%02x" % b for b in hip[:64]))
    print("  ascii:", "".join(chr(b) if 32 <= b < 127 else "." for b in hip[:64]))
    try:
        he, rs, k, nc = abcfile.parse(abc, 0)
        print("  abc: he=%d rs=%d k=%d nc=%d trailer=%s" %
              (he, rs, k, nc, struct.unpack_from("<3H", abc, rs-6)))
    except Exception as e:
        print("  abc parse failed:", e)
