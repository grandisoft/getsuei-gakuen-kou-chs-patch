# -*- coding: utf-8 -*-
"""生成 text_15_03_1_st 的 A 线校润 fix 文件（280 条，第 15 章 03-1 节）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_15_03_1_st'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

REPLACE = {
    # 「人気の生徒会長」被断成「人気の生徒／会長」，中文照搬会拆散「学生会会长」
    '8': [('课间时，会长来找过我。毕竟是受欢迎的学生\r\n会会长，教室里闹得相当厉害。',
           '课间时，会长来找过我。毕竟是受欢迎的\r\n学生会会长，教室里闹得相当厉害。')],
    # 「気を遣ってくれた」= 体贴，原译「照顾我的意思」不通
    '44': [('难得她还特意照顾我的意思。', '难得她这么体贴。')],
    # 「割と、っていうかかなり、ドキッとしちまった」原译「不算小」偏离
    '216': [('不算小，不，是相当大的\r\n那一下，我这不是心跳漏了吗……。',
             '还算，不，是相当地\r\n心跳漏了一拍啊……。')],
    # 「幸恵さん」用「女士」比「姐」得体（对方是同学的母亲）
    '183': [('幸惠姐只是在开玩笑，', '幸惠女士只是在开玩笑，')],
    '249': [('就在这时，幸惠姐忽然一下', '就在这时，幸惠女士忽然一下')],
    '258': [('我被意外地有力气的幸惠姐拉住，', '我被意外地有力气的幸惠女士拉住，')],
    '261': [('紧接着，幸惠姐歪了歪头？', '紧接着，幸惠女士歪了歪头？')],
    '264': [('幸惠姐抓住麻生的手，像闹着玩一样', '幸惠女士抓住麻生的手，像闹着玩一样')],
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


def insert_spaces(zh, anchors):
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
        out = out[:k + 1] + '\u3000' + out[k + 1:]
        pos = k + 2
        done += 1
    return out, done


report = []
# 138/155 的全角空格只在行末；273 译文已与日文等长
SPACE_SKIP = {'138', '155', '273'}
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
            ny, d = insert_spaces(y, anchors)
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
