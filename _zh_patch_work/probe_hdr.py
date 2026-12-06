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

for nm in ("text_00_0-02", "text_00_0-03", "text_10_1-01", "text_10_1-04", "text_00_0-04"):
    o = blobs(os.path.join(GAME, "_zh_patch_backup", REL, nm + ".pac"))
    abc = o["font.abc"]
    f = bb.Font(abc, o["font.hip"])
    k = (len(abc) - f.rs) // 56
    print("== %s  len=%d he=%d rs=%d k=%d n=%d atlas %dx%d" % (nm, len(abc), f.he, f.rs, k, f.n, f.aw, f.ah))
    print("   head hex:", abc[:f.he].hex(" "))
    print("   as u32  :", struct.unpack_from("<%dI" % (f.he // 4), abc, 0) if f.he % 4 == 0 else "n/a")
    print("   tail of header:", struct.unpack_from("<5fH", abc, 16))
