# -*- coding: utf-8 -*-
"""Locate the record area of a glyph abc file whose header layout may differ
from the scene-pack variant (different metrics, different table length)."""
import struct
import sys

PATH = sys.argv[1] if len(sys.argv) > 1 else \
    r"G:/SteamLibrary/steamapps/common/Getsui Gakuen -kou-/data/text/jpn/jpn_glyph.abc"
PATH = PATH.replace("Getsui", "Getsuei")

REC = 24
abc = open(PATH, "rb").read()
print("len", len(abc), hex(len(abc)))
print("head48", abc[:48].hex())
for i in range(0, 40, 4):
    print("  @%02d f32=%-16g u32=%d" % (i, struct.unpack_from("<f", abc, i)[0],
                                         struct.unpack_from("<I", abc, i)[0]))


def f32(o):
    return struct.unpack_from("<f", abc, o)[0]


def ok(o, tol=1.05):
    if o + 16 > len(abc):
        return False
    x0, y0, x1, y1 = (f32(o + k) for k in (0, 4, 8, 12))
    if not all(-0.01 <= v <= tol for v in (x0, y0, x1, y1)):
        return False
    return x0 < x1 and y0 < y1


best = (0, 0)
for o in range(16, len(abc) - REC, 2):
    if not ok(o):
        continue
    g = 0
    p = o
    while ok(p):
        g += 1
        p += REC
    if g > best[0]:
        best = (g, o)
    if g > 200:
        break
print("longest run:", best, " -> rs=%d count_full=%d" % (best[1], best[0]))
rs = best[1]
for o in (rs - 48, rs - 24, rs, rs + 24, rs + 48):
    if o >= 0 and o + 24 <= len(abc):
        print("  @%d quad=%s tail=%s" % (o, [round(f32(o + k), 5) for k in (0, 4, 8, 12)],
                                         struct.unpack_from("<4h", abc, o + 16)))
print("count=(len-rs)/24 =", (len(abc) - rs) / REC)
for he in range(0, 64, 2):
    n = (rs - he) // 2
    if (rs - he) % 2 == 0 and 60000 <= n <= 70000:
        print("  candidate he=%d -> n=%d" % (he, n))
