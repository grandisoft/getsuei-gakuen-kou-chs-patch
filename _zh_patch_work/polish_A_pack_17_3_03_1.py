# -*- coding: utf-8 -*-
"""生成 text_17_3-03_1_ky 的 A 线校润 fix 文件（196 条，第 17 章 3-3 节前半，濑川操偶计策、山丘增殖灾兽群战）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_17_3-03_1_ky'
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
    # 重排超长：「这样的我如今能这样，……」23>22
    '2': [('这样的我如今能这样，和御月走在夜晚的住宅区，' + CRLF + '全靠濑川。',
           '这样的我如今还能和御月' + CRLF + '走在夜晚的住宅区，全靠濑川。')],
    # 「してやったり」= 正中下怀
    '19': [('不过实际上是我们赢了。', '不过实际上正中我们下怀。')],
    # 「また襲う」= 袭胸梗
    '38': [('濑川，真动手的话我还会袭击你', '濑川，真写的话我还会袭胸的哦')],
    # 「見た」= 见过
    '42': [('就是以前见女神模式阿式的那个小屋。', '就是以前见过女神模式阿式的那个小屋。')],
    # 「摘下眼镜的我的眼睛」双「的」
    '61': [('摘下眼镜的我的眼睛，', '摘下眼镜后的这双眼，')],
    # 术语：蜃気楼→蜃景
    '65': [('也不是蜃气楼。', '也不是蜃景。')],
    # 「異常な数」= 数量异常多
    '67': [('难怪这几天出现异常的数量。', '难怪这几天出现的数量异常多。')],
    # 「胴を薙ぎ払う」主谓明确
    '84': [('用护手的爪子扫开逼近灾兽的躯干。', '用护手的爪子横扫逼近灾兽的躯干。')],
    # 「一度後退し」= 先退开
    '85': [('我后退一次，在濑川身前', '我先退开，在濑川身前')],
    # 「栄斗さん」敬称
    '95': [('荣斗快下来！', '荣斗小姐快下来！')],
    # 「洒落にならねぇ」= 不是闹着玩的
    '111': [('不过这下有点不好笑了……', '不过这可不是闹着玩的……')],
    # 「品切れ」幽默保留
    '119': [('总之很快就没退路了。', '总之退路这东西很快就要售罄了。')],
    # 「じりじりジリジリ」= 磨磨蹭蹭
    '122': [('结果我们只能又一点点后退。', '结果我们又磨磨蹭蹭一点点后退。')],
    # 断句顺滑
    '126': [('就在我正要下定决心，' + CRLF + '的那一瞬间……',
             '就在我正要下定决心的，' + CRLF + '那一瞬间……')],
    # 「八つ当たり」= 撒气
    '140': [('让我认真发一次火……', '让我认真撒一回气吧……')],
    # 「一人の不良に」补全
    '154': [('被一个不良。', '被区区一个不良少年。')],
    # 「増えている」= 增殖
    '159': [('就又有新的增出来。', '就又有增殖出来的。')],
    # 「一幕」呼应傀儡戏主题
    '162': [('这一幕就不会结束。', '这场戏就不会落幕。')],
    # 「殺さず」= 不下杀手
    '173': [('御月不打杀地狠揍最后尾的一头。', '御月不下杀手地狠揍最后尾的一头。')],
    # 「任せな」无句号，超长 7>6
    '184': [('好，交给我吧。', '好，交给我。')],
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