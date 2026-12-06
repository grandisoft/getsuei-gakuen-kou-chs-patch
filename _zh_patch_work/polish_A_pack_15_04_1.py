# -*- coding: utf-8 -*-
"""生成 text_15_04_1_st 的 A 线校润 fix 文件（265 条，第 15 章 04-1 节）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_15_04_1_st'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

REPLACE = {
    # 「だが？　って」是副会長复述執行的话，需要引号，且全角空格在引号外
    '36': [('是？你这人……', '『是？』\u3000你这人……')],
    # 日文用『』标作品名，中文不该换成《》
    '52': [('把一张《小猫物语13》的ＤＶＤ，', '把一张『小猫物语13』的ＤＶＤ，')],
    # 「ピアノを……」省略的是「弾く」，原译“按下”接不上
    '130': [('然后，战战兢兢地按下……。', '然后，战战兢兢地弹起钢琴……。')],
    # 「麻生ッ！！　」全角空格在「！！」之后，锚点会错插到两个「！」之间
    '152': [('麻生！！快点给我醒过来！！', '麻生！！\u3000快点给我醒过来！！')],
    # 「喜んでもらえるって……よ、喜んで……」是“以为她会高兴”
    '162': [('想让她高兴……她、高兴的话……', '以为她会高兴……她、会高兴……')],
    # 「いた。見つけた。」= 在那儿，找到了
    '178': [('在。找到了。可是……。', '在那儿。找到了。可是……')],
    # 「どこの誰だか知らないが」原译“不知你是哪来的谁”不成句
    '220': [('不知你是哪来的谁，', '不管你是哪来的什么人，')],
    # 「なんらかの形で」原译“某种形式地”位置错
    '235': [('就算被操纵，你是说麻生原本就某种形式地\r\n期望过变成那样吗？',
             '就算被操纵，你是说麻生原本就以某种形式\r\n期望过变成那样吗？')],
    # 日文断在「知って／いる」，中文跟着拆成“知／道”
    '239': [('皐月也会想些讨厌的事……别以为你知\r\n道的那个皐月就是全部。',
             '皐月也会想些讨厌的事……别以为\r\n你认识的那个皐月就是全部。')],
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

# 「幸恵さん」统一作「幸惠女士」
n_mei = 0
for k, zh in fix.items():
    if '幸惠姐' in zh:
        n_mei += zh.count('幸惠姐')
        fix[k] = zh.replace('幸惠姐', '幸惠女士')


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
SPACE_SKIP = {'36', '152'}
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
print('已生成 fix_%s.json %d 条，替换 %d 条，幸惠姐→女士 %d 处，空格改动 %d 条，句号改动 %d 条'
      % (NAME, len(fix), len(REPLACE), n_mei, len(report), changes))
