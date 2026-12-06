# -*- coding: utf-8 -*-
"""Version 4: keep the whole glyph record array exactly as it is.

Why the earlier builds failed in game
------------------------------------
The abc ships `count` glyph records but the codepoint table only references the
first `maxref` of them (e.g. 457 of 1064).  Writing new records *past* the end
of that array (gid >= count) makes the engine read outside its buffer: the
garbage quad it gets back samples a random patch of the atlas, which is why the
dialog showed stray kana, and sometimes nothing at all.

The fix is to stop growing anything:

  * every original record keeps its bytes (pixels, quad, advance untouched),
  * each Chinese character gets one of the *unused records inside the array*
    (maxref+1 .. count-1), a fresh quad into empty atlas space,
  * the atlas only grows (1024x2048, the largest retail size) when the new
    glyphs really do not fit below the existing ones,
  * the record array length never changes, so no gid is ever out of range.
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
PAD = 1


def _blobs(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    return raw, {e["name"]: raw[e["offset"]:e["offset"] + e["size"]]
                 for e in info["entries"]}, [e["name"] for e in info["entries"]]


def _make_cells(need, size, row_h):
    font = ImageFont.truetype(TTF, size)
    cells = []
    for ch in need:
        adv = int(round(font.getlength(ch))) + 2
        cell = Image.new("L", (adv, row_h), 0)
        d = ImageDraw.Draw(cell)
        d.text((adv // 2, row_h // 2), ch, font=font, fill=255, anchor="mm",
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
    if len(op) != len(zp):
        raise SystemExit("slot count differs")

    shown = [k for k, s in enumerate(op) if len(s) > 1 and is_clean_japanese(s)]
    used_chars = set("".join(zp[k] for k in shown)) - set("\r\n")
    need = sorted(c for c in used_chars if ord(c) > 0x20 and not f.has(c))

    refs = sorted(f._refs())
    maxref = max(g for g in refs if g > 0)
    # Records inside the array that no codepoint references.  These are the
    # only slots we may touch: writing here changes nothing the engine already
    # uses, and keeps every gid inside the array it was built for.
    pocket = list(range(maxref + 1, f.count))
    if len(pocket) < len(need):
        raise SystemExit("%s: pocket %d < need %d" % (name, len(pocket), len(need)))

    # ---- canvas
    occ = [g for g in refs if f._rect(g)]
    bottom = max(f._rect(g)[3] for g in occ)
    cands = [(W, H)]
    big = (min(MAX_W, max(W, 1024)), MAX_H)
    if big != (W, H):
        cands.append(big)

    chosen = None
    for size in range(40, 19, -1):
        row_h = size + 8
        cells = _make_cells(need, size, row_h)
        for cw, chh in cands:
            grown = (cw, chh) != (W, H)
            base = H if grown else bottom
            top = int(np.ceil(base / float(row_h))) * row_h
            if top + _rows_needed(cells, cw) * row_h <= chh:
                chosen = (size, row_h, top, cells, cw, chh)
                break
        if chosen:
            break
    if chosen is None:
        raise SystemExit("%s: %d glyphs do not fit" % (name, len(need)))
    size, row_h, top, cells, nw, nh = chosen

    if verbose:
        print("%-16s refs=%d maxref=%d pocket=%d need=%d" % (name, len(refs), maxref, len(pocket), len(need)))
        print("   atlas %dx%d -> %dx%d size=%d row_h=%d top=%d" % (W, H, nw, nh, size, row_h, top))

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

    x, y = 0, top
    placed = []
    for i, (ch, pix, adv) in enumerate(cells):
        if x + adv > nw:
            x, y = 0, y + row_h
        if y + row_h > nh:
            raise SystemExit("atlas full at %r" % ch)
        idx = np.zeros(pix.shape, dtype=np.uint8)
        nz = pix > 8
        if nz.any():
            lut = {int(v): to_index(int(v)) for v in np.unique(pix[nz])}
            idx[nz] = [lut[int(v)] for v in pix[nz]]
        img[y:y + row_h, x:x + adv] = idx

        g = pocket[i]
        o = f.rs + g * REC
        struct.pack_into("<4f", abc, o, x / nw, y / nh, (x + adv) / nw, (y + row_h) / nh)
        struct.pack_into("<4h", abc, o + 16, 0, adv, adv, 0)
        struct.pack_into("<H", abc, f.he + ord(ch) * 2, g)
        placed.append((ch, g, x, y, adv))
        x += adv + PAD

    blobs["font.abc"] = bytes(abc)
    blobs["font.hip"] = bb.tga_encode(img, f.p)
    blobs["string.atf"] = atf
    out = bb.rebuild_pac([(n, blobs[n]) for n in order], raw)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    open(out_path, "wb").write(out)
    if verbose:
        print("   gids %d..%d  abc %d->%d (count %d)  pac %d->%d"
              % (placed[0][1], placed[-1][1], len(blobs["font.abc"]), len(abc),
                 f.count, len(raw), len(out)))
    return placed, out


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "text_00_0-02.pac"
    src = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out", "zh_installed", name)
    dst = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "out", "free", name)
    build(name, src, dst)
