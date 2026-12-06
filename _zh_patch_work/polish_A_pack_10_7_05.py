# -*- coding: utf-8 -*-
"""生成 text_10_7-05 的 A 线校润 fix 文件（带行数/长度自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_10_7-05'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

OVERRIDE = {
    '22': '是因为每天都过得这么充实吗。\r\n假日才会觉得这么无聊。',
    '69': '喂……！？　那、那个，远山……嗯嗯！\r\n那、那个……您是不是认错人了呢？',
    '74': '你、你好像搞错了什么哦～\r\n哦呵呵，我可不叫御月英理这种名字哦？',
    '86': '『赢得选举的100条规则』？\r\n那本你要买？',
    '92': '我觉得，这没什么好藏着\r\n或害羞的吧？',
    '105': '嗯？　说起来……几乎每天都\r\n见面嘛，那种程度当然分得出。',
    '107': '…………？\r\n这家伙怎么了？　和平时有点不一样？',
    '132': '毕竟是御月啊？　怎么会不在意。',
    '140': '我知道。\r\n御月为了这座城，赌上了多少性命。',
    '162': '你在那种情况下，在那样强势的立场，\r\n还想一个人扛起学生会长选举……。',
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
