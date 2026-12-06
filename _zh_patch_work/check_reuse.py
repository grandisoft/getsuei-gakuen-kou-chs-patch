# -*- coding: utf-8 -*-
"""Verify a reuse build against the pristine pack."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

import numpy as np                                     # noqa: E402
from PIL import Image                                  # noqa: E402

import build_baked as bb                               # noqa: E402
from patch_tools import parse_fpac, is_clean_japanese   # noqa: E402

GAME = os.path.dirname(HERE)
REL = "data/story/text/jpn"
NAMES = ["text_00_0-02", "text_00_0-03", "text_00_0-04", "text_10_1-01",
         "text_10_1-02", "text_10_1-04", "text_10_1-08"]


def blobs(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    return raw, {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}


def check(name, outdir):
    po = os.path.join(GAME, "_zh_patch_backup", REL, name + ".pac")
    pn = os.path.join(outdir, name + ".pac")
    _, o = blobs(po)
    _, n = blobs(pn)
    fo = bb.Font(o["font.abc"], o["font.hip"])
    fn = bb.Font(n["font.abc"], n["font.hip"])
    problems = []

    if n["font.abc"][:fo.he] != o["font.abc"][:fo.he]:
        problems.append("header changed")
    if (fn.rs - fn.he) != (fo.rs - fo.he):
        problems.append("table length changed")

    op = o["string.atf"].decode("utf-16le", "replace").split("\x00")
    zp = n["string.atf"].decode("utf-16le", "replace").split("\x00")
    shown = [k for k, s in enumerate(op) if len(s) > 1 and is_clean_japanese(s)]
    used = set("".join(zp[k] for k in shown)) - set("\r\n")

    # 1) chars that the original atlas already covered must keep rendering
    #    exactly as before (same rect, same pixels)
    reused = 0
    for c in sorted(used):
        cp = ord(c)
        if cp >= fo.n or not fo.has(c):
            continue
        go, gn = fo.gid(c), fn.gid(c)
        if go != gn:
            problems.append("kept char %r moved gid %d->%d" % (c, go, gn))
            continue
        ro, rn = fo._rect(go), fn._rect(gn)
        if ro != rn:
            problems.append("kept char %r rect %s->%s" % (c, ro, rn))
            continue
        if ro and not np.array_equal(fo.img[ro[1]:ro[3], ro[0]:ro[2]],
                                     fn.img[rn[1]:rn[3], rn[0]:rn[2]]):
            problems.append("kept char %r pixels differ" % c)
        reused += 1

    # 2) every displayed char must resolve to a non-empty glyph
    missing = []
    blank = []
    for c in sorted(used):
        if ord(c) <= 0x20 or c == "\u3000":
            continue
        g = fn.gid(c)
        r = fn._rect(g)
        if r is None:
            missing.append(c)
            continue
        sub = fn.img[r[1]:r[3], r[0]:r[2]]
        if sub.size == 0 or sub.max() == 0:
            blank.append(c)

    # 3) baked glyphs: gid must be < count (engine-accepted zone) when possible
    baked = [c for c in sorted(used) if ord(c) > 0x20 and not fo.has(c)]
    high = [c for c in baked if fn.gid(c) >= fo.count]

    print("%-15s abc %d->%d count %d->%d  kept=%d baked=%d(in-range %d, appended %d)"
          % (name, len(o["font.abc"]), len(n["font.abc"]), fo.count, fn.count,
             reused, len(baked), len(baked) - len(high), len(high)))
    if missing:
        print("   MISSING gid: %d %s" % (len(missing), "".join(missing)[:60]))
    if blank:
        print("   BLANK pixels: %d %s" % (len(blank), "".join(blank)[:60]))
    if high:
        print("   appended gids: %d %s" % (len(high), "".join(high)[:40]))
    if problems:
        print("   PROBLEMS %d: %s" % (len(problems), problems[:6]))
    return not problems and not missing and not blank


def sheet(name, outdir, text):
    _, o = blobs(os.path.join(GAME, "_zh_patch_backup", REL, name + ".pac"))
    _, n = blobs(os.path.join(outdir, name + ".pac"))
    f = bb.Font(n["font.abc"], n["font.hip"])
    rows = []
    for ch in text:
        g = f.gid(ch)
        r = f._rect(g)
        rows.append(f.img[r[1]:r[3], r[0]:r[2]].copy() if r else None)
    W = 56
    s = np.zeros((52, max(1, len(rows)) * W), np.uint8)
    for i, c in enumerate(rows):
        if c is not None:
            s[0:c.shape[0], i * W:i * W + c.shape[1]] = c
    out = os.path.join(HERE, "reuse_%s.png" % name)
    Image.fromarray(s).resize((s.shape[1] * 2, s.shape[0] * 2), Image.NEAREST).save(out)
    return out


if __name__ == "__main__":
    outdir = os.path.join(HERE, "out", "reuse")
    ok = True
    for nm in NAMES:
        if not os.path.exists(os.path.join(outdir, nm + ".pac")):
            continue
        ok = check(nm, outdir) and ok
    print("ALL OK" if ok else "HAS ISSUES")
    if len(sys.argv) > 1:
        print(sheet(sys.argv[1], outdir, sys.argv[2]))
