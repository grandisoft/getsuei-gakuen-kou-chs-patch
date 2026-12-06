# -*- coding: utf-8 -*-
"""生成 text_10_6-06 的 A 线校润 fix 文件（带行数/长度自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_10_6-06'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

OVERRIDE = {
    '2': '醒来时真够惨，一身冷汗。\r\n最糟的早晨。',
    '21': '不不，那可不好笑！\r\n可恶！　把我的道歉还来！',
    '32': '什么啊！？　有点过分吧！？\r\n人家难得坦率地感谢你！',
    '42': '啊……浩前辈～！\r\n早上～～好～～！',
    '47': '……呃，英理学姐怎么了？　难道……\r\n是想向浩前辈道谢却失败了？',
    '48': '哇……！？　我、我才没生气呢！\r\n没什么……我才不认识那种人！',
    '49': '哦哦～？　说中了？　呵呵，这个这个～！\r\n英理学姐真是个别扭的人啊～',
    '50': '不、不是啦！　别这样皐月！\r\n别说奇怪的话！',
    '54': '左右颜色不同的漂亮……又神秘的眼睛，\r\n让我不由心跳加速。',
    '55': '皐、皐月？　那双眼睛……',
    '57': '浩前辈！　昨天，\r\n真的非常感谢您！',
    '61': '谁？　当然是副会长。\r\n问了也是多余。',
    '65': '那个是，那个，怎么说呢……\r\n啊、啊哈哈！　对、对不起……',
    '67': '嗯？　我本来是想逗她笑的，\r\n难道被当成讽刺了？',
    '70': '哎呀哎呀～？　\r\n英理学姐，你该不会是在吃醋吧～？',
    '83': '…………我会处理。\r\n各种事，谢谢你。',
    '93': '我忍不住嘴角上扬。',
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
