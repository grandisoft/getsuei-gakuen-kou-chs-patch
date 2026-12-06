# -*- coding: utf-8 -*-
"""Full structural + pixel check of the v7 build."""
import os, sys, struct, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import numpy as np
import build_baked as bb
import abcfile
from patch_tools import parse_fpac

GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"
NAMES = ["text_00_0-02","text_00_0-03","text_00_0-04","text_10_1-01","text_10_1-02","text_10_1-04","text_10_1-08"]
OUT = os.environ.get("OUTDIR", os.path.join(HERE, "out", "v7"))

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}

def pool(atf):
    a, b = struct.unpack_from("<II", atf, 48)
    return atf[a + b:]

ok = True
for nm in NAMES:
    o = blobs(os.path.join(GAME, "_zh_patch_backup", REL, nm + ".pac"))
    n = blobs(os.path.join(OUT, nm + ".pac"))
    fo_img, fp = bb.tga_decode(o["font.hip"])
    fn_img, np_ = bb.tga_decode(n["font.hip"])
    Ha, Wa = fo_img.shape; Hb, Wb = fn_img.shape
    ho, ro, ko, nco = abcfile.parse(o["font.abc"], Ha)
    hn, rn, kn, ncn = abcfile.parse(n["font.abc"], Hb)
    probs = []
    if hn != ho or rn != ro or ncn != nco: probs.append("layout moved")
    tr = struct.unpack_from("<3H", n["font.abc"], rn - 6)
    if tr != (kn - 1, kn, 0): probs.append("trailer %s != (%d,%d,0)" % (tr, kn-1, kn))
    # original rects identical
    ro_old = [struct.unpack_from("<4i", o["font.abc"], ro + ko*24 + g*32) for g in range(ko)]
    rn_new = [struct.unpack_from("<4i", n["font.abc"], rn + kn*24 + g*32) for g in range(kn)]
    if rn_new[:ko] != ro_old: probs.append("original rects changed")
    # quads consistent with rects for every gid
    bad = 0
    for g in range(kn):
        x0, x1, y0, y1 = rn_new[g]
        q = struct.unpack_from("<4f", n["font.abc"], rn + g*24)
        if (abs(q[0]*Wb-x0) > 0.8 or abs(q[1]*Hb-y0) > 0.8
                or abs(q[2]*Wb-x1) > 0.8 or abs(q[3]*Hb-y1) > 0.8): bad += 1
    if bad: probs.append("quad/rect mismatch %d" % bad)
    # everything the retail glyphs cover must be untouched
    rb = max(r[3] for r in ro_old) if ro_old else 0
    if not np.array_equal(fn_img[:rb, :Wa], fo_img[:rb, :Wa]):
        probs.append("retail pixels changed above y=%d" % rb)
    # every displayed character resolves to a glyph with ink
    txt = pool(n["string.atf"]).decode("utf-16le", "replace")
    table = struct.unpack_from("<%dH" % ncn, n["font.abc"], 22)
    blank = []
    for ch in sorted(set(txt) - set("\r\n")):
        cp = ord(ch)
        if cp <= 0x20 or ch == "\u3000": continue
        g = table[cp] if cp < ncn else (tr[0] if cp == ncn else None)
        if g is None or g >= kn:
            blank.append((ch, g)); continue
        x0, x1, y0, y1 = rn_new[g]
        if not fn_img[y0:y1, x0:x1].any():
            blank.append((ch, g))
    if blank: probs.append("blank glyphs %s" % blank[:6])
    print("%-14s k %3d->%3d  atlas %dx%d->%dx%d  chars=%3d  missing=%2d  %s"
          % (nm, ko, kn, Wa, Ha, Wb, Hb, len(set(txt) - set("\r\n")), len(blank),
             "OK" if not probs else probs[:3]))
    ok = ok and not probs
print("ALL OK" if ok else "PROBLEMS")
