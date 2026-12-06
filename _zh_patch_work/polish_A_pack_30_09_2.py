# -*- coding: utf-8 -*-
"""生成 text_30_09_2 的 A 线校润 fix 文件（85 条，匣中阴谋与复仇对峙）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_30_09_2'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 匣中阴谋与复仇对峙：断词跨行、错别字、漏译、误译、代词、标点
    '3': [('虽然设法逃进了附近偶然发现的门，' + CRLF + '但这里……是……以前来过的灾兽的研究室。',
           '虽然设法逃进了附近偶然发现的门，' + CRLF + '但这里……是以前来过的灾兽的研究室吗？')],
    '7': [('从我第一次看到这个房间的时' + CRLF + '候起，我的计划就已经开始了……',
           '从我第一次看到这个房间时' + CRLF + '我的计划就已经开始了……')],
    '11': [('想知道吗？他们在这里到底在做什么。', '想知道吗？他们在这里到底在做什么？')],
    '14': [('但那些卑劣的家伙在匣中仍求私利' + CRLF + '最后开始了某项研究',
            '但那些卑劣的家伙在匣子中仍追逐私利私欲' + CRLF + '最后开始了某项研究')],
    '16': [('本该开发疫苗的那些人，' + CRLF + '反而寻求化身病毒存在的灾兽的力量',
            '本该开发疫苗的那些人，' + CRLF + '反而寻求具现化为病毒的灾兽的力量')],
    '17': [('连本来的职责也放弃了，' + CRLF + '开始沉迷于为了自己而进行…',
            '连本来的职责也放弃了，' + CRLF + '开始沉迷于为自己争霸……')],
    '20': [('奴隶们在这里制造的武器，' + CRLF + '是因为它具有聚集灾兽力量的性质……',
            '那些家伙在这里制造的武器，' + CRLF + '是因为它具有聚集灾兽力量的性质……')],
    '23': [('然后，只要用那件武器打倒从梅框架发' + CRLF + '放用于实验的灾兽，力量就会聚集',
            '然后，只要用那件武器打倒从梅框架' + CRLF + '发放的用于实验的灾兽，力量就会聚集')],
    '30': [('咯咯……想必你非常讨厌创造这' + CRLF + '个世界的那些人吧……',
            '咯咯……想必你非常讨厌创造' + CRLF + '这个世界的那些人吧……')],
    '32': [('大家的家人，也被消掉了吗…', '大家的家人也被消掉了吗……')],
    '36': [('嘛，虽然也有例外…' + CRLF + '…没办法，他对我也有恩情……',
            '嘛，虽然也有例外……' + CRLF + '没办法，他对我也有恩情……')],
    '37': [('确实，我也能理解家伙的心情。' + CRLF + '如果我处在他的立场上，也许也会做同样的事。',
            '确实，我也能理解这家伙的心情。' + CRLF + '如果我处在他的立场上，也许也会做同样的事。')],
    '45': [('外面御月正在战斗。' + CRLF + '他那家伙也还没有放弃。',
            '外面御月正在战斗。' + CRLF + '那家伙也还没有放弃。')],
    '47': [('咕……你这家伙，给我稳住……' + CRLF + '！现在可不是被头痛打败的时候……！！',
            '咕……你这家伙，给我稳住……！' + CRLF + '现在可不是被头痛打败的时候……！！')],
    '58': [('不是让我不要舔……我不是说过吗！！？', '说了别小看我……我不是说过吗！！？')],
    '63': [('如果是茜的话，就和其他被试体融合了哦！' + CRLF + '我只是借用了名字，纯粹的伪造……很奇怪吧！',
            '如果是茜的话，就和其他被试体融合了哦！' + CRLF + '我只是借用了名字，纯粹的冒牌货……很奇怪吧！')],
    '65': [('一直扮演小丑的我，' + CRLF + '你们知道我有多么嫉妒吗！？',
            '一直扮演小丑的我，' + CRLF + '你知道我有多么嫉妒吗！？')],
    '68': [('你是想毁掉一切，' + CRLF + '然后向那些创造你的人…',
            '你是想毁掉一切，' + CRLF + '再向创造你的人复仇吗？')],
    '74': [('不会违背！！', '我没说错！！')],
    '76': [('你所做的事情，是对' + CRLF + '那些努力奋斗的人的亵渎！我不会承认那种事情！',
            '你所做的事情，是对那些' + CRLF + '努力奋斗的人的亵渎！我不会承认那种事情！')],
    '81': [('……嗯？', '……………………嗯？')],
    '83': [('怎么会……为、为什么……' + CRLF + '大……河…………大、人…………',
            '怎么会……为、什、么……' + CRLF + '大……河…………大、人…………')],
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
