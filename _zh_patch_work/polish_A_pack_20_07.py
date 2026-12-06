# -*- coding: utf-8 -*-
"""生成 text_20_07 的 A 线校润 fix 文件（78 条，第 20 章尾声，15 年后重逢）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_20_07'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 尾声：全角数字/专名/漏译/断句
    '3': [('从那以后……十五年。', '从那以后……15年。')],
    '4': [('相信总有一天机会会降临，' + CRLF + '默默地活了下来。',
            '相信总有一天机会会降临，' + CRLF + '一味地活了下来。')],
    '6': [('忍受一切羞辱，即使在不满意的时候也低下头，' + CRLF + '即使被嘲笑为异类。',
            '忍受一切羞辱，即使无法接受也低下头，' + CRLF + '即便被嘲笑为异类。')],
    '7': [('不断地努力积累，储备知识，胜过大人……' + CRLF + '正是削减生命，一步步前进过来的。',
            '不断努力积累，储备知识，超越大人……' + CRLF + '正是削减着生命，一路走到今天。')],
    '11': [('大家，好久不见…', '大家，好久不见…')],
    '14': [('大家，都能理解我吗？' + CRLF + '只有一个人，长得这么大了……',
            '大家，还认得我吗？' + CRLF + '只有我一个人，长得这么大了……')],
    '15': [('把手放在玻璃上，贴着额头…' + CRLF + '…凝视每一个人的脸。',
            '把手贴在玻璃上，额头抵着……' + CRLF + '凝视着每一个人的脸。')],
    '29': [('噩梦，真痛苦啊……呃……咳！' + CRLF + '嘎哈！？……！？』',
            '噩梦，真痛苦啊……呃……咳！' + CRLF + '咳哈！？……！？')],
    '32': [('死在这里可不行' + CRLF + '再撑一会……拜托了……',
            '死在这里就糟了' + CRLF + '再撑一会儿……拜托了……')],
    '36': [('剩下的时间还剩多少呢。' + CRLF + '自己也不知道。',
            '剩下的时间还有多少。' + CRLF + '连我自己也不知道。')],
    '39': [('这是为了让我能够来到这里……吗，' + CRLF + '执行老师，您为我留下了虚假的户籍这条路。',
            '这是为了让我能来到这里……吗，' + CRLF + '执行老师，为我留下了伪造户籍这条路。')],
    '57': [('……呵', '……噗')],
    '58': [('虽然是一瞬间，', '虽然只有一瞬间，')],
    '63': [('那个座位似乎关系到人类的命运，' + CRLF + '是工藤院实验设施的中枢。',
            '那个座位似乎关系到人类的命运，' + CRLF + '是久远院实验设施的中枢。')],
    '64': [('虽然我是后辈…' + CRLF + '…今后请多多关照',
            '我虽是后辈……' + CRLF + '今后请多关照')],
    '65': [('以虚伪的笑容撑在桌上，' + CRLF + '向周围的研究员们戴着假的面具打招呼。',
            '带着虚假的笑容把手撑在桌上，' + CRLF + '戴着假面具向周围的研究员们打了招呼。')],
    '66': [('坐下的是，这个计划……不，实验中的' + CRLF + '最高负责人『大师』的席位。',
            '我要坐下的，是这个计划……不，这项实验的' + CRLF + '最高负责人「主人」的席位。')],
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