# -*- coding: utf-8 -*-
"""把译文里的繁体/日文旧字形统一成简体（只动真正会变的字）。

    python to_simplified.py --dry
"""
import argparse
import collections
import json
import os

import opencc

HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.path.join(HERE, 'ui_zh', '_state.json')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry', action='store_true')
    args = ap.parse_args()
    cc = opencc.OpenCC('t2s')
    state = json.load(open(SP, encoding='utf-8'))
    diff = collections.Counter()
    changed = {}
    for jp, zh in state.items():
        new = cc.convert(zh)
        if new != zh:
            for a, b in zip(zh, new):
                if a != b:
                    diff[a + '>' + b] += 1
            changed[jp] = new
    print('修改 %d 条 / %d，涉及 %d 种字' % (len(changed), len(state), len(diff)))
    for k, v in diff.most_common(25):
        print('  %s %d' % (k, v))
    if args.dry:
        return
    state.update(changed)
    json.dump(state, open(SP, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('已写入')


if __name__ == '__main__':
    main()
