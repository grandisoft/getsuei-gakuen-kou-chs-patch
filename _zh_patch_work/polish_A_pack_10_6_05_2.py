# -*- coding: utf-8 -*-
"""生成 text_10_6-05_2 的 A 线校润 fix 文件（带行数/长度自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_10_6-05_2'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

OVERRIDE = {
    '2': '噗？　噗—噗！',
    '8': '麻生抱着头，像要哭出来似的，\r\n瘫坐在地上。',
    '18': '喂！　双邑，你没事吧！？',
    '19': '哎呀？　那声音是远山浩先生吗？\r\n好久不见了……我是久远院朱音。',
    '20': '学园长！？　为什么学园长会\r\n用双邑的手机打给麻生？',
    '22': '诶？　啊，她在是在……\r\n不过现在，她好像不太能说话。',
    '34': '不，等等，我刚才说得太轻描淡写，\r\n但等一下。',
    '38': '哈？　为什么麻生会知道那种事……',
    '46': '哈？　你在说什么……',
    '50': '增援？　诶，什么，能过来吗？\r\n可是现在这座校舍……',
    '56': '我在低着头的麻生面前跪下，\r\n凑近看她的脸。',
    '78': '为什么要道歉？　\r\n谁都会有一两个秘密吧。',
    '90': '啊啊，可恶。',
    '127': '总觉得非常内疚。',
    '190': '虽然还稍微能感到她在勉强自己。',
    '197': '哟，学园长拜托我来的吧？\r\n转校生和眼镜妹，也让本大爷加入吧！',
    '201': '怎么了怎么了？　一脸苦相。\r\n救世主大人登场了哦？　再多感动一点啊。',
    '204': '啊？　无聊……这种麻烦的力量，\r\n用气势弹回去不就行了！',
    '217': '呃，哇！？\r\n妹妹！？　你没事吧！',
    '225': '我还不想死。\r\n虽是事实，但先暂且把罪推给了灾兽。',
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
