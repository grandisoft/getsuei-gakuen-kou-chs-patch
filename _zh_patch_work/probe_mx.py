# -*- coding: utf-8 -*-
"""What are the codepoints whose gid == k, and what does the last record look like?"""
import os, sys, struct, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import abcfile
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"
D = os.path.join(GAME, "_zh_patch_backup", REL)

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}

for fn in ("text_00_0-02.pac", "text_10_1-01.pac", "text_00_0-01.pac"):
    b = blobs(os.path.join(D, fn))
    ah = struct.unpack_from("<H", b["font.hip"], 14)[0]
    s = abcfile.split(b["font.abc"], ah)
    k, n, he = s["k"], s["n"], s["he"]
    table = struct.unpack_from("<%dH" % n, b["font.abc"], he)
    mx = max(table)
    cps = [i for i, v in enumerate(table) if v == mx]
    print("== %-14s k=%d max(table)=%d  cps=%d %s" % (fn, k, mx, len(cps), [(hex(c), chr(c) if 32 <= c < 0x3000 else '') for c in cps[:8]]))
    print("   last quad  :", [round(v, 6) for v in struct.unpack_from("<4f", b["font.abc"], s["rs"] + (k - 1) * 24)],
          struct.unpack_from("<4h", b["font.abc"], s["rs"] + (k - 1) * 24 + 16))
    print("   last rect  :", abcfile.rect(s["rects"], k - 1))
    print("   first rect :", abcfile.rect(s["rects"], 0), " first quad:", [round(v,6) for v in struct.unpack_from("<4f", b["font.abc"], s["rs"])])
    print("   gid 0 refs :", sum(1 for v in table if v == 0), " gid1 refs:", sum(1 for v in table if v == 1))
