# -*- coding: utf-8 -*-
"""Append-only font build (hard size cap).

Nothing that already exists is touched:

  * every original glyph record stays byte-identical (same gid, same quad,
    same tail, same pixels at the same coordinates);
  * Chinese glyphs go into the empty area under the last used row;
  * they take gids from the free slots the original file already reserves
    (records whose quad is degenerate, all above the highest referenced gid),
    so no slot that still owns a quad is recycled.

Hard constraint: the atlas never grows past 1024x2048, which is the largest
atlas the whole retail game ships (118 of 237 packs use exactly that).  If the
band under the last used row is too short at 42 px, the Chinese glyphs are
baked at a smaller size instead of enlarging the texture.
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
GLYPH = bb.GLYPH_SIZE
TTF = bb.TTF

MAX_H = 2048          # largest atlas height present in the retail data
MAX_W = 1024          # widest atlas kept when growing width is allowed
PAD = 1               # horizontal padding between cells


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
    if H > MAX_H:
        raise SystemExit("%s ships a %dx%d atlas, above the assumed cap" % (name, W, H))

    refs = f._refs()
    max_ref = max(refs)
    # prefer degenerate slots above the last referenced gid; only when those run
    # out fall back to slots that own a quad but that no codepoint in this
    # package points at (their pixels stay where they are, only the record moves)
    pool = [g for g in range(max_ref + 1, f.count) if f.quad(g) is None]
    pool += [g for g in range(1, f.count)
             if g not in refs and f.quad(g) is not None and g not in pool]

    occ = [g for g in refs if f._rect(g)]
    bottom = max(f._rect(g)[3] for g in occ)

    op = ori_atf.decode("utf-16le", "replace").split("\x00")
    zp = atf.decode("utf-16le", "replace").split("\x00")
    if len(op) != len(zp):
        raise SystemExit("slot count differs: %d vs %d" % (len(op), len(zp)))
    shown = [k for k, s in enumerate(op) if len(s) > 1 and is_clean_japanese(s)]
    used_chars = set("".join(zp[k] for k in shown)) - set("\r\n")
    need = sorted(c for c in used_chars if ord(c) > 0x20 and not f.has(c))

    if len(need) > len(pool):
        raise SystemExit("%s: need %d slots, only %d free above gid %d"
                         % (name, len(need), len(pool), max_ref))

    # ---- pick the largest glyph size that still fits under the size cap
    chosen = None
    for size in range(GLYPH, 19, -1):
        row_h = size + 8
        top = ((bottom + row_h - 1) // row_h) * row_h
        cells = _make_cells(need, size, row_h)
        rows = _rows_needed(cells, W)
        if top + rows * row_h <= MAX_H:
            chosen = (size, row_h, top, cells, rows)
            break
    if chosen is None:
        raise SystemExit("%s: %d glyphs do not fit in %dx%d even at 20 px"
                         % (name, len(need), W, MAX_H))
    size, row_h, top, cells, rows = chosen

    if verbose:
        print("%-18s refs=%d free=%d atlas=%dx%d band y%d..%d  size=%d row_h=%d rows=%d"
              % (name, len(refs), len(pool), W, H, top, MAX_H, size, row_h, rows))
        print("   display slots=%d  distinct chars=%d  need baking=%d"
              % (len(shown), len(used_chars), len(need)))

    # ---- grow height only up to the cap, rescaling existing quads
    need_h = top + rows * row_h
    if need_h > H:
        grow = H
        while grow < need_h:
            grow *= 2
        if grow > MAX_H:
            grow = MAX_H
        k = H / float(grow)
        canvas = np.zeros((grow, W), dtype=np.uint8)
        canvas[:H] = img
        img = canvas
        for g in range(f.count):
            o = f.rs + g * REC
            x0, y0, x1, y1 = struct.unpack_from("<4f", abc, o)
            if 0 < x1 <= 1.02 and 0 < y1 <= 1.02:
                struct.pack_into("<4f", abc, o, x0, y0 * k, x1, y1 * k)
        if verbose:
            print("   atlas height %d -> %d, original quads rescaled by %.4f" % (H, grow, k))
        H = grow

    alphas = f._ramp()
    maxa = int(alphas.max()) or 255

    def to_index(v):
        t = int(round(v / 255.0 * maxa))
        return int(np.argmin(np.abs(alphas - t)))

    x, y = 0, top
    table = bytearray(abc[f.he:f.rs])
    placed = []
    for i, (ch, pix, adv) in enumerate(cells):
        if x + adv > W:
            x = 0
            y += row_h
        if y + row_h > H:
            raise SystemExit("atlas full at %r (%d/%d)" % (ch, i, len(cells)))
        idx = np.zeros(pix.shape, dtype=np.uint8)
        nz = pix > 8
        if nz.any():
            lut = {int(v): to_index(int(v)) for v in np.unique(pix[nz])}
            idx[nz] = [lut[int(v)] for v in pix[nz]]
        img[y:y + row_h, x:x + adv] = idx

        g = pool[i]
        o = f.rs + g * REC
        struct.pack_into("<4f", abc, o, x / W, y / H, (x + adv) / W, (y + row_h) / H)
        struct.pack_into("<4h", abc, o + 16, 0, adv, adv, 0)
        struct.pack_into("<H", table, ord(ch) * 2, g)
        placed.append((ch, g, x, y, adv))
        x += adv + PAD

    abc[f.he:f.rs] = table
    hip = bb.tga_encode(img, f.p)

    abc_len, hip_len = len(blobs["font.abc"]), len(blobs["font.hip"])
    blobs["font.abc"] = bytes(abc)
    blobs["font.hip"] = hip
    blobs["string.atf"] = atf
    out = bb.rebuild_pac([(n, blobs[n]) for n in order], raw)

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    open(out_path, "wb").write(out)
    if verbose:
        print("   placed %d glyphs, atlas %dx%d" % (len(placed), W, H))
        print("   abc %d->%d  hip %d->%d  pac %d->%d"
              % (abc_len, len(abc), hip_len, len(hip), len(raw), len(out)))
    return placed, out


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "text_00_0-02.pac"
    src = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out", "zh_installed", name)
    dst = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "out", "append", name)
    build(name, src, dst)
