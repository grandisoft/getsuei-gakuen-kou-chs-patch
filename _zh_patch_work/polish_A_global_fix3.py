# -*- coding: utf-8 -*-
"""全局修订 A_global_fix3：单引号‘’统一为『』，并补掉最后一处未闭合的《》。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_global_fix3'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

state = json.load(open(SF, encoding='utf-8'))

PAIRS = [
    ('否定『<ruby>闇の蜃気楼<シャドウミラージュ/ruby>』を否定するなら、\r\n……それは、俺を否定するのと同じだ……！',
     None),
]

queue = []
fix = {}
handled = set()
for jp, v in state.items():
    if '《' in v and '》' not in v:
        nv = v.replace('《', '『')
        queue.append(jp)
        handled.add(jp)
        fix[str(len(queue))] = nv

for jp, v in state.items():
    if jp in handled:
        continue
    if '‘' not in v and '’' not in v:
        continue
    nv = v.replace('‘', '『').replace('’', '』')
    if nv != v:
        queue.append(jp)
        handled.add(jp)
        fix[str(len(queue))] = nv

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
        continue
    if re.search(r'[“”‘’「」《》]', zh):
        bad.append((k, '仍含中文引号/书名号'))

if bad:
    print('自检失败:')
    for x in bad:
        print(' ', x)
    raise SystemExit(1)

json.dump(queue, open(QF, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(fix, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('已生成 %s：%d 条' % (NAME, len(fix)))
