# -*- coding: utf-8 -*-
"""生成 text_10_6-04 的 A 线校润 fix 文件（带行数/长度自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_10_6-04'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

OVERRIDE = {
    '1': '至今与灾兽的战斗都只是险胜。',
    '2': '可对方也有新型、协同之类的，\r\n偶尔会展现出有组织的行动。',
    '32': '协作提升、随机应变，见鬼去吧！\r\n这从一开始就是多大的劣势啊！',
    '41': '结果薙刀太重挥不动，\r\n情急之下就先这样了。',
    '46': '在等待训练开始信号的间隙，\r\n副会长负责说明了作战计划。',
    '51': '也就是让我当弃子？　嗯，\r\n反正看着也帮不上忙，无所谓了。',
    '71': '哪里啊！？\r\n骗人！　你骗人！',
    '84': '副会长说，那时委员长会顺势攻来，\r\n她能立刻处理掉。',
    '88': '说实话，只要能那样争取三秒，\r\n好像挺有把握的？　这位副会长。',
    '113': '什么？　我们完全不明白啊，副会长。',
    '126': '自己的话没被相信，\r\n麻生明显沮丧起来。',
    '135': '诶？　啊，是……可是……',
    '139': '我这么想着，朝门伸出手……',
    '140': '……！？　不可以！',
    '141': '副会长转过身来，声音响起。\r\n下一瞬间——。',
    '143': '笨蛋！　突击啊啊啊啊啊啊啊啊啊！',
    '144': '什么！？',
    '153': '哦哦！？　什……什么啊啊啊啊！？',
    '157': '被正中剑突的委员长，\r\n翻着白眼昏了过去。',
    '176': '哈、哈诶……',
    '207': '麻生！　净天眼！',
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
