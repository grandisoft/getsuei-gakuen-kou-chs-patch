# -*- coding: utf-8 -*-
"""扫描产物 pac 池内仍含假名的条目（玩家实际看到的残留日文）。

用法：
    python scan_jp_residual.py [--dir out/zh_all_v8] [--pack text_X] [--show 0]

判定：字符串 strip 后长度 >= 2、命中假名区（\u3040-\u30ff）、
且至少含一个汉字或假名连写 —— 排除单假名标点。
"""
import argparse
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'patch_project'))
from patch_tools import parse_fpac  # noqa: E402

# U+30FB（片假名中点）在中文里用作间隔号（如「是・否」），不算假名残留
KANA = re.compile(r'[\u3040-\u309f\u30a0-\u30fa\u30fc-\u30ff]')
CJK = re.compile(r'[\u4e00-\u9fff]')
# 只含这些字符的串视为特效/占位，不算正文
NOISE = re.compile(r'^[\s\u3000\x00-\x1f]*$')


def split_pool(blob):
    """按池边界切分；失败则整体解码。"""
    import struct
    base = None
    if len(blob) >= 56:
        try:
            b = struct.unpack_from('<I', blob, 48)[0] + struct.unpack_from('<I', blob, 52)[0]
            if 0 < b < len(blob):
                base = b
        except struct.error:
            pass
    if base is not None:
        body = blob[base:]
        even = len(body) // 2 * 2
        text = body[:even].decode('utf-16le', errors='replace')
    else:
        even = len(blob) // 2 * 2
        text = blob[:even].decode('utf-16le', errors='replace')
    return text.split('\x00')


def scan_one(path):
    data = open(path, 'rb').read()
    try:
        info = parse_fpac(data)
    except Exception:
        return None
    hits = []
    for e in info['entries']:
        if e['name'].lower() != 'string.atf':
            continue
        blob = data[e['offset']:e['offset'] + e['size']]
        for i, s in enumerate(split_pool(blob)):
            t = s.strip()
            if len(t) < 2 or NOISE.match(t):
                continue
            if not KANA.search(t):
                continue
            hits.append((i, t))
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', default=os.path.join(HERE, 'out', 'zh_all_v8'))
    ap.add_argument('--pack', default=None)
    ap.add_argument('--show', type=int, default=0, help='每包打印前 N 条（0=只统计）')
    ap.add_argument('--json', default=None)
    args = ap.parse_args()

    files = sorted(os.listdir(args.dir))
    files = [f for f in files if f.lower().endswith('.pac')]
    if args.pack:
        files = [f for f in files if f[:-4] == args.pack]

    total = 0
    rows = {}
    for f in files:
        hits = scan_one(os.path.join(args.dir, f))
        if hits is None:
            print('%-28s PARSE FAIL' % f)
            continue
        if hits:
            rows[f[:-4]] = hits
            total += len(hits)
            print('%-28s %4d' % (f[:-4], len(hits)))
            if args.show:
                for i, t in hits[:args.show]:
                    print('    [%d] %s' % (i, t[:70].replace('\r', '\\r').replace('\n', '\\n')))

    print('\n== %d 包 / %d 条残留 ==' % (len(rows), total))
    if args.json:
        with io.open(args.json, 'w', encoding='utf-8') as fp:
            json.dump(rows, fp, ensure_ascii=False, indent=1)
        print('已写 %s' % args.json)


if __name__ == '__main__':
    main()
