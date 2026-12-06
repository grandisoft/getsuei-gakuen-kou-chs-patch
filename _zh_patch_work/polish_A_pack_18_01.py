# -*- coding: utf-8 -*-
"""生成 text_18_01_ak 的 A 线校润 fix 文件（240 条，第 18 章 1 节，兼城线开场：尾行会长与教室风波）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_18_01_ak'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 「〜といい」句式：昨晚的样子也好
    '1': [('昨晚的举动加上现在，会长明显不正常……', '昨晚的样子也好，现在的会长明显不对劲……')],
    # 「心の中で自分自身が」= 心里有个自己
    '6': [('心里自己在喊着停下。', '心里有个自己在喊着住手。')],
    # 「異質」= 异样
    '8': [('如今的会长异质到这种地步。', '如今的会长异样到这种程度。')],
    # 「無事では済まない」= 没法平安收场
    '13': [('这次说不定就不是平安能了事的。', '这次说不定就没法平安收场了。')],
    # 「草を踏みつける」= 踩踏草丛
    '22': [('我听见像有人踩草的声音。', '我听见了仿佛有人踩踏草丛的声音。')],
    # 「〜ながら歩いて行く」跨行重组
    '37': [('像是在窥探四周般东张西望' + CRLF + '地走着。',
            '像是在窥探四周一样东张西望，' + CRLF + '朝前走去。')],
    # 「お方では」= 那位
    '102': [('难道你是坐在浩前辈旁边的哪位！', '莫非你就是浩前辈邻座的那位！？')],
    # 「深深深呼吸」叠字误
    '120': [('然后深深深呼吸。', '然后深深地呼吸。')],
    # 「まばらだ」= 稀稀拉拉
    '140': [('到座的学生也还稀疏。', '就座的学生也还稀稀拉拉。')],
    # 「むぅ〜！むむ！」= 唔～
    '142': [('嗯～！嗯嗯！', '唔～！唔唔！')],
    # 「話は聞かせてもらった」= 你们的对话我可听到了
    '155': [('我也听见了！！', '你们的对话我可听到了！！')],
    # 「しっ……」慌乱口吃
    '162': [('不……不知道啦……！！', '才……才不知道呢……！！')],
    # 「嫌って訳じゃない」指那份经历非讨厌你
    '211': [('我并不是讨厌你的意思……', '其实我也并不讨厌……')],
    # 「〜イメージはあまりない」句式杂糅重排
    '231': [('兼城认真又文静，的确不太像会' + CRLF + '和异性玩闹的那种印象……',
             '兼城认真又文静，确实没有那种' + CRLF + '和异性玩闹的印象……')],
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