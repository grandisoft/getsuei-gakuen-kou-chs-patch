# -*- coding: utf-8 -*-
"""生成 text_14_04_rr 的 A 线校润 fix 文件（222 条，第 14 章 04 节完整包）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_14_04_rr'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

REPLACE = {
    # 「ではなく……」行尾省略号被截断成单点
    '3': [('而是…', '而是……')],
    # 「神さん」与 [025]「神大人」统一，波さん称呼体系
    '13': [('不，是神……吧。', '不，是神大人……吧。')],
    # 「廃墟を走る」= 在废墟中穿行，原译「奔走废墟」不成词
    '15': [('奔走废墟的军队。', '穿行废墟的军队。')],
    # 「歓喜の涙を流す波さん」主语被吞掉
    '23': [('流下欢喜的泪水。', '流下欢喜泪水的波奶奶。')],
    # 「神……だと？」的「だと」反问语气
    '26': [('还有，神……？', '还有，神……是吗？')],
    # 「そう思うほど」= 到了这么想的程度，原译丢掉了这层
    '48': [('恐惧让身体僵住到这种程度。', '这么一想，恐惧就让我身体发僵。')],
    # 原文 ？　中间有全角空格，译文因等长需压缩后再补空格
    '53': [('……？好像有什么不对……', '……？　好像不对劲……')],
    # 「させたいのか」= 想让人做什么
    '56': [('又想让做什么。', '又想让人做什么。')],
    # 日文以「なんだ。」收尾，译文只剩省略号
    '62': [('是没用的……', '是没用的……啊。')],
    # 原文是四个点的长停顿
    '63': [('……为什……么？', '…………为什……么？')],
    # 「解消」中文规范写法为「消解」，与全库另一处一致
    '78': [('是解消人心里的负担。', '是消解人心里的负担。')],
    # 「部屋を出ようと」= 正要走出房间，非「像要」
    '123': [('像要走出房间，', '正要走出房间，')],
    # 「萎えた気持ち」= 萎靡的心情
    '148': [('我硬把那萎掉的心振作起来。', '我硬把萎靡的心振作起来。')],
    # 「向像」连读拗口，改「朝像」
    '150': [('向像在说梦话一样', '朝像在说梦话一样')],
    # 原文是四个点的长停顿
    '184': [('……你要踏过那个人，', '…………你要踏过那个人，')],
    # 「……という事らしい。」译文以省略号收尾，句子未落地
    '206': [('据说那就是朝仓的本质……', '据说那就是朝仓的本质……似乎是这样。')],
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
# 70 / 188 的全角空格位于行末，中文排版不加行尾全角，跳过
SPACE_SKIP = {'70', '188'}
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
