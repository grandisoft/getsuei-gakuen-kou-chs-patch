# -*- coding: utf-8 -*-
"""二遍处理：超长译文换通道重译，仍超长则按标点智能截断。

用法: python refit.py [--pac xxx] [--dry]
"""
import argparse
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mt_fill as M  # noqa: E402

BREAK = '。！？…，、」'


def smart_cut(z, maxlen):
    if len(z) <= maxlen:
        return z
    head = z[:maxlen]
    pos = max((head.rfind(c) for c in BREAK), default=-1)
    if pos >= maxlen * 0.5:
        return head[:pos + 1]
    return head[:maxlen - 1] + '…'


def rows_of(zh, rows_jp):
    rows = re.split(r'\s*\r?\n\s*', zh)
    if len(rows) != len(rows_jp):
        rows = M.resplit(zh.replace('\n', '').replace('\r', ''),
                         [len(x) for x in rows_jp])
    return rows


def ok_len(rows_jp, rows):
    return len(rows) == len(rows_jp) and all(
        len(b) <= len(a) for a, b in zip(rows_jp, rows))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pac', default=None)
    ap.add_argument('--dry', action='store_true')
    args = ap.parse_args()

    table, nl, pats = M.load_gloss()
    M.PATS = pats
    sp = os.path.join(HERE, 'ui_zh', '_state.json')
    state = json.load(open(sp, encoding='utf-8'))
    idx = json.load(open(os.path.join(HERE, 'script', 'index.json'), encoding='utf-8'))
    pac_of = {}
    for r in idx:
        pac_of.setdefault(r['jp'], r['pac'])

    tr = M.Translator(24)
    todo = []
    for jp in state:
        if args.pac and pac_of.get(jp) != args.pac:
            continue
        prot, mp = M.protect(jp, table)
        raw = tr.cache.get(prot)
        if not raw:
            continue
        rows_jp = M.split_lines(jp)[0]
        if not ok_len(rows_jp, rows_of(M.common_fix(M.restore(raw, mp)), rows_jp)):
            todo.append(jp)

    print('超长条目 %d / %d' % (len(todo), len(state)))
    if args.dry or not todo:
        return

    gmap = {}

    def retrans(jp):
        prot = M.protect(jp, table)[0]
        try:
            gmap[jp] = tr._google(prot, len(jp) % 3)
        except Exception:
            gmap[jp] = None
        return jp

    with ThreadPoolExecutor(20) as ex:
        list(ex.map(retrans, todo))

    fixed = hard = swapped = 0
    for jp in todo:
        prot, mp = M.protect(jp, table)
        rows_jp, sep = M.split_lines(jp)
        cands = []
        bing = tr.cache.get(prot)
        if bing:
            cands.append(('bing', rows_of(M.common_fix(M.restore(bing, mp)), rows_jp)))
        g = gmap.get(jp)
        if g:
            cands.append(('google', rows_of(M.common_fix(M.restore(g, mp)), rows_jp)))
        best = next((c for c in cands if ok_len(rows_jp, c[1])), None)
        if best:
            if best[0] == 'google':
                swapped += 1
            state[jp] = sep.join(best[1])
            fixed += 1
            continue
        base = min(cands, key=lambda c: sum(len(x) for x in c[1]))[1] if cands else None
        if base is None:
            continue
        out = []
        for a, b in zip(rows_jp, base):
            b = b.strip()
            if len(b) > len(a):
                hard += 1
            out.append(b if len(b) <= len(a) else smart_cut(b, len(a)))
        state[jp] = sep.join(out)
        fixed += 1

    json.dump(state, open(sp, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('更新 %d 条（改用 google 版 %d，硬截断 %d 行）' % (fixed, swapped, hard))


if __name__ == '__main__':
    main()
