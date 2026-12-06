# -*- coding: utf-8 -*-
"""导出原版 pac 池内全部字符串（带池内索引），用于未进 index 的包做人工翻译。

用法:
    python dump_pack.py text_40_01_1 [--tout]
"""
import argparse
import io
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'patch_project'))
from patch_tools import parse_fpac  # noqa: E402

GAME = os.path.dirname(HERE)
BK = os.path.join(GAME, '_zh_patch_backup', 'data/story/text/jpn')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pack')
    ap.add_argument('--out', default=None)
    args = ap.parse_args()

    path = os.path.join(BK, args.pack + '.pac')
    data = open(path, 'rb').read()
    info = parse_fpac(data)
    ent = [x for x in info['entries'] if x['name'].lower() == 'string.atf']
    if not ent:
        print('no string.atf')
        return
    e = ent[0]
    blob = data[e['offset']:e['offset'] + e['size']]
    base = struct.unpack_from('<I', blob, 48)[0] + struct.unpack_from('<I', blob, 52)[0]
    body = blob[base:]
    even = len(body) // 2 * 2
    parts = body[:even].decode('utf-16le', errors='replace').split('\x00')

    lines = []
    for i, s in enumerate(parts):
        t = s.replace('\r\n', '\\r\\n')
        lines.append('[%d] %s' % (i, t))

    out = args.out or os.path.join(HERE, 'review', 'raw_%s.txt' % args.pack)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with io.open(out, 'w', encoding='utf-8') as fp:
        fp.write('\n'.join(lines))
    print('池内 %d 条 -> %s' % (len(parts), out))


if __name__ == '__main__':
    main()
