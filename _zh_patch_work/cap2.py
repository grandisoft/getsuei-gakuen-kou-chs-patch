# -*- coding: utf-8 -*-
"""Capacity of a strictly in-place rebuild (abc length, atlas size, rects unchanged)."""
import os, sys, struct, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import abcfile
from patch_tools import parse_fpac

GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"
NAMES = ["text_00_0-02","text_00_0-03","text_00_0-04","text_10_1-01","text_10_1-02","text_10_1-04","text_10_1-08"]

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}

for nm in NAMES:
    o = blobs(os.path.join(GAME, "_zh_patch_backup", REL, nm + ".pac"))
    z = blobs(os.path.join(HERE, "out", "zh_installed", nm + ".pac"))
    ah = struct.unpack_from("<H", o["font.hip"], 14)[0]
    aw = struct.unpack_from("<H", o["font.hip"], 12)[0]
    s = abcfile.split(o["font.abc"], ah)
    k, n, he = s["k"], s["n"], s["he"]
    table = struct.unpack_from("<%dH" % n, o["font.abc"], he)
    atf = z["string.atf"].decode("utf-16le", "replace")
    used = set(atf) - set("\x00\r\n")
    keep = set()
    for c in used:
        cp = ord(c)
        if cp < n and table[cp]:
            keep.add(table[cp])
    allg = set(range(1, k))
    rec = sorted(allg - keep)
    need = sorted(c for c in used if ord(c) > 0x20 and not (ord(c) < n and table[ord(c)]))
    ws = [abcfile.rect(s["rects"], g)[2] - abcfile.rect(s["rects"], g)[0] for g in rec]
    hs = set(abcfile.rect(s["rects"], g)[3] - abcfile.rect(s["rects"], g)[1] for g in rec)
    print("%-14s atlas %dx%d k=%3d keep=%3d recycle=%3d need=%3d margin=%+3d  cell w %d..%d h %s"
          % (nm, aw, ah, k, len(keep), len(rec), len(need), len(rec) - len(need),
             min(ws), max(ws), sorted(hs)))
