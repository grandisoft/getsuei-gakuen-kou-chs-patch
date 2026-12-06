# -*- coding: utf-8 -*-
"""生成 text_13_02_yk 的 A 线校润 fix 文件（带行数/长度/替换命中自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_13_02_yk'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

# 生硬表达/断句重排
OVERRIDE = {
    # [064]「異様な光景が広がっていた」译「展开了异样的景象」生硬
    '64': '御月家周围呈现出异样的景象。\r\n这些家伙是……久远院家的黑衣人？',
    # [077] 原译把「数据」拆到下一行开头，断句断裂，重排
    '77': '也就是说，雄喜的数据被潘多拉\r\n删除的可能性极高。',
}
fix.update(OVERRIDE)

# 全角空格缺失：精确片段替换
# [059] 行末的尾部空格为日文语气停顿，中文排版不加，仅补行首
SPACE_FIX = {
    '37': [('前辈？英理小姐没有弟弟', '前辈？　英理小姐没有弟弟')],
    '59': [('诶？啊，浩前辈', '诶？　啊，浩前辈')],
    '149': [('隔……离？什么叫', '隔……离？　什么叫')],
    '188': [('这样好吗？啊，当然', '这样好吗？　啊，当然')],
    '198': [('一个了结！用我自己的手', '一个了结！　用我自己的手')],
    '208': [('喂……雄喜！？怎么', '喂……雄喜！？　怎么')],
}
miss = []
for k, pairs in SPACE_FIX.items():
    for old, new in pairs:
        if old not in fix[k]:
            miss.append((k, old))
        else:
            fix[k] = fix[k].replace(old, new, 1)
if miss:
    print('替换未命中:', miss)
    raise SystemExit(1)

# 日文行以「……。」结尾、译文行只写「……」时，自动补回句号
# [073][177] 译文已与日文等长，补句号会超长，跳过
SKIP = {'73', '177'}
changes = 0
for k, zh in fix.items():
    if k in SKIP:
        continue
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
print('已生成 fix_%s.json %d 条，变更 %d 条（整段 %d + 替换 %d + 句号 %d）' % (
    NAME, len(fix), changes + len(OVERRIDE) + len(SPACE_FIX), len(OVERRIDE), len(SPACE_FIX), changes))
