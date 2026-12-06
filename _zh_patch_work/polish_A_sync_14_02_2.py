# -*- coding: utf-8 -*-
"""同步 text_14_02_2_rr 的 fix 文件到 state 中较新的校润结果。

背景：text_14_02_rr（完整包）与 text_14_02_2_rr（拆分包）共享部分日文键，
完整包上的改进（[39] 那样的确信 / [48] 命运悲惨 / [80] 心的负担 / [122] 状态的阿式）
已写入 state，导致拆分包 fix 文件滞后。此处以 state 为准回填，
并修正 [122] 引入的双重「的」。
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_14_02_2_rr'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
FF = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')

queue = json.load(open(QF, encoding='utf-8'))
fix = json.load(open(FF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))

SYNC = ['30', '39', '72', '116']
for k in SYNC:
    jp = queue[int(k) - 1]
    fix[k] = state[jp]

# 修正双重「的」：「消除坏掉状态的阿式的佐藤和田中」→「消除处于坏掉状态的阿式的」
old = '消除坏掉状态的阿式的'
new = '消除处于坏掉状态的阿式的'
if old not in fix['116']:
    print('未命中:', repr(fix['116']))
    raise SystemExit(1)
fix['116'] = fix['116'].replace(old, new, 1)

json.dump(fix, open(FF, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('已同步 %d 条并修正 [116]：' % len(SYNC))
for k in SYNC:
    print('  [%s] %r' % (k, fix[k]))
