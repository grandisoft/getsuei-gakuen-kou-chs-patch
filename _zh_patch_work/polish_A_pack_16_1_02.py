# -*- coding: utf-8 -*-
"""生成 text_16_1-02_rt 的 A 线校润 fix 文件（175 条，第 16 章 1-2 节）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_16_1-02_rt'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

REPLACE = {
    # 「腹ペコペコペコリンじゃんけんぽん」是拟声玩梗，"前胸贴后背+剪刀石头布"组合费解
    '3': [('我都饿得前胸贴后背了，剪刀石头布！', '我都饿得肚子咕咕咕直叫啦！')],
    # 「嘘の清算と更新」——"更新"即继续圆谎，译"延续"更达意
    '17': [('为了清算和更新我撒的谎，', '为了清算和延续我撒的谎，')],
    # 结巴在「ぬ」，不在「それ」
    '32': [('那、那是真的吗？', '那是真的吗？')],
    # 「狂い咲き」指反常的狂热劲头，"乱开花"字面直译难解
    '37': [('那种乱开花的模样，究竟是麻烦呢，', '那股异常狂热的劲头，究竟是麻烦呢，')],
    # 「腹が減っては戦は出来ぬ」谚语正形
    '40': [('饱肚子才能打仗，对吧。', '饿着肚子可打不了仗，对吧。')],
    # 「くわばらくわばら」是避灾咒语"老天保佑"；ロリコン全库统一萝莉控
    '50': [('哎呀，小心小心。幸好浩是恋童癖啊，', '哎呀，老天保佑。幸好浩是萝莉控啊，')],
    # 「爆弾の投げ逃げ」——"炸弹投放后跑路"拗口
    '51': [('简直是个讨厌到极点的炸弹投放后跑路。', '简直是麻烦到极点的扔完炸弹就跑。')],
    # 「本当に、ロリコンなのか？」统一萝莉控
    '53': [('你真是恋童癖吗？', '你真是萝莉控吗？')],
    # 「あっ……ばっ！？」是被打断的话头，不是拟声"啪"
    '63': [('啊……啪！？', '啊……你！？')],
    # 「だ、大体！」结巴的是"再说（大体）"，"而、且"结巴对象不对
    '70': [('而、且！你根本不够格！', '再、再说！你根本不够格！')],
    # 「恥ずかしいってのは嘘じゃないんだ」
    '110': [('别生气，我说害羞不是假的。', '别生气，说害羞可不是骗你。')],
    # 「視界に現れ＋俺に手を差し伸べた」跨行重组，补行末句号
    '136': [('抬头一看，执行老师……委员长的父亲\r\n出现在眼前，向我伸手',
             '抬头一看，执行老师……委员长的父亲\r\n朝我伸出了手。')],
    # 「いやぁ」是感叹词"哎呀"，误译"不行啊"
    '155': [('哈哈，不行啊，这话说出口还真丢脸。', '哈哈，哎呀，这话说出口还真丢脸。')],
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
