# -*- coding: utf-8 -*-
"""生成 text_10_6-03 的 A 线校润 fix 文件（带行数/长度自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_10_6-03'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

OVERRIDE = {
    '15': '真是的，没办法啊～\r\n喂，委员长！　要不要去游戏厅？',
    '22': '哎呀，放开我远山！　放☆开☆我～！！！\r\n本座和佐藤就是有差距！',
    '24': '…………呃，呃？',
    '27': '泉！？　才、才没有那种事！',
    '30': '佐藤，委员长和远山接下来有\r\n学生会，今天就先算了吧',
    '38': '诶……我？\r\n和佐藤君独处有点……',
    '54': '…………噗？',
    '57': '御月是在找帮忙的时机吗，\r\n时不时地留意着麻生。',
    '63': '啊呜……好、好的……\r\n对不起，浩前辈',
    '66': '诶？　……啊，嗯\r\n明白了',
    '67': '成功拉进来了，收工。',
    '74': '虽然说得有点刻薄，\r\n不过嘛，应该不是那样。',
    '77': '因为刚才副会长自己不是说了吗？\r\n说是会计的职责。',
    '105': '是吧？　副会长。',
    '129': '现任学生会长……御月大河，\r\n下个月就要毕业了。',
    '134': '从我转学来时就一直觉得不对劲了。\r\n到现在才发现，真是……',
    '142': '一直任职到毕业前夕，\r\n这个时期交接也毫不奇怪。',
    '160': '如果不能以正式形式获胜上任，\r\n就只能说还远不成熟。',
    '166': '等下？　我也算？',
    '171': '表面的学生会……普通意义上的。\r\n背后的学生会……夜晚那边的。',
    '178': '这一点，真当上了自然会有自觉……\r\n我希望这不算是太高看她。',
    '179': '明白了！　啊，顺便说一句，\r\n我会站到英理那边，你们有个数。',
    '193': '被盯上了！？　怎么会！',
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
