# -*- coding: utf-8 -*-
"""验收：确认所有产物图集都不超过 1024 列（游戏引擎的硬限制）。

用法: python check_atlas_width.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'patch_project'))
import build_baked as bb  # noqa: E402
from patch_tools import parse_fpac  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'zh_all_v8')

bad = []
widths = {}
for f in sorted(os.listdir(OUT)):
    if not f.endswith('.pac'):
        continue
    d = open(os.path.join(OUT, f), 'rb').read()
    info = parse_fpac(d)
    e = [x for x in info['entries'] if x['name'].lower() == 'font.hip']
    if not e:
        continue
    img, _ = bb.tga_decode(d[e[0]['offset']:e[0]['offset'] + e[0]['size']])
    w, h = img.shape[1], img.shape[0]
    if w == 0:
        continue                      # HIP 容器字体，不用 TGA 解码
    widths[(w, h)] = widths.get((w, h), 0) + 1
    if w > 1024:
        bad.append((f[:-4], w, h))

print('图集尺寸分布:', dict(widths))
print('超过 1024 列的包:', len(bad))
for x in bad[:20]:
    print('  ', x)
