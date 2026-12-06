# -*- coding: utf-8 -*-
"""生成 text_40_02_4 的 A 线校润 fix 文件（69 条，灾兽寄生与皐月失踪）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_40_02_4'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 灾兽寄生与皐月失踪：断词跨行、错别字、漏译、误译、代词、专名、标点（单省略号/跨行省略号）、日汉字
    '4': [('对不起……真是大意了。看，' + CRLF + '别哭，英理。',
           '对不起……真是大意了。' + CRLF + '看，别哭，英理。')],
    '6': [('兄长意识一断', '哥哥意识一断')],
    '9': [('他说肚子疼', '她说肚子疼')],
    '16': [('寄生的瞬间', '被寄生的瞬间')],
    '17': [('<DQ>匣<DQ>', '<DQ>匣子<DQ>')],
    '18': [('是爆発感染型的寄生灾兽。', '是爆发感染型的寄生灾兽。')],
    '19': [('力量…' + CRLF + '…一旦看了最后，就会被当作获取养分的依附体',
            '力量……' + CRLF + '一旦看了，就会被当作获取养分的依代')],
    '20': [('虽然时间上可能因人而异……' + CRLF + '很可能会逐渐被精神吞噬',
            '虽然时间上可能因人而异……从心弱的人开始，' + CRLF + '精神很可能被逐渐吞噬殆尽。')],
    '21': [('雄喜、前辈――对' + CRLF + '两人的担心在胸中掠过。',
            '雄喜、兼城前辈——' + CRLF + '对两人的担心掠过心间。')],
    '24': [('虽然没有持有希望的理由，' + CRLF + '…这也是一个非常大的光明。',
            '虽然没有抱有希望的理由，' + CRLF + '但也没有放弃的理由……这是非常大的光明。')],
    '31': [('兄长自己也有灾兽讨伐的计划。', '哥哥自己也有灾兽讨伐的计划。')],
    '32': [('现在的远山前辈的声音……' + CRLF + '不是平时战斗中的语调。是紧张的、',
            '现在的远山前辈的声音……' + CRLF + '不是平时战斗语调。是紧张、苦战的声音……')],
    '38': [('虽然是老一套的事情…' + CRLF + '…但被这样对待时，我几乎要流泪了。',
            '虽然是老一套的事情……' + CRLF + '但被这样对待时，我几乎要流泪了。')],
    '42': [('明白了…', '明白吗？')],
    '52': [('我一边继续打手机，' + CRLF + '一边走向一年级楼层的学生女生洗手间。',
            '我一边继续拨打电话，' + CRLF + '一边走向一年级楼层的学生女洗手间。')],
    '62': [('我要吃掉你……我要吃掉你…' + CRLF + '…你的……心……',
            '我要吃掉你……我要吃掉你……' + CRLF + '你的……心……')],
    '65': [('皐月那就在保健室睡吧', '皐月的话在保健室睡觉哦')],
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
