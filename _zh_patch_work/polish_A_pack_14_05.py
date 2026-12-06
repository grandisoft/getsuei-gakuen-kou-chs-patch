# -*- coding: utf-8 -*-
"""生成 text_14_05_rr 的 A 线校润 fix 文件（321 条，第 14 章 05 节）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_14_05_rr'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

REPLACE = {
    # 「裏庭の先にある」= 位于后院尽头
    '1': [('在其后院前方的，久远院家。', '位于其后院尽头的久远院家。')],
    # 「影響なのだろう」的推测语气被吞
    '6': [('最强最恶的灾兽', '大概是最强最恶的灾兽')],
    # 「見事に倒壊」= 干脆利落地塌掉，非「漂亮」
    '8': [('漂亮地倒塌了。', '干净利落地倒塌了。')],
    # 「制限を解放された」= 限制被解除，原译「被解放限制」歧义
    '18': [('被解放限制的那份力量', '被解除限制的那份力量')],
    # 「おかげで」= 多亏如此
    '45': [('多亏此我们才赶上了市能濑先生', '多亏如此，我们才赶上了市能濑先生')],
    # 「血の赤で爛々と輝く瞳」
    '61': [('血红地炯炯发光的眼睛。', '血红色炯炯发光的眼瞳。')],
    # 「たい……が……さま」= 大河様（御月大河），非「大人」
    '72': [('大……人……大人……', '大……河……大人……')],
    # 「下部」统一译「部下」
    '87': [('两名部属破风而去。', '两名部下破风而去。')],
    # 「かすり傷」= 擦伤，原译「带伤」为错字
    '99': [('连带伤都没有。', '连擦伤都没有。')],
    # 「届いてる」= 心意传达到了
    '118': [('已经……收到了吧，', '已经……传达到了吧，')],
    # 「大丈夫じゃなくたって」= 就算不顺利，原译「就算没问题」意思相反
    '132': [('不过，就算没问题，我也会去做。', '不过，就算不顺利，我也会去做。')],
    # 与 [163] 同一句，补回第二个「コロセ」
    '137': [('——杀，杀死久远院', '——杀，杀死久远院，杀死')],
    # 「私……は……」是被打断的「我是……」，非否定「不」
    '150': [('我……不……呃！', '我……是……呃！')],
    # 「蹂躙」为日文汉字，中文作「蹂躏」
    '162': [('蹂躙', '蹂躏')],
    # 与 [137] 用词统一
    '163': [('——杀，杀掉久远院，杀掉', '——杀，杀死久远院，杀死')],
    # 「守ってくれたから」的因果被吞
    '168': [('守护了我的心。', '是因为守护了我的心。')],
    # 「そこだ」= 就是那里
    '200': [('就是那！', '就是那里！')],
    # 「見えた」补回「看见了」
    '226': [('在看似要死无数次战斗里，出现了终结的曙光。', '在看似要死无数次的战斗中，看见了终结的曙光。')],
    # 「装甲の上から斬り飛ばす」= 连同装甲一起斩飞
    '231': [('隔着装甲斩飞了我的手臂。', '连同装甲一起斩飞了我的手臂。')],
    # 「吸い取られた」不该断成「被吸，走了」
    '250': [('……被吸，走了？', '……被吸走了？')],
    # 补回主语「会长」的动作方向
    '255': [('剩下那只黑鬼逼近。', '朝剩下那只黑鬼逼近。')],
    # 「いやらしく」= 猥琐地
    '261': [('会长的嘴角，讨厌地歪起。', '会长的嘴角，猥琐地歪起。')],
    # 「ルルの光無き今」= 露露的光已不在
    '277': [('露露无光的现在，我必死无疑。', '露露的光已不在，我必死无疑。')],
    # 阿式为女性集团，用「她们」
    '294': [('也就是阿式他们的总本山吗……', '也就是阿式她们的总本山吗……')],
    # 行尾省略号被截断成单点，且首句「虽然」已表转折，「但」可省
    '300': [('但那份无法言说的心，我确实感受到了…', '那份无法言说的心，我确实感受到了……')],
    # 术语「大いなる意思」= 伟大意志，不加「的」
    '306': [('伟大的意志无视我，', '伟大意志无视我，')],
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
# 202 的全角空格位于行末，中文排版不加行尾全角，跳过
SPACE_SKIP = {'202'}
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
