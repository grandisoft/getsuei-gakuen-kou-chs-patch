# -*- coding: utf-8 -*-
import os, sys, struct
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
from patch_tools import parse_fpac, is_clean_japanese
GAME = os.path.dirname(HERE)
BK = os.path.join(GAME, "_zh_patch_backup", "data/story/text/jpn")

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}

def pool(atf):
    a, b = struct.unpack_from("<II", atf, 48)
    return atf[a+b:]

names = ["text_10_2-08", "text_14_04_rr", "text_15_01_st", "text_15_03_st", "text_17_2-03_ky", "text_18_03_ak"]
for nm in names:
    o = blobs(os.path.join(BK, nm + ".pac"))
    z = blobs(os.path.join(HERE, "out", "zh_full", nm + ".pac"))
    abc = o["font.abc"]
    nc = struct.unpack_from("<H", abc, 20)[0]
    rs = 22 + nc*2 + 6
    k = (len(abc) - rs) // 56
    tbl = np.frombuffer(abc[22:22+nc*2], dtype=np.uint16)
    tr = struct.unpack_from("<3H", abc, rs-6)
    op = pool(o["string.atf"]).decode("utf-16le", "replace").split("\x00")
    zp = pool(z["string.atf"]).decode("utf-16le", "replace").split("\x00")
    shown = [i for i, s in enumerate(op) if len(s) > 1 and is_clean_japanese(s)]
    changed = [i for i in shown if i < len(zp) and zp[i] != op[i]]
    chars = set()
    for i in changed:
        chars |= {c for c in zp[i] if ord(c) > 0x20 and c not in "\r\n"}
    need = sorted(c for c in chars if ord(c) >= nc or tbl[ord(c)] == 0)
    print("%-18s nc=%d k=%d tr=%s  shown=%d changed=%d chars=%d NEED=%d  %s"
          % (nm, nc, k, tr, len(shown), len(changed), len(chars), len(need), "".join(need[:40])))
