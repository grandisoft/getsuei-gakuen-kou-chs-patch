# -*- coding: utf-8 -*-
"""生成 text_11_2-04_er 的 A 线校润 fix 文件（带行数/长度自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_11_2-04_er'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

OVERRIDE = {
    # 日文原文 15 处全角空格，译文全部缺失，逐处补回
    '40': '……咦？　本该在旁边的御月，\r\n不知何时不见了。',
    '43': '喂！　你没事吧！？',
    '110': '御月！　你没事吧！？',
    '123': '委员长！　麻生！　听得到吗！？',
    '125': '可恶！　偏偏这时候通讯器坏了！',
    '128': '远山！　你听得到吗！？',
    '129': '副会长！　太好了，接通了！\r\n御月出大事了！',
    '148': '啊——我知道了！　那不背了……',
    '153': '真的会掉！　喂，你这家伙！！',
    '159': '呜噢噢噢！？　开、开玩笑的！\r\n笨蛋，别乱动！　真会掉的！！',
    '237': '糟了！　我忘了御月还在背上！\r\n我真是笨蛋……麻生是御月的好友啊！',
    '243': '别去！　不能过去！\r\n冷静点……拜托！！',
    '264': '不会吧……？　那么，你是说\r\n会长在杀大家？',
    '280': '英理！　没事吧！？\r\n到底发生了什么……！？',
    '311': '诶……！？　那副会长呢！？',
    # 断句与语义修正
    '5': '双邑是我们重要的伙伴……不，是家人。\r\n大家都一样痛。',
    '17': '因为是九头龙。因为是能力者。\r\n因为是学生会。我想各有各的理由。',
    '18': '但也许我想错了。',
    '30': '…………。\r\n说起来，她的身体怎么样了。',
    '201': '因为我还以为你怀着\r\n我想象不了的了不起信念在战斗。',
    '245': '可御月不管不顾，在我怀里\r\n挣扎，想挣脱我。',
    '277': '忽然，副会长发现我身后\r\n有什么，停住了话。我也转过身去。',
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
