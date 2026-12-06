# -*- coding: utf-8 -*-
"""Structural + pixel check for the v6 (56-byte stride) build."""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

import numpy as np                                     # noqa: E402

import build_baked as bb                               # noqa: E402
from patch_tools import parse_fpac, is_clean_japanese  # noqa: E402

GAME = os.path.dirname(HERE)
REL = "data/story/text/jpn"
NAMES = ["text_00_0-02", "text_00_0-03", "text_00_0-04",
         "text_10_1-01", "text_10_1-02", "text_10_1-04", "text_10_1-08"]
OUT = os.environ.get("OUTDIR", os.path.join(HERE, "out", "v6"))


def blobs_of(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    return raw, info, {e["name"]: raw[e["offset"]:e["offset"] + e["size"]]
                       for e in info["entries"]}


def tables(abc, rs, k):
    quads = [struct.unpack_from("<4f4h", abc, rs + g * 24) for g in range(k)]
    rects = [struct.unpack_from("<4i", abc, rs + k * 24 + g * 32) for g in range(k)]
    return quads, rects


ok = True
for nm in NAMES:
    _, _, ob = blobs_of(os.path.join(GAME, "_zh_patch_backup", REL, nm + ".pac"))
    _, _, nb = blobs_of(os.path.join(OUT, nm + ".pac"))
    fo = bb.Font(ob["font.abc"], ob["font.hip"])
    oa, na = ob["font.abc"], nb["font.abc"]
    he, rs = fo.he, fo.rs
    n_cp = (rs - he) // 2
    ko = (len(oa) - rs) // 56
    if (len(na) - rs) % 56:
        print("%-14s BAD stride" % nm); ok = False; continue
    kn = (len(na) - rs) // 56

    probs = []
    fn_img, fp = bb.tga_decode(nb["font.hip"])
    nh, nw = fn_img.shape
    if (len(na) - rs) < 0 or na[:he] != oa[:he]:
        probs.append("header changed")
    if na[he:rs].__len__() != oa[he:rs].__len__():
        probs.append("table length changed")

    to = np.frombuffer(oa[he:rs], "<u2")
    tn = np.frombuffer(na[he:rs], "<u2")
    changed = set(np.nonzero(to != tn)[0].tolist())
    qo, ro = tables(oa, rs, ko)
    qn, rn = tables(na, rs, kn)

    bad = [g for g in range(ko)
           if rn[g] != ro[g]]
    if bad:
        probs.append("int rect %d changed" % bad[0])
    bad = [g for g in range(ko)
           if not np.allclose((qn[g][0] * nw, qn[g][2] * nw, qn[g][1] * nh, qn[g][3] * nh),
                              np.array(rn[g], float), atol=0.6)]
    if bad:
        probs.append("float/int disagree at %d %s vs %s" % (bad[0], qn[bad[0]][:4], rn[bad[0]]))
    if qn and any(qn[g][4:] != qo[g][4:] for g in range(ko)):
        probs.append("advance tail changed")

    # every original glyph keeps its pixels
    chg = 0
    for g in range(ko):
        x0, x1, y0, y1 = ro[g]
        if not np.array_equal(fn_img[y0:y1, x0:x1], fo.img[y0:y1, x0:x1]):
            chg += 1
    if chg:
        probs.append("%d original glyphs overwritten" % chg)

    zp = nb["string.atf"].decode("utf-16le", "replace").split("\x00")
    op = ob["string.atf"].decode("utf-16le", "replace").split("\x00")
    shown = [i for i, s in enumerate(op) if len(s) > 1 and is_clean_japanese(s)]
    used = set("".join(zp[i] for i in shown)) - set("\r\n")

    # which codepoints we were allowed to retarget
    allowed = set()
    for c in used:
        if ord(c) > 0x20 and c != "\u3000" and not fo.has(c):
            allowed.add(ord(c))
    stray = changed - allowed
    if stray:
        probs.append("retargeted %d unrelated codepoints" % len(stray))

    def has(c):
        cp = ord(c)
        if cp >= n_cp:
            return False
        g = int(tn[cp])
        return 0 < g < kn

    miss = [c for c in used if ord(c) > 0x20 and c != "\u3000" and not has(c)]
    blank = []
    for c in used:
        if ord(c) <= 0x20 or c == "\u3000":
            continue
        if not has(c):
            continue
        g = int(tn[ord(c)])
        x0, x1, y0, y1 = rn[g]
        if not (0 <= x0 < x1 <= nw and 0 <= y0 < y1 <= nh):
            blank.append(c + "(range)")
        elif not (fn_img[y0:y1, x0:x1] > 0).any():
            blank.append(c)
    if miss:
        probs.append("missing %d: %s" % (len(miss), "".join(miss[:12])))
    if blank:
        probs.append("blank %d: %s" % (len(blank), "".join(blank[:12])))

    print("%-14s k %d->%d  atlas %dx%d->%dx%d  chars=%d  %s"
          % (nm, ko, kn, fo.aw, fo.ah, nw, nh, len(used),
             "OK" if not probs else probs[:3]))
    ok = ok and not probs
print("ALL OK" if ok else "PROBLEMS")
