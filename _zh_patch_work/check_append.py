import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

import numpy as np                      # noqa: E402
from PIL import Image                   # noqa: E402

import build_baked as bb                # noqa: E402
from patch_tools import parse_fpac      # noqa: E402

GAME = os.path.dirname(HERE)
REL = "data/story/text/jpn"


def blobs(p):
    raw = open(p, "rb").read()
    i = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in i["entries"]}


def check(name, show_line=True):
    o = blobs(os.path.join(GAME, "_zh_patch_backup", REL, name))
    n = blobs(os.path.join(HERE, "out", "append", name))
    fo = bb.Font(o["font.abc"], o["font.hip"])
    fn = bb.Font(n["font.abc"], n["font.hip"])
    refs = sorted(fo._refs())
    ok = True

    if len(o["font.abc"]) != len(n["font.abc"]):
        print("  !! abc length %d -> %d" % (len(o["font.abc"]), len(n["font.abc"])))
        ok = False
    if fo.he != fn.he or fo.rs != fn.rs or fo.count != fn.count:
        print("  !! layout he/rs/count %s/%s/%s -> %s/%s/%s"
              % (fo.he, fo.rs, fo.count, fn.he, fn.rs, fn.count))
        ok = False
    if o["font.abc"][:fo.he] != n["font.abc"][:fn.he]:
        print("  !! abc header changed")
        ok = False

    # referenced glyph pixels must be identical where they were
    pxbad = 0
    for g in refs:
        r = fo._rect(g)
        if not r:
            continue
        x0, y0, x1, y1 = r
        a = fo.img[y0:y1, x0:x1]
        b = fn.img[y0:min(y1, fn.ah), x0:x1]
        if a.shape != b.shape or not np.array_equal(a, b):
            pxbad += 1
    if pxbad:
        print("  !! %d referenced glyphs changed pixels" % pxbad)
        ok = False

    # quad of referenced glyphs: same, or uniformly rescaled in v
    k = fo.ah / float(fn.ah)
    qbad = 0
    for g in refs:
        a = struct_quad(o["font.abc"], fo.rs + g * 24)
        b = struct_quad(n["font.abc"], fn.rs + g * 24)
        if a is None:
            continue
        if b is None:
            qbad += 1
            continue
        if abs(a[0] - b[0]) > 1e-6 or abs(a[2] - b[2]) > 1e-6 or \
           abs(a[1] * k - b[1]) > 1e-6 or abs(a[3] * k - b[3]) > 1e-6:
            qbad += 1
    if qbad:
        print("  !! %d referenced quads mismatch" % qbad)
        ok = False

    chg = [cp for cp in range(fo.n) if fo.table[cp] != fn.table[cp]]
    stole = [cp for cp in chg if fo.has(chr(cp))]
    if stole:
        print("  !! %d codepoints lost a glyph: %s" % (len(stole), [hex(c) for c in stole[:8]]))
        ok = False
    newg = sorted({int(fn.table[cp]) for cp in chg})
    inv = [g for g in newg if fn.quad(g) is None]
    if inv:
        print("  !! %d new gids have no quad" % len(inv))
        ok = False

    # every glyph the displayed text needs must exist now
    txt = n["string.atf"].decode("utf-16le", "replace").split("\x00")
    otxt = o["string.atf"].decode("utf-16le", "replace").split("\x00")
    from patch_tools import is_clean_japanese
    shown = [kk for kk, s in enumerate(otxt) if len(s) > 1 and is_clean_japanese(s)]
    drawn = set("".join(txt[kk] for kk in shown)) - set("\r\n")
    miss = [c for c in drawn if ord(c) > 0x20 and not fn.has(c)]
    if miss:
        print("  !! %d chars still missing: %s" % (len(miss), "".join(miss[:20])))
        ok = False

    print("  %-18s atlas %dx%d -> %dx%d  slots+%d  need %d  ink %d->%d  %s"
          % (name, fo.aw, fo.ah, fn.aw, fn.ah, len(chg), len(newg),
             int((fo.img > 0).sum()), int((fn.img > 0).sum()), "OK" if ok else "FAIL"))

    if show_line:
        line = next(s for s in txt
                    if len(s) > 6 and all((0x3000 <= ord(c) <= 0x30ff) or (0x4e00 <= ord(c) <= 0x9fff)
                                          or (0xff01 <= ord(c) <= 0xff60) or c in "“”…—"
                                          for c in s)
                    and any(0x4e00 <= ord(c) <= 0x9fff for c in s))
        rows = []
        for ch in line:
            if ch in "\r\n":
                continue
            r = fn._rect(fn.gid(ch))
            rows.append(fn.img[r[1]:r[3], r[0]:r[2]].copy() if r else None)
        W = 56
        sheet = np.zeros((52, len(rows) * W), np.uint8)
        for i, c in enumerate(rows):
            if c is not None:
                sheet[0:c.shape[0], i * W:i * W + c.shape[1]] = c
        Image.fromarray(sheet).resize((sheet.shape[1] * 2, sheet.shape[0] * 2), Image.NEAREST).save(
            os.path.join(HERE, "append_%s.png" % name.replace(".pac", "")))
    return ok


def struct_quad(abc, o):
    import struct
    if o + 16 > len(abc):
        return None
    v = struct.unpack_from("<4f", abc, o)
    if not (0 <= v[0] < v[2] <= 1.02 and 0 <= v[1] < v[3] <= 1.02):
        return None
    return v


if __name__ == "__main__":
    names = sys.argv[1:] or ["text_00_0-02.pac", "text_00_0-03.pac", "text_00_0-04.pac",
                             "text_10_1-01.pac", "text_10_1-02.pac", "text_10_1-04.pac",
                             "text_10_1-08.pac"]
    allok = True
    for nm in names:
        allok &= check(nm)
    print("ALL OK" if allok else "PROBLEMS FOUND")
