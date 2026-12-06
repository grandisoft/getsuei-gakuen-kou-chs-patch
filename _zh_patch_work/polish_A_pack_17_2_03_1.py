# -*- coding: utf-8 -*-
"""生成 text_17_2-03_1_ky 的 A 线校润 fix 文件（140 条，第 17 章 2-3 节前半，浩尾随会长偷听大河与学园长对话）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_17_2-03_1_ky'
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
    # 节奏重排：「做还是不做」
    '4': [('会长会做什么。' + CRLF + '还是，不做……',
             '会长究竟要做什么。' + CRLF + '还是说，按兵不动……')],
    # 量词：灾兽用「只」
    '14': [('十几具人形灾兽', '十几只人形灾兽')],
    # 「办入宅手续」→「办进宅手续」
    '31': [('办入宅手续', '办进宅手续')],
    # 主语前置更顺
    '37': [('握着牵引绳的警卫能骗过，', '能骗过握着牵引绳的警卫，')],
    # 「负责接待的警卫」
    '45': [('接待的警卫走到会长面前。', '负责接待的警卫走到会长面前。')],
    # 喊的对象是狗：「那位不对」歧义
    '42': [('喂，站住！那位不对！', '喂，停下！那位不是坏人！')],
    # 原文尾巴处被打断，悬念由下文揭晓
    '49': [('哈、哈地摇起了尾巴……咦？', '哈、哈，尾巴……咦？')],
    # 「吠えられた」是被狗吠
    '58': [('还以为是我被叫了呢……', '还以为是我被狗吠了呢……')],
    # 「扉の一室」是房间
    '62': [('一扇看着就豪华的门。', '一间门看着就豪华的房间。')],
    # 术语：御月大河さん→御月大河同学（学园长语境）
    '71': [('御月大河先生，请把话说清楚', '御月大河同学，请把话说清楚')],
    '90': [('御月大河先生，很抱歉，', '御月大河同学，很抱歉，')],
    # 「復権してもらう」是让学园长恢复权位
    '99': [('不快些复权的话，英理就……', '不尽快让学园长恢复权位的话，英理就……')],
    # 「小男」是小个子
    '103': [('被那个小男人的阴谋害到几时！', '被那小个子男人的阴谋耍到几时！')],
    # 「フェンスをシバく」是抓着猛摇
    '119': [('猛踢屋顶的围栏', '猛摇屋顶的围栏')],
    # 「被讨厌」→「招人恨」
    '128': [('后堂的当主到底有多被讨厌啊。', '后堂的当主到底有多招人恨啊。')],
    # 「カタをつける」做个了断
    '130': [('好，那就由本大爷来解决完事！', '好，那就由本大爷来做个了断！')],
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