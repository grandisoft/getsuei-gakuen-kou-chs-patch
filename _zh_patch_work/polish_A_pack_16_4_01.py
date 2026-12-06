# -*- coding: utf-8 -*-
"""生成 text_16_4-01_rt 的 A 线校润 fix 文件（98 条，第 16 章 4-1 节）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_16_4-01_rt'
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
    # 「下僕が指図をするな」直接喝止下仆
    '12': [('吵死了，别让下仆来指手画脚。', '吵死了，下仆别指手画脚。')],
    # 「倒れた」补「下去」
    '19': [('无力地倒了。', '无力地倒下。')],
    # 「不敵に歪む」是狞笑
    '34': [('学园长的面具，和傲慢扭曲的嘴角。', '学园长的面具，和狞笑扭曲的嘴角。')],
    # 「たられば」是「如果当初」
    '38': [('不，算了。假设没有意义。', '不，算了。说『如果』没有意义。')],
    # 句式理顺
    '45': [('学生会是否在某地，' + CRLF + '发生了无意义的内斗。',
            '不知道在某处，' + CRLF + '学生会有没有发生无意义的内斗。')],
    # 「逃げてる間に」是逃走期间，非之后
    '51': [('如果是在律逃走之后才被带走的，', '如果是趁律逃走时被运走的，')],
    # 「ヤクザキック」是极道踢
    '86': [('炸开的，只有一记混混式飞踢。', '炸开的，只有一记极道飞踢。')],
    # 「文句なく殺るぜ」是毫不犹豫地杀
    '95': [('敢的话老子宰了你。', '老子会毫不犹豫宰了你。')],
    # 「鬼気迫る」是杀气逼人
    '96': [('甩下这话看向我，眼神诡异得吓人。', '甩下这话看向我，眼神杀气逼人。')],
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