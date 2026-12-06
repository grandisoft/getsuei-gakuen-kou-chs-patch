# -*- coding: utf-8 -*-
"""v6 build: the abc layout is header | table | float quads (k*24) | int rects (k*32).

Verified on every retail pack:  (len - rs) % 56 == 0,  k = (len - rs) // 56,
and the int32 rect table at rs + k*24 matches the float quads one to one.

That is why every earlier attempt failed:

  append floats only      -> (len-rs) % 56 != 0, the engine derives a wrong k
  write into "free" slots -> overwrote the int rect table
  insert 24-byte records  -> moved the int rect table by need*24 bytes

So a glyph must always be added as a *pair*: 24 bytes of float quad plus
32 bytes of int32 pixel rect.  The file then grows by 56 bytes per glyph and
the engine's own arithmetic keeps working.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

import numpy as np                                     # noqa: E402
from PIL import Image, ImageDraw, ImageFont            # noqa: E402

import build_baked as bb                               # noqa: E402
import abcfile                                         # noqa: E402
from patch_tools import parse_fpac, is_clean_japanese  # noqa: E402

GAME = os.path.dirname(HERE)
REL = "data/story/text/jpn"
REC = 24
RECT = 32
STRIDE = REC + RECT
TTF = bb.TTF
PAD = 1
MAX_W, MAX_H = 1024, 2048
# Retail invariant, measured over all 237 shipped packs: every glyph rect is
# exactly 49 px tall and its y0 is 50*row + 1. Matching it is not cosmetic --
# the engine appears to treat a record with any other height as the end of the
# glyph array, which silently truncates the count and misplaces the rect table.
CELL_H = 49
PITCH = 50


def blobs_of(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    return raw, info, {e["name"]: raw[e["offset"]:e["offset"] + e["size"]]
                       for e in info["entries"]}


def cells_for(chars, size):
    font = ImageFont.truetype(TTF, size)
    out = []
    for ch in chars:
        adv = int(round(font.getlength(ch))) + 2
        cell = Image.new("L", (adv, CELL_H), 0)
        ImageDraw.Draw(cell).text((adv // 2, CELL_H // 2), ch, font=font, fill=255,
                                  anchor="mm", stroke_width=bb.STROKE, stroke_fill=255)
        out.append((ch, np.asarray(cell), adv))
    return CELL_H, out


def rows_for(cells, width):
    x, n = 0, 1
    for _, _, adv in cells:
        if x + adv > width:
            x, n = 0, n + 1
        x += adv + PAD
    return n


def layout(chars, W, H, bottom):
    """First (size, canvas) that fits, preferring 40 px over a bigger atlas."""
    cands = [(W, H)]
    big = (min(MAX_W, max(W, 1024)), MAX_H)
    if big != (W, H):
        cands.append(big)
    for size in range(40, 17, -1):
        row_h, cells = cells_for(chars, size)
        for cw, ch in cands:
            grown = (cw, ch) != (W, H)
            base = H if grown else bottom
            top = -(-base // PITCH) * PITCH + 1
            need_h = 1 + (rows_for(cells, cw) - 1) * PITCH + CELL_H
            if top - 1 + need_h <= ch:
                return size, row_h, top, cells, cw, ch
    raise SystemExit("no layout for %d glyphs" % len(chars))


def build(name, atf_src, outdir, verbose=True, diag_one=False):
    raw, info, ob = blobs_of(os.path.join(GAME, "_zh_patch_backup", REL, name + ".pac"))
    _, _, sb = blobs_of(atf_src)

    abc = bytearray(ob["font.abc"])
    f = bb.Font(bytes(abc), ob["font.hip"])
    W, H = f.aw, f.ah
    # locate the three regions with the strict retail rules (all 237 packs pass)
    he, rs, k, n_cp = abcfile.parse(bytes(abc), H)
    f.he, f.rs = he, rs
    rest = len(abc) - rs
    if rest != k * STRIDE:
        raise SystemExit("%s: unexpected trailer %d" % (name, rest - k * STRIDE))

    op = ob["string.atf"].decode("utf-16le", "replace").split("\x00")
    zp = sb["string.atf"].decode("utf-16le", "replace").split("\x00")
    if len(op) != len(zp):
        raise SystemExit("%s: slot mismatch %d vs %d" % (name, len(op), len(zp)))
    shown = [i for i, s in enumerate(op) if len(s) > 1 and is_clean_japanese(s)]
    used = set("".join(zp[i] for i in shown)) - set("\r\n")
    over = [c for c in used if ord(c) >= n_cp]
    if over:
        raise SystemExit("%s: codepoint beyond table: %r" % (name, over[:5]))
    need = sorted(c for c in used if ord(c) > 0x20 and not f.has(c))
    if diag_one:
        # diagnostic: add exactly ONE new glyph and point every uncovered
        # character at it.  If the game draws that glyph for all of them, the
        # engine accepts a grown abc and the problem is elsewhere.
        need = need[:1]

    bottom = max((f._rect(g)[3] for g in range(k) if f._rect(g)), default=0)
    size, row_h, top, cells, cw, chh = layout(need, W, H, bottom)
    nw, nh = cw, chh

    # Grow the canvas only downwards/rightwards and keep every original pixel
    # where it is; the float quads are recomputed from the (unchanged) pixel
    # rects so the two tables stay consistent, exactly like the retail files.
    img = f.img.copy()
    if (nw, nh) != (W, H):
        canvas = np.zeros((nh, nw), dtype=np.uint8)
        canvas[:H, :W] = img
        img = canvas
        for g in range(k):
            oi = f.rs + k * REC + g * RECT
            x0, x1, y0, y1 = struct.unpack_from("<4i", abc, oi)
            struct.pack_into("<4f", abc, f.rs + g * REC,
                             x0 / nw, y0 / nh, x1 / nw, y1 / nh)

    alphas = f._ramp()
    maxa = int(alphas.max()) or 255

    def to_index(v):
        return int(np.argmin(np.abs(alphas - int(round(v / 255.0 * maxa)))))

    quads, rects, placed = [], [], []
    x, y = 0, top
    for i, (ch, pix, adv) in enumerate(cells):
        if x + adv > nw:
            x, y = 0, y + PITCH
        if y + CELL_H > nh:
            raise SystemExit("%s: atlas full at %r" % (name, ch))
        idx = np.zeros(pix.shape, dtype=np.uint8)
        nz = pix > 8
        if nz.any():
            lut = {int(v): to_index(int(v)) for v in np.unique(pix[nz])}
            idx[nz] = [lut[int(v)] for v in pix[nz]]
        img[y:y + CELL_H, x:x + adv] = idx
        quads.append(struct.pack("<4f4h", x / nw, y / nh, (x + adv) / nw, (y + CELL_H) / nh,
                                 0, adv, adv, 0))
        rects.append(struct.pack("<4i4i", x, x + adv, y, y + CELL_H, 0, 0, 0, 0))
        placed.append((ch, k + i, x, y, adv))
        x += adv + PAD

    abc2 = bytes(abc[:f.rs + k * REC]) + b"".join(quads) + bytes(abc[f.rs + k * REC:]) + b"".join(rects)

    table = np.frombuffer(bytes(abc2[f.he:f.rs]), dtype=np.uint16).copy()
    if diag_one and placed:
        g = placed[0][1]
        for c in used:
            if ord(c) > 0x20 and not f.has(c):
                table[ord(c)] = g
    for ch, g, _, _, _ in placed:
        table[ord(ch)] = g
    abc2 = bytearray(abc2)
    abc2[f.he:f.rs] = table.tobytes()

    hip2 = bb.tga_encode(img, f.p)
    order = [e["name"] for e in info["entries"]]
    blob = dict(ob)
    blob["font.abc"] = bytes(abc2)
    blob["font.hip"] = hip2
    blob["string.atf"] = sb["string.atf"]
    pac = bb.rebuild_pac([(nm, blob[nm]) for nm in order], raw[:info["header_size"]])

    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, name + ".pac")
    open(dst, "wb").write(pac)
    if verbose:
        print("%-14s k=%4d need=%3d -> +%d gids  atlas %dx%d->%dx%d  size=%d rows=%d  pac %d->%d"
              % (name, k, len(need), len(placed), W, H, nw, nh, size,
                 (len(placed) and ((placed[-1][3] - top) // PITCH + 1)) or 0, len(raw), len(pac)))
    return dst


def main():
    atf_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out", "zh_installed")
    outdir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out", "v6")
    names = sys.argv[3:]
    if not names:
        names = ["text_00_0-02", "text_00_0-03", "text_00_0-04",
                 "text_10_1-01", "text_10_1-02", "text_10_1-04", "text_10_1-08"]
    for nm in names:
        build(nm, os.path.join(atf_dir, nm + ".pac"), outdir)


if __name__ == "__main__":
    main()
