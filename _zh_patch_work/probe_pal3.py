# -*- coding: utf-8 -*-
import os, sys, hashlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_baked as bb
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"
src = os.path.join(GAME, "_zh_patch_backup", REL)

def sig(pal):
    p = pal.reshape(256,4).astype(int)
    gray = p[:,0]
    alpha = p[:,3]
    opaque_black = int(((gray==0)&(alpha==255)).sum())
    opaque_gray  = int(((gray>0)&(alpha==255)).sum())
    semi_black   = int(((gray==0)&(alpha>0)&(alpha<255)).sum())
    white = int(((gray==255)&(alpha==255)).sum())
    maxg = int(gray[alpha==255].max()) if (alpha==255).any() else -1
    return (opaque_black, opaque_gray, semi_black, white, maxg)

groups = {}
for fn in sorted(os.listdir(src)):
    if not fn.endswith(".pac"): continue
    raw = open(os.path.join(src, fn), "rb").read()
    info = parse_fpac(raw)
    ob = {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}
    hip = ob.get("font.hip")
    if hip[:4] == b"HIP\x00": continue
    p = bb.tga_parts(hip)
    s = sig(np.frombuffer(p["pal"], dtype=np.uint8))
    groups.setdefault(s, []).append(fn)
print("distinct structures: %d" % len(groups))
for s, v in sorted(groups.items(), key=lambda kv: -len(kv[1])):
    print("  pure_black=%d mid_gray=%d semi_black=%d white255=%d maxgray=%d  n=%d  e.g. %s"
          % (s[0], s[1], s[2], s[3], s[4], len(v), ", ".join(v[:2])))
