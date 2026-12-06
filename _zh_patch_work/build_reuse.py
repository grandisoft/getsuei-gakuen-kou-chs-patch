# -*- coding: utf-8 -*-
"""Reuse build: put Chinese glyphs inside the gid range the engine accepts.

Facts established by in-game tests:

  * the engine does read the codepoint table we write (pointing every Chinese
    codepoint at one known glyph makes the whole line that glyph);
  * glyphs appended at gid >= max_ref are NOT rendered (dialog stays half
    blank), so the engine does not accept records above the referenced range.

So this build keeps every glyph inside `refs` whenever possible:

  1. gids whose codepoints no longer appear in the translated text are
     recycled -- their record is rewritten and their pixels are replaced;
  2. only when those run out does it append new records at gid >= count
     (this also tells us whether a growing record array is accepted);
  3. the atlas never exceeds 1024x2048 (the largest size the retail game
     ships); packs that are too small grow once to that size, keeping the
     original pixels in the top-left corner and rescaling existing quads.
"""
import os
import sys
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

import numpy as np                                    # noqa: E402
from PIL import Image, ImageDraw, ImageFont           # noqa: E402

import build_baked as bb                              # noqa: E402
from patch_tools import parse_fpac, is_clean_japanese  # noqa: E402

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
    return raw, info, {e["name"]: raw[e["offset"]:e["offset"] + e["size"]]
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
    raw, info, blobs, order = _blobs(os.path.join(GAME, "_zh_patch_backup", REL, name))
    _, _, sb, _ = _blobs(atf_source)

    atf = sb["string.atf"]
    ori_atf = blobs["string.atf"]
    if len(atf) != len(ori_atf):
        raise SystemExit("atf size differs for %s (%d vs %d)" % (name, len(atf), len(ori_atf)))

    f = bb.Font(blobs["font.abc"], blobs["font.hip"])
    abc = bytearray(blobs["font.abc"])
    img = f.img.copy()
    W, H = f.aw, f.ah

    # ---- what the translated text actually displays
    op = ori_atf.decode("utf-16le", "replace").split("\x00")
    zp = atf.decode("utf-16le", "replace").split("\x00")
    if len(op) != len(zp):
        raise SystemExit("slot count differs: %d vs %d" % (len(op), len(zp)))
    shown = [k for k, s in enumerate(op) if len(s) > 1 and is_clean_japanese(s)]
    used_chars = set("".join(zp[k] for k in shown)) - set("\r\n")
    need = sorted(c for c in used_chars if ord(c) > 0x20 and not f.has(c))

    # ---- gids that must keep their original pixels
    keep = set()
    for c in used_chars:
        cp = ord(c)
        if cp < f.n:
            g = int(f.table[cp])
            if g:
                keep.add(g)
    refs = sorted(f._refs())
    # gid 0 is the "no glyph" slot: every codepoint whose table entry is 0
    # (spaces, unsupported chars) renders through it, so it must never be
    # recycled even though no codepoint references it explicitly.
    recyclable = [g for g in refs if g > 0 and g not in keep]

    # ---- canvas: keep the original size when possible, else go to 1024x2048
    # Prefer full-size glyphs: try every size from 40 down at the original
    # atlas size first, then at the standard large atlas, so a pack never ends
    # up with tiny 24 px characters just because its own texture is small.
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
        for cw, ch in cands:
            grown = (cw, ch) != (W, H)
            # when the canvas grows, the untouched original pixels still occupy
            # y in [0, H), so new glyphs must start below them
            base = H if grown else bottom
            top = int(np.ceil(base / float(row_h))) * row_h
            rows = _rows_needed(cells, cw)
            if top + rows * row_h <= ch:
                chosen = (size, row_h, top, cells, rows, cw, ch)
                break
        if chosen:
            break
    if chosen is None:
        raise SystemExit("%s: %d glyphs do not fit in %dx%d" % (name, len(need), MAX_W, MAX_H))
    size, row_h, top, cells, rows, nw, nh = chosen

    if verbose:
        print("%-16s refs=%d keep=%d recycle=%d need=%d" % (name, len(refs), len(keep), len(recyclable), len(need)))
        print("   atlas %dx%d -> %dx%d  size=%d row_h=%d top=%d rows=%d"
              % (W, H, nw, nh, size, row_h, top, rows))

    # ---- grow canvas, keep original pixels top-left, rescale existing quads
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
            print("   rescaled existing quads by (%.4f, %.4f)" % (kx, ky))
    else:
        kx = ky = 1.0

    # ---- gid pool: recycled first, appended records only as overflow
    pool = list(recyclable)
    n_appended = max(0, len(need) - len(pool))

    # the record area is not always a whole multiple of REC bytes; pad it so
    # the first appended record lands exactly on gid boundary
    pad = (len(abc) - f.rs) % REC
    if pad:
        abc.extend(b"\x00" * (REC - pad))
    base_gid = (len(abc) - f.rs) // REC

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
            raise SystemExit("atlas full at %r (%d/%d)" % (ch, i, len(cells)))
        idx = np.zeros(pix.shape, dtype=np.uint8)
        nz = pix > 8
        if nz.any():
            lut = {int(v): to_index(int(v)) for v in np.unique(pix[nz])}
            idx[nz] = [lut[int(v)] for v in pix[nz]]
        img[y:y + row_h, x:x + adv] = idx

        if i < len(pool):
            g = pool[i]
            o = f.rs + g * REC
            struct.pack_into("<4f", abc, o, x / nw, y / nh, (x + adv) / nw, (y + row_h) / nh)
            struct.pack_into("<4h", abc, o + 16, 0, adv, adv, 0)
        else:
            g = base_gid + (i - len(pool))
            abc.extend(struct.pack("<4f4h", x / nw, y / nh, (x + adv) / nw, (y + row_h) / nh,
                                   0, adv, adv, 0))
        struct.pack_into("<H", abc, f.he + ord(ch) * 2, g)
        placed.append((ch, g, x, y, adv))
        x += adv + PAD

    hip = bb.tga_encode(img, f.p)
    abc_len, hip_len = len(blobs["font.abc"]), len(blobs["font.hip"])
    blobs["font.abc"] = bytes(abc)
    blobs["font.hip"] = hip
    blobs["string.atf"] = atf
    out = bb.rebuild_pac([(n, blobs[n]) for n in order], raw)

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    open(out_path, "wb").write(out)
    if verbose:
        print("   gids: %d recycled + %d appended = %d" % (len(pool), n_appended, len(placed)))
        print("   abc %d->%d  hip %d->%d  pac %d->%d"
              % (abc_len, len(abc), hip_len, len(hip), len(raw), len(out)))
    return placed, out


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "text_00_0-02.pac"
    src = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out", "zh_installed", name)
    dst = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "out", "reuse", name)
    build(name, src, dst)
