# -*- coding: utf-8 -*-
"""生成 text_11_1-04_er 的 A 线校润 fix 文件（带行数/长度自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_11_1-04_er'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

OVERRIDE = {
    '9': '诶？　可、可是……\r\n对初次见面的人那样……',
    '13': '你就是传闻中的傲娇女孩吗！\r\n我就是健！　多指教！',
    '15': '佐藤，本座可是下届会长哦？　太亲近的话\r\n说不定会被停学哦',
    '18': '哼，太天真了……我的野心是！\r\n就是！　在学园里建游戏中心！！',
    '45': '虽然我是这样的人……\r\n但请各位助我一臂之力！　拜托了！',
    '51': '好！\r\n接下来就由我们亲手让御月赢下来！',
    '57': '好！　那么各位，请看这里！',
    '77': '哦，想免于停学吗？　那就去贴这海报\r\n不管哪里都要贴哦？',
    '81': '嗯！不能输给佐藤！\r\n我们也上，刚！！',
    '87': '是啊！　走吧，英理同学！',
    '114': '哈！？　不、不是！？\r\n没什么！　没什么啦——！？',
    '118': '不不不不不不。\r\n别想，我！　放空，我！！',
    '128': '咦？　咦，咦？\r\n这难道……',
    '133': '咦？　浩前辈？\r\n摆着奇怪的姿势……怎么了？',
    '134': '咳、咳！！　不，不，没什么！\r\n话说回来，怎么了麻生同学？',
    '138': '皐月同学？　怎么了？\r\n好像有什么好事呢',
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
