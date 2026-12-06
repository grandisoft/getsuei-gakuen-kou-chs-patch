# -*- coding: utf-8 -*-
"""生成 text_14_02_rr（完整包，271 条）的 A 线校润 fix 文件。

与 text_14_02_1_rr / _2_rr 有 234 条重叠键，重叠部分已继承校润结果；
本脚本只处理本包独有/仍存在的局部问题：REPLACE 精确片段替换 + 锚点法补全角空格 + 省略号句号。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_14_02_rr'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

# ---- 1. 精确片段替换 ----
REPLACE = {
    # 「よく知らずに」= 不知情，非「不了解」
    '11': [('不了解就擅自做了', '不知情就擅自做了')],
    # 「そんな確信」= 那样的确信
    '39': [('我有这样的确信。', '我有那样的确信。')],
    # 「悲運」= 命运悲惨，非生造「悲运」
    '48': [('是个悲运的选手', '是个命运悲惨的选手')],
    # 「心の負荷」= 心的负担
    '80': [('那份心里的负担', '那份心的负担')],
    # 「特殊な力」漏译「特殊」
    '95': [('对拥有能力的存在并不习惯', '对拥有特殊能力的存在并不习惯')],
    # 「手緩い」= 手软，非「手松」
    '112': [('您做得可真是手松啊', '您做得可真是手软啊')],
    # 「壊れた状態の阿式」缺「的」
    '122': [('消除坏掉状态阿式', '消除坏掉状态的阿式')],
    # 「向けられたクナイ」= 指向我的苦无
    '152': [('从对着我的苦无传来的', '从指向我的苦无传来的')],
    # 「心の負荷」= 心的负担
    '247': [('意志、心里负担之类的东西', '意志、心的负担之类的东西')],
    # 「鎮圧」= 镇压
    '249': [('笨蛋压下去', '笨蛋镇压下去')],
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


# ---- 2. 全角空格锚点法 ----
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
for k, zh in list(fix.items()):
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
        newzh = '\r\n'.join(newb)
        fix[k] = newzh
        report.append((k, zh, newzh))

# ---- 3. 省略号句号自动补 ----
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

# ---- 自检 ----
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
