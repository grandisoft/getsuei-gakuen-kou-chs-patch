# -*- coding: utf-8 -*-
import os, sys, struct, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_baked as bb, abcfile
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"
name = "text_00_0-02"
raw = open(os.path.join(GAME, "_zh_patch_backup", REL, name + ".pac"), "rb").read()
info = parse_fpac(raw)
ob = {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}
p = bb.tga_parts(ob["font.hip"])
pal = np.frombuffer(p["pal"], dtype=np.uint8).reshape(256, 4)
print("full palette (idx: B,G,R,A):")
for i in range(256):
    print("  %3d: %3d %3d %3d %3d" % (i, pal[i,0], pal[i,1], pal[i,2], pal[i,3]))
