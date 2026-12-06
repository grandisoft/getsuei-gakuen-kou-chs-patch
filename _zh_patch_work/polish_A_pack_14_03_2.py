# -*- coding: utf-8 -*-
"""生成 text_14_03_2_rr 的 A 线校润 fix 文件（266 条）。

主要问题：阿式（女神）被系统性误用「他」，全部改「她」。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_14_03_2_rr'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

REPLACE = {
    # 佐藤是在说「我们每晚都够辛苦」，非「辛苦你了」
    '24': [('每晚都辛苦你了', '每晚都够辛苦的')],
    # 原文「いたら。」为未完成的条件句，不应补「也没用」
    '33': [('我在场也没用。', '我在场的话。')],
    # 「山小屋」统一作「山间小屋」（本包混用木屋/山间小屋）
    '44': [('守在木屋前的田中', '守在山间小屋前的田中')],
    # 阿式为女神，代词应为「她」
    '49': [('希望你能去支撑他。', '希望你能去支撑她。')],
    '64': [('他也没有察觉的样子。', '她也没有察觉的样子。')],
    '66': [('我轻轻把手放在他头上打招呼。', '我轻轻把手放在她头上打招呼。')],
    '70': [('他刚才哭过吧。', '她刚才哭过吧。')],
    '85': [('因为他在拼命想跨过这场试炼。', '因为她在拼命想跨过这场试炼。')],
    # 「傷付けられて」= 被伤害，非被刺伤
    '79': [('被刺伤。', '被伤害。')],
    # 引号统一：项目内强调用『』，此处误用‘’
    '100': [('在‘人’的意义上', '在『人』的意义上'),
            ('但他本人并没有这种自觉。', '但她本人并没有这种自觉。')],
    # 「胸の中の阿式」= 你心中的阿式，非「怀里的」
    '109': [('你去问问怀里的阿式吧，', '你去问问你心中的阿式吧，')],
    # 「阿式を求める負荷」语序
    '113': [('就会有人对阿式产生需求的重负。', '就会在别人身上生出渴求阿式的负担。')],
    # 「『人』として……なんだろう？」= 该怎么做
    '120': [('作为『人』……该怎么说呢？', '作为『人』……该怎么做呢？')],
    # 谚语「毒を食らわば皿まで」原译生硬
    '127': [('决心要吃毒就吃到盘子的我，也一样。', '决定连盘子一起吃下毒的我，也一样。')],
    '132': [('他很清楚这事有多难', '她很清楚这事有多难')],
    '133': [('他还是说要去做。', '她还是说要去做。')],
    '135': [('你的意志不会浅薄到，', '你的意志不至于浅薄到，')],
    '144': [('……又会变成同样的重复哦？', '……又会重复同样的事哦？')],
    '153': [('我想他察觉到了。', '我想她察觉到了。')],
    # 「今度こそ、俺も……だな」= 这次轮到我也……了
    '164': [('不，这次我也要想……是吧。', '不，这次就轮到我也……了吧。')],
    '169': [('在阿式身边支持他。', '在阿式身边支持她。')],
    '170': [('我心里怀的是确定的决心。', '我心中怀着确定的决心。')],
    '180': [('这场异常，就让今天做个了结吧。', '这场异常事态，就在今天做个了结吧。')],
    '226': [('看来他是想一次性对所有人，', '看来她是想一次性对所有人，')],
    '229': [('我得去支撑他一把……对吧。', '我得去支撑她一把……对吧。')],
    '240': [('虽然不清楚他实际在做什么。', '虽然不清楚她实际在做什么。')],
    '254': [('全是久远院在幕后。', '全是久远院在幕后搞的。')],
    '260': [('去山丘那边的木屋看看。', '去山丘那边的山间小屋看看。')],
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
