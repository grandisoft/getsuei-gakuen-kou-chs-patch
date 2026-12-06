# -*- coding: utf-8 -*-
"""生成 text_14_03_3_rr 的 A 线校润 fix 文件（206 条）。

REPLACE 精确片段替换 + 锚点法补全角空格 + 省略号句号。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_14_03_3_rr'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

REPLACE = {
    # 「エージェント」全库以「特工」为主流，统一
    '5': [('久远院的探员动了起来。', '久远院的特工动了起来。')],
    # 「鬼と戦う超人」= 与鬼战斗的超人
    '33': [('与斗鬼超人的激战。', '与斗鬼的超人的激战。')],
    # 说话人是田中本人，「ハザードではない」指我々
    '35': [('我只能明说，他们不是灾兽。', '至少可以明说，我们不是灾兽。')],
    # 「そんな」= 不会吧，非「不对」
    '41': [('不对，确实刺中了心脏……', '不会吧，确实刺中心脏……')],
    # 术语：蜃気楼 → 蜃景（本包混用「海市蜃楼/蜃景」）
    '45': [('海市蜃楼！', '蜃景！')],
    '50': [('所有的海市蜃楼，从出现到消散', '所有的蜃景，从出现到消散')],
    # 「映し身」= 分身
    '46': [('浮现出好几个身影。', '浮现出好几个分身。')],
    # 「頭突きをかまし」= 来了一记头槌
    '65': [('佐藤朝挥来的钝器撞上去一头，', '佐藤对着挥来的钝器来了一记头槌，')],
    # 引号统一为『』
    '74': [('“再刺一百把”', '『再刺一百把』')],
    '76': [('“跨过我们的尸体过去吧”，', '『跨过我们的尸体过去吧』，')],
    # 御月（女）与双邑（男）为混合群体，应用「他们」
    '84': [('我不知道她们是', '我不知道他们是')],
    '85': [('若她们站到敌对一方，', '若他们站到敌对一方，')],
    # 「精神が汚染された」语序
    '95': [('连你也精神被污染了吗……', '连你的精神也被污染了吗……')],
    # 「真横に」= 横向
    '105': [('被朝正侧面弹飞了。', '被横向弹飞了。')],
    '125': [('正要冲向我，会长脚边', '正要冲向我的会长脚边，')],
    # 断行把「不熟悉」拆开了
    '152': [('是因为连续用了不\r\n熟悉的副会长能力吗。', '是因为不熟悉副会长能力\r\n还连续用了好几次吗。')],
    # 术语：「心の負荷」→「心里的负担」
    '161': [('众人的心之负荷', '众人心里的负担')],
    # 「今」后置，原译「了吧——现在」生硬
    '172': [('但是，阿式没醒，恐怕佐藤和田中', '但是，阿式没醒，而如今恐怕佐藤和田中'),
            ('已被学生会消灭了吧——现在。', '已被学生会消灭了吧。')],
    # 「話が通る」= 说得通 / 打过招呼
    '197': [('能打招呼？', '能说得通？')],
    # 「応変」= 随机应变
    '205': [('……我们的神希望应变', '……我们的神希望随机应变')],
    '155': [('有大量久远院的探员。', '有大量久远院的特工。')],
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
SPACE_SKIP = {'31'}  # 译文已与日文等长，补全角空格会超长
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
print('已生成 fix_%s.json %d 条，替换 %d 条，空格改动 %d 条，句号改动 %d 条'
      % (NAME, len(fix), len(REPLACE), len(report), changes))
