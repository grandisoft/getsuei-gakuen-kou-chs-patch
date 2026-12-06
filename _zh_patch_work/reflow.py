# -*- coding: utf-8 -*-
"""重排：把整条译文按原行宽重新分配，避免因单行溢出而被硬截断。

    python reflow.py --dry
    python reflow.py
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mt_fill as M  # noqa: E402

SP = os.path.join(HERE, 'ui_zh', '_state.json')
BREAK = '。！？…，、」』'
# 可作行首的字（断在这些字前面，读起来更自然）
START = set('我他她它这那你您谁别但而却然后所以如果虽然但是因为另外而且并且不过只是就算'
            '好可然后起来过去出来进去上下里外时候事情东西')
TAIL = set('的了着过地得便吗呢吧啊呀嘛')


def reflow(text, caps):
    text = re.sub(r'[\r\n]+', '', text).strip()
    n = len(caps)
    if n == 1:
        return [text] if len(text) <= caps[0] else None
    rows = []
    rem = text
    for i in range(n - 1):
        rest = caps[i + 1:]
        if not rem:
            rows.append('')
            continue
        lo = max(1, len(rem) - sum(rest))
        hi = min(caps[i], len(rem))
        if len(rem) >= n - i:
            hi = min(hi, len(rem) - (n - 1 - i))
        if lo > hi:
            return None
        ideal = int(round(len(rem) * caps[i] / float(sum(caps[i:]))))
        ideal = max(lo, min(hi, ideal))
        take = ideal
        best = None
        best_score = -1
        for p in range(lo, hi + 1):
            sc = 0
            if p > 0 and rem[p - 1] in BREAK:
                sc = 10
            elif p < len(rem) and rem[p] in START:
                sc = 6
            elif p > 0 and rem[p - 1] in TAIL:
                sc = 2
            else:
                sc = 0
            if sc > best_score or (sc == best_score and best is not None
                                   and abs(p - ideal) < abs(best - ideal)):
                best_score = sc
                best = p
        if best is not None and best_score > 0:
            take = best
        rows.append(rem[:take])
        rem = rem[take:]
    rows.append(rem)
    if len(rows[-1]) > caps[-1]:
        return None
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry', action='store_true')
    args = ap.parse_args()

    table, nl, pats = M.load_gloss()
    M.PATS = pats
    state = json.load(open(SP, encoding='utf-8'))
    tr = M.Translator(1)  # 只要缓存
    queue = json.load(open(os.path.join(HERE, 'polish', 'queue_trunc.json'), encoding='utf-8'))

    ok = miss = fail = 0
    changed = {}
    for jp in queue:
        prot, mp = M.protect(jp, table)
        raw = tr.cache.get(prot)
        if not raw:
            miss += 1
            continue
        full = M.common_fix(M.restore(raw, mp))
        rows_jp, sep = M.split_lines(jp)
        caps = [len(x.strip()) for x in rows_jp]
        rows = reflow(full, caps)
        if rows is None:
            fail += 1
            continue
        cand = sep.join(r.strip() for r in rows)
        if cand != state[jp]:
            changed[jp] = cand
        ok += 1
    print('可重排 %d，无缓存 %d，仍超容 %d' % (ok, miss, fail))
    for jp in list(changed)[:6]:
        print('JP:', jp.replace('\r\n', ' ⏎ '))
        print(' -:', state[jp].replace('\r\n', ' ⏎ '))
        print(' +:', changed[jp].replace('\r\n', ' ⏎ '))
    if args.dry:
        return
    state.update(changed)
    json.dump(state, open(SP, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('写入 %d 条' % len(changed))


if __name__ == '__main__':
    main()
