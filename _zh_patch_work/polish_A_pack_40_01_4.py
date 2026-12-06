# -*- coding: utf-8 -*-
"""生成 text_40_01_4 的 A 线校润 fix 文件（73 条，朝仓暴走后的清算与告别）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_40_01_4'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 朝仓暴走后的清算与告别：断词跨行、错别字、漏译、误译、代词、专名、标点、全角数字
    '18': [('【女子生徒Ｃ】', '【女学生C】')],
    '24': [('现在说也没用的事', '事到如今说也没用。')],
    '27': [('你在乎那个奴隶吗……？', '你在乎那家伙吗……？')],
    '28': [('那时候……朝仓的脸看起' + CRLF + '来像被父母遗弃的孩子',
            '那时候……朝仓像被父母遗弃的' + CRLF + '孩子一样。')],
    '30': [('在露露大难临头的时候……竟然不见了……', '在露露大人大难临头的时候……竟然不见了……')],
    '35': [('哪里有那个……所以才这样', '正因为忙得不可开交……')],
    '41': [('那是怎么……', '那是什么意思……')],
    '43': [('这是什么尖叫声！？朝仓……是你干的吗！？', '这是什么尖叫声！？朝仓……是你这混蛋干的吗！？')],
    '49': [('远山！一个人很危险！！等等！！…' + CRLF + '…朝仓，这到底是怎么一回事！？',
            '远山！一个人很危险！！等等！！' + CRLF + '……朝仓，这到底是怎么一回事！？')],
    '50': [('这是在医院的病床上睡觉的那只母狗的能力啊…' + CRLF + '…半死不活的家伙，黑进她很容易',
            '这是在医院的病床上睡觉的那只母狗的能力啊……' + CRLF + '……半死不活的家伙，黑进她很容易')],
    '52': [('非常铃的响声是行动开始的信号……已经下达了', '紧急铃声是行动开始的信号……已经下达了')],
    '53': [('不过……剩下的只要把洗脑无效的学' + CRLF + '生会和风纪委员会的人都干掉就结束了',
            '不过……剩下的只要把洗脑无效的' + CRLF + '学生会和风纪委员会的人都干掉就结束了')],
    '55': [('通过这次清算，', '通过这次肃清，')],
    '65': [('……嘿，这是第一次啊，' + CRLF + '叫我名字的时候要不是在这种时候……',
            '……嘿，第一次啊，有人喊我名字' + CRLF + '要不是在这种时候……肯定会很高兴吧……')],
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
