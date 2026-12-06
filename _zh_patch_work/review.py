# -*- coding: utf-8 -*-
"""导出对照文本供校润；应用人工修正。

    python review.py --pack text_00_0-02      # 导出单个包
    python review.py --list                   # 列出可导出的包
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_state():
    return json.load(open(os.path.join(HERE, 'ui_zh', '_state.json'), encoding='utf-8'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pack', default=None)
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--max', type=int, default=400)
    args = ap.parse_args()

    idx = json.load(open(os.path.join(HERE, 'script', 'index.json'), encoding='utf-8'))
    state = load_state()

    by_pac = {}
    for r in idx:
        s = r['jp']
        if s in state:
            by_pac.setdefault(r['pac'], [])
            if s not in by_pac[r['pac']]:
                by_pac[r['pac']].append(s)

    if args.list:
        for pac in sorted(by_pac):
            print('%-26s %4d' % (pac, len(by_pac[pac])))
        return

    d = os.path.join(HERE, 'review')
    os.makedirs(d, exist_ok=True)
    packs = [args.pack] if args.pack else sorted(by_pac)
    for pac in packs:
        rows = by_pac.get(pac, [])[:args.max]
        out = []
        for i, jp in enumerate(rows, 1):
            out.append('[%03d] %s' % (i, jp.replace('\r\n', ' ⏎ ')))
            out.append('      %s' % state[jp].replace('\r\n', ' ⏎ '))
        fn = os.path.join(d, pac.replace('.pac', '') + '.txt')
        open(fn, 'w', encoding='utf-8').write('\n'.join(out))
        print('%s  %d 条' % (fn, len(rows)))


if __name__ == '__main__':
    main()
