# -*- coding: utf-8 -*-
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import abcfile
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"
D = os.path.join(GAME, "_zh_patch_backup", REL)

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}

for fn in ("text_00_0-01.pac", "text_00_0-02.pac", "text_10_1-01.pac", "text_15_03_st.pac"):
    b = blobs(os.path.join(D, fn))
    abc = b["font.abc"]
    ah = struct.unpack_from("<H", b["font.hip"], 14)[0]
    aw = struct.unpack_from("<H", b["font.hip"], 12)[0]
    try:
        s = abcfile.split(abc, ah)
        he, k, n = s["he"], s["k"], s["n"]
    except ValueError:
        he = k = n = -1
    print("== %-16s hip=%s %dx%d len=%d he=%s k=%s n=%s" % (fn, b["font.hip"][:3], aw, ah, len(abc), he, k, n))
    print("   head:", abc[:40].hex(" "))
    for off in range(0, 40, 2):
        print("     +%02d u16=%-6d f32=%s" % (off, struct.unpack_from("<H", abc, off)[0],
                                             ("%.6g" % struct.unpack_from("<f", abc, off)[0])))
