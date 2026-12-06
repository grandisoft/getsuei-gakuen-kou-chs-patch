# -*- coding: utf-8 -*-
"""Diagnose why some Chinese characters never get baked.

Two suspects:
  A) the "shown slot" filter (is_clean_japanese on the ORIGINAL line) throws
     away whole lines, so their Chinese characters are never counted;
  B) the original codepoint table already maps some Chinese codepoints to a
     bogus gid (identity / garbage), so Font.has() says "already covered" and
     the char is skipped, but the glyph it points at is a kana or nothing.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

import numpy as np
import build_baked as bb                                  # noqa: E402
from patch_tools import parse_fpac, is_clean_japanese      # noqa: E402

GAME = os.path.dirname(HERE)
REL = "data/story/text/jpn"
NAMES = ["text_00_0-02", "text_10_1-01"]


def blobs(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}


for name in NAMES:
    o = blobs(os.path.join(GAME, "_zh_patch_backup", REL, name + ".pac"))
    z = blobs(os.path.join(HERE, "out", "zh_installed", name + ".pac"))
    f = bb.Font(o["font.abc"], o["font.hip"])
    op = o["string.atf"].decode("utf-16le", "replace").split("\x00")
    zp = z["string.atf"].decode("utf-16le", "replace").split("\x00")
    nonempty = [k for k, s in enumerate(op) if len(s) > 1]
    shown = [k for k in nonempty if is_clean_japanese(op[k])]
    print("=" * 70)
    print("%s  slots=%d nonempty=%d clean_jp=%d (%.0f%%)"
          % (name, len(op), len(nonempty), len(shown), 100.0 * len(shown) / max(1, len(nonempty))))
    rej = [k for k in nonempty if k not in set(shown)]
    for k in rej[:6]:
        print("   REJ %r -> %r" % (op[k][:40], zp[k][:40]))

    used_all = set("".join(zp[k] for k in nonempty)) - set("\r\n")
    used_clean = set("".join(zp[k] for k in shown)) - set("\r\n")
    only = sorted(c for c in used_all - used_clean if ord(c) > 0x20)
    print("   chars: all=%d clean-only=%d  MISSED=%d %s"
          % (len(used_all), len(used_clean), len(only), "".join(only)[:60]))

    # what does the pristine font claim about those characters?
    ident = 0
    zero = 0
    sane = 0
    bad = []
    for c in only:
        cp = ord(c)
        g = int(f.table[cp]) if cp < f.n else 0
        if g == 0:
            zero += 1
        elif g == cp:
            ident += 1
        elif f.has(c):
            sane += 1
            if len(bad) < 12:
                bad.append((c, g))
    print("   of missed: zero=%d identity=%d plausible=%d %s" % (zero, ident, sane, bad))

    # global sanity of the table: how many entries equal their index?
    idx = np.arange(f.n)
    eq = int((f.table == idx).sum())
    print("   whole table: n=%d entries==index: %d (%.1f%%)"
          % (f.n, eq, 100.0 * eq / f.n))
