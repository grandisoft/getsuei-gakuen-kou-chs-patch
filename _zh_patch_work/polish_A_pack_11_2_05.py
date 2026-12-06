# -*- coding: utf-8 -*-
"""生成 text_11_2-05_er 的 A 线校润 fix 文件（带行数/长度自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_11_2-05_er'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

OVERRIDE = {
    # 日文原文 6 处全角空格，译文全部缺失，逐处补回
    '4': '御月才没那么重！　……虽然想这么说。\r\n可一直背着负重走，实在到极限了。',
    '15': '嗯？　怎么了？',
    '35': '你知道吗……？　天空，是家人哦。',
    '118': '鬼屋？　说起来，以前佐藤说过……。',
    '121': '从这里看，正好在对面的山进去一点，\r\n樱之原……对吧？　爬上去那一带。',
    '123': '是吗？　我没见过。',
    # [067] 日文「――――」四破折号，与邻条 [068][069] 统一
    '67': '————只是条兽道啊？',
    # 省略号句号贴合原文
    '73': '…………。\r\n仔细看，草丛里隐约有一条路。',
    '97': '…………。\r\n没有回应。',
    '101': '…………。\r\n果然，哪里都没有……。',
    # 表达优化
    '105': '还是说，我现在看到的是幻象……？',
}
fix.update(OVERRIDE)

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
print('已生成 fix_%s.json %d 条，变更 %d 条' % (NAME, len(fix), len(OVERRIDE)))
