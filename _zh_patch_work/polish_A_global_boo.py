# -*- coding: utf-8 -*-
"""全局统一「ぶー」类拟声词的译法：残留的「布」改为「噗」。

背景：双邑剛的口癖「ぶー」在 state 中混用 布/噗/呜/嘟，
统计以「噗」为主流，故将残留的「布」统一改为「噗」（等长替换，不改行数）。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SF = os.path.join(HERE, 'ui_zh', '_state.json')
QOUT = os.path.join(HERE, 'polish', 'queue_A_global_boo.json')
FOUT = os.path.join(HERE, 'polish', 'fix_A_global_boo.json')

state = json.load(open(SF, encoding='utf-8'))

queue = []
fix = {}
hits = []
for jp, zh in state.items():
    if 'ぶ' not in jp or '布' not in zh:
        continue
    a = re.split(r'\r?\n', jp)
    b = re.split(r'\r?\n', zh)
    if len(a) != len(b):
        continue
    nb = [y.replace('布', '噗') for y in b]
    if nb == b:
        continue
    if any(len(y) > len(x) for x, y in zip(a, nb)):
        print('跳过（超长）:', repr(zh))
        continue
    queue.append(jp)
    fix[str(len(queue))] = '\r\n'.join(nb)
    hits.append((zh, '\r\n'.join(nb)))

if not hits:
    print('无需要修改的条目')
    raise SystemExit(0)

print('=== 改动明细 %d 条 ===' % len(hits))
for old, new in hits:
    print('  OLD:', repr(old))
    print('  NEW:', repr(new))

json.dump(queue, open(QOUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(fix, open(FOUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('已生成 queue/fix_A_global_boo.json %d 条' % len(queue))
