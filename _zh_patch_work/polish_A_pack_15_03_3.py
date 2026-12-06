# -*- coding: utf-8 -*-
"""生成 text_15_03_3_st 的 A 线校润 fix 文件（225 条，第 15 章 03-3 节）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_15_03_3_st'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

REPLACE = {
    # 「賑やかに、ってね」原译“热闹些，这样”收尾生硬
    '6': [('既然要办就办得热闹些，这样。', '既然要办就办得热闹点嘛。')],
    # 「副会長に気づかれないよう」= 做得不被副会长发现，原译“让她被…察觉”指代不清
    '9': [('而且，不能让她被副会长察觉。', '而且，要做得不让副会长察觉。')],
    # 「い、意外と…」是“いや”的起头，原译丢了这层
    '18': [('我、我觉得她会意外地高兴哦？所以你也', '不、不过我觉得她会意外地高兴哦？所以你也')],
    # 「ブービー」= 倒数第一/垫底
    '23': [('所以我就成了倒数的那个？', '所以我就成了垫底的？')],
    # 「下心の魔人」= 别有居心的魔人，不是“下流魔人”
    '29': [('把我当下流魔人，跑去向麻生告状。', '把我当成别有居心的魔人，跑去向麻生告状。')],
    # 「気付けって結構無／理な話だ」日文断在“無／理”，中文跟着断成“难／了”
    '32': [('那样的话算是成功了，可要我自己察觉也太难\r\n了。我真想说，迟钝的人是你。',
            '那样的话算是成功了，可要我自己察觉\r\n也太难了。我真想说，迟钝的人是你。')],
    # 「使い潰す」= 用到废，比“用到底”更贴合御月的口气
    '42': [('皐月！这是个机会！这个前辈就算\r\n用到底，你也得在这里拿出勇气来！',
            '皐月！这是个机会！这个前辈就算\r\n用废了，你也得在这里拿出勇气来！')],
    '43': [('你说用到底……', '你说用废……')],
    # 「そう、映ってしまっている」= 在麻生眼里就成了这样
    '55': [('是的，就是这么映出来的。', '是的，就这么映在她眼里。')],
    # 「言えなかった／だけで」中文断在“说／出口”
    '69': [('副会长只是笨拙，只是碍于立场没法说\r\n出口而已，她一直都在真心担心你',
            '副会长只是笨拙，只是碍于立场\r\n没法说出口而已，她一直都在真心担心你')],
    # 「イメージの問題なのか」= 问题出在意象上
    '87': [('现在的理解度大约九成，问题是意象吗。', '现在的理解度大约九成，问题出在意象上吗。')],
    # 「命短し恋せよ乙女」是固定句，原译直接留了日文
    '122': [('所谓命短し恋せよ乙女，\r\n别让人等太久哦？',
             '所谓『人生苦短，恋爱吧\r\n少女』，别让人等太久哦？')],
    # 「我侭を言った事があったらしい」原译“那样耍过任性”不成句
    '150': [('据说我那样耍过任性。', '据说我那时候闹过一回任性。')],
    # 「怒るかもしれないが」句尾的「が」原译丢了
    '207': [('这样说她可能会生气……。', '这样说她可能会生气，不过……')],
    # 「こ、浩先輩」有口吃，原译未体现
    '209': [('浩……前辈……', '浩、浩前辈……')],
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

# 「幸恵さん」统一作「幸惠女士」
n_mei = 0
for k, zh in fix.items():
    if '幸惠姐' in zh:
        n_mei += zh.count('幸惠姐')
        fix[k] = zh.replace('幸惠姐', '幸惠女士')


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
            ny, d = insert_spaces(y, anchors)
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
print('已生成 fix_%s.json %d 条，替换 %d 条，幸惠姐→女士 %d 处，空格改动 %d 条，句号改动 %d 条'
      % (NAME, len(fix), len(REPLACE), n_mei, len(report), changes))
