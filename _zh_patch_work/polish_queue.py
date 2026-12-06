# -*- coding: utf-8 -*-
"""校润队列：从 state 里挑出需要人工处理的条目，编好号存到 polish/queue_<name>.json。

    python polish_queue.py --kind kana
    python polish_queue.py --kind trunc
    python polish_queue.py --pack text_00_0-01
    python polish_queue.py --kind kana --show
"""
import argparse
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.path.join(HERE, 'ui_zh', '_state.json')
QDIR = os.path.join(HERE, 'polish')
KANA = re.compile(r'[\u3040-\u309f\u30a0-\u30ff]')


def is_cut(jp, zh):
    """判断译文是否被长度裁剪（行尾硬加了省略号）。"""
    a_rows = re.split(r'\r?\n', jp)
    b_rows = re.split(r'\r?\n', zh)
    if len(a_rows) != len(b_rows):
        return False
    for a, b in zip(a_rows, b_rows):
        b = b.strip()
        a = a.strip()
        if not b or not a:
            continue
        if not b.endswith('…'):
            continue
        a0 = a.rstrip('。')
        if a0.endswith(('…', '—', '―', '」', '』', '！', '？')):
            continue
        if len(b) >= len(a) - 2:
            return True
    return False


def load_index():
    idx = json.load(open(os.path.join(HERE, 'script', 'index.json'), encoding='utf-8'))
    p2 = os.path.join(HERE, 'script', 'index2.json')
    if os.path.exists(p2):
        idx = idx + json.load(open(p2, encoding='utf-8'))
    return idx


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--kind', default=None)
    ap.add_argument('--pack', default=None)
    ap.add_argument('--name', default=None)
    ap.add_argument('--show', action='store_true')
    ap.add_argument('--limit', type=int, default=0)
    args = ap.parse_args()

    os.makedirs(QDIR, exist_ok=True)
    state = json.load(open(SP, encoding='utf-8'))
    rows = []

    if args.pack:
        idx = load_index()
        key = os.path.splitext(os.path.basename(args.pack))[0]
        seen = []
        for r in idx:
            if os.path.splitext(os.path.basename(r['pac']))[0] != key:
                continue
            s = r['jp']
            if s in state and s not in seen:
                seen.append(s)
        rows = seen
        name = args.name or ('pack_' + key)
    elif args.kind == 'trunc':
        rows = [jp for jp, zh in state.items() if is_cut(jp, zh)]
        name = args.name or 'trunc'
    else:
        rows = [jp for jp, zh in state.items() if KANA.search(zh)]
        name = args.name or (args.kind or 'queue')

    if args.limit:
        rows = rows[:args.limit]
    fn = os.path.join(QDIR, 'queue_%s.json' % name)
    json.dump(rows, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('%s  %d 条' % (fn, len(rows)))
    if args.show:
        for i, jp in enumerate(rows, 1):
            print('%03d JP: %s' % (i, jp.replace('\r\n', ' ⏎ ')))
            print('    ZH: %s' % state[jp].replace('\r\n', ' ⏎ '))


if __name__ == '__main__':
    main()
