# -*- coding: utf-8 -*-
import os, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
from patch_tools import parse_fpac
from fontTools.ttLib import TTFont

chars = set()
for p in glob.glob(os.path.join(HERE, "out", "zh_installed", "*.pac")):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    ob = {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}
    txt = ob["string.atf"].decode("utf-16le", "replace")
    for ch in txt:
        cp = ord(ch)
        if 0x2E80 <= cp <= 0x9FFF or 0x3000 <= cp <= 0x303F or 0xFF00 <= cp <= 0xFF65:
            chars.add(ch)
print("CJK chars: %d" % len(chars))
print("".join(sorted(chars))[:100])
for path in [r"F:/Font/简中字体/澹雅明体A.ttf", r"F:/Font/简中字体/汇文明朝体.otf"]:
    f = TTFont(path, fontNumber=0, lazy=True)
    cmap = set()
    for t in f["cmap"].tables: cmap |= set(t.cmap.keys())
    missing = sorted(c for c in chars if ord(c) not in cmap)
    print("%-22s missing=%d  %s" % (os.path.basename(path), len(missing), "".join(missing[:80])))
