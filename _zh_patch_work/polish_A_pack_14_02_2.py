# -*- coding: utf-8 -*-
"""生成 text_14_02_2_rr 的 A 线校润 fix 文件。

策略：
1. REPLACE 精确片段替换（带未命中检测），只改有问题的局部，保留原有空白结构；
2. 全角空格用锚点法自动插入（日文空格前的锚点字符 → 译文同字符后），打印改动供核查；
3. 省略号句号自动补。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_14_02_2_rr'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

# ---- 1. 精确片段替换 ----
REPLACE = {
    # 「捜し出す」= 找出 / 找出处 → 中文「名单中找出」更顺
    '1': [('名单里找出的', '名单中找出的')],
    # 仮定「たら」丢失，补「倘若」
    '6': [('在我失落时，一个既说想帮忙、', '在我失落时，倘若一个既说想帮忙、')],
    # 「女神の押し売り」原译语序混乱
    '27': [('一再被拒的女神强加好意。', '被一再拒绝的，女神强加的好意。')],
    # 「転ぶ」= 走向 / 发展
    '90': [('这个词今后会怎么转。', '这个词今后究竟会如何发展。')],
    # 「手緩い」= 手软 / 不够狠
    '106': [('……您做得可真是温和啊，露露大人', '……您做事可真是手软啊，露露大人')],
    # 「戻らないから」因果丢失
    '119': [('不快点处理完回去……', '因为不快点收拾完回去……')],
    # 「向けられたクナイ」= 指向我的苦无
    '146': [('对着我的苦无传来的', '从指向我的苦无传来的')],
    # 「すっと…俺を庇うように立ち」= 悄然…站到护住我的位置
    '152': [('阿式利落地张开双手，站起护住我，', '阿式悄然张开双手，站到护住我的位置，')],
    # 「心の負荷」= 心的负担，非「心里负担」
    '158': [('从心里负担中', '从心的负担中')],
    # 「ククク」全库统一译「呵呵呵」
    '173': [('和我一起回去吧……呵呵。', '和我一起回去吧……呵呵呵')],
    # 「も…も…も」三项并列丢失
    '175': [('然后周围的景色，田中，佐藤。', '然后景色也是，田中也是，佐藤也是。')],
    # 「者です」= …的人，原译漏「人」
    '183': [('留在伟大意志之下的', '留在伟大意志之下的人')],
    # 「過干渉」= 过度干涉，原译「过干涉」为漏字
    '189': [('她处在无法过干涉的立场', '她处在无法过度干涉的立场')],
    '190': [('就是用那份过干涉', '就是用那份过度干涉')],
    '221': [('被赋予过干涉权限的朝仓', '被赋予过度干涉权限的朝仓')],
    # 「詳しくわかろう」= 弄清详情
    '192': [('就算想弄详细也根本做不到。', '就算想弄清详情也根本做不到。')],
    # 「未来の様相」= 未来的样貌
    '226': [('会如何反应，是未来的样子……', '会如何反应，那未来的样貌……')],
    # 「鎮圧」= 镇压
    '243': [('得把月兔的信徒压下去！', '得把月兔的信徒镇压下去！')],
    # 「背を押されて」= 被人从背后推着
    '249': [('被推着背走出来的', '被人从背后推出来的')],
    # 「数の暴力」= 人多势众，非「人数暴力」
    '256': [('他们用人数暴力甩开学生会成员的阻拦。', '他们凭着人多势众甩开学生会成员的阻拦。')],
    # 「そのさらに先」= 还在更后面
    '261': [('不，还更后。', '不，还在更后面。')],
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


# ---- 2. 全角空格锚点法 ----
def space_anchors(jp):
    """返回日文行中「非行尾」全角空格前的锚点字符列表。"""
    anchors = []
    i = 0
    n = len(jp)
    while i < n:
        if jp[i] == '\u3000':
            k = i + 1
            while k < n and jp[k] == '\u3000':
                k += 1
            if k >= n:
                break  # 行尾空格，跳过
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
    """在译文行中按顺序找到锚点，其后插入全角空格。"""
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
        newzh = '\r\n'.join(newb)
        fix[k] = newzh
        report.append((k, zh, newzh))

# ---- 3. 省略号句号自动补 ----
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

# ---- 自检 ----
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
