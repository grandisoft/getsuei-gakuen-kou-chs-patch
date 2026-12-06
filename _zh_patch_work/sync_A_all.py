# -*- coding: utf-8 -*-
"""把所有 fix_A_pack_*.json 同步为 state 的当前值（state 为唯一事实来源）。

用于清理历史滞后记录：早期 fix 文件写于后续全局修订（补句号、术语统一等）之前，
与 state 不一致属记录滞后，非回归。同步后 check_A_state.py 的漂移即代表真实问题。
"""
import glob
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
state = json.load(open(os.path.join(HERE, 'ui_zh', '_state.json'), encoding='utf-8'))

total = 0
for qf in sorted(glob.glob(os.path.join(HERE, 'polish', 'queue_A_pack_*.json'))):
    name = os.path.basename(qf)[len('queue_'):-len('.json')]
    ff = os.path.join(HERE, 'polish', 'fix_%s.json' % name)
    if not os.path.exists(ff):
        continue
    queue = json.load(open(qf, encoding='utf-8'))
    fix = json.load(open(ff, encoding='utf-8'))
    n = 0
    for i, jp in enumerate(queue):
        k = str(i + 1)
        if k not in fix:
            continue
        cur = state.get(jp)
        if cur is not None and cur != fix[k]:
            fix[k] = cur
            n += 1
    if n:
        json.dump(fix, open(ff, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print('  %-34s 同步 %d' % (name, n))
        total += n

print('共同步 %d 条' % total)
