# -*- coding: utf-8 -*-
"""生成 text_11_2-06_er 的 A 线校润 fix 文件（带行数/长度自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_11_2-06_er'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

OVERRIDE = {
    # 日文原文全角空格缺失（[023] 已正确，无需改）
    '32': '走吧，御月！　去月英学园！',
    '40': '……为什么？　原来，是问为什么吗。\r\n当然了……为了成就目的。',
    '64': '顺手……？　顺手怎么了……！？\r\n哥哥……在哪里……！？',
    '74': '嗯？　怎么了？　再坦率点高兴吧，英理。\r\n这是哥哥给你的最后一份礼物哦？',
    '78': '冷静点御月！　怎么了……喂！！',
    # 表达优化与标点贴合原文
    '71': '那就是你哥哥。\r\n不过，已经只是一团血肉。',
    '84': '不行，要是我在这里失去意识…………。\r\n御月，就……………………。',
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
