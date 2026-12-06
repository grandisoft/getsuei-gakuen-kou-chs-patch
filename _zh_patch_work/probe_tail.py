# -*- coding: utf-8 -*-
import os, sys, struct, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_baked as bb
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}

nm = "text_00_0-02"
o = blobs(os.path.join(GAME, "_zh_patch_backup", REL, nm + ".pac"))
f = bb.Font(o["font.abc"], o["font.hip"])
abc = o["font.abc"]
print("abc len=%d rs=%d count=%d" % (len(abc), f.rs, f.count))
print("\n-- records 452..466 as 6 int16 / 4 floats / 2 int32")
for g in range(452, 467):
    off = f.rs + g * RECG if False else f.rs + g * 24
    b = abc[off:off + 24]
    i16 = struct.unpack("<12h", b)
    f32 = struct.unpack("<6f", b)
    i32 = struct.unpack("<6i", b)
    print("gid %4d i16=%s" % (g, i16))
    print("         f32=%s" % (str([round(v, 4) for v in f32]),))
    print("         i32=%s" % (i32,))
print("\n-- block statistics (gid 457..count-1)")
blk = [struct.unpack("<12h", abc[f.rs + g * 24:f.rs + g * 24 + 24]) for g in range(457, f.count)]
print("units:", len(blk))
cols = list(zip(*blk))
for i in range(12):
    c = collections.Counter(cols[i])
    print("  f%-2d distinct=%3d  min=%6d max=%6d  top=%s" % (i, len(c), min(cols[i]), max(cols[i]), c.most_common(3)))
