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
abc = ob["font.abc"]
he, rs, k, nc = abcfile.parse(abc, 2048)
table = np.frombuffer(abc[he:he+nc*2], dtype=np.uint16)
img, p = bb.tga_decode(ob["font.hip"])
print("he=%d rs=%d k=%d nc=%d" % (he, rs, k, nc))

def cell(ch):
    cp = ord(ch)
    if cp >= nc: return None
    g = int(table[cp])
    if g == 0 or g >= k: return None
    o = rs + k*24 + g*32
    x0,x1,y0,y1 = struct.unpack_from("<4i", abc, o)
    return g, x0,x1,y0,y1

for ch in ["一","中","日","口","国","あ","ア","A","0","、"]:
    c = cell(ch)
    if not c:
        print("%r: no glyph" % ch); continue
    g,x0,x1,y0,y1 = c
    sub = img[y0:y1, x0:x1]
    white = (sub >= 216) & (sub <= 230)
    black = (sub == 215)
    semi  = (sub >= 1) & (sub <= 213)
    print("=== %r gid=%d rect=(%d,%d,%d,%d) wh=%dx%d white=%d black=%d semi=%d empty=%d"
          % (ch, g, x0,y0,x1,y1, x1-x0, y1-y0, white.sum(), black.sum(), semi.sum(), (sub==0).sum()))
    for r in range(sub.shape[0]):
        line = ""
        for v in sub[r]:
            if v == 0: line += "."
            elif v == 215: line += "#"
            elif 1 <= v <= 213: line += "+"
            elif v >= 216: line += "@" if v >= 229 else "o"
            else: line += "?"
        print("   " + line)
