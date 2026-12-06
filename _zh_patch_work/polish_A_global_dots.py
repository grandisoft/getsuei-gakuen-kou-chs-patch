# -*- coding: utf-8 -*-
"""全局修订 A_global_dots：把混入的半角「...」「.」统一为中文省略号，并修掉几条明显的机翻残留。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_global_dots'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

PAIRS = [
    # 「無駄よ」= 没用的，原译“太浪费了”偏离；半角「......」统一为「……」
    ('無駄よ……時間が来たら、私は消えるわ\r\nもうこの私は、死んでるから',
     '没用的……时间一到，我就会消失\r\n毕竟现在的我已经死了。'),
    # 原文含「⟨ 把它设为0⟩」机翻占位残留；「大河様」误作「大牙大人」
    ('<ruby>如何様<いかよう/ruby>にするも、大河様の自由です\r\n全員、皆殺しにしましょう……我らが復讐のために',
     '要怎么做都由大河大人决定\r\n把所有人都杀光……为了我们的复仇'),
    # 「いいんだ」= 算了/无所谓了，不是“这样可以吗”；「終わってしまう」是陈述不是疑问
    ('でも、もう……いいんだ…………\r\nどうせもう……全部、終わってしまう……',
     '可是，已经……算了吧…………\r\n反正已经……全都要结束了……'),
    ('そう、あの学園長のように……。\r\nその事を考えると、迂闊に飛び込む事は出来ない。',
     '是的，就像那位学园长一样……。\r\n一想到那件事，就无法轻率地跳进去。'),
    ('あの偽物野郎じゃない。\r\nまるで、女の子の声みたいな……。',
     '不是那个冒牌货。\r\n简直像是女孩子的声音……。'),
    ('…………。\r\n自分で喋っていて、ふと思う。',
     '…………。\r\n自己说着话，突然一想。'),
]

state = json.load(open(SF, encoding='utf-8'))
queue = []
fix = {}
for i, (jp, zh) in enumerate(PAIRS, 1):
    if jp not in state:
        print('日文键未找到:', repr(jp))
        raise SystemExit(1)
    queue.append(jp)
    fix[str(i)] = zh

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
    if '...' in zh:
        bad.append((k, '仍含半角省略号'))

if bad:
    print('自检失败:', bad)
    raise SystemExit(1)

json.dump(queue, open(QF, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(fix, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('已生成 %s：%d 条' % (NAME, len(fix)))
