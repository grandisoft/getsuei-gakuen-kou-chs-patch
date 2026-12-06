# -*- coding: utf-8 -*-
"""找出译文在行尾被硬切断词的条目。

判定（两条同时成立才算高危）：
1. 译文的第 k 行长度 == 对应日文行的可见长度（塞满了）
2. 该行结尾不是标点，且下一行开头也不是标点

这类基本就是 refit 硬切留下的「腰斩词」，玩家会看到半截字。

用法:
    python scan_broken.py [--pac text_X] [--show 40]
"""
import argparse
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUBY = re.compile(r'<ruby>(.*?)<.*?/ruby>')
PUNCT = '，。！？…—～、；：』」』】）·.．!?'
STATE = os.path.join(HERE, 'ui_zh', '_state.json')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--show', type=int, default=40)
    ap.add_argument('--pac', default=None)
    ap.add_argument('--json', default=None)
    args = ap.parse_args()

    state = json.load(io.open(STATE, encoding='utf-8'))
    pac_of = {}
    if args.pac:
        for name in ('index.json', 'index2.json', 'index3.json'):
            p = os.path.join(HERE, 'script', name)
            if os.path.exists(p):
                for r in json.load(io.open(p, encoding='utf-8')):
                    pac_of.setdefault(r['jp'], r['pac'])

    hits = []
    for jp, zh in state.items():
        if args.pac and pac_of.get(jp, '').replace('.pac', '') != args.pac:
            continue
        a = re.split(r'\r\n', RUBY.sub(r'\1', jp))
        b = re.split(r'\r\n', zh)
        if len(a) != len(b) or len(b) < 2:
            continue
        for k in range(len(b) - 1):
            L, R = b[k], b[k + 1]
            if not L or not R:
                continue
            if len(L) != len(a[k]):
                continue
            if L[-1] in PUNCT or R[0] in PUNCT:
                continue
            if not (re.match(r'[\u4e00-\u9fff]', L[-1]) and re.match(r'[\u4e00-\u9fff]', R[0])):
                continue
            hits.append((jp, zh, k, L[-3:], R[:3]))

    print('疑似断词 %d 条' % len(hits))
    for jp, zh, k, tail, head in hits[:args.show]:
        print('  %r | %r  ->  「%s」/「%s」' % (jp[:26], zh.replace('\r\n', '|')[:34], tail, head))
    if args.json:
        with io.open(args.json, 'w', encoding='utf-8') as fp:
            json.dump([[h[0], h[1]] for h in hits], fp, ensure_ascii=False, indent=1)
        print('已写 %s' % args.json)


if __name__ == '__main__':
    main()
