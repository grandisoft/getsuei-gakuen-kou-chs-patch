# -*- coding: utf-8 -*-
import os, sys, glob, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
from patch_tools import parse_fpac, is_clean_japanese
from fontTools.ttLib import TTFont

# gather every character the translation actually shows
chars = set()
src = os.path.join(HERE, "out", "zh_installed")
for p in glob.glob(os.path.join(src, "*.pac")):
    raw = open(p, "rb").read()
    info = parse_fpac(raw)
    ob = {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}
    atf = ob.get("string.atf")
    if not atf: continue
    txt = atf.decode("utf-16le", "replace")
    for ch in txt:
        if ord(ch) > 0x20 and ch not in "\ufffd\r\n":
            chars.add(ch)
print("unique chars in translation: %d" % len(chars))
for path in [r"F:/Font/简中字体/澹雅明体A.ttf", r"F:/Font/简中字体/汇文明朝体.otf"]:
    f = TTFont(path, fontNumber=0, lazy=True)
    cmap = set()
    for t in f["cmap"].tables:
        cmap |= set(t.cmap.keys())
    missing = sorted(c for c in chars if ord(c) not in cmap)
    print("%-28s cmap=%d  missing=%d  %s" % (os.path.basename(path), len(cmap), len(missing), "".join(missing[:60])))
