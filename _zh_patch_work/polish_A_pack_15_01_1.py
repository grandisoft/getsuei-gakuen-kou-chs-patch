# -*- coding: utf-8 -*-
"""生成 text_15_01_1_st 的 A 线校润 fix 文件（201 条，第 15 章 01-1 节）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_15_01_1_st'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

REPLACE = {
    # 原文是四个点的长停顿
    '8': [('……你太用力了', '…………你太用力了')],
    # 「考慮の余地無しとばかりに切り捨てる」= 像在说没有考虑余地一样一口回绝
    '33': [('她把麻生的提案毫不考虑地砍掉。', '她像在说没有考虑余地一样一口回绝。')],
    # 「やるしかないのもまた事実」原文是同位语，原译断句生硬
    '44': [('但也只能上是事实。', '但也只能上，这也是事实。')],
    # 「生身じゃ即死」修饰的是「爪」的杀伤力，原译易读成「肉身即死的灾兽」
    '59': [('连肉身即死的灾兽之爪也不怕。', '连肉身状态下必死的灾兽之爪也不怕。')],
    # 原文是四条破折号
    '74': [('——但是，那样的话！', '————但是，那样的话！')],
    # 「三体のハザードが倒れる」= 三只灾兽倒下，不是「第三只」
    '84': [('在第三只灾兽倒下的瞬间。', '在三只灾兽倒下的瞬间。')],
    # 「私はいいと言ってな――」= 我不是说了不行（话被打断）
    '157': [('我说了可以——', '我不是说了不行——')],
    # 「俺の状況を見て歯噛みしつつも」主体是副会长，原译变成「我咬牙」
    '169': [('看着我咬牙，却动不了。', '看着我的处境咬牙焦急，却动不了。')],
    # 「俺への攻撃を止めていた／ハザードが」被断错，读成「停止攻击／我的灾兽」
    '179': [('是听到那个声音了吗，刚才停止攻击\r\n我的灾兽放下了举起的手臂。',
             '是听到那个声音了吗，那只刚才\r\n停止攻击我的灾兽放下了手臂。')],
    # 「操られていないエリア外の同類」= 区域外未被操纵的同类
    '186': [('一齐望向未被控制区域外的同类。', '一齐望向区域外未被操纵的同类。')],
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
