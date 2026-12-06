# -*- coding: utf-8 -*-
"""全局统一双邑剛的口癖「ぶー」为「噗」。

state 中纯拟声条目共 31 条，混用 噗/嘟/呜/咕/呼噜，
按多数统一为「噗」，并顺带修正个别与日文省略号不一致的条目。
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SF = os.path.join(HERE, 'ui_zh', '_state.json')
QOUT = os.path.join(HERE, 'polish', 'queue_A_global_boo2.json')
FOUT = os.path.join(HERE, 'polish', 'fix_A_global_boo2.json')

MAP = {
    'ぶー……？': '噗……？',
    'ぶ……？': '噗……？',
    'ぶ、ぶー……': '噗、噗……',
    'ぶ、ぶー！': '噗、噗—！',
    '……ぶー': '……噗',
    'ぶ、ぶー…………？': '噗、噗……？',
    'ぶー！？': '噗！？',
    'ぶ、ぶー': '噗噗——',
    'ぶ……、ぶぶぶーぶぶ？': '噗……噗噗噗——噗噗？',
    'ぶー': '噗。',
    '…………ぶー？': '……噗？',
    'ぶー、ぶぶー！': '噗——，噗噗…',
    'ぶー！　ぶーーー！': '噗！　噗———！',
    'ぶーー！': '噗——！',
    'ぶ……ぶー？': '噗……噗？',
    'ぶ、ぶぶぶー！': '噗、噗噗噗！',
    'ぶ、ぶー？': '噗……噗？',
    'ぶー、ぶぶぶー……ぶぶー？': '噗——，噗噗噗——，噗噗？',
}

state = json.load(open(SF, encoding='utf-8'))

queue = []
fix = {}
for jp, zh in MAP.items():
    if jp not in state:
        print('未在 state 中找到:', repr(jp))
        continue
    if len(zh) > len(jp):
        print('超长，跳过:', repr(jp), repr(zh))
        continue
    if state[jp] == zh:
        continue
    queue.append(jp)
    fix[str(len(queue))] = zh
    print('  %r  %r -> %r' % (jp, state[jp], zh))

if not queue:
    print('无需改动')
    raise SystemExit(0)

json.dump(queue, open(QOUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(fix, open(FOUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('已生成 queue/fix_A_global_boo2.json %d 条' % len(queue))
