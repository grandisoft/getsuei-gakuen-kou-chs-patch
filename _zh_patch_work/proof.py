# -*- coding: utf-8 -*-
"""校润工具：导出单包对照文本 / 回写修正。

    python proof.py --pack text_00_0-01          # 导出 review/<pack>.txt
    python proof.py --pack text_00_0-01 --rows 1 40
    python proof.py --stat                       # 各包条数与完成度
"""
import argparse
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))


def load_index():
    idx = json.load(open(os.path.join(HERE, 'script', 'index.json'), encoding='utf-8'))
    p2 = os.path.join(HERE, 'script', 'index2.json')
    if os.path.exists(p2):
        idx = idx + json.load(open(p2, encoding='utf-8'))
    return idx


def load_state():
    return json.load(open(os.path.join(HERE, 'ui_zh', '_state.json'), encoding='utf-8'))


def pack_key(r):
    return os.path.splitext(os.path.basename(r['pac']))[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pack', default=None)
    ap.add_argument('--rows', default=None, help='起止行 1-based，如 1 40')
    ap.add_argument('--stat', action='store_true')
    args = ap.parse_args()

    idx = load_index()
    state = load_state()

    by = {}
    for r in idx:
        s = r['jp']
        if s in state:
            by.setdefault(pack_key(r), [])
            if s not in by[pack_key(r)]:
                by[pack_key(r)].append(s)

    if args.stat:
        tot = 0
        for k in sorted(by):
            n = len(by[k])
            tot += n
            print('%-24s %4d' % (k, n))
        print('合计 %d 条 / %d 包' % (tot, len(by)))
        return

    if not args.pack:
        ap.error('need --pack')
    key = os.path.splitext(os.path.basename(args.pack))[0]
    rows = by.get(key, [])
    if args.rows:
        a, b = [int(x) for x in args.rows.split()]
        rows = rows[a - 1:b]
    d = os.path.join(HERE, 'review')
    os.makedirs(d, exist_ok=True)
    out = []
    for i, jp in enumerate(rows, 1):
        out.append('[%03d] %s' % (i, jp.replace('\r\n', ' ⏎ ')))
        out.append('      %s' % state[jp].replace('\r\n', ' ⏎ '))
    fn = os.path.join(d, key + '.txt')
    open(fn, 'w', encoding='utf-8').write('\n'.join(out))
    print(fn, len(rows), '条')


if __name__ == '__main__':
    main()
