# -*- coding: utf-8 -*-
"""把 ui_zh/_state.json 的机翻结果按剧本包写入 batches/，供 apply_batches 使用。

用法:
    python mt_apply.py --all            # 全部写入
    python mt_apply.py --list           # 只看统计不写
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--min-len', type=int, default=0)
    args = ap.parse_args()

    idx = json.load(open(os.path.join(HERE, 'script', 'index.json'), encoding='utf-8'))
    for extra_name in ('index2.json', 'index3.json'):
        extra = os.path.join(HERE, 'script', extra_name)
        if os.path.exists(extra):
            idx = idx + json.load(open(extra, encoding='utf-8'))
    state = json.load(open(os.path.join(HERE, 'ui_zh', '_state.json'), encoding='utf-8'))

    by_pac = {}
    for r in idx:
        s = r['jp']
        pac = r['pac'] if r['pac'].endswith('.pac') else r['pac'] + '.pac'
        if s in state and state[s]:
            by_pac.setdefault(pac, {})[s] = state[s]

    total = sum(len(v) for v in by_pac.values())
    print('剧本包 %d 个，译文 %d 条' % (len(by_pac), total))
    if args.list:
        for pac in sorted(by_pac):
            print('  %-24s %d' % (pac, len(by_pac[pac])))
        return

    # 超长条目单独报告
    bad = []
    for pac, d in by_pac.items():
        for jp, zh in d.items():
            for a, b in zip(re.split(r'\r?\n', jp), re.split(r'\r?\n', zh)):
                if len(b) > len(a):
                    bad.append((pac, jp[:30], a, b))
    print('分行超长 %d 处' % len(bad))
    for x in bad[:10]:
        print('  ', x)

    out = os.path.join(HERE, 'batches')
    os.makedirs(out, exist_ok=True)
    n = 0
    for pac, d in by_pac.items():
        fn = os.path.join(out, 'mt_%s.json' % pac.replace('.pac', ''))
        json.dump(d, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        n += len(d)
    print('写入 %d 条到 batches/mt_*.json' % n)


if __name__ == '__main__':
    from pipelock import pipelock
    with pipelock():
        main()
