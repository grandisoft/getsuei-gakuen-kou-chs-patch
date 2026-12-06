# -*- coding: utf-8 -*-
import os, sys, struct
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE)
BK = os.path.join(GAME, "_zh_patch_backup", "data/story/text/jpn")
def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}
raw = open(os.path.join(BK, "text_10_2-08.pac"), "rb").read()
hip = blobs(os.path.join(BK, "text_10_2-08.pac"))["font.hip"]
print("len", len(hip))
print("header 0x00..0x1f:", " ".join("%02x" % b for b in hip[:32]))
# look for the familiar alpha-ramp palette
pat = bytes([0,0,0,0, 14,0,0,0, 21,0,0,0, 28,0,0,0, 29,0,0,0])
print("alpha ramp pattern at:", [i for i in range(len(hip)) if hip.startswith(pat, i)][:5])
# look for white entry pattern
pat2 = bytes([255,255,255,255])
print("first pure-white BGRA at:", [i for i in range(len(hip)) if hip.startswith(pat2, i)][:8])
# per-offset byte histogram / repetition in 0x20..0x500
for off in (0x20, 0x24, 0x120, 0x320, 0x420, 0x4a4, 0x500):
    chunk = hip[off:off+32]
    print("0x%04x:" % off, " ".join("%02x" % b for b in chunk))
# how much of the tail is zero
print("tail 1KB uniq:", len(set(hip[-1024:])))
