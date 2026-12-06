# -*- coding: utf-8 -*-
"""生成 text_15_03_st 的 A 线校润 fix 文件（766 条，第 15 章 03 节完整包）。

该完整包与 15_03_1/15_03_2/15_03_3 三个拆分包重叠 713 条，重叠部分直接继承已校润结果；
本次只针对 53 条「仅存在于完整包」的变体行（日文有细微差异，如「力」/「能力」、
缺助词、原文笔误）逐条对齐。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_15_03_st'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

REPLACE = {
    # 「だからしねぇって！」= 我都说了不会了
    '39': [('所以说不会了！\r\n啊真是的！来，麻生，复制了',
            '我都说了不会了！\r\n啊真是的！来，麻生，开始复制了')],
    # 「一応、両方同時に使える」= 姑且能同时用两种，不是“理论上”
    '61': [('那个，麻生的能力这个，\r\n理论上可以两边同时用吧？',
            '那个，麻生的能力，这个\r\n姑且是能同时用两种的吧？')],
    # 「凄まじく新鮮というか良い」原译把「新鮮」译丢
    '96': [('……这相当……不错。', '……喔，出奇地新鲜，感觉不错。')],
    # 「客の隣に座って接待し」原译漏了“坐在客人旁边”
    '114': [('穿着荷叶边制服的女服务员，\r\n正在接待客人。',
             '穿着荷叶边制服的女服务员，\r\n坐在客人旁边接待。')],
    '115': [('墙上写着禁止触摸的告示。', '墙上贴着严禁触摸的告示。')],
    # 「いかがわしい」原译译丢
    '116': [('与外观截然相反的仿女仆咖啡厅\r\n就在那里。',
             '与外观截然不同的、透着不正经的\r\n假女仆咖啡厅就在那里。')],
    # 「指名料全員分払ってんだしさぁ」原译两个“把”字连用
    '307': [('喂喂，指名费我可是把所有人的份都付了\r\n把所有人都叫过来嘛～',
             '喂喂，指名费我可是全员的份都付了\r\n把所有人都叫过来嘛～')],
    # 「苦しんでいるのを見て、ね」语序重排（与 15_03_2 同句对齐）
    '396': [('看到皐月开始显现那个人的能力，\r\n并且为此痛苦，对吧',
             '看到皐月因刚开始显现的\r\n那个人的能力而痛苦，是吧')],
    # 「極秘だから言えない。」补逗号
    '438': [('因为是绝密不能说。', '因为是绝密，不能说。')],
    # 「暴発」统一作“失控”
    '413': [('要是能力暴发', '要是能力失控')],
    '417': [('以前皐月的能力暴发那次呢，', '以前皐月的能力失控那次呢，')],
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
print('已生成 fix_%s.json %d 条，替换 %d 条，幸惠姐→女士 %d 处，空格改动 %d 条，句号改动 %d 条'
      % (NAME, len(fix), len(REPLACE), n_mei, len(report), changes))
