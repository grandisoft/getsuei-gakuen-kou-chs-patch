# -*- coding: utf-8 -*-
"""For every character actually present in string.atf, check whether its glyph
record really points at a non-empty atlas cell.  Run on both the pristine and
the patched pac so the two can be compared."""
import os
import sys
import collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_baked as bb
import numpy as np
from patch_tools import parse_fpac

GAME = os.path.dirname(HERE)
REL = "data/story/text/jpn"


def load(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    blobs = {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}
    f = bb.Font(blobs["font.abc"], blobs["font.hip"])
    return f, blobs


def report(tag, f, atf):
    txt = atf.decode("utf-16le", "replace")
    chars = collections.Counter(c for c in txt if ord(c) > 0x20)
    tot = sum(chars.values())
    ok = 0
    miss = collections.Counter()
    empty_cells = collections.Counter()
    for c, k in chars.items():
        g = f.gid(c)
        if g <= 0 or g >= f.count:
            miss[c] += k
            continue
        r = f._rect(g)
        if r is None:
            miss[c] += k
            continue
        x0, y0, x1, y1 = r
        cell = f.img[y0:y1, x0:x1]
        if cell.size == 0 or cell.max() == 0:
            empty_cells[c] += k
            continue
        ok += k
    print("%-8s chars=%d tokens=%d  ok=%d (%.1f%%)  no-quad=%d  blank-cell=%d"
          % (tag, len(chars), tot, ok, 100.0 * ok / max(tot, 1),
             sum(miss.values()), sum(empty_cells.values())))
    if miss:
        print("    missing glyphs sample:", "".join(sorted(miss)[:40]).encode("unicode_escape").decode())
    if empty_cells:
        print("    blank cells sample:", "".join(sorted(empty_cells)[:40]).encode("unicode_escape").decode())
    return ok, miss, empty_cells


for name in sys.argv[1:]:
    print("#", name)
    ori = os.path.join(GAME, "_zh_patch_backup", REL, name)
    pat = os.path.join(GAME, REL, name)
    fo, bo = load(ori)
    report("orig", fo, bo["string.atf"])
    if os.path.exists(pat):
        fp, bp = load(pat)
        report("patched", fp, bp["string.atf"])
    print()
