# -*- coding: utf-8 -*-
"""把某个 pac 的全部（或新增）字形排成网格图，肉眼排查坏字形。

用法:
    python glyph_sheet.py text_00_0-01 [--all] [--cols 20]
输出: glyphs_<pack>.png
"""
import argparse
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'patch_project'))
import build_baked as bb  # noqa: E402
import abcfile  # noqa: E402
from patch_tools import parse_fpac  # noqa: E402

GAME = os.path.dirname(HERE)
BK = os.path.join(GAME, '_zh_patch_backup', 'data/story/text/jpn')
OUT = os.path.join(HERE, 'out', 'zh_all_v8')


def blobs(p):
    raw = open(p, 'rb').read()
    info = parse_fpac(raw)
    return {e['name']: raw[e['offset']:e['offset'] + e['size']] for e in info['entries']}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pack')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--cols', type=int, default=20)
    args = ap.parse_args()

    n = blobs(os.path.join(OUT, args.pack + '.pac'))
    img, pd = bb.tga_decode(n['font.hip'])
    pal = np.frombuffer(pd['pal'], dtype=np.uint8).reshape(-1, 4)[:, [2, 1, 0, 3]]
    H, W = img.shape
    he, rs, k, nc = abcfile.parse(n['font.abc'], H)

    start = 0
    if not args.all:
        o = blobs(os.path.join(BK, args.pack + '.pac'))
        io_, _ = bb.tga_decode(o['font.hip'])
        _, _, ko, _ = abcfile.parse(o['font.abc'], io_.shape[0])
        start = ko

    table = struct.unpack_from('<%dH' % nc, n['font.abc'], he)
    rev = {}
    for cp, g in enumerate(table):
        rev.setdefault(g, []).append(cp)
    try:
        rev.setdefault(k - 1, []).append(struct.unpack_from('<H', n['font.abc'], rs - 6)[0])
    except struct.error:
        pass

    rects = [struct.unpack_from('<4i', n['font.abc'], rs + k * 24 + g * 32) for g in range(k)]
    cw, ch = 46, 66
    gs = list(range(start, k))
    cols = args.cols
    rows = (len(gs) + cols - 1) // cols
    canvas = np.full((rows * ch, cols * cw, 3), 26, np.uint8)
    draw = None

    for i, g in enumerate(gs):
        x0, x1, y0, y1 = rects[g]
        if x1 <= x0 or y1 <= y0:
            continue
        sub = img[y0:y1, x0:x1]
        rgba = pal[sub]
        a = rgba[..., 3:4].astype(np.float32) / 255.0
        rgb = rgba[..., :3].astype(np.float32)
        ox = (i % cols) * cw + 1
        oy = (i // cols) * ch + 1
        hh, ww = sub.shape
        if ww > cw - 2 or hh > ch - 12:
            continue
        region = canvas[oy:oy + hh, ox:ox + ww].astype(np.float32)
        canvas[oy:oy + hh, ox:ox + ww] = (rgb * a + region * (1 - a)).astype(np.uint8)

    im = Image.fromarray(canvas)
    draw = ImageDraw.Draw(im)
    for i, g in enumerate(gs):
        ox = (i % cols) * cw + 1
        oy = (i // cols) * ch + 52
        cps = rev.get(g, [])
        txt = ''.join(chr(c) if 32 <= c < 0xfffe else '?' for c in cps[:2])
        draw.text((ox, oy), txt, fill=(120, 200, 120))

    dst = os.path.join(HERE, 'glyphs_%s.png' % args.pack)
    im.save(dst)
    print('%s: glyph %d..%d (%d 个) -> %s' % (args.pack, start, k - 1, len(gs), dst))


if __name__ == '__main__':
    main()
