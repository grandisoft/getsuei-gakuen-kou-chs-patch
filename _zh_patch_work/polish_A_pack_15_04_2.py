# -*- coding: utf-8 -*-
"""生成 text_15_04_2_st 的 A 线校润 fix 文件（226 条，第 15 章 04-2 节）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_15_04_2_st'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

REPLACE = {
    # 「ッ……」是倒吸一口气，不是“喂”
    '15': [('喂……从那个孩子身边离开！', '唔……从那个孩子身边离开！')],
    # 「蹴り」「転がして」原译两个“踢”重复
    '31': [('像要让我们看清似的踢滚过来……', '像要让我们看清似的滚到跟前……')],
    # 「ハザードの指揮官らしき、あのフードの人物」定语被断行拆散
    '33': [('出现的是那个兜帽人，像是\r\n灾兽的指挥官。听声音是男人……',
            '出现的是那个像是灾兽指挥官的\r\n兜帽人。听声音是男人……')],
    # 麻生是女性，原译误用“他”
    '46': [('像要把他压趴下，又加了劲。', '像要把她压趴下，又加了劲。')],
    # 「こっちは腹違い」指的是说话人自己，原译“这个”指代不明
    '51': [('那边的麻生是同母异父，这个才是同父异母。', '那边的麻生是同母异父，我才是同父异母。')],
    # 「そら、お手付きだ」= 瞧，你先动手了（花札/将棋的“抢先出手”）
    '85': [('瞧，中了一记。', '瞧，先出手了吧。')],
    # 「変成する」是形态转化，不是食物“变质”
    '161': [('那具身体开始变质。', '那具身体开始转化。')],
    # 「ハザードの声」不必译成“嘶鸣”
    '182': [('镇方向开始响起灾兽的嘶鸣。', '镇方向开始响起灾兽的叫声。')],
    # 「頬を引っ叩いた」= 扇一巴掌
    '193': [('扇了我的脸颊。', '扇了我一巴掌。')],
    # 引号统一用『』，禁止混入「」
    '202': [('确实，「毁掉吧」的声音听得见……', '确实，『毁掉吧』的声音听得见……')],
    # 「急ぐから、我慢して」原译“快得很”偏离
    '214': [('一口气越过住宅区……快得很，忍着。', '一口气越过住宅区……要赶时间，忍着点。')],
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
