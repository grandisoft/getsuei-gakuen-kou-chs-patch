# -*- coding: utf-8 -*-
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE)
BK = os.path.join(GAME, "_zh_patch_backup", "data/story/text/jpn")
def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}
def pool(atf):
    a,b = struct.unpack_from("<II", atf, 48); return atf[a+b:]
for nm in ["text_10_2-05", "text_11_1-09_er", "text_18_03_1_ak"]:
    o = blobs(os.path.join(BK, nm+".pac"))["string.atf"]
    z = blobs(os.path.join(HERE, "out", "zh_full", nm+".pac"))["string.atf"]
    op = pool(o).decode("utf-16le","replace").split("\x00")
    zp = pool(z).decode("utf-16le","replace").split("\x00")
    print("=== %s  %d vs %d" % (nm, len(op), len(zp)))
    print("  first 12:")
    for i in range(12):
        print("    %5d O=%r" % (i, op[i][:40]))
        print("          Z=%r" % zp[i][:40])
    # find first index where they stop matching
    n = 0
    while n < min(len(op), len(zp)) and op[n] == zp[n]: n += 1
    print("  common prefix =", n)
    n2 = 0
    while n2 < min(len(op), len(zp)) and op[-1-n2] == zp[-1-n2]: n2 += 1
    print("  common suffix =", n2)
    if n < len(op) and n < len(zp):
        print("  first diff O=%r / Z=%r" % (op[n][:60], zp[n][:60]))
