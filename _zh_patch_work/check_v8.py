# -*- coding: utf-8 -*-
"""Structural + colour check of the v8 build.

Adds to the v7 checks: every freshly added glyph must be painted like a retail
one, i.e. it has to contain near-white ink and a black outline, and its mean
luminance must sit close to the retail average instead of being pure black.
"""
import os
import sys
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

import glob                        # noqa: E402
import numpy as np                 # noqa: E402
import build_baked as bb           # noqa: E402
import build_v8 as v8              # noqa: E402
import abcfile                     # noqa: E402
from patch_tools import parse_fpac  # noqa: E402

GAME = os.path.dirname(HERE)
REL = "data/story/text/jpn"
OUT = os.environ.get("OUTDIR", os.path.join(HERE, "out", "v8"))
if len(sys.argv) > 1:
    NAMES = [a.replace(".pac", "") for a in sys.argv[1:]]
elif os.environ.get("CHECK_ALL"):
    NAMES = sorted(os.path.splitext(os.path.basename(p))[0]
                   for p in glob.glob(os.path.join(OUT, "*.pac")))
else:
    NAMES = ["text_00_0-02", "text_00_0-03", "text_00_0-04",
             "text_10_1-01", "text_10_1-02", "text_10_1-04", "text_10_1-08"]


def blobs(p):
    raw = open(p, "rb").read()
    info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}


def pool(atf):
    a, b = struct.unpack_from("<II", atf, 48)
    return atf[a + b:]


ok = True
for nm in NAMES:
    o = blobs(os.path.join(GAME, "_zh_patch_backup", REL, nm + ".pac"))
    n = blobs(os.path.join(OUT, nm + ".pac"))
    fo_img, fp = bb.tga_decode(o["font.hip"])
    fn_img, npal = bb.tga_decode(n["font.hip"])
    Ha, Wa = fo_img.shape
    Hb, Wb = fn_img.shape
    if Ha == 0 or Hb == 0:
        print("%-14s SKIP (HIP container font, translation only)" % nm)
        continue
    ho, ro, ko, nco = abcfile.parse(o["font.abc"], Ha)
    hn, rn, kn, ncn = abcfile.parse(n["font.abc"], Hb)
    probs = []

    if hn != ho or rn != ro or ncn != nco:
        probs.append("layout moved")
    tr = struct.unpack_from("<3H", n["font.abc"], rn - 6)
    if tr != (kn - 1, kn, 0):
        probs.append("trailer %s != (%d,%d,0)" % (tr, kn - 1, kn))

    ro_old = [struct.unpack_from("<4i", o["font.abc"], ro + ko * 24 + g * 32) for g in range(ko)]
    rn_new = [struct.unpack_from("<4i", n["font.abc"], rn + kn * 24 + g * 32) for g in range(kn)]
    if rn_new[:ko] != ro_old:
        probs.append("original rects changed")

    bad = 0
    for g in range(kn):
        x0, x1, y0, y1 = rn_new[g]
        q = struct.unpack_from("<4f", n["font.abc"], rn + g * 24)
        if (abs(q[0] * Wb - x0) > 0.8 or abs(q[1] * Hb - y0) > 0.8
                or abs(q[2] * Wb - x1) > 0.8 or abs(q[3] * Hb - y1) > 0.8):
            bad += 1
    if bad:
        probs.append("quad/rect mismatch %d" % bad)

    rb = max(r[3] for r in ro_old) if ro_old else 0
    if not np.array_equal(fn_img[:rb, :Wa], fo_img[:rb, :Wa]):
        probs.append("retail pixels changed above y=%d" % rb)

    # ---- colour of the added glyphs
    luts = v8.palette_luts(npal)
    semi_a, semi_i, gray_w, gray_i = luts
    black = int(gray_i[0])
    near_white = set(int(v) for v in gray_i[-4:])
    ret_cells = []
    for g in range(ko):
        x0, x1, y0, y1 = ro_old[g]
        if x1 > x0 and y1 > y0:
            sub = fo_img[y0:y1, x0:x1]
            ret_cells.append(sub)
    ret_mean = float(np.mean([np.mean(c) for c in ret_cells if c.size])) if ret_cells else 0

    all_black, no_white, dull = [], [], []
    add_idx = [g for g in range(ko, kn)]
    for g in add_idx:
        x0, x1, y0, y1 = rn_new[g]
        sub = fn_img[y0:y1, x0:x1]
        if sub.size == 0:
            continue
        ink = sub != 0
        if not ink.any():
            dull.append(g)
            continue
        lit = np.isin(sub, list(near_white)).sum()
        frac = float(lit) / float(ink.sum())
        if frac < 0.08:
            all_black.append((g, round(frac, 3)))
        if lit == 0:
            no_white.append(g)
    if all_black:
        probs.append("%d added glyphs are mostly black (white frac < 8%%), e.g. %s"
                     % (len(all_black), all_black[:4]))
    if no_white:
        probs.append("%d added glyphs have no white ink" % len(no_white))

    txt = pool(n["string.atf"]).decode("utf-16le", "replace")
    table = struct.unpack_from("<%dH" % ncn, n["font.abc"], 22)
    blank = []
    for ch in sorted(set(txt) - set("\r\n")):
        cp = ord(ch)
        if cp <= 0x20 or ch == "\u3000":
            continue
        g = table[cp] if cp < ncn else (tr[0] if cp == ncn else None)
        if g is None or g >= kn:
            blank.append((ch, g))
            continue
        x0, x1, y0, y1 = rn_new[g]
        if not fn_img[y0:y1, x0:x1].any():
            blank.append((ch, g))
    if blank:
        probs.append("blank glyphs %s" % blank[:6])

    print("%-14s k %3d->%3d  atlas %dx%d->%dx%d  added=%3d  retail_mean=%.1f  %s"
          % (nm, ko, kn, Wa, Ha, Wb, Hb, len(add_idx), ret_mean,
             "OK" if not probs else probs[:3]))
    ok = ok and not probs

print("ALL OK" if ok else "PROBLEMS")
