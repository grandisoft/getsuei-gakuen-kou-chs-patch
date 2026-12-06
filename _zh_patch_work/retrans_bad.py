# -*- coding: utf-8 -*-
"""重译「没翻出来」的条目：译文里还剩假名/日文标记的行。

    MT_PROXY=... python retrans_bad.py [--dry]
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

KANA = re.compile(r'[\u3040-\u309f\u30a0-\u30ff]')
KANJI_JP = re.compile(r'[々ヶ]')
SP = os.path.join(HERE, 'ui_zh', '_state.json')


class Fresh(M.Translator):
    """复用通道，但绕开缓存（缓存里存的就是坏译文）。"""

    def __init__(self, workers=24):
        self.bing = M.Bing()
        self.bing._refresh()
        self.workers = workers
        import threading
        self.lock = threading.Lock()
        self.i = 0
        self.stat = {'bing': 0, 'google': 0, 'err': 0}
        self.cache = {}
        self.fh = open(os.path.join(HERE, 'mt_retry.jsonl'), 'a', encoding='utf-8')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry', action='store_true')
    args = ap.parse_args()

    table, nl, pats = M.load_gloss()
    M.PATS = pats
    state = json.load(open(SP, encoding='utf-8'))
    bad = [jp for jp, zh in state.items() if KANA.search(zh)]
    print('待重译 %d 条' % len(bad))
    if args.dry:
        for jp in bad[:8]:
            print('JP:', jp.replace('\r\n', ' ⏎ ')[:60])
            print('ZH:', state[jp].replace('\r\n', ' ⏎ ')[:60])
        return

    tr = Fresh(24)
    jobs = {}
    for jp in bad:
        jobs[jp] = M.protect(jp, table)[0]

    def work(jp):
        try:
            return jp, tr._bing(jobs[jp])
        except Exception:
            return jp, None

    with ThreadPoolExecutor(24) as ex:
        raw = dict(ex.map(work, bad))

    fixed = keep = 0
    for jp in bad:
        r = raw.get(jp)
        if not r:
            continue
        mp = M.protect(jp, table)[1]
        rows_jp, sep = M.split_lines(jp)
        zh = M.common_fix(M.restore(r.strip(), mp))
        rows = re.split(r'\s*\r?\n\s*', zh)
        if len(rows) != len(rows_jp):
            rows = M.resplit(zh.replace('\n', '').replace('\r', ''),
                             [len(x) for x in rows_jp])
        out = []
        for a, b in zip(rows_jp, rows):
            b = b.strip()
            if len(b) > len(a):
                b, _ = M.fit(b, len(a))
            out.append(b)
        cand = sep.join(out)
        if KANA.search(cand):
            keep += 1
            continue
        state[jp] = cand
        fixed += 1
    json.dump(state, open(SP, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('重译成功 %d，仍含假名 %d' % (fixed, keep))


if __name__ == '__main__':
    main()
