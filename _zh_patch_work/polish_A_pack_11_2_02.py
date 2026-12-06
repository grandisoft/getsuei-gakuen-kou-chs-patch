# -*- coding: utf-8 -*-
"""生成 text_11_2-02_er 的 A 线校润 fix 文件（带行数/长度自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_11_2-02_er'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

OVERRIDE = {
    # 日文原文 6 处全角空格，译文全部缺失，逐处补回
    '26': '诶？　喂，选举活动怎么办！？',
    '43': '对了，我之后也有事想问你。\r\n今天可别跑了？　那就这样。',
    '71': '童话……？　那是指——',
    '107': '拜托，刚……睁开……眼睛……！\r\n别把本座丢下……！　回答我，刚！！',
    '165': '…………？\r\n咦？　说起来……。',
    '168': '恭一郎？　有人看到他吗？',
    # [054] 日文「――」为双破折号，译文仅单个「—」
    '54': '——后堂前辈！',
    # 轻微润色
    '51': '安静的夜晚。\r\n御月此刻，正过着怎样的时光呢。',
    '76': '后堂前辈蹬地，从屋顶头朝下……\r\n坠下，在下面漂亮地落地了。',
    '164': '可恶……脑子里难受得很。\r\n无情的现实在搅乱我的脑子……。',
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
