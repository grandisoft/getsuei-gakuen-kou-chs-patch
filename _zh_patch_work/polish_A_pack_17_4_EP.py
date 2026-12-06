# -*- coding: utf-8 -*-
"""生成 text_17_4-EP_ky 的 A 线校润 fix 文件（171 条，第 17 章最终话，伪会长事件余波与新生学生会成立）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_17_4-EP_ky'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 术语：荣斗弟 + 结构修正（余波治好的是我和后堂前辈的伤）
    '11': [('那夜，荣斗小弟为救姐姐的余波治好了伤，' + CRLF + '我和后堂前辈立刻策划打倒伪会长、夺回御月。',
            '那夜，荣斗弟救治姐姐的余波治好了' + CRLF + '我和后堂前辈的伤，立刻策划打倒伪会长、夺回御月。')],
    # 「だが」后置拗口
    '26': [('曾一度被当作灾兽的后堂前辈，不过。', '后堂前辈虽曾一度被当作灾兽对待。')],
    # 「そういった事実はない」自然化
    '28': [('据我所知，没有那种事实哦？', '据我所知，并没有那种事哦？')],
    # 「過ぎていき」= 不断流逝
    '38': [('令人焦躁的时间流逝而过……', '令人焦躁的时间不断流逝……')],
    # 「心強い」= 心里踏实
    '73': [('或者说，老实说让我觉得可靠。', '或者说，老实说心里挺踏实的。')],
    # 「積年の恨みで」跨行断词重排
    '83': [('你肯定会因积年' + CRLF + '怨恨去整麻生吧……',
            '你绝对会因为积怨，' + CRLF + '去整麻生吧……')],
    # 术语：荣斗弟
    '85': [('活跃的荣斗小弟来干就……', '活跃的荣斗弟来干就……')],
    # 术语：荣斗弟
    '91': [('荣斗小弟因失去姐姐的打击，', '荣斗弟因失去姐姐的打击，')],
    # 「求められた握手に」= 对方所求的握手
    '102': [('我回应了那份求握。', '对方所求的握手，我予以回应。')],
    # 「必ず…いつか」= 总有一天
    '106': [('我们一定会有一天把御月……。', '我们总有一天会把御月……。')],
    # 「キナ臭ぇ」= 可疑
    '125': [('真是的，这又不妙了啊。', '真是的，这也太可疑了啊喂。')],
    # 「んなことはまず行って」歧义重排
    '130': [('那种事先动手，停下再想。' + CRLF + '动作快才好。',
             '那种事先干了再说，' + CRLF + '动作快才好。')],
    # 「随后堂前辈」连读歧义
    '137': [('虽然显得有些不情愿，但随后堂前辈一声令下，', '虽然显得有些不情愿，但跟着后堂前辈一声令下，')],
    # 「小さい」= 押注金额小
    '149': [('两个人都真小气……', '两个人都押这么少啊……')],
}


miss = []
for k, pairs in REPLACE.items():
    for old, new in pairs:
        if new in fix[k]:
            continue
        if old not in fix[k]:
            miss.append((k, old))
        else:
            fix[k] = fix[k].replace(old, new, 1)
print('跳过（new 已存在）: 0 条应为常态')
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