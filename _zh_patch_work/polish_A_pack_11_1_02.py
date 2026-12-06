# -*- coding: utf-8 -*-
"""生成 text_11_1-02_er 的 A 线校润 fix 文件（带行数/长度自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_11_1-02_er'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

OVERRIDE = {
    '22': '……浩前辈？　怎么一脸难色',
    '27': '…………。\r\n也许还是先确认一下比较好。',
    '56': '诶……？　这、这个……？',
    '57': '我给你想了选举海报\r\n怎么样？　有中意的就好',
    '63': '嗯？　当然啊？\r\n啊，字丑就请包涵了',
    '75': '正好！　不肖麻生皐月\r\n从今天起让我帮英理同学做事！',
    '109': '那只是嘴歪着而已啦～\r\n要这样，『咧——』！　笑一笑～',
    '121': '吵死了！　滚开！！',
    '122': '是是……',
    '133': '啊——真是！　你怎么连笑都做不到！\r\n笨拙也该有个度吧！',
    '141': '说别人说得那么起劲\r\n自己当然做得到吧～？　远山前辈？',
    '143': '为什么？　我可不像前辈说的\r\n那样容易笑出来',
    '144': '所以我只是请你示范\r\n一下而已吧？　有什么问题？',
    '172': '诶？　不，我老实说想砍掉……\r\n还是更贴近学园的具体内容好吧？',
    '173': '不不，没那回事！　至少\r\n能拉到后援会的人吧！',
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
