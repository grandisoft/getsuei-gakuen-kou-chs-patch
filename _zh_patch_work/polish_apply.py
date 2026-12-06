# -*- coding: utf-8 -*-
"""把人工校润结果写回 state。

    polish/fix_<name>.json  ->  {"1": "第一行译文", "2": "第二行\\r\\n下一行"}
    python polish_apply.py --name still --dry
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.path.join(HERE, 'ui_zh', '_state.json')
QDIR = os.path.join(HERE, 'polish')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--name', required=True)
    ap.add_argument('--dry', action='store_true')
    args = ap.parse_args()

    qf = os.path.join(QDIR, 'queue_%s.json' % args.name)
    queue = json.load(open(qf, encoding='utf-8'))
    # 精确匹配优先：避免 A_pack_text_20_06 的 glob 误抓 _1/_2 分卷 fix
    exact = os.path.join(QDIR, 'fix_%s.json' % args.name)
    if os.path.exists(exact):
        fixes = json.load(open(exact, encoding='utf-8'))
    else:
        fixes = {}
        import glob as _g
        for ff in sorted(_g.glob(os.path.join(QDIR, 'fix_%s*.json' % args.name))):
            fixes.update(json.load(open(ff, encoding='utf-8')))
    state = json.load(open(SP, encoding='utf-8'))

    bad = []
    applied = 0
    for k, zh in fixes.items():
        i = int(k) - 1
        if i < 0 or i >= len(queue):
            bad.append((k, '越界'))
            continue
        jp = queue[i]
        rows_jp = re.split(r'\r?\n', jp)
        rows_zh = re.split(r'\r?\n', zh)
        if len(rows_zh) != len(rows_jp):
            bad.append((k, '行数 %d!=%d' % (len(rows_zh), len(rows_jp))))
            continue
        over = [(a, b) for a, b in zip(rows_jp, rows_zh) if len(b) > len(a)]
        if over:
            bad.append((k, '超长 %d>%d' % (len(over[0][1]), len(over[0][0]))))
            continue
        if not zh.strip():
            bad.append((k, '空'))
            continue
        state[jp] = zh
        applied += 1

    print('应用 %d / 提交 %d' % (applied, len(fixes)))
    for k, why in bad:
        print('  跳过 [%s] %s' % (k, why))
        print('     JP:', queue[int(k) - 1].replace('\r\n', ' ⏎ ') if k.isdigit() else '')
        print('     ZH:', fixes[k].replace('\r\n', ' ⏎ '))
    if args.dry:
        return
    json.dump(state, open(SP, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('已写入 state')


if __name__ == '__main__':
    from pipelock import pipelock
    with pipelock():
        main()
