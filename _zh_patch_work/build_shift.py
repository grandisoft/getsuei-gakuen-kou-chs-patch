# -*- coding: utf-8 -*-
"""Version 5: extend the glyph array itself, and move the trailing block.

What the abc really looks like
------------------------------
    header (22 B) | codepoint table (2 B * n) | glyph records | trailing block

Only the *first* `maxref+1` records are glyphs: they all have a quad that is
exactly 49 px tall.  The bytes after them decode as 24-byte units whose four
floats are zero and whose tail is a pair of int16 (e.g. ``(1, 0, 50, 0)``), so
they are a different structure, not glyph slots.  That is why v4 -- which
dropped glyphs into those units -- lost most of the dialog: it destroyed data
the engine needs, while the glyph count still refused to grow.

So this build does the only thing left to try: it inserts the new glyph
records *between* the real glyph array and that trailing block, letting the
block slide down.  The geometry of the new records is copied from the original
ones exactly (pitch 50 px, quad height 49 px, 1 px top gap, tail = adv), so a
loader that walks records until the first invalid one keeps walking.
"""
import os
import sys
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

import numpy as np                                     # noqa: E402
from PIL import Image, ImageDraw, ImageFont            # noqa: E402

import build_baked as bb                               # noqa: E402
from patch_tools import parse_fpac, is_clean_japanese   # noqa: E402

GAME = os.path.dirname(HERE)
REL = "data/story/text/jpn"
REC = bb.REC
TTF = bb.TTF

MAX_W = 1024
MAX_H = 2048
PITCH = 50          # row pitch of the retail atlas
INK_H = 49          # every retail glyph quad is exactly 49 px tall
TOP_PAD = 1         # ... and starts 1 px below the row line
PAD = 1


def _blobs(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    return raw, {e["name"]: raw[e["offset"]:e["offset"] + e["size"]]
                 for e in info["entries"]}, [e["name"] for e in info["entries"]]


def _make_cells(need, size):
    font = ImageFont.truetype(TTF, size)
    cells = []
    for ch in need:
        adv = int(round(font.getlength(ch))) + 2
        cell = Image.new("L", (adv, INK_H), 0)
        d = ImageDraw.Draw(cell)
        d.text((adv // 2, INK_H // 2), ch, font=font, fill=255, anchor="mm",
               stroke_width=bb.STROKE, stroke_fill=255)
        cells.append((ch, np.array(cell), adv))
    return cells


def _rows_needed(cells, width):
    x, n = 0, 1
    for _, _, adv in cells:
        if x + adv > width:
            x, n = 0, n + 1
        x += adv + PAD
    return n


def build(name, atf_source, out_path, verbose=True):
    raw, blobs, order = _blobs(os.path.join(GAME, "_zh_patch_backup", REL, name))
    _, sb, _ = _blobs(atf_source)
    atf = sb["string.atf"]
    if len(atf) != len(blobs["string.atf"]):
        raise SystemExit("atf size differs for %s" % name)

    f = bb.Font(blobs["font.abc"], blobs["font.hip"])
    abc = bytearray(blobs["font.abc"])
    img = f.img.copy()
    W, H = f.aw, f.ah

    op = blobs["string.atf"].decode("utf-16le", "replace").split("\x00")
    zp = atf.decode("utf-16le", "replace").split("\x00")
    shown = [k for k, s in enumerate(op) if len(s) > 1 and is_clean_japanese(s)]
    used_chars = set("".join(zp[k] for k in shown)) - set("\r\n")
    need = sorted(c for c in used_chars if ord(c) > 0x20 and not f.has(c))

    refs = [g for g in sorted(f._refs()) if g > 0]
    maxref = max(refs)
    glyph_end = f.rs + (maxref + 1) * REC
    trailing = bytes(abc[glyph_end:])

    # ---- canvas: keep the retail size unless the new rows do not fit
    occ = [f._rect(g) for g in refs if f._rect(g)]
    bottom = max(r[3] for r in occ)
    cands = [(W, H)]
    big = (min(MAX_W, max(W, 1024)), MAX_H)
    if big != (W, H):
        cands.append(big)

    chosen = None
    for size in range(40, 19, -1):
        cells = _make_cells(need, size)
        for cw, chh in cands:
            grown = (cw, chh) != (W, H)
            base = H if grown else bottom
            first = ((base + PITCH - 1) // PITCH) * PITCH + TOP_PAD
            if first + _rows_needed(cells, cw) * PITCH <= chh:
                chosen = (size, first, cells, cw, chh)
                break
        if chosen:
            break
    if chosen is None:
        raise SystemExit("%s: %d glyphs do not fit" % (name, len(need)))
    size, first, cells, nw, nh = chosen

    if verbose:
        print("%-16s glyphs=%d..%d  trailing=%dB  need=%d" % (name, 0, maxref, len(trailing), len(need)))
        print("   atlas %dx%d -> %dx%d  size=%d  first row y=%d" % (W, H, nw, nh, size, first))

    if (nw, nh) != (W, H):
        canvas = np.zeros((nh, nw), dtype=np.uint8)
        canvas[:H, :W] = img
        img = canvas
        kx, ky = W / float(nw), H / float(nh)
        for g in range(f.count):
            o = f.rs + g * REC
            x0, y0, x1, y1 = struct.unpack_from("<4f", abc, o)
            if 0 <= x0 <= 1.02 and 0 <= x1 <= 1.02 and 0 <= y0 <= 1.02 and 0 <= y1 <= 1.02:
                struct.pack_into("<4f", abc, o, x0 * kx, y0 * ky, x1 * kx, y1 * ky)
        if verbose:
            print("   rescaled quads by (%.4f, %.4f)" % (kx, ky))

    alphas = f._ramp()
    maxa = int(alphas.max()) or 255

    def to_index(v):
        t = int(round(v / 255.0 * maxa))
        return int(np.argmin(np.abs(alphas - t)))

    x, y = 0, first
    recs = bytearray()
    table = bytearray(abc[f.he:glyph_end])          # not used, keep for clarity
    placed = []
    for i, (ch, pix, adv) in enumerate(cells):
        if x + adv > nw:
            x, y = 0, y + PITCH
        if y + INK_H > nh:
            raise SystemExit("atlas full at %r" % ch)
        idx = np.zeros(pix.shape, dtype=np.uint8)
        nz = pix > 8
        if nz.any():
            lut = {int(v): to_index(int(v)) for v in np.unique(pix[nz])}
            idx[nz] = [lut[int(v)] for v in pix[nz]]
        img[y:y + INK_H, x:x + adv] = idx

        g = maxref + 1 + i
        recs += struct.pack("<4f4h", x / nw, y / nh, (x + adv) / nw, (y + INK_H) / nh,
                            0, adv, adv, 0)
        struct.pack_into("<H", abc, f.he + ord(ch) * 2, g)
        placed.append((ch, g, x, y, adv))
        x += adv + PAD

    abc2 = bytes(abc[:glyph_end]) + bytes(recs) + trailing
    blobs["font.abc"] = abc2
    blobs["font.hip"] = bb.tga_encode(img, f.p)
    blobs["string.atf"] = atf
    out = bb.rebuild_pac([(n, blobs[n]) for n in order], raw)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    open(out_path, "wb").write(out)
    if verbose:
        print("   inserted %d records at gid %d..%d  abc %d->%d  pac %d->%d"
              % (len(placed), placed[0][1], placed[-1][1], len(f.abc), len(abc2),
                 len(raw), len(out)))
    return placed, out


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "text_00_0-02.pac"
    src = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out", "zh_installed", name)
    dst = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "out", "shift", name)
    build(name, src, dst)
