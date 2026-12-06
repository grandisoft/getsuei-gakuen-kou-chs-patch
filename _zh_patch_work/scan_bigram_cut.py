# -*- coding: utf-8 -*-
"""精确定位「跨行腰斩词」。

思路：中文里常见的双字词若被 \r\n 劈开，那这两个字在别处大概率也会
以连续形式出现。于是：
  1. 扫一遍全库译文，收集「行内相邻两字」组成的 bigram 集合
  2. 对每个跨行边界取 (末字, 首字)，若这对 bigram 在集合里出现过，
     说明它本该连写 —— 判定为腰斩

用法:
    python scan_bigram_cut.py [--show 60] [--json out.json]
"""
import argparse
import io
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
RUBY = re.compile(r'<ruby>(.*?)<.*?/ruby>')
STATE = os.path.join(HERE, 'ui_zh', '_state.json')
CJK = re.compile(r'[\u4e00-\u9fff]')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--show', type=int, default=60)
    ap.add_argument('--json', default=None)
    args = ap.parse_args()

    state = json.load(io.open(STATE, encoding='utf-8'))

    # 1. 行内 bigram 频次
    freq = Counter()
    for zh in state.values():
        for line in re.split(r'\r\n', zh):
            for i in range(len(line) - 1):
                if CJK.match(line[i]) and CJK.match(line[i + 1]):
                    freq[line[i:i + 2]] += 1

    # 2. 跨行边界检测
    hits = []
    for jp, zh in state.items():
        lines = re.split(r'\r\n', zh)
        if len(lines) < 2:
            continue
        for k in range(len(lines) - 1):
            L, R = lines[k], lines[k + 1]
            if not L or not R:
                continue
            c1, c2 = L[-1], R[0]
            if not (CJK.match(c1) and CJK.match(c2)):
                continue
            pair = c1 + c2
            n = freq.get(pair, 0)
            if n >= 2:            # 至少两处出现才认为确实是常用词
                hits.append((n, pair, jp, zh, k))

    hits.sort(key=lambda x: -x[0])
    print('疑似腰斩 %d 处（按该词全库频次排序）\n' % len(hits))
    for n, pair, jp, zh, k in hits[:args.show]:
        print('[%3d] 「%s」  %s' % (n, pair, zh.replace('\r\n', ' ⏎ ')[:58]))
        print('        JP: %s' % jp.replace('\r\n', ' ⏎ ')[:58])

    if args.json:
        with io.open(args.json, 'w', encoding='utf-8') as fp:
            json.dump([[h[1], h[2], h[3]] for h in hits], fp, ensure_ascii=False, indent=1)
        print('\n已写 %s' % args.json)


if __name__ == '__main__':
    main()
