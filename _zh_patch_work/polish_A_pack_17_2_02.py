# -*- coding: utf-8 -*-
"""生成 text_17_2-02_ky 的 A 线校润 fix 文件（195 条，第 17 章 2-2 节）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_17_2-02_ky'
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
    # 「覚悟ってヤツがよぉ」是「你缺的就是」
    '15': [('就是所谓的觉悟啊！', '缺的就是所谓的觉悟！')],
    # 「一つ」是数数
    '18': [('一条！…………啊～……圭酱！', '一！…………啊～……圭酱！')],
    # 「ぐぬ」是闷哼
    '20': [('唔奴……濑川！', '唔嗯……濑川！')],
    # 「ゴドーさん」是男性后堂前辈
    '50': [('后堂姐加油！把那家伙狠狠地' + CRLF + '收拾掉！看，姐姐也来加油！',
            '后堂先生加油！把那家伙狠狠地' + CRLF + '收拾掉！看，姐姐也来加油！')],
    '51': [('哇——后—堂—姐—，加—油—', '哇——后—堂—先—生—加油—')],
    '55': [('哇！？后堂姐就那儿！现在！', '哇！？后堂先生就那儿！现在！')],
    # 「ただ唯一、ハッキリしていることはあった」
    '85': [('不过唯一清楚的事是有的。', '但有一件事，我是清楚的。')],
    # 「ゴドーさん」是男性后堂前辈
    '123': [('后堂姐！', '后堂先生！')],
    # 「我を通す」是贯彻自己的意志
    '105': [('而接下这一击硬撑住的一方，贯彻了自己。', '而接下这一击硬撑住的一方，贯彻了意志。')],
    # 「手を、組もう」是联手合作，非握手
    '131': [('『握手吧』', '『联手吧』')],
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