# -*- coding: utf-8 -*-
"""检测图集里出现「横条纹乱码」的字形。

正常汉字每一行的像素分布都在变化；若某个字形的相邻行大量完全相同，
说明它被画成了横向条纹（字体渲染失败 / rect 指错位置）。

默认只检查新加入的字形（原版 k 之后的），--all-glyphs 可查全部。
"""
import argparse
import os
import struct
import sys

import numpy as np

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


def check_pack(nm, threshold, all_glyphs):
    o = blobs(os.path.join(BK, nm + '.pac'))
    n = blobs(os.path.join(OUT, nm + '.pac'))
    if 'font.hip' not in n or 'font.abc' not in n:
        return None
    img_o, _ = bb.tga_decode(o['font.hip'])
    img_n, _ = bb.tga_decode(n['font.hip'])
    _, _, ko, _ = abcfile.parse(o['font.abc'], img_o.shape[0])
    he, rs, k, nc = abcfile.parse(n['font.abc'], img_n.shape[0])

    table = struct.unpack_from('<%dH' % nc, n['font.abc'], he)
    rev = {}
    for cp, g in enumerate(table):
        rev.setdefault(g, []).append(chr(cp))
    try:
        rev.setdefault(k - 1, []).append(chr(struct.unpack_from('<H', n['font.abc'], rs - 6)[0]))
    except struct.error:
        pass

    rects = [struct.unpack_from('<4i', n['font.abc'], rs + k * 24 + g * 32) for g in range(k)]
    start = 0 if all_glyphs else ko
    bad = []
    for g in range(start, k):
        x0, x1, y0, y1 = rects[g]
        if x1 <= x0 + 2 or y1 <= y0 + 3:
            continue
        sub = img_n[y0:y1, x0:x1].astype(np.int16)
        h = sub.shape[0]
        same = sum(1 for i in range(h - 1) if np.array_equal(sub[i], sub[i + 1]))
        ratio = same / max(1, h - 1)
        rowstd = float(np.mean([np.std(row) for row in sub]))
        if ratio >= threshold:
            bad.append((ratio, rowstd, g, ''.join(rev.get(g, []))[:10], (x0, y0, x1, y1)))
    return ko, k, bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('packs', nargs='*')
    ap.add_argument('--threshold', type=float, default=0.55)
    ap.add_argument('--all-glyphs', action='store_true')
    args = ap.parse_args()

    names = args.packs or [os.path.splitext(f)[0] for f in sorted(os.listdir(OUT)) if f.endswith('.pac')]
    total = 0
    for nm in names:
        try:
            r = check_pack(nm, args.threshold, args.all_glyphs)
        except Exception as e:
            print('%-18s ERR %s: %s' % (nm, type(e).__name__, e))
            continue
        if r is None:
            continue
        ko, k, bad = r
        if bad:
            bad.sort(reverse=True)
            total += len(bad)
            print('%-18s k %d->%d  可疑 %d' % (nm, ko, k, len(bad)))
            for ratio, rowstd, g, chars, rc in bad[:8]:
                print('   g=%-5d %-10r repeat=%.2f rowstd=%.1f rect=%s'
                      % (g, chars, ratio, rowstd, rc))
    print('\n可疑总数 %d' % total)


if __name__ == '__main__':
    main()
