# -*- coding: utf-8 -*-
import os, sys, glob, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
from patch_tools import parse_fpac, is_clean_japanese
from fontTools.ttLib import TTFont

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}

chars = set()
for p in glob.glob(os.path.join(HERE, "out", "zh_installed", "*.pac")):
    nm = os.path.basename(p)
    bp = os.path.join(HERE, "_zh_patch_backup", "data/story/text/jpn", nm)
    if not os.path.exists(bp): continue
    zp = blobs(p)["string.atf"].decode("utf-16le", "replace").split("\x00")
    op = blobs(bp)["string.atf"].decode("utf-16le", "replace").split("\x00")
    shown = [i for i, s in enumerate(op) if len(s) > 1 and is_clean_japanese(s)]
    for i in shown:
        if i < len(zp):
            chars |= {c for c in zp[i] if ord(c) > 0x20 and c not in "\r\n\ufffd"}
print("displayed unique chars: %d" % len(chars))
for path in [r"F:/Font/简中字体/澹雅明体A.ttf", r"F:/Font/简中字体/汇文明朝体.otf"]:
    f = TTFont(path, fontNumber=0, lazy=True)
    cmap = set()
    for t in f["cmap"].tables: cmap |= set(t.cmap.keys())
    missing = sorted(c for c in chars if ord(c) not in cmap)
    print("%-22s missing=%d  %s" % (os.path.basename(path), len(missing), "".join(missing[:80])))
