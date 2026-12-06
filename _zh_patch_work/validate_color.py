# -*- coding: utf-8 -*-
"""Side-by-side check: retail glyph vs v8 raster, same character."""
import os
import sys
import struct

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

import build_baked as bb          # noqa: E402
import build_v8 as v8             # noqa: E402
import abcfile                    # noqa: E402
from patch_tools import parse_fpac  # noqa: E402

GAME = os.path.dirname(HERE)
REL = "data/story/text/jpn"
NAME = sys.argv[1] if len(sys.argv) > 1 else "text_00_0-02"
CHARS = sys.argv[2:] or ["\u65e5", "\u4e2d", "\u3042", "\u4e00", "A", "0"]


def load(name):
    raw = open(os.path.join(GAME, "_zh_patch_backup", REL, name + ".pac"), "rb").read()
    info = parse_fpac(raw)
    ob = {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}
    return ob


def stats(idx, luts):
    semi_a, semi_i, gray_w, gray_i = luts
    black = int(gray_i[0])
    n = idx.size
    ink = idx != 0
    white = np.isin(idx, gray_i[1:])
    pure_black = idx == black
    return dict(n=n, ink=int(ink.sum()), white=int(white.sum()),
                black=int(pure_black.sum()),
                semi=int((ink & ~white & ~pure_black).sum()))


def to_rgb(idx, pal):
    pal = pal.reshape(-1, 4)[:, [2, 1, 0, 3]].astype(np.float32) / 255.0
    bg = np.array([0.25, 0.28, 0.32], dtype=np.float32)
    a = pal[idx][..., 3:4]
    return (pal[idx][..., :3] * a + bg * (1 - a))


def main():
    ob = load(NAME)
    abc = ob["font.abc"]
    f = bb.Font(abc, ob["font.hip"])
    luts = v8.palette_luts(f.p)
    he, rs, k, nc = abcfile.parse(abc, f.ah)
    table = np.frombuffer(abc[he:he + nc * 2], dtype=np.uint16)
    pal = np.frombuffer(f.p["pal"], dtype=np.uint8)

    print("%s   palette: semi=%d gray=%d" % (NAME, len(luts[0]), len(luts[2])))
    tiles = []
    for ch in CHARS:
        cp = ord(ch)
        g = int(table[cp]) if cp < nc else 0
        if not (0 < g < k):
            print("  %r: not in retail font" % ch)
            continue
        o = rs + k * 24 + g * 32
        x0, x1, y0, y1 = struct.unpack_from("<4i", abc, o)
        sub = f.img[y0:y1, x0:x1]
        st = stats(sub, luts)

        best = None
        for stroke in (1, 2, 3):
            v8.STROKE = stroke
            for size in (34, 36, 38, 40, 42):
                font = v8.make_fonts(size)
                adv = int(round(font.getlength(ch))) + 2
                w, a = v8.render(ch, font, adv)
                idx = v8.colorize(w, a, luts)
                s2 = stats(idx, luts)
                # compare the ink composition, which is what colour means here
                def frac(s):
                    return s["white"] / max(1, s["ink"]), s["black"] / max(1, s["ink"])
                rw, rb = frac(st)
                nw, nb = frac(s2)
                err = abs(rw - nw) + abs(rb - nb) + abs(1 - s2["ink"] / max(1, st["ink"])) * 0.2
                if best is None or err < best[0]:
                    best = (err, size, stroke, adv, idx, s2)
        err, size, stroke, adv, idx, s2 = best
        print("  %r retail %dx%d ink=%d (w %.0f%% b %.0f%%) | v8 size=%d stroke=%d %dx%d ink=%d (w %.0f%% b %.0f%%) err=%.3f"
              % (ch, x1 - x0, y1 - y0, st["ink"],
                 100.0 * st["white"] / max(1, st["ink"]), 100.0 * st["black"] / max(1, st["ink"]),
                 size, stroke, adv, sub.shape[0], s2["ink"],
                 100.0 * s2["white"] / max(1, s2["ink"]), 100.0 * s2["black"] / max(1, s2["ink"]), err))
        tiles.append((ch, to_rgb(sub, pal), to_rgb(idx, pal)))

    if tiles:
        scale = 6
        pad = 6
        rowh = max(max(t[1].shape[0], t[2].shape[0]) for t in tiles) * scale
        colw = max(max(t[1].shape[1], t[2].shape[1]) for t in tiles) * scale
        W = (colw * 2 + pad * 3) * len(tiles)
        canvas = np.full((rowh + pad * 2, W, 3), 0.10, dtype=np.float32)
        xoff = pad
        for ch, a, b in tiles:
            for img in (a, b):
                im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
                im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
                arr = np.asarray(im).astype(np.float32) / 255.0
                canvas[pad:pad + arr.shape[0], xoff:xoff + arr.shape[1]] = arr
                xoff += arr.shape[1] + pad
            xoff += pad
        out = os.path.join(HERE, "v8_compare_%s.png" % NAME)
        Image.fromarray((np.clip(canvas, 0, 1) * 255).astype(np.uint8)).save(out)
        print("wrote", out)


if __name__ == "__main__":
    main()
