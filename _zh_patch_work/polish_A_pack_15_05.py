# -*- coding: utf-8 -*-
"""生成 text_15_05_st 的 A 线校润 fix 文件（343 条，第 15 章 05 节·终章决战）。

本包只处理包内特有问题（误译润色 + 全角空格锚点补全）。
术语类修正（司令塔/ロングメイス/麻生姉妹/さつき・御月・執行称呼/意思→意志）
统一由 polish_A_terms3.py 全局处理，本脚本不触碰，避免两头改动冲突。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_15_05_st'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
assert len(queue) == 343, len(queue)
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

REPLACE = {
    # 「すでに崩壊し、形を成していない体育倉庫」是定语前置，原译拆成两句生硬
    '46': [('体育仓库已经崩塌，不成型了。', '已经崩塌、不成形的体育仓库。')],
    # 「その前で」的"その"指体育仓库，"它"指代生硬
    '47': [('在它面前，御月正独自', '在那前面，御月正独自')],
    # 「会長に案内されて以来になる大空洞」漏译"会长带路"
    '80': [('刚入会时，\r\n再次来到这个大空洞。',
            '加入学生会时，\r\n被会长带着来过之后的大空洞。')],
    # 「壊サレナイ」是被动"不被毁掉"；「壊スマデ」=在全部毁掉之前，原译语序错乱
    '122': [('我……不会毁掉……\r\n全部，直到毁掉……',
             '我不会被毁掉……\r\n直到全部毁掉……')],
    # 「壊レチャエ」是命令形"毁掉吧"，不是"坏掉"
    '143': [('再见……坏掉吧……', '再见……毁掉吧……')],
    # 「やめ、ろ」是一个词被硬挤出来的喊声
    '146': [('住、手啊啊啊啊啊啊啊啊！', '住手啊啊啊啊啊啊啊啊！')],
    # 「殺したいと願う事だってある」——"甚至杀意"不通，顺成完整句
    '181': [('她也会因自己的境遇而愤怒，\r\n想伤害副会长……甚至杀意。',
             '她也会因自己的境遇而愤怒，想伤害副会长……\r\n甚至想杀了她。')],
    # 「オ姉チャン……壊レテ？」是恳求"把我毁掉吧"，不是疑问
    '205': [('姐……姐……坏掉了吗？', '姐……姐……毁掉我吧？')],
    # 「クアッ」是喉音"咕"，不是"咳"
    '242': [('咳……啊……啊啊啊啊啊啊！', '咕……啊……啊啊啊啊啊啊！')],
    # 「浩先輩は渡さない」=我不会让出浩前辈，原译方向反了
    '305': [('可是，浩前辈……不会让给我的……所以', '可是，浩前辈……我不会让的……所以')],
    # 「寄り掛かる形だった」是麻生倚着副会长，副会长是被倚靠的一方
    '308': [('原本靠着她的副会长，', '原本被她倚靠着的副会长，')],
    # 「収穫量」=收获量（兜帽男收割的东西），"收成"偏农业语感
    '317': [('……真是的，这样收成会大跌。', '……真是的，这样收获量会大跌。')],
    # 「！！　」后的全角空格：锚点法会错插到两个！之间，手工补
    '94': [('哼……哈哈哈哈哈！！蠢话也该有个限度。',
            '哼……哈哈哈哈哈！！　蠢话也该有个限度。')],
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
SPACE_SKIP = {'94'}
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
