# -*- coding: utf-8 -*-
"""生成 text_30_01 的 A 线校润 fix 文件（108 条，时间循环开篇）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_30_01'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 时间循环开篇：断词、漏译、误译、标点与术语
    '1': [('白的，白的世界。', '白，白茫茫世界。')],
    '14': [('经历了很多悲伤的事情。' + CRLF + '很多人去世了。',
            '经历了很多悲伤的事。' + CRLF + '死了很多人。')],
    '15': [('学生会的成员也好。纪' + CRLF + '律委员也好。',
            '学生会的成员也好。' + CRLF + '风纪委员也。')],
    '16': [('我的，班级梅的大家也是。' + CRLF + '一次又一次，',
            '我的同学们也是。' + CRLF + '一次又一次。')],
    '19': [('对……没错。那无疑，' + CRLF + '所有的一切都是真实的。',
            '对……没错。' + CRLF + '那无疑，一切都是真实的。')],
    '29': [('那一天背着御月回来的日子。', '背着御月回来的那一天。')],
    '33': [('房间的灯亮不起。', '房间的灯打不开。')],
    '37': [('以前，当我被御月斩时，成为了灾兽的' + CRLF + '我也有同样的感觉。',
            '以前，变成灾兽的我被御月斩时，' + CRLF + '也是同样的感觉。')],
    '52': [('谁也没能守住，只知道自己的无力…' + CRLF + '…我还要再次经历那种悔恨吗……！？',
            '谁也没能守住，只知道自己的无力……' + CRLF + '我还要再次经历那种悔恨吗……！？')],
    '55': [('现在，我想起了这件事实。', '现在，我想起了这件事。')],
    '58': [('再也不会让自己杀害伙伴们。' + CRLF + '再也不会让自己破坏应该回去的地方。',
            '再也不会让伙伴们被杀。' + CRLF + '再也不会让该回去的地方被毁。')],
    '60': [('那样的话，我来……阻止你。', '那样的话，我来……阻止它。')],
    '61': [('如果我的记忆没错的话，久远院家……' + CRLF + '还有那个假会长应该掌握着关键。',
            '如果我的记忆没错的话，久远院家……' + CRLF + '还有那个伪会长应该掌握着关键。')],
    '65': [('大家，真的在学园里吗……', '大家真的在学园里吗……')],
    '66': [('……好吧，换好衣服去学校吧。', '……好吧，换好衣服去学园吧。')],
    '73': [('现在，在这个时候，我还甚至没有和会长见过面。', '现在这个时候，我甚至还没见过会长。')],
    '82': [('也许是因为一直一直都在拥有它吧。' + CRLF + '戴着这个家伙的时候，心情会稍微平静一些。',
            '也许是因为一直带着它吧。' + CRLF + '带着这把刀的时候，心情会稍微平静一些。')],
    '85': [('一不注意，又泪水盈了眼眶。' + CRLF + '用校服的袖子擦拭了它。',
            '回过神来，眼里又泛起了泪。' + CRLF + '用校服袖子擦掉。')],
    '94': [('那个垃圾女人……随它吧。', '那个垃圾女人……算了。')],
    '98': [('覆盖着灰尘的家具们，显示出这' + CRLF + '所房子已经多年没有人居住了。',
            '蒙尘的家具们表明，' + CRLF + '这所房子已经多年没人住了。')],
    '99': [('可我……我们确实' + CRLF + '曾经住在这家里……应该。',
            '可我……我们是真的' + CRLF + '曾住在这里……应该没错。')],
    '105': [('那也好，数不清地，很多次。', '而且数都数不清，很多次。')],
    '107': [('……我想，我自己应该不记得了。', '……我想老师本人应该不记得了。')],
    '108': [('一边想着那样的事情，' + CRLF + '我现在再次为了前往月英学园，走出了家门。',
             '一边想着这些，' + CRLF + '为了再次前往月英学园，我走出了家门。')],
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