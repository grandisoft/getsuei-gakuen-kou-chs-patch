# -*- coding: utf-8 -*-
"""生成 text_10_6-05_1 的 A 线校润 fix 文件（带行数/长度自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_10_6-05_1'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

OVERRIDE = {
    '2': '死亡的可能性，清晰地近在咫尺。',
    '11': '而且先不说我们，正在训练的\r\n会长和御月应该没拿武器……刀具。',
    '17': '……不在？　不会吧？',
    '24': '副会长！　你在哪！？　在哪！？\r\n听得到就回来！',
    '29': '怎么了？　看到了什么？',
    '31': '好像有四个像灾兽的气息……\r\n移动的人的反应……一个都没有。',
    '38': '好像就是它在干扰我的视线……',
    '47': '关于灾兽的那些常识性\r\n『规则』，最好认为已经崩坏了。',
    '68': '太好了！　你没事！',
    '77': '诶？　那个…………！？',
    '87': '不对吧？　求你了，告诉我不是。\r\n希望只是被操纵之类的情况。',
    '100': '打中了？　不会吧？',
    '106': '与御月对峙的我，感到一阵违和感。',
    '126': '麻生！　\r\n你知道这是怎么回事吗！？',
    '131': '应该……没看错……',
    '163': '英理学姐！　住手——！',
    '165': '什……什么？　刚才那是……',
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
