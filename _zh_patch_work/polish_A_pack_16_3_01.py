# -*- coding: utf-8 -*-
"""生成 text_16_3-01_rt 的 A 线校润 fix 文件（198 条，第 16 章 3-1 节）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_16_3-01_rt'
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
    # 「呆れられ」是被嫌弃/无语
    '9': [('麻生担心，副会长则是一脸呆住。', '麻生担心，副会长则一脸嫌弃。')],
    # 「こここ」结巴在名字上
    '20': [('啊……你、你你浩！？', '啊……浩、浩浩浩！？')],
    # 「締まらねぇ」是不像样，非「收尾」
    '41': [('这样下去不管做什么都不收尾哦？', '那样做起来怎么都不像样哦？')],
    # 远山自称应是「我」，「本座」是律的
    '59': [('……好好好，是本座这搭档不好。', '……好好好，是这搭档没当好。')],
    # 「誤魔化し」是糊弄自己感觉
    '62': [('为了掩饰自己对这份感觉的动摇，', '也算是糊弄一下自己的感觉，')],
    # 「その……」是「那个……」的结巴
    '67': [('这、这是……那、那是武者震！', '这、这是……那、那个……是武者震！')],
    # 「あれ」是迟疑回想
    '86': [('今天应该是二月的……啊，15号吧？', '今天应该是二月的……咦，15号吧？')],
    # 「コンビニのシール」是便利店贴纸，非便利贴
    '93': [('便利贴上还标着价格呢？', '还贴着便利店的价签呢？')],
    # 「わざわざありがとう」语序
    '112': [('谢谢你特意的，律。', '特意为我，谢谢了，律。')],
    # 「集中砲火」主语是律被围攻
    '155': [('要是我不在，今天大概会成为集中火力吧。', '正因为我不在，今天她一定被火力集中了吧。')],
    # 「炸裂」更贴原文
    '168': [('踢。爆裂。', '踢击。炸裂。')],
    # 「うぇぇ」是呜咽
    '178': [('……诶？等、呜、呃嘿！？', '……诶？等、呜、呜欸！？')],
    # 与校内广播「执行律同学」一致
    '195': [('执行律小姐', '执行律同学')],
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