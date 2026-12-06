# -*- coding: utf-8 -*-
"""生成 text_10_7-07 的 A 线校润 fix 文件（带行数/长度自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_10_7-07'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

OVERRIDE = {
    '10': '别替英理担心，远山。\r\n她比你想象的强得多。',
    '23': '空气，变了。\r\n那是贴在皮肤上的独特气息。',
    '31': '会长毫无防备地迈开步子。\r\n……朝着它们的方向。',
    '36': '但阿式那个不是人类能做到的。\r\n那已经不是能力的问题——',
    '37': '可是，会长是人。\r\n虽是超人中的超人。',
    '39': '会长！　请回来！！',
    '48': '双手左右展开，像打拍子般轻挥刀，\r\n那副走在死地的模样宛如交响乐团的指挥。',
    '52': '哇哈哈哈！　很好！　再哭大声点！\r\n你们哭得越凶，这座城就下越多的雨！！',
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
        bad.append((k, '空'))
if bad:
    for k, why in bad:
        print('[%s] %s' % (k, why))
        print('  JP:', queue[int(k) - 1].replace('\r\n', ' ⏎ '))
        print('  ZH:', fix[k].replace('\r\n', ' ⏎ '))
    raise SystemExit(1)

json.dump(fix, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('已生成 %s %d 条，变更 %d 条' % (os.path.basename(OUT), len(fix), len(OVERRIDE)))
