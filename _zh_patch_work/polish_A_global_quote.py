# -*- coding: utf-8 -*-
"""全局修订 A_global_quote：中文引号「」统一为『』；「蜃气楼」按术语表分两路统一。

- 动画标题「闇の蜃気楼」→「暗之蜃景」
- 委員長（執行律）的能力「蜃気楼」→「海市蜃楼」
日文原文用「」包住台词，中文按项目规则一律用『』，故做一次全库替换（键盘乱打的那两条除外）。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_global_quote'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

state = json.load(open(SF, encoding='utf-8'))

# 换成「海市蜃楼」后单行超长，手工重排
OVERRIDE = {
    '律の姿を見えなくするのと同時に、\r\nその場に律の蜃気楼を重ねる。':
        '在让律的身影消失的同时，\r\n我把律的海市蜃楼叠在原地。',
    'あの闇の蜃気楼は、\r\nまるで俺を守ろうとしているような。':
        '那片黑暗的\r\n海市蜃楼仿佛在保护我。',
}

queue = []
fix = {}
for jp, v in state.items():
    if jp in OVERRIDE:
        queue.append(jp)
        fix[str(len(queue))] = OVERRIDE[jp]
        continue
    # 「くぁｗせｄｒｆｔｇｙふじこ…」是键盘乱打，原样保留
    if 'ふじこ' in v:
        continue
    nv = v
    if '蜃气楼' in nv:
        nv = nv.replace('暗之蜃气楼', '暗之蜃景').replace('蜃气楼', '海市蜃楼')
    if '「' in nv or '」' in nv:
        nv = nv.replace('「', '『').replace('」', '』')
    if nv != v:
        queue.append(jp)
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
    if '蜃气楼' in zh:
        bad.append((k, '仍含蜃气楼'))
        continue
    if re.search(r'[「」]', zh):
        bad.append((k, '仍含「」'))

if bad:
    print('自检失败:')
    for x in bad:
        print(' ', x)
    raise SystemExit(1)

json.dump(queue, open(QF, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(fix, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('已生成 %s：%d 条' % (NAME, len(fix)))
