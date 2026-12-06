# -*- coding: utf-8 -*-
"""生成 text_18_03_ak 的 A 线校润 fix 文件（211 条，第 18 章 3 主包，牢房醒悟与兼城诀别）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_18_03_ak'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 主包独有残留：术语统一（学园长/铁栏杆）、断句、误译
    '43': [('这个校长是在完全知情的情况下，' + CRLF + '让会长杀掉学生会的所有人。',
            '这个学园长明明全都知情，' + CRLF + '让会长杀掉了学生会的所有人。')],
    '56': [('在失去意识之前，会长的话。', '在失去意识前，会长说的那句话。')],
    '61': [('那么……如果只是装糊涂，' + CRLF + '或者，是真的什么都不知道呢……',
            '那么……如果只是装糊涂，' + CRLF + '还是说，是真的什么都不知道呢……')],
    '72': [('学园长只是看了我一眼，' + CRLF + '究竟说自己看出了什么呢？',
            '学园长明明只是看了看我，' + CRLF + '到底能看出什么呢？')],
    '74': [('然后，会长突然转身，开始走路。' + CRLF + '校长也跟在会长后面。',
            '然后，会长突然转身走人。' + CRLF + '学园长也跟在会长后面。')],
    '75': [('谢谢你提供充分的信息远山……呵呵呵……', '多谢你提供的情报，远山……呵呵呵……')],
    '83': [('从远处，传来门被无情' + CRLF + '关上的声音。',
            '从远处，传来门被无情关上' + CRLF + '的声音。')],
    '90': [('大家的脸一个接一个地浮现在' + CRLF + '脑海中，然后消失了。',
            '大家的脸一个个浮上心头，' + CRLF + '然后又消失了。')],
    '95': [('有人，有人……告诉我啊……', '谁来，谁来……告诉我啊……')],
    '96': [('无论多么叹息，无论持续哭泣。', '无论怎么悲叹，怎么哭个不停。')],
    '97': [('虽然不能教你……', '虽然我没法告诉你……')],
    '100': [('不知不觉中。一转眼，', '不知不觉间，回过神来，')],
    '113': [('把手伸向铁栅栏。', '把手伸向铁栏杆。')],
    '114': [('装在铁栅栏上的铰链自己脱落了。', '装在铁栏杆上的铰链自己脱落了。')],
    '135': [('时间到了……' + CRLF + '啊啊，本以为还能坚持一会儿的……',
             '看来是时间到了……' + CRLF + '啊——本以为还能再撑一会儿的……')],
    '141': [('那是我在学园里看到的、坐在我旁边的、', '那是她在学园里展现的、坐在我旁边的、')],
    '151': [('明明是任务……没有免疫的话，可不行呢', '明明是任务……可要是没有抵抗力，真是不行呢')],
    '153': [('把公私混同，竟然帮了你……', '还公私不分地帮了你……')],
    '161': [('混蛋……那当然没问题了啊！我也对你…' + CRLF + '…啊，算了！比起这个，快点去医院吧！',
             '混蛋……那当然没问题了啊！' + CRLF + '我也对你……啊，算了！比起这个，快去医院！')],
    '211': [('抱着喜欢上的兼城的尸体……', '抱着喜欢的兼城的遗体……')],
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