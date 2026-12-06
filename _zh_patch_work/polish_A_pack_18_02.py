# -*- coding: utf-8 -*-
"""生成 text_18_02_ak 的 A 线校润 fix 文件（264 条，第 18 章 2 节主包，多数修正经共享键生效，仅 10 处独有残留）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_18_02_ak'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 主包独有 jp 变体：jp 乱码「一つのカフェ」按意译收紧
    '2': [('到处都在『啊～』叫着，紧贴着一' + CRLF + '起吃同一家咖啡店的东西。',
           '到处都在『啊～』，或者紧贴着' + CRLF + '一起吃着东西。')],
    # 「安心/感」跨行断裂
    '3': [('我的内心弥漫着终于结束的安心' + CRLF + '感和已经结束了吗的寂寞感。',
           '我心中弥漫着终于结束的安心感' + CRLF + '和『就这么结束了么』的寂寞。')],
    # 代词：她
    '4': [('之后他从怀里拿出什么，' + CRLF + '一边晃动着，让我也能看清，一边回答。',
           '之后她从怀里拿出什么，' + CRLF + '一边晃着让我也能看清，一边回答。')],
    # 漏译「夜」
    '5': [('不知不觉，' + CRLF + '结果，还是走到了这里。',
           '察觉时已是夜。' + CRLF + '结果还是走到了这里。')],
    # 「我会杀人 英」残留断裂
    '33': [('我会杀人 英', '我会杀')],
    # jp 乱码「早いの中」按「林の中」意译
    '72': [('她再次跳进了快速的其中。', '她再次跳进了林中。')],
    # 「笔记本ＰＣ」→ 笔记本电脑
    '90': [('是房间中央的笔记本ＰＣ。', '是放在房间正中央的笔记本电脑。')],
    # 「肩すかし」= 扑空；省略号断裂
    '152': [('明明观察了很久…' + CRLF + '…结果却大失所望',
             '明明盯了那么久……' + CRLF + '结果却扑了个空。')],
    # ruby「ひと」断裂句重排
    '173': [('是啊……啊，' + CRLF + '我也觉得会是这样呢远山你啊，本来就是那种男生嘛',
             '是啊……嘛，我也料到了会这样。' + CRLF + '远山你啊，本来就是那种人嘛。')],
    '240': [('你来确认的意思是，说明你不敢确定。', '既然来确认，就说明还不敢确定。')],
}


miss = []
for k, pairs in REPLACE.items():
    for old, new in pairs:
        if new in fix[k]:
            continue
        if old not in fix[k]:
            miss.append((k, old))
        else:
            fix[k] = fix[k].replace(old, new, 1)
print('跳过（new 已存在）: 0 条应为常态')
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