# -*- coding: utf-8 -*-
"""累计一致性校验：所有 polish/queue_A_pack_*.json 对应 fix 是否已完整落入 state。

用法：
    python check_A_state.py            # 校验全部已校润包
    python check_A_state.py 14_02      # 只校验名字含该片段的包
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
state = json.load(open(os.path.join(HERE, 'ui_zh', '_state.json'), encoding='utf-8'))

filt = sys.argv[1] if len(sys.argv) > 1 else ''
total = 0
ok = 0
drift = []
miss_fix = []
for qf in sorted(glob.glob(os.path.join(HERE, 'polish', 'queue_A_pack_*.json'))):
    name = os.path.basename(qf)[len('queue_'):-len('.json')]
    if filt and filt not in name:
        continue
    ff = os.path.join(HERE, 'polish', 'fix_%s.json' % name)
    if not os.path.exists(ff):
        miss_fix.append(name)
        continue
    queue = json.load(open(qf, encoding='utf-8'))
    fix = json.load(open(ff, encoding='utf-8'))
    bad = 0
    for i, jp in enumerate(queue):
        k = str(i + 1)
        if k not in fix:
            continue
        total += 1
        cur = state.get(jp)
        if cur == fix[k]:
            ok += 1
        else:
            bad += 1
            if len(drift) < 80:
                drift.append((name, k, jp[:24], fix[k][:40], (cur or '')[:40]))
    if bad:
        print('  %-34s 漂移 %d' % (name, bad))

print('累计 %d 条，一致 %d 条，漂移 %d 条' % (total, ok, total - ok))
if miss_fix:
    print('缺少 fix 文件的队列:', miss_fix)
for d in drift:
    print('  DRIFT %s[%s] jp=%r fix=%r state=%r' % d)
