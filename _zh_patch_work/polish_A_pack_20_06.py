# -*- coding: utf-8 -*-
"""生成 text_20_06 的 A 线校润 fix 文件（418 条，第 20 章 6 主包）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_20_06'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 主包独有残留：分卷未覆盖的断句/误译/全角数字
    '9': [('……这是为什么？', '……为什么呢？')],
    '12': [('不停下脚步地，那样回答。', '脚步不停，我这样回答。')],
    '60': [('来，走吧' + CRLF + '得找……睡觉的地方', '好了，走吧' + CRLF + '得去找……住处')],
    '64': [('对不起……' + CRLF + '都是我的错吧……', '对不起……' + CRLF + '都是我的错……吧？')],
    '65': [('没那回事，英理一点也没错只是' + CRLF + '我自己擅自行事而已',
            '没那回事，英理没错。' + CRLF + '是我自己擅自做的而已')],
    '75': [('到那种程度……' + CRLF + '他们肯定比我更开始把那些家伙当成家人了吧。',
            '到那种程度……肯定比起我自己，' + CRLF + '早就把那些家伙当成家人了吧。')],
    '84': [('那是某天说过的，成为起因的话。', '那是某天说下的、成为开端的话。')],
    '104': [('用手掌舀起的一点水。' + CRLF + '可能能延续希望的透明水。',
             '用手掌舀起的一点水。' + CRLF + '也许能延续希望的透明之水。')],
    '116': [('出了问题是从那个晚上开始的。', '出问题的，是那天晚上开始。')],
    '121': [('明明之前那么警惕。' + CRLF + '却犯下了严重的错误。',
             '明明之前那么警惕。' + CRLF + '却犯了个大错。')],
    '127': [('那水可能……是诱发的吧。', '那水可能……是诱因吧。')],
    '146': [('从那天开始，' + CRLF + '我的节奏突然大幅下降。',
             '从那天开始，' + CRLF + '我的步伐突然大幅变慢。')],
    '154': [('然后……复发后３天。', '然后……复发后3天。')],
    '216': [('逃跑，放走。' + CRLF + '支配胸口的思绪仅有这两个。',
             '逃跑，放她走。' + CRLF + '支配心头的只有这两个念头。')],
    '241': [('喂，等一下，你…' + CRLF + '…为什么打实弹！？',
             '喂，等一下，你……' + CRLF + '为什么打实弹！？')],
    '286': [('什……你们……呃？', '什……你们……呃啊！？')],
    '287': [('【少年声】', '【少年之声】')],
    '289': [('【孩子们声】', '【孩子之声】')],
    '292': [('【少女声】', '【少女之声】')],
    '316': [('腿一直很痛，咳嗽也还在出。', '腿一直很痛，咳嗽也还没停。')],
    '323': [('即使现在胸口依然痛得受不了，' + CRLF + '也充满了某种温暖的东西。',
             '胸口明明仍痛得受不了，' + CRLF + '却充满了某种温暖的东西。')],
    '327': [('在胸部的温暖面前，问题算不了什么。', '在胸口的温暖面前，问题算不了什么。')],
    '331': [('……是吗' + CRLF + '等待的价值还是有的呢',
             '……是吗' + CRLF + '总算没白等呢')],
    '370': [('……嗯？', '……唔？')],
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