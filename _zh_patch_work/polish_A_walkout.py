# -*- coding: utf-8 -*-
"""全局清理：把残留的「走了起来」统一为「迈开步子」，并修正主客颠倒误译。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_walkout'
SF = os.path.join(HERE, 'ui_zh', '_state.json')
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

state = json.load(open(SF, encoding='utf-8'))
keys = [k for k, v in state.items() if '走了起来' in v]
# 固定顺序以便行号稳定
keys.sort()

NEW = {
    'その間にも阿式はゆっくり、あの男子に\r\n吸い込まれるようにして歩き出していた。':
        '与此同时，阿式已慢慢朝那男生\r\n像被吸过去一样迈开步子。',
    'そんな光景を前に、俺はひとり歩き出した。':
        '面对那样的景象，我一个人迈开了步子。',
    'ルルは満足そうに頷くと、\r\nさらにゆっくり歩き出し……。':
        '露露满意地点点头，\r\n然后又慢慢地迈开步子……',
    '俺と瀬川は、ゆっくりと歩き出した後堂先輩の\r\n脇に控える形で、あとに続いた。':
        '我和濑川跟在慢慢迈开步子的\r\n后堂前辈身侧，随后跟上。',
}

fix = {}
bad = []
for i, jp in enumerate(keys):
    zh = NEW.get(jp, state[jp].replace('走了起来', '迈开步子'))
    a = re.split(r'\r?\n', jp)
    b = re.split(r'\r?\n', zh)
    if len(a) != len(b):
        bad.append((i + 1, '行数 %d!=%d' % (len(b), len(a))))
        continue
    over = [(x, y) for x, y in zip(a, b) if len(y) > len(x)]
    if over:
        bad.append((i + 1, '超长 %d>%d' % (len(over[0][1]), len(over[0][0]))))
        continue
    fix[str(i + 1)] = zh

if bad:
    for k, why in bad:
        print('[%s] %s' % (k, why))
    raise SystemExit(1)

json.dump(keys, open(QF, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(fix, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('已生成 queue/fix %s，共 %d 条' % (NAME, len(fix)))
for k, jp in enumerate(keys, 1):
    print('[%d] %s' % (k, fix[str(k)].replace('\r\n', ' ⏎ ')))
