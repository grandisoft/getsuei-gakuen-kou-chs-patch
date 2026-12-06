# -*- coding: utf-8 -*-
"""生成 text_12_03_tg 的 A 线校润 fix 文件（带行数/长度/替换命中自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_12_03_tg'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

# 全角空格缺失：用精确片段替换，避免整段覆盖
SPACE_FIX = {
    '68': [('诶？我记得', '诶？　我记得')],
    '70': [('诶？那是什么意思', '诶？　那是什么意思')],
    '103': [('会长？怎么了', '会长？　怎么了')],
    '137': [('吗？赶不上了', '吗？　赶不上了')],
    '145': [('……？已经没有时间', '……？　已经没有时间')],
    '238': [('话。他来回', '话。　他来回')],
    '286': [('御月！喂', '御月！　喂')],
}
miss = []
for k, pairs in SPACE_FIX.items():
    for old, new in pairs:
        if old not in fix[k]:
            miss.append((k, old))
        else:
            fix[k] = fix[k].replace(old, new, 1)
if miss:
    print('空格替换未命中:', miss)
    raise SystemExit(1)

# 日文行以「……。」结尾、译文行只写「……」时，自动补回句号
changes = 0
for k, zh in fix.items():
    jp = queue[int(k) - 1]
    a = re.split(r'\r?\n', jp)
    b = re.split(r'\r?\n', zh)
    if len(a) != len(b):
        continue
    newb = []
    changed = False
    for x, y in zip(a, b):
        if x.rstrip().endswith('……。') and y.rstrip().endswith('……') and not y.rstrip().endswith('……。'):
            y = y + '。'
            changed = True
        newb.append(y)
    if changed:
        fix[k] = '\r\n'.join(newb)
        changes += 1

bad = []
for k, zh in fix.items():
    jp = queue[int(k) - 1]
    a = re.split(r'\r?\n', jp)
    b = re.split(r'\r?\n', zh)
    if len(a) != len(b):
        bad.append((k, '行数 %d!=%d' % (len(b), len(a))))
        continue
    over = [(x, y) for x, y in zip(a, b) if len(y) > len(x)]
    if over:
        bad.append((k, '超长 %d>%d' % (len(over[0][1]), len(over[0][0]))))
        continue
    if not zh.strip():
        bad.append((k, '空译文'))

if bad:
    print('自检失败:', bad[:20])
    raise SystemExit(1)

json.dump(fix, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('已生成 fix_%s.json %d 条，变更 %d 条（含空格 %d）' % (NAME, len(fix), changes + len(SPACE_FIX), len(SPACE_FIX)))
