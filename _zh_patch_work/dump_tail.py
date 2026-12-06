# -*- coding: utf-8 -*-
"""Compare glyph records between the pristine pac and the patched one."""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_baked as bb
from patch_tools import parse_fpac

GAME = os.path.dirname(HERE)
REL = "data/story/text/jpn"


def load(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    blobs = {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}
    f = bb.Font(blobs["font.abc"], blobs["font.hip"])
    return f, blobs


def dump(tag, f):
    print("=== %s  he=%d rs=%d count=%d n=%d atlas=%dx%d trailer=%d"
          % (tag, f.he, f.rs, f.count, f.n, f.aw, f.ah, len(f.trailer)))
    print("    header:", f.abc[:f.he].hex())
    tails = {}
    bad = 0
    for g in range(f.count):
        q = f.quad(g)
        t = f.abc[f.rs + g * REC + 16:f.rs + g * REC + 24]
        key = struct.unpack("<4h", t)
        tails[key] = tails.get(key, 0) + 1
        if q is None:
            bad += 1
    print("    invalid quads:", bad, " unique tails:", len(tails))
    for k, v in sorted(tails.items(), key=lambda kv: -kv[1])[:8]:
        print("      tail %-24s x%d" % (str(k), v))
    return tails


REC = bb.REC
for name in sys.argv[1:]:
    print("#", name)
    ori = os.path.join(GAME, "_zh_patch_backup", REL, name)
    pat = os.path.join(GAME, REL, name)
    fo, _ = load(ori)
    dump("orig", fo)
    if os.path.exists(pat):
        fp, _ = load(pat)
        dump("patched", fp)
    print()
