# -*- coding: utf-8 -*-
"""生成 text_14_03_1_rr 的 A 线校润 fix 文件（309 条）。

REPLACE 精确片段替换 + 锚点法补全角空格 + 省略号句号。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_14_03_1_rr'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

REPLACE = {
    # 掛け声「でぇぃっ」音译「得诶」生硬
    '7': [('得诶！', '嘿呀！')],
    # 「ってことは」= 也就是说
    '23': [('说起来恶鬼，', '也就是说，恶鬼')],
    # 「どうも…本当に」语气
    '24': [('真是变得麻烦了，真的。', '看来事情真变麻烦了，真的。')],
    # 「鼻をかむ」= 擤鼻子，非擦鼻子
    '36': [('擦了擦鼻子', '擤了擤鼻子')],
    # 术语：後堂さん → 后堂前辈（不可用「先生」）
    '123': [('后堂先生……请您息怒', '后堂前辈……请您息怒')],
    # 「土下座」全库译「下跪 / 下跪磕头」
    '126': [('土下座……吗。', '下跪……吗。')],
    # 「喝斥」为错字，应作「呵斥」
    '137': [('一声喝斥', '一声呵斥')],
    # 「〜したいのは山々だが」转折丢失
    '170': [('去和阿式说话。', '去和阿式说话，可是……')],
    # 「状態も状態」= 状况很不妙
    '171': [('麻生那样子也确实是那样，我不好开口。', '麻生的状况也确实糟，我不好开口。')],
    # 「純然」→「纯然不便」不成词
    '180': [('我行动就纯然不便', '我行动就单纯变得不方便')],
    # 「迷惑行為での主張」搭配
    '186': [('用捣乱行为来主张', '靠捣乱行为来主张')],
    # 「テロ」= 恐怖袭击，非「恐怖领域」
    '189': [('踏进了恐怖领域。', '踏进了恐怖袭击的领域。')],
    # 「聞くに堪えない」= 不堪入耳
    '219': [('无法入耳的喊叫', '不堪入耳的喊叫')],
    # 原文 <ruby>（笑）</ruby> 漏译
    '247': [('这个蠢货差不多吗', '这个蠢货（笑）差不多吗')],
    # 术语：朝倉自称「私」→ 我；「本座」是委员长专用
    '249': [('竟敢愚弄本座', '竟敢愚弄我')],
    # 术语：大いなる意思 → 伟大意志，不可译作「神」
    '250': [('戏搅了，神一定会发火吧？', '戏搅了，伟大意志一定会发火吧？')],
    # 「〜くらいなら」= 与其
    '265': [('如果会有这种心情，', '与其变成这种心情，')],
    # 「求める声」漏译
    '267': [('呼唤阿式的声音。', '呼唤阿式之声。渴求之声。')],
    # 「阿式との話」= 和阿式要说的话
    '287': [('和阿式的话，今晚之内', '和阿式要说的话，今晚之内')],
    # 「不穏な空気」= 不祥的气息
    '301': [('林中另一侧弥漫的不安稳空气，', '林对面弥漫的不祥气息，')],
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


def insert_spaces(zh, anchors):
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
        out = out[:k + 1] + '\u3000' + out[k + 1:]
        pos = k + 2
        done += 1
    return out, done


report = []
for k, zh in list(fix.items()):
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
            ny, d = insert_spaces(y, anchors)
            hit += d
            newb.append(ny)
        else:
            newb.append(y)
    if hit:
        # 行尾全角空格按既定策略去掉（中文排版不加行尾全角）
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
