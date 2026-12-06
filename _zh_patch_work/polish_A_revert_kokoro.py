# -*- coding: utf-8 -*-
"""统一「心の負荷」译法为「心里的负担」。

此前 14_02 两处被我改成「心的负担」，但全库统计「心里的负担」8 处、
「心的负担」仅我改的 2 处，应以多数为准回退。
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_14_02_rr'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
FF = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')

queue = json.load(open(QF, encoding='utf-8'))
fix = json.load(open(FF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))

PATCH = {
    '80': ('那份心的负担', '那份心里的负担'),
    '247': ('意志、心的负担之类的东西', '意志、心里负担之类的东西'),
}

miss = []
for k, (old, new) in PATCH.items():
    if old not in fix[k]:
        miss.append((k, old))
    else:
        fix[k] = fix[k].replace(old, new, 1)
if miss:
    print('未命中:', miss)
    raise SystemExit(1)

json.dump(fix, open(FF, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for k in PATCH:
    print('[%s] %r' % (k, fix[k]))
print('已回退 %d 条' % len(PATCH))
