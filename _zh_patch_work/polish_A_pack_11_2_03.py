# -*- coding: utf-8 -*-
"""生成 text_11_2-03_er 的 A 线校润 fix 文件（带行数/长度自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_11_2-03_er'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

OVERRIDE = {
    # 日文原文 14 处全角空格，译文全部缺失，逐处补回
    '28': '御月？　怎么了？',
    '29': '喂，怎么了！？　没事吧！？',
    '34': '你身体不舒服吧？　我过去，\r\n你乖乖待着，明白吗！？',
    '48': '——哇啊！？　是爷爷啊……\r\n吓我一跳，别吓我啊。',
    '53': '诶？　是吗？\r\n明明这么晴朗……',
    '56': '咦？　爷爷……？',
    '110': '那持有那把刀的人就是凶手……？\r\n御月，你知道！？　那个人……？',
    '121': '嗯？　有人来了？',
    '127': '躲进这个房间！　绝对不许出来！',
    '137': '——诶？　怎么知道我名字……',
    '140': '诶……？　不，我一直一个人啊……？',
    '144': '……雄喜？　在吗？',
    '159': '诶？　啊，知、知道了……',
    '163': '诶……？　可你刚才的话……',
    # [063] 日文首行「…………。」带句号
    '63': '…………。\r\n……没事的吧？',
    # 断句与指代澄清
    '85': '过了一会儿御月坐下，\r\n神色一正，终于开口。',
    '96': '对手是能一击刺中双邑前辈唯一弱点的达人，\r\n所以双邑前辈很可能是用能力战斗的。',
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
