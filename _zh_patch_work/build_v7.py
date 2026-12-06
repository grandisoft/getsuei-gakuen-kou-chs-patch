# -*- coding: utf-8 -*-
"""v7 build -- the abc layout is

    header(22) | codepoint table (n * u16) | trailer 6B | quads (k * 24) | rects (k * 32)

with the trailer holding `(k-1, k, 0)`, i.e. **the glyph count itself**, verified
on all 224 non-HIP retail packs.  Every earlier attempt grew the glyph array
without touching that field, so the engine kept the old count and read the rect
table from the middle of the freshly appended quads -- which is why growing the
font produced either missing characters or no text at all.

This build repairs that and nothing else changes:

* glyphs are appended as 24 B float quad + 32 B int rect (stride 56);
* the trailer is rewritten to the new count;
* the atlas is only enlarged downwards when the rows do not fit, original
  pixels stay put and every quad is recomputed from its (unchanged) pixel rect;
* only codepoints that are actually displayed get a new gid.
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
REC = abcfile.REC
RECT = abcfile.RECT
STRIDE = abcfile.STRIDE
CELL_H = abcfile.CELL_H
PITCH = abcfile.PITCH
TTF = bb.TTF
PAD = 1
MAX_W, MAX_H = 1024, 2048


def blobs_of(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    return raw, info, {e["name"]: raw[e["offset"]:e["offset"] + e["size"]]
                       for e in info["entries"]}


def pool_of(atf):
    """The displayed strings start after the id/name tables (offsets 48/52)."""
    a, b = struct.unpack_from("<II", atf, 48)
    return atf[a + b:]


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
    cands = [(W, H)]
    big = (min(MAX_W, max(W, 1024)), MAX_H)
    if big != (W, H):
        cands.append(big)
    for size in range(40, 17, -1):
        row_h, cells = cells_for(chars, size)
        for cw, ch in cands:
            # new rows always start below whatever the retail glyphs already use
            top = -(-bottom // PITCH) * PITCH + 1
            need_h = 1 + (rows_for(cells, cw) - 1) * PITCH + CELL_H
            if top - 1 + need_h <= ch:
                return size, row_h, top, cells, cw, ch
    raise SystemExit("no layout for %d glyphs" % len(chars))


def build(name, atf_src, outdir, verbose=True, force_chars=None):
    raw, info, ob = blobs_of(os.path.join(GAME, "_zh_patch_backup", REL, name + ".pac"))
    _, _, sb = blobs_of(atf_src)

    abc = bytearray(ob["font.abc"])
    f = bb.Font(bytes(abc), ob["font.hip"])
    W, H = f.aw, f.ah
    he, rs, k, n_cp = abcfile.parse(bytes(abc), H)

    table = np.frombuffer(bytes(abc[he:he + n_cp * 2]), dtype=np.uint16).copy()

    op = ob["string.atf"].decode("utf-16le", "replace").split("\x00")
    zp = sb["string.atf"].decode("utf-16le", "replace").split("\x00")
    if len(op) != len(zp):
        raise SystemExit("%s: slot mismatch %d vs %d" % (name, len(op), len(zp)))
    shown = [i for i, s in enumerate(op) if len(s) > 1 and is_clean_japanese(s)]
    used = set("".join(zp[i] for i in shown)) - set("\r\n")
    def covered(c):
        cp = ord(c)
        if cp < n_cp:
            return table[cp] != 0
        if cp == n_cp:                 # mapped by the 6-byte trailer
            return struct.unpack_from("<H", abc, rs - 6)[0] != 0
        return False

    need = sorted(c for c in used if ord(c) > 0x20 and not covered(c))
    if force_chars is not None:
        need = list(force_chars)

    # Codepoints above the table cannot be given a glyph.  Only a handful of
    # full-width forms ever hit this, so substitute a mappable equivalent and
    # keep the atf byte length (one char in, one char out).
    bad = sorted(c for c in used if ord(c) > n_cp)
    atf2 = sb["string.atf"]
    if bad:
        subs = {"～": "〜", "？": "?", "！": "!", "：": ":", "；": ";", "（": "(",
                "）": ")", "％": "%", "＆": "&", "＠": "@"}
        txt = atf2.decode("utf-16le", "replace")
        for ch in bad:
            txt = txt.replace(ch, subs.get(ch, " "))
        atf2 = txt.encode("utf-16le", "replace")
        zp = atf2.decode("utf-16le", "replace").split("\x00")
        used = set("".join(zp[i] for i in shown)) - set("\r\n")

    need = sorted(c for c in used if ord(c) > 0x20 and not covered(c))
    if force_chars is not None:
        need = list(force_chars)

    # rects live right after all quads: (x0, x1, y0, y1)
    bottom = 0
    for g in range(k):
        oi = rs + k * REC + g * RECT
        y1 = struct.unpack_from("<4i", abc, oi)[3]
        if y1 > bottom:
            bottom = y1
    if need:
        # reserve room for one extra cell: the copy of the glyph that currently
        # owns the last slot (see below)
        size, row_h, top, cells, nw, nh = layout(need + ["\u4e2d"], W, H, bottom)
        cells = cells[:-1]
    else:
        size, top, cells, nw, nh = 40, 0, [], W, H

    img = f.img.copy()
    if (nw, nh) != (W, H):
        canvas = np.zeros((nh, nw), dtype=np.uint8)
        canvas[:H, :W] = img
        img = canvas
        for g in range(k):
            oi = rs + k * REC + g * RECT
            x0, x1, y0, y1 = struct.unpack_from("<4i", abc, oi)
            struct.pack_into("<4f", abc, rs + g * REC,
                             x0 / nw, y0 / nh, x1 / nw, y1 / nh)
    else:
        # keep the retail quads byte for byte
        pass

    alphas = f._ramp()
    maxa = int(alphas.max()) or 255

    def to_index(v):
        return int(np.argmin(np.abs(alphas - int(round(v / 255.0 * maxa)))))

    # The 6 bytes right before the glyph array are `(k-1, k, 0)`: last codepoint
    # index and glyph count.  Growing the array must move both, so the character
    # that owns the last slot today (～ or ？) is appended once more as the new
    # last glyph; that keeps its codepoint pointing at its own shape.
    if need:
        o_last = rs + k * REC + (k - 1) * RECT
        lx0, lx1, ly0, ly1 = struct.unpack_from("<4i", abc, o_last)
        crop = f.img[ly0:ly1, lx0:lx1]
        cells.append((None, alphas[crop].astype(np.int32), lx1 - lx0))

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

    k2 = k + len(placed)
    head = bytearray(abc[:rs])
    struct.pack_into("<3H", head, rs - 6 - 0, k2 - 1, k2, 0)   # trailer holds the count
    abc2 = bytes(head) + bytes(abc[rs:rs + k * REC]) + b"".join(quads) \
        + bytes(abc[rs + k * REC:rs + k * STRIDE]) + b"".join(rects)
    if len(abc2) != len(abc) + len(placed) * STRIDE:
        raise SystemExit("%s: length bookkeeping broke" % name)

    tbl = np.frombuffer(bytes(abc2[he:he + n_cp * 2]), dtype=np.uint16).copy()
    for ch, g, _, _, _ in placed:
        if ch is not None:
            tbl[ord(ch)] = g
    abc2 = bytearray(abc2)
    abc2[he:he + n_cp * 2] = tbl.tobytes()

    hip2 = bb.tga_encode(img, f.p)
    order = [e["name"] for e in info["entries"]]
    blob = dict(ob)
    blob["font.abc"] = bytes(abc2)
    blob["font.hip"] = hip2
    blob["string.atf"] = bytes(atf2)
    pac = bb.rebuild_pac([(nm, blob[nm]) for nm in order], raw[:info["header_size"]])

    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, name + ".pac")
    open(dst, "wb").write(pac)
    if verbose:
        print("%-14s k=%4d -> %4d (+%d)  atlas %dx%d->%dx%d  size=%d  abclen %d->%d"
              % (name, k, k2, len(placed), W, H, nw, nh, size, len(abc), len(abc2)))
    return dst


DEFAULT = ["text_00_0-02", "text_00_0-03", "text_00_0-04",
           "text_10_1-01", "text_10_1-02", "text_10_1-04", "text_10_1-08"]


def main():
    atf_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out", "zh_installed")
    outdir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out", "v7")
    names = sys.argv[3:] or DEFAULT
    for nm in names:
        build(nm, os.path.join(atf_dir, nm + ".pac"), outdir)


if __name__ == "__main__":
    main()
