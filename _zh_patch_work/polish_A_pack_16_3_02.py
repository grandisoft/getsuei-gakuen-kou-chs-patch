# -*- coding: utf-8 -*-
"""生成 text_16_3-02_rt 的 A 线校润 fix 文件（270 条，第 16 章 3-2 节）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_16_3-02_rt'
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
    # 「おそらく律の兄だろう、執行蓮」同位语，避免双「的」
    '34': [('还有大概是律的哥哥的执行莲。', '还有律那位哥哥——执行莲。')],
    # 「全部忘れて」是母亲的请求
    '99': [('莲和爸爸的事已经够了。' + CRLF + '全忘掉？那可不是能随随便便解决的事啊。',
            '莲和爸爸的事就别再管了。' + CRLF + '全都忘掉吧。那不是能想办法解决的事啊。')],
    # 「是不是不是」双重否定拗口
    '141': [('本座，是不是不是执行的女儿？', '本座，难道不是执行家的女儿吗？')],
    # 错字：东
    '187': [('说東说西', '说东说西')],
    # 「べべべ別になんでも良かろう」是没特别说什么
    '188': [('才、才没有呢！', '才、才没说什么呀！')],
    # 「痴れ者」=蠢货，与下一条一致
    '192': [('咕呜呜……，你这家伙……笨蛋！', '咕呜呜……你这家伙……蠢货！')],
    '193': [('啊啊，我就是笨蛋。', '啊啊，我就是蠢货。')],
    # 「間が出来た」是喘息空档
    '199': [('多亏如此，稍微有了点空隙。', '多亏如此，稍微有了点空档。')],
    # 句式重构，原文是整理后得出结论
    '210': [('我把刚才想到的迹象和整理好的假设，' + CRLF + '得出的结论讲给律听。',
             '我把刚才想到的事和假设整理后，' + CRLF + '得出了结论，讲给律听。')],
    # 「繋がって来た」是关联起来，非「联系吻合」
    '211': [('与现实的联系奇异地吻合的『暗之蜃景』。', '与现实奇妙地关联起来的『暗之蜃景』。')],
    # 成语规范：浑水摸鱼；删冗余「找个机会」
    '260': [('也可以趁和灾兽战斗时混水摸鱼，' + CRLF + '找个机会。',
             '也可以趁和灾兽战斗时' + CRLF + '浑水摸鱼。')],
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