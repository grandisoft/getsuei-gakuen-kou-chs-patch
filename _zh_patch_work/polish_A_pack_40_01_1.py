# -*- coding: utf-8 -*-
"""生成 text_40_01_1 的 A 线校润 fix 文件（98 条，断词跨行、标点异常、漏译误译与术语统一）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_40_01_1'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 断词跨行、标点异常、漏译误译、专名与术语统一
    '7': [('——主机最警惕的是由致' + CRLF + '命错误引起的程序反叛。',
           '——主机最警惕的是由致命' + CRLF + '错误引起的程序反叛。')],
    '8': [('如果拥有匣管理权限的露露大人抱' + CRLF + '有敌对的意图的话，将会变得相当麻烦。',
           '如果拥有匣子管理权限的露露大人' + CRLF + '抱有敌对的意图的话，将会变得相当麻烦。')],
    '13': [('简直像圣人一样，', '简直像圣人，或者装神弄鬼。')],
    '14': [('结果，到目前为止，除了继续静观之外' + CRLF + '，没有有效的手段。',
            '结果，目前除了继续静观之外，' + CRLF + '没有有效的手段。')],
    '16': [('……监视起来很方便，', '……监视起来很方便呢。')],
    '29': [('接下来是大家期待已久的露露大人的登…', '接下来是期待已久的露露大人的登场！')],
    '30': [('诶！？还不走的话不要啊！', '诶！？还不想走啊——！')],
    '37': [('讲演会', '演讲会')],
    '40': [('呃……那个……', '呃……啊、那个……')],
    '44': [('让人心痛的女孩', '让人尴尬的女孩')],
    '46': [('总比像你们那样的讨厌女人强吧？', '总比你们那种烂女人强吧？')],
    '53': [('佐藤！等一…', '佐藤！等一下！')],
    '54': [('露露请好好听露露大人的话！', '请好好听露露大人说话！')],
    '60': [('接下来不是露露要让男生们开心…', '接下来露露要让男生们开心了吧？')],
    '63': [('那家伙是怎么回事啊我可是特意放学后才过来呢？',
            '那家伙是怎么回事啊，我可是特意放学后才过来呢？')],
    '66': [('是啊，佐藤先生/小姐，', '是啊，佐藤，回头见～！')],
    '70': [('不……田中没有错的', '不……田中没有做错哦')],
    '71': [('讲座会', '演讲会')],
    '75': [('呵呵，真高兴', '呵呵，真高兴。')],
    '77': [('哼……不值一提的闹剧', '哼……连闹剧都不如')],
    '85': [('这朝仓，我将成为您的手脚。', '我朝仓，愿成为您的手足。')],
    '90': [('朝仓、月兔欢迎你哦', '朝仓，月兔欢迎你哦')],
    '91': [('不过，大家要和睦相处……', '不过，大家要和睦相处……这是参加条件')],
    '96': [('……你、在盘算什么？', '……你在盘算什么？')],
    '97': [('背叛露露大人的信任可不行哦', '背叛露露大人的信任我可饶不了你')],
    '98': [('腐败的学校', '腐败的学园')],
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
