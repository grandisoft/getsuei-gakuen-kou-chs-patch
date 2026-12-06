# -*- coding: utf-8 -*-
"""生成 text_14_04_1_rr 的 A 线校润 fix 文件（252 条）。

本包为市能濑家日常过渡剧情（阿式/露露人格分裂、朝仓反差），
问题集中在漏译、搭配生硬与引号风格。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_14_04_1_rr'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

REPLACE = {
    # 「九頭龍分家」漏译「九头龙」
    '32': [('月英学园里也有分家的人', '月英学园里也有九头龙分家的人')],
    # 「軽く畑と呼ぶレベル」搭配生硬
    '40': [('轻松就能叫田地了。', '轻松就能称得上是田地了。')],
    # 引号统一为『』（本包混用“”与『』）
    '67': [('同时“咔嚓”一声可惜的响。', '同时响起『咔嚓』一声可惜的响。')],
    '71': [('“哎呀哎呀”地笑了。', '『哎呀哎呀』地笑了。')],
    '133': [('因为她在要求“啊——”那个动作。', '因为她在要求『啊——』那个动作。')],
    '165': [('回应那个“啊——”。', '回应那个『啊——』。')],
    # 「不穏な言葉」= 不祥的话
    '79': [('传过来这么一句不安的话。', '传过来这么一句不祥的话。')],
    # 「怒っているのか」陈述语气
    '134': [('他是气了吧，一直板着脸', '是生气了吧，一直板着脸')],
    # 「や」= 不要（拒绝），非感叹词「呀」
    '141': [('呀……和朝仓好好相处。', '不……和朝仓好好相处。')],
    # 「汚れ役」与 14_02「恶人」统一
    '152': [('去当脏手角色。', '去当恶人角色。')],
    # 「ドギツい視線」= 凶狠的眼神
    '171': [('朝仓就用凶眼', '朝仓就用凶狠的眼神')],
    # 「怖がられる」= 被害怕
    '198': [('结果就是被怕啊……', '结果就是被害怕啊……')],
    # 「強面」= 凶相
    '209': [('那副凶脸很配这个词。', '那副凶相很配这个词。')],
    # 「胸騒ぎ」= 忐忑不安
    '240': [('为什么我心里这么不祥地跳。', '为什么我心里这么忐忑不安。')],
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
