# -*- coding: utf-8 -*-
import os, sys, struct
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_baked as bb, build_v8 as v8, abcfile
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"
raw = open(os.path.join(GAME, "_zh_patch_backup", REL, "text_00_0-02.pac"), "rb").read()
info = parse_fpac(raw)
ob = {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}
f = bb.Font(ob["font.abc"], ob["font.hip"])
luts = v8.palette_luts(f.p)
he, rs, k, nc = abcfile.parse(ob["font.abc"], f.ah)
table = np.frombuffer(ob["font.abc"][he:he+nc*2], dtype=np.uint16)
gi = luts[3]
def cls(idx):
    white = np.isin(idx, gi[-4:])       # near-white ramp
    black = idx == gi[0]
    ink = idx != 0
    return ink.sum(), white.sum(), black.sum()
for ch in ["日","中","あ","一"]:
    g = int(table[ord(ch)])
    o = rs + k*24 + g*32
    x0,x1,y0,y1 = struct.unpack_from("<4i", ob["font.abc"], o)
    sub = f.img[y0:y1, x0:x1]
    ink,w,b = cls(sub)
    print("retail %r %dx%d ink=%d near_white=%.0f%% black=%.0f%%" % (ch, x1-x0, y1-y0, ink, 100*w/ink, 100*b/ink))
    for size in (40, 38, 36):
        for stroke in (1, 2, 3):
            v8.STROKE = stroke
            font = v8.make_fonts(size)
            adv = int(round(font.getlength(ch))) + 2
            W, A = v8.render(ch, font, adv)
            idx = v8.colorize(W, A, luts)
            ink2,w2,b2 = cls(idx)
            print("   size=%d stroke=%d adv=%d ink=%d near_white=%.0f%% black=%.0f%%"
                  % (size, stroke, adv, ink2, 100*w2/max(1,ink2), 100*b2/max(1,ink2)))
