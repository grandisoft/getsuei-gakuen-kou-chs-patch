# -*- coding: utf-8 -*-
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_baked as bb
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}

for nm in ("text_00_0-02", "text_10_1-01"):
    o = blobs(os.path.join(GAME, "_zh_patch_backup", REL, nm + ".pac"))
    f = bb.Font(o["font.abc"], o["font.hip"]); abc = o["font.abc"]
    A = 457 * 24 if nm == "text_00_0-02" else None
    # find end of valid float records
    g = 0
    while f.quad(g) is not None and g < f.count: g += 1
    last = g - 1
    A = (last + 1) * 24
    print("== %s  last valid float record gid=%d  A=%d  len=%d" % (nm, last, A, len(abc)))
    match = 0; bad = []
    for i in range(0, last + 1):
        off = f.rs + A + i * 8
        if off + 8 > len(abc): break
        x0, x1, y0, y1 = struct.unpack_from("<4h", abc, off)
        r = f._rect(i)
        if r and (x0, y0, x1, y1) == tuple(r): match += 1
        elif len(bad) < 5: bad.append((i, (x0, x1, y0, y1), r))
    print("   int16 rect table at A matches %d/%d  first bad %s" % (match, last + 1, bad[:3]))
    # how far does the table go
    print("   entries available: %d" % ((len(abc) - f.rs - A) // 8))
    for i in (0, 1, 2, 456, 457, 460, 500, 600, 800, 1000):
        off = f.rs + A + i * 8
        if off + 8 <= len(abc):
            print("     entry %4d = %s" % (i, struct.unpack_from("<4h", abc, off)))
