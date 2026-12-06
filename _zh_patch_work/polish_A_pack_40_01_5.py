# -*- coding: utf-8 -*-
"""生成 text_40_01_5 的 A 线校润 fix 文件（81 条，露露暴走后的爱意与毁灭）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_40_01_5'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 露露暴走后的爱意与毁灭：断词跨行、错别字、漏译、误译、代词、专名、标点、全角数字
    '3': [('这……这是……', '什么……这是……')],
    '4': [('——涌了出来。第一次出生以来流下的泪水。', '——涌了出来。有生以来第一次流下的泪水。')],
    '11': [('你对露露的感情……太过纯粹了', '你对露露大人的感情……太过纯粹了')],
    '15': [('一边和露露笑着支持月兔，' + CRLF + '一边和田中以及佐藤作为朋友一起度过——那样的…',
            '一边和露露大人笑着支持月兔，与田中、佐藤' + CRLF + '作为朋友一起度过——那样的未来吗？')],
    '23': [('……', '…………')],
    '27': [('迟到了，仿佛全身的骨头都碎裂了一样的剧痛袭来。', '随后，仿佛全身骨头都碎裂般的剧痛袭来。')],
    '31': [('头发和……眼睛……简直像是完全不同的人…', '头发和……眼睛……简直像完全不同的人……')],
    '42': [('呃……好……好强的力量…', '呃……好……力量好强……')],
    '43': [('露露抓住了佐藤和田中的脖子，紧紧地勒住。', '露露大人抓住佐藤和田中的脖子，紧紧勒住。')],
    '44': [('那位露露大人，正试图杀掉我们两人。', '那位露露大人，正试图杀掉那两人。')],
    '47': [('发出让人想捂住耳朵的讨厌声音——无力' + CRLF + '下垂的佐藤和田中的身体，落在了地上。',
            '发出让人想捂住耳朵的讨厌声音——' + CRLF + '无力下垂的佐藤和田中的身体，落在地上。')],
    '49': [('即使想要发出悲鸣，声带几乎已经发不出声音了。', '即使想要发出悲鸣，也几乎发不出声音了。')],
    '55': [('从露露溢出的『黑暗』，慢慢地侵蚀着', '从露露大人溢出的『黑暗』，慢慢地侵蚀着')],
    '57': [('在属于你自己的『盒子』中，幸福地生活吧', '在属于你自己的『匣子』中，幸福地生活吧')],
    '59': [('啊，说起来你也在吧？真是感谢你啊…' + CRLF + '…我能醒过来，多亏了那个护臂呢？',
            '啊，说起来你也在吧？真是感谢你啊' + CRLF + '……我能醒过来，多亏了那个护臂呢？')],
    '61': [('你也在箱子里幸福吧', '你也要在匣子里变得幸福吧')],
    '73': [('露露的力量已经超越了主机。', '露露大人的力量已经超越了主机。')],
    '75': [('终有一天，现实世界也将被露露的爱所包围，', '终有一天，现实世界也将被露露大人的爱包围，')],
    '77': [('可惜的是——我自己未能得' + CRLF + '到那样渴望的露露大人的爱。',
            '可惜的是——那样渴望的露露大人的爱' + CRLF + '我自己却未能得到。')],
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
