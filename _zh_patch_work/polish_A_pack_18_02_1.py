# -*- coding: utf-8 -*-
"""生成 text_18_02_1_ak 的 A 线校润 fix 文件（232 条，第 18 章 2-1 节，约会篇：情侣咖啡厅与归途）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_18_02_1_ak'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 告示原文语气：请入内————？
    '22': [('只有情侣男女方可入内〜', '仅限情侣男女，请入内————？')],
    # 漏译称呼「兼城」
    '24': [('等等，', '等等，兼城！')],
    # 「含みのある笑い方」= 意味深长的笑法
    '19': [('那意味深长的笑法是什么。', '那种意味深长的笑法是怎么回事。')],
    # 与 [96] 告示措辞统一
    '34': [('入店时，要请各位情侣', '入店时，请各位情侣')],
    # 「そんな風に言わないで」= 别那样说自己
    '67': [('所以请别那么说……至少', '所以请不要那样说自己……至少')],
    # 「かなり……いや相当」递进
    '70': [('相当……不，是真的高兴，但', '很……不，是非常高兴，但')],
    # 「胸焼け」= 发腻
    '100': [('从甜得让人胃灼的桃色空间脱身', '从甜得让人发腻的桃色空间脱身')],
    # 「もう終わりか」引语化
    '108': [('以及就这么结束了的寂寞。', '以及『就这么结束了么』的寂寞。')],
    # 「少なからず」= 相当程度（与 17_3-03 一致）
    '122': [('无疑她在某种程度上支撑着我。', '无疑她在相当程度上支撑着我。')],
    # 「また一緒です」= 还会在一起
    '134': [('嗯，又在一起了……', '嗯，还会在一起的……')],
    # 「この辺で」= 先到这里
    '137': [('那么，我就在这里了', '那么，我就先到这里了')],
    # 「遠慮気味」= 小心翼翼；「拘拘谨谨」误叠
    '166': [('拘拘谨谨相拥的样子。', '小心翼翼相拥的样子。')],
    # 「一定の距離を保ちながら」跨行断词重排
    '179': [('一边想着这些，我保持着' + CRLF + '一定距离跟在会长后面。',
             '一边想着这些，我隔着一段距离' + CRLF + '跟在会长后面。')],
    # 「まず」= 先是
    '203': [('我的处境。', '先是我的处境。')],
    # 「って事だ」= 就这么回事
    '210': [('嗯，果然只能继续往前走了——是吧。', '嗯，果然只能继续往前走了，就这么回事。')],
    # 「だけど」= 不过
    '213': [('只是，要怎么进这座宅邸。', '不过，要怎么进这座宅邸呢。')],
    # 术语：蜃景
    '216': [('若是蜃气楼', '若是蜃景')],
    # 「毒を食らわば皿まで」= 一不做二不休
    '231': [('吃了毒，连盘子也……吗', '一不做二不休……吧')],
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