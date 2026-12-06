# -*- coding: utf-8 -*-
"""生成 text_11_1-05_er 的 A 线校润 fix 文件（带行数/长度自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_11_1-05_er'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

OVERRIDE = {
    '16': '远山！　这到底是……！？',
    '42': '…………太过分',
    '52': '咦？　前辈们都在……\r\n在这种地方做什么呢？',
    '57': '哎呀哎呀哎呀？　那儿烧着的难道是\r\n学生会长的妹妹的海报吗——？',
    '66': '诶？　为什么我们要做那么绕弯的事？',
    '67': '可是？　这样不就明白了吗\r\n她根本没资格参选。',
    '82': '还有一件，那些多余的暗中动作\r\n别让御月知道……是吧',
    '83': '对！　不能给我们家傲娇公主\r\n添多余的负担',
    '117': '你看吧！　我的意见！　这里重要！',
    '126': '……嗯？　那我们复印的这些海报\r\n结果都是白费了……？',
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
