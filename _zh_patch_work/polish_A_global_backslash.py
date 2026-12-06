# -*- coding: utf-8 -*-
"""全局修订 A_global_backslash：清掉译文里混入的字面「\n」「\」并修正被截断的省略号。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_global_backslash'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

PAIRS = [
    # 字面「\n」会原样显示在游戏里
    ('御月を背負って帰って来たあの日。\r\n突然廃墟になってしまった家。',
     '那一天背着御月回来的日子。\r\n突然变成废墟的房子。'),
    ('その目は氷の如く冷たい。\r\nまるで俺の身体ごと時間を止められてるみたいだ。',
     '那双眼睛冷得如同冰一般。\r\n仿佛连我的身体都被时间冻结了一样。'),
    # 这条还把「不……」拆到了两行，一并修好
    ('いっそ、後堂先輩にタイマンでも申し込むとか。\r\nいや……出来れば時間も無駄にはしたくないしな。',
     '干脆，去向后堂前辈单挑怎么样。\r\n不……如果可以的话，也不想浪费时间。'),
    # 顺带把半角「...」改成中文省略号
    ('それをマスターである彼が知らない筈はありません\r\nどうも彼の行動には……裏があるような気がしますね',
     '作为大师的他不可能不知道这件事。\r\n总觉得他的行为……好像有什么暗面。'),
    ('確かに俺は無力だ。\r\n結局世界の事情や運命に振り回されてばかりだ。',
     '确实我很无力。\r\n到头来，我总是被世界的状况和命运所摆布。'),
    ('何十人もいる警備員が全員。\r\nそれも、立ったまま爆睡している。',
     '好几十名保安全部都在。\r\n而且，还都是站着睡得很熟。'),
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
    if '\\' in zh:
        bad.append((k, '仍含反斜杠'))

if bad:
    print('自检失败:', bad)
    raise SystemExit(1)

json.dump(queue, open(QF, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(fix, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('已生成 %s：%d 条' % (NAME, len(fix)))
