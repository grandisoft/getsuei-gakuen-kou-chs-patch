# -*- coding: utf-8 -*-
"""生成 text_11_2-07_er 的 A 线校润 fix 文件（带行数/长度自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_11_2-07_er'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

OVERRIDE = {
    # 日文原文 17 条全角空格（[065] 有两处），译文全部缺失，逐处补回
    '5': '去哪儿？　为了什么？',
    '9': '御月怎么样了！？　那个伪会长呢！？',
    '33': '为什么！？　她不在这里吗！？',
    '57': '要回去……？　说得真怪……\r\n她本来就不是你的东西吧',
    '65': '家人……？　哼，别逗我笑！\r\n我才是英理的家人！　你是外人，远山！',
    '77': '诶……？　这里是哪里……？\r\n我为什么会在学校里～？',
    '84': '——好！　我做！\r\n本姑娘该做什么！？',
    '89': '这里就交给我吧！　啦啦啦～♪',
    '90': '什……！？\r\n喂，住手！　一个人太乱来了！！',
    '91': '诶～？　可是我相信，只要听我唱歌，\r\n灾兽先生们一定会明白的～',
    '92': '唱歌……？　开什么玩笑，这家伙说什么！？\r\n这可不是玩，是真的会被杀……！？',
    '94': '来吧，请听和平之歌！　灾兽先生！',
    '97': '你们干吗就默默看着！！　杀了它们！！\r\n快点把那群怪物杀掉啊啊啊啊！！',
    '104': '嗯？　可你们不是想当学生会长吗？\r\n那连这点都跨不过去，我可就为难了',
    '106': '不要……我不想死……！　因、因为……！\r\n我又不是自愿生为九头龙的……！',
    '111': '怎么样？　余兴还合你意吗？',
    '118': '——来吧！　开始吧，英理！\r\n世界的破坏与创世！！',
    # 省略号句号贴合原文
    '27': '遗憾只有一件。\r\n没能让御月当上学生会长啊……。',
    '155': '…………。\r\n非常，安静……。',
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
