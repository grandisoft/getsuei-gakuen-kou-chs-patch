# -*- coding: utf-8 -*-
"""生成 text_30_11_1 的 A 线校润 fix 文件（179 条，断词跨行、漏译误译、专名标点统一）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_30_11_1'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 断词跨行、错别字、漏译、误译、代词、专名、标点（单省略号/跨行省略号）
    '3': [('可、死了……身体……', '可、恶……身体……。')],
    '4': [('身体无法像想的那样活动。', '身体无法随心所欲地活动。')],
    '8': [('前辈，没时间了……加油', '远山前辈，没时间了……加油')],
    '12': [('——不行！再用能力下去的…' + CRLF + '身体承受不了了哦！？',
            '——不行！再用能力的话……' + CRLF + '身体会承受不了的哦！？')],
    '13': [('不过，如果不快点的话，', '不过，不快点的话时间就——')],
    '16': [('刚才的，是那个灾兽产生的吗？', '是刚才那个灾兽产生的吗？')],
    '17': [('前辈……那里……看学校那边', '远山前辈……那里……看校舍那边')],
    '21': [('远处可见的整个学院校舍，被紫色的', '远处可见的整个学园校舍，被紫色的')],
    '22': [('正在整个吞噬校舍……', '正在把整座校舍吞下……。')],
    '26': [('仅凭我们两人就突破这个数量……', '仅凭我们两人就突破这个数量——')],
    '40': [('会长和……前辈……？', '会长和后堂前辈……？'),
           ('这是，幻觉吗……？', '这是幻觉吗……？')],
    '46': [('在那里出现的，无疑是真正的本物。', '出现在那里的是货真价实的人。'),
           ('正真正铭，是我们熟知的、伟大的前辈们。', '是货真价实、我们熟知的伟大前辈们。')],
    '49': [('多亏了那个假货家伙碰了盒子', '多亏了那个伪会长碰了匣子')],
    '51': [('会长的假冒者触碰盒子之后，', '伪会长触碰匣子之后，')],
    '52': [('会长们也能够回到自己的身体里…', '会长他们也能回到身体里……。')],
    '59': [('不对！别在我不在的时候乱设置成奇怪…', '不对！别在我不在的时候乱加奇怪设定！')],
    '80': [('月英学园的学生会长和风纪委' + CRLF + '员长竟然如此强大。',
            '月英学园的学生会长和风纪委员长' + CRLF + '竟然如此强大。')],
    '92': [('时间所剩不多。必须尽快击倒…' + CRLF + '…在他开始攻击梅帧之前……！',
            '时间所剩不多。必须尽快击倒……' + CRLF + '在他开始攻击主框架之前……！')],
    '93': [('但是，如果跳进这个里面的话，根本没有胜算。', '但是，跳进去的话根本撑不了片刻。')],
    '94': [('不知不觉中，身后紧紧地逼近了灾兽。', '不知不觉中，灾兽已经逼近到身后。')],
    '95': [('仅靠前辈们是不可能应付所有人的。', '仅靠前辈们不可能应付得了这么多。')],
    '99': [('刚才一样的光的粒子，又再次聚集过来。', '和刚才一样的光粒又聚集了过来。')],
    '116': [('——大家，', '——大家抬头！')],
    '117': [('御月喊叫着，不由自主地抬头看' + CRLF + '去。那是……飞行灾兽！？',
             '御月喊着，不由得抬头看去。' + CRLF + '那是……飞行灾兽！？')],
    '119': [('是无法应对那么多危险的——', '是无法应对那么多灾兽的——')],
    '127': [('真厉害呢，执行！', '真厉害呢，执行老师！')],
    '132': [('双邑持有的圣杯，即使被灾兽的攻击在防御壁' + CRLF + '上留下伤痕，也能瞬间恢复。',
             '双邑持有的圣杯，即使防御壁被灾兽攻击' + CRLF + '留下伤痕，也能瞬间恢复。')],
    '133': [('大家，不知不觉中竟然拥有了这…', '大家不知不觉有了这力量……。')],
    '135': [('……什！？', '……什么！？')],
    '136': [('从空中，不知不觉已经绕到我身后灾兽，', '从空中，不知不觉绕到我身后的灾兽，')],
    '137': [('你、没事吧！？』', '远山君，没事吧！？')],
    '139': [('那样的话，本应该具现化更' + CRLF + '强力的武器才好……比如刀之类的',
             '那样的话，具现化更强的武器' + CRLF + '才好……比如刀之类的')],
    '149': [('浩……你就是关键…' + CRLF + '…认清自己的能力……',
             '浩……你就是关键……' + CRLF + '认清自己的能力…………')],
    '150': [('我、钥匙……那是、怎么回事？', '我是钥匙……那是怎么回事？')],
    '152': [('回想一下。那家伙在那时…' + CRLF + '…他说我的能力……是什么能力……！？',
             '回想一下。那家伙当时……' + CRLF + '他说我的能力……是什么能力……！？')],
    '154': [('明白了，他所说的事情的意思。', '明白了，他话里的意思。')],
    '156': [('前辈？怎么了？', '远山前辈？怎么了？')],
    '157': [('抓住我……' + CRLF + '不要松手哦？', '御月，抓住我……' + CRLF + '不要松手哦？')],
    '160': [('分析所见程序的能力。', '解析所见程序的能力。')],
    '165': [('然后，远山前辈…', '然后远山前辈……')],
    '166': [('干嘛嘛，一副担心的样子。', '干嘛啊，一副担心的样子。')],
    '168': [('根据分析结果……接下来……是…' + CRLF + '…自己周围的……改写……！',
             '根据分析结果……接下来……是……' + CRLF + '自己周围的……改写……！')],
    '170': [('没问题……前辈的话，一定能做到的', '没问题……远山前辈的话，一定能做到的')],
    '178': [('还有，稍微……一点……', '还差一点……就一点……')],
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
