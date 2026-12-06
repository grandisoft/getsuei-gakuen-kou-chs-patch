# -*- coding: utf-8 -*-
"""生成 text_17_2-03_2_ky 的 A 线校润 fix 文件（280 条，第 17 章 2-3 节后半，后堂家庭大战、英理灾兽化袭来）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_17_2-03_2_ky'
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
    # 重排断句
    '11': [('正如担心的那样，后堂前辈立刻挥拳，' + CRLF + '而那拳头被轻巧躲开等等，事有很多，但在这之前。',
            '如担心的那样，后堂前辈当场挥拳、' + CRLF + '拳头又被轻巧躲开等等，事不少，但在此之前。')],
    # 「そこらの女子」= 街上的女孩
    '13': [('比附近的女孩子还小。', '比街上的女孩还矮小。')],
    # 语义补全
    '19': [('母亲被灾兽杀了，你可真能瞒这么多年', '母亲被灾兽杀了这件事，你可真能瞒这么多年')],
    # 「待て待て」叠词
    '25': [('嗯？等等。等等，冷静点，我。', '嗯？等等。等等等等，冷静点，我。')],
    # 「上演着的」
    '41': [('展开的奇妙父子争吵。', '上演着的奇妙父子争吵。')],
    # 「いちいち」= 专门
    '47': [('都要一个个摆姿势', '都要专门摆个姿势')],
    # 「浮かばれねぇ」= 死不瞑目
    '56': [('妈妈也死得不甘啊', '妈妈也死不瞑目啊')],
    # 「うすっぺらい」= 浅薄
    '68': [('真是个处处轻薄的家伙……', '真是个浅薄透顶的家伙……')],
    # 「嘘だろ？」= 骗人的吧
    '90': [('什、什么啊，刚才的…真的假的？', '什么啊，刚才的…骗人的吧？')],
    # 语气停顿
    '96': [('不行的恭君，你们是赢不了我们的', '不行的，恭君，你们是赢不了我们的')],
    # 「かっさらう」= 抢走
    '102': [('还把她夺走了？', '还把她抢走了？')],
    # 「そんな物音」指突然响起的响动
    '133': [('那种声响响起，几乎是同时。', '一声响动，几乎同时响起。')],
    # 「朱音チャン」= 朱音酱
    '140': [('是朱音的计划吗？', '是朱音酱的计划吗？')],
    # 「テメェはあああっ」
    '177': [('你这混————！', '你这混账啊啊啊啊啊啊！')],
    # 错字：「得」→「的」
    '194': [('可不是睡觉得时候！', '可不是睡觉的时候！')],
    # 「不安から生じた」= 由不安催生
    '197': [('是由不安生的确信。', '是由不安催生的确信。')],
    # 「足りてないぜ？」是断言非疑问求证
    '205': [('还不够吧？', '还差得远呢？')],
    # 「有り余るくらい」= 多到用不完
    '210': [('影子长度足够，甚至多到有余。', '影子长度多到用不完。')],
    # 「影が触れた以上」= 一旦被影子碰到
    '211': [('影子碰到之物，那具身体已是我的木偶。', '一旦被影子碰到，那具身体已是我的木偶。')],
    # 断句
    '222': [('可我在后堂前辈嘴里是豆芽。也没人望。', '可我在后堂前辈嘴里是豆芽，也没有人望。')],
    # 「蹴破らせ」是使役：操纵他踢破
    '249': [('踢破拉门，不管本人意愿，', '操纵他踢破拉门，不管本人意愿，')],
    # 「ただの操り人形」= 任人摆布的木偶
    '261': [('你被当成一个纯粹的木偶了！', '你就是个任人摆布的木偶啊！')],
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