# -*- coding: utf-8 -*-
import os, sys, struct, hashlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_baked as bb
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"
src = os.path.join(GAME, "_zh_patch_backup", REL)
names = sorted(os.listdir(src))
sigs = {}
for fn in names:
    if not fn.endswith(".pac"): continue
    raw = open(os.path.join(src, fn), "rb").read()
    try:
        info = parse_fpac(raw)
        ob = {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}
        hip = ob.get("font.hip")
        if hip[:4] == b"HIP\x00":
            sigs.setdefault("HIP", []).append(fn); continue
        p = bb.tga_parts(hip)
        sig = hashlib.md5(p["pal"]).hexdigest()[:10] + " w%d h%d len%d esz%d" % (p["w"], p["h"], p["length"], p["esz"])
    except Exception as e:
        sig = "ERR " + str(e)[:40]
    sigs.setdefault(sig, []).append(fn)
print("distinct palettes: %d" % len(sigs))
for k, v in sorted(sigs.items(), key=lambda kv: -len(kv[1])):
    print("  %-45s %3d  e.g. %s" % (k, len(v), ", ".join(v[:3])))
