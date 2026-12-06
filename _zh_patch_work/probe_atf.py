# -*- coding: utf-8 -*-
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}

for nm in ("text_00_0-02",):
    o = blobs(os.path.join(GAME, "_zh_patch_backup", REL, nm + ".pac"))["string.atf"]
    n = blobs(os.path.join(HERE, "out", "zh_installed", nm + ".pac"))["string.atf"]
    print("orig atf len", len(o), "new", len(n))
    # find the first long run of utf16 text
    for start in (0, 7584, 12784, 15582):
        seg = o[start:start+400].decode("utf-16le", "replace")
        print(" @%d %r" % (start, seg[:80]))
