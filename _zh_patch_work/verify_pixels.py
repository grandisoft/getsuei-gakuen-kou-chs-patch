# -*- coding: utf-8 -*-
"""Pixel-level verification: does every displayed character actually show
the glyph it is supposed to show?

For each character of the translated text we compare the atlas crop that the
built font resolves to against a reference render from the TTF.  A real
mismatch (kana where Chinese is expected) and a blank both fall out here,
unlike check_reuse.py which only inspects gids and bookkeeping.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

import numpy as np                                     # noqa: E402
from PIL import Image, ImageDraw, ImageFont            # noqa: E402

import build_baked as bb                               # noqa: E402
from patch_tools import parse_fpac                     # noqa: E402

GAME = os.path.dirname(HERE)
REL = "data/story/text/jpn"
TTF = bb.TTF
PAD = 3


def blobs(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}


def norm(a, size=(32, 32)):
    if a.size == 0:
        return np.zeros(size, np.float32)
    im = Image.fromarray(a.astype(np.uint8)).resize((size[1], size[0]), Image.BILINEAR)
    v = np.array(im, np.float32)
    if v.max() <= 0:
        return np.zeros(size, np.float32)
    return v / v.max()


def score(a, b):
    a, b = norm(a), norm(b)
    num = float((a * b).sum())
    den = float(np.sqrt((a * a).sum() * (b * b).sum())) or 1.0
    return num / den


def main(name, outdir):
    o = blobs(os.path.join(GAME, "_zh_patch_backup", REL, name + ".pac"))
    n = blobs(os.path.join(outdir, name + ".pac"))
    fn = bb.Font(n["font.abc"], n["font.hip"])
    fo = bb.Font(o["font.abc"], o["font.hip"])
    op = o["string.atf"].decode("utf-16le", "replace").split("\x00")
    zp = n["string.atf"].decode("utf-16le", "replace").split("\x00")

    trans = [k for k in range(len(op)) if len(op[k]) > 1 and op[k] != zp[k]]
    cj = set("".join(zp[k] for k in trans if any("\u4e00" <= c <= "\u9fff" for c in zp[k])))
    print("%s: slots=%d translated=%d chars=%d" % (name, len(op), len(trans), len(cj)))

    cache = {}
    for size in (40, 38, 36, 34, 32, 30, 28, 26, 24, 22, 20):
        cache[size] = ImageFont.truetype(TTF, size)

    bad, blank, okc = [], [], 0
    for c in sorted(cj):
        if c in "\r\n":
            continue
        g = fn.gid(c)
        r = fn._rect(g)
        if r is None:
            bad.append((c, "no-rect", g))
            continue
        crop = fn.img[r[1]:r[3], r[0]:r[2]]
        if crop.size == 0 or crop.max() == 0:
            blank.append(c)
            continue
        best = 0.0
        for size, fnt in cache.items():
            adv = max(4, int(round(fnt.getlength(c))) + 2)
            cell = Image.new("L", (adv, size + 8), 0)
            d = ImageDraw.Draw(cell)
            d.text((adv // 2, (size + 8) // 2), c, font=fnt, fill=255, anchor="mm",
                   stroke_width=bb.STROKE, stroke_fill=255)
            best = max(best, score(crop, np.array(cell)))
        if best < 0.55:
            bad.append((c, round(best, 2), g))
        else:
            okc += 1

    print("   ok=%d blank=%d mismatch=%d" % (okc, len(blank), len(bad)))
    if blank:
        print("   BLANK: %s" % "".join(blank)[:80])
    if bad:
        print("   MISMATCH: %s" % "".join(str(b[0]) for b in bad)[:80])
        for b in bad[:10]:
            print("      %r %s" % (b[0], b[1:]))
    return not bad and not blank


if __name__ == "__main__":
    outdir = os.environ.get("OUTDIR") or os.path.join(HERE, "out", "reuse")
    names = sys.argv[1:] or ["text_00_0-02"]
    print("ALL OK" if all([main(n, outdir) for n in names]) else "HAS ISSUES")
