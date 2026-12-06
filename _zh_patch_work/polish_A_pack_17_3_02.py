# -*- coding: utf-8 -*-
"""生成 text_17_3-02_ky 的 A 线校润 fix 文件（303 条，第 17 章 3-2 节，浩拦截濑川、濑川背景揭露与联络后堂）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_17_3-02_ky'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

CRLF = chr(13) + chr(10)

CRLF = chr(13) + chr(10)

REPLACE = {
    # 「駆け出し」= 追上去
    '3': [('一看见那身影，我就冲出去拼命喊。', '一看见那身影，我就追上去拼命喊。')],
    # 「迫る」= 纠缠；旁人敬称「御月小姐」
    '23': [('那个人不是也对御月同学动手动脚吗？', '那个人不是也对御月小姐纠缠过吗？')],
    # 「社会的地位」= 社会地位
    '24': [('我的社会评价太危险了！？', '我的社会地位岌岌可危了！？')],
    # 「危機と聞いて」
    '38': [('听说可爱的女孩有危机！', '听说可爱的女孩陷入危机！')],
    # 「社会的にピンチ」= 社会性死亡
    '99': [('虽然因为你会传出社会性危机的谣言，', '虽然你会让我传出社会性死亡的谣言，')],
    # 「一応来とけ」= 顺便来一下
    '133': [('濑川～，你也一快来', '濑川～，你也顺便来一下')],
    # 「これだから生徒会の人間は……」
    '151': [('远山前辈……所以学生会的才……', '远山前辈……所以说学生会的人啊……')],
    # 「適当な女」= 不相干的女人
    '163': [('睦美拓哉让随便的女人生下', '睦美拓哉让不相干的女人生下')],
    # 「後堂さん」是男性恭一郎
    '188': [('以为她是后堂小姐秘书时的濑川，', '以为她是后堂前辈秘书时的濑川，')],
    # 「作戦練って」= 定作战计划
    '234': [('赶紧联系、定作战、决定对策吧', '赶紧联系、定作战计划、决定对策吧')],
    # 「段取ってくれる」= 替我们安排
    '235': [('干脆利落地安排着的濑川，那表情', '干脆利落替我们安排的濑川，那表情')],
    # 「話を聞くに」= 听她说的
    '239': [('是啊，听下来后堂前辈那台大概和你', '是啊，听她说的，后堂前辈那台大概和你')],
    # 「後堂さん」= 后堂先生
    '246': [('如果后堂已经不在这世上，', '如果后堂先生已经不在这世上，')],
    # 「手土産」= 筹码
    '250': [('拿这个当伴手礼卖身，能不能混进', '拿这个当筹码卖身，能不能混进')],
    # 「プギャー」= 傻眼
    '253': [('会让那些学生会的人吃一惊吧？', '会让那些学生会的人傻眼吧？')],
    # 「代われ」= 把电话给他
    '261': [('那就换人！马上换他！', '那就把电话给他！马上给他！')],
    # 「それどころじゃねぇ」
    '271': [('那种事无所谓，现在不是时候', '那种事无所谓！哪有功夫顾那个')],
    # 「ゴドーさん」是男性后堂前辈
    '284': [('……后堂姐，接下来怎么办？', '……后堂先生，接下来怎么办？')],
    # 「ドサクサ」= 乱哄哄
    '286': [('……先趁夜里的混乱，去和那边会合', '……先趁夜里乱哄哄的，去和那边会合')],
    '292': [('话说后堂姐', '话说后堂先生')],
    '294': [('后堂姐，不用勉强去逗人笑', '后堂先生，不用勉强去逗人笑')],
    # 「とんだ」= 一场莫名其妙的
    '301': [('变成了不得了的山中求生', '变成了一场莫名其妙的山中求生')],
}


miss = []
for k, pairs in REPLACE.items():
    for old, new in pairs:
        if old not in fix[k]:
            miss.append((k, old))
        else:
            fix[k] = fix[k].replace(old, new, 1)
if miss:
    print('替换未命中:', miss)
    raise SystemExit(1)


def space_anchors(jp):
    anchors = []
    i = 0
    n = len(jp)
    while i < n:
        if jp[i] == '\u3000':
            k = i + 1
            while k < n and jp[k] == '\u3000':
                k += 1
            if k >= n:
                break
            j = i - 1
            while j >= 0 and jp[j] == '\u3000':
                j -= 1
            if j >= 0:
                anchors.append(jp[j])
            i = k
        else:
            i += 1
    return anchors


def insert_spaces(zh, anchors, limit):
    out = zh
    pos = 0
    done = 0
    for a in anchors:
        k = out.find(a, pos)
        if k < 0:
            continue
        if k + 1 < len(out) and out[k + 1] == '\u3000':
            pos = k + 1
            continue
        if len(out) + 1 > limit:
            pos = k + 1
            continue
        out = out[:k + 1] + '\u3000' + out[k + 1:]
        pos = k + 2
        done += 1
    return out, done


report = []
SPACE_SKIP = set()
for k, zh in list(fix.items()):
    if k in SPACE_SKIP:
        continue
    jp = queue[int(k) - 1]
    a = re.split(r'\r?\n', jp)
    b = re.split(r'\r?\n', zh)
    if len(a) != len(b):
        continue
    if sum(x.count('\u3000') for x in a) <= sum(y.count('\u3000') for y in b):
        continue
    newb = []
    hit = 0
    for x, y in zip(a, b):
        if x.count('\u3000') > y.count('\u3000'):
            anchors = space_anchors(x)
            ny, d = insert_spaces(y, anchors, len(x))
            hit += d
            newb.append(ny)
        else:
            newb.append(y)
    if hit:
        newb = [y.rstrip('\u3000') for y in newb]
        newzh = '\r\n'.join(newb)
        fix[k] = newzh
        report.append((k, zh, newzh))

SKIP = set()
changes = 0
for k, zh in list(fix.items()):
    if k in SKIP:
        continue
    jp = queue[int(k) - 1]
    a = re.split(r'\r?\n', jp)
    b = re.split(r'\r?\n', zh)
    if len(a) != len(b):
        continue
    newb = []
    changed = False
    for x, y in zip(a, b):
        if x.rstrip().endswith('……。') and y.rstrip().endswith('……') and not y.rstrip().endswith('……。'):
            if len(y) + 1 <= len(x):
                y = y + '。'
                changed = True
        newb.append(y)
    if changed:
        fix[k] = '\r\n'.join(newb)
        changes += 1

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

print('=== 空格改动明细 ===')
for k, old, new in report:
    print('[%s]' % k)
    print('  OLD:', repr(old))
    print('  NEW:', repr(new))

json.dump(fix, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('已生成 fix_%s.json %d 条，替换 %d 条，空格改动 %d 条，句号改动 %d 条'
      % (NAME, len(fix), len(REPLACE), len(report), changes))