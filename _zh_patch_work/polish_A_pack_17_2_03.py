# -*- coding: utf-8 -*-
"""生成 text_17_2-03_ky 的 A 线校润 fix 文件（418 条，第 17 章 2-3 节主包，浩尾随偷听与后堂家庭大战）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_17_2-03_ky'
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
    # 「办入宅手续」→「办进宅手续」
    '31': [('办入宅手续', '办进宅手续')],
    # 单行版主语前置更顺
    '37': [('握着牵引绳、被狗拽着的警卫能骗过，但狗的嗅觉蜃景骗不过。',
            '能骗过握着牵引绳、被狗拽着的警卫，但狗的嗅觉蜃景骗不过。')],
    # 术语：御月大河さん→御月大河同学（学园长语境）
    '71': [('御月大河先生，请把话说清楚', '御月大河同学，请把话说清楚')],
    '90': [('御月大河先生，很抱歉，', '御月大河同学，很抱歉，')],
    # 主包日文与分卷不同：「生徒会長は、そういう役割も担うから……」
    '97': [('会让你受委屈……', '学生会长本就要承担这种角色……')],
    # 单行版措辞
    '150': [('正如担心的，后堂前辈立刻挥拳、那拳头被轻巧躲开等事很多，但在这之前。',
             '正如担心的，后堂前辈当场挥拳、拳头又被轻巧躲开等等，事不少，但在此之前。')],
    # 「そこらの女子」= 街上的女孩
    '152': [('比附近的女孩子还小。', '比街上的女孩还矮小。')],
    # 「ぺらい野郎」= 浅薄
    '207': [('真是个处处轻薄的家伙……', '真是个浅薄透顶的家伙……')],
    # 「なっ！　にぃいいいっ！？」拉长喊叫
    '223': [('什、什么！　？', '什！　什么啊——！？')],
    # 语气停顿
    '234': [('不行的恭君，你们是赢不了我们的', '不行的，恭君，你们是赢不了我们的')],
    # 「也会听他的」指代不明
    '356': [('仆从双邑也会听他的。', '仆从双邑大概会听委员长的。')],
    # 「生徒会vs後堂先輩」对战
    '370': [('学生会对后堂前辈就真的开始了。', '学生会对后堂前辈的对战就真的开始了。')],
    # 日文行以「元に戻る。」完整结束
    '417': [('那操纵后堂前辈的影子，啪地断了，', '那操纵后堂前辈的影子，啪地断开复原。')],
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