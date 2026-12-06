# -*- coding: utf-8 -*-
"""生成 text_40_01_2 的 A 线校润 fix 文件（172 条，断词跨行、错别字、漏译误译、代词错、专名与标点统一）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_40_01_2'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 断词跨行、错别字、漏译误译、代词错、专名与标点统一（引号『』保持）
    '4': [('露露，你真的很喜欢拉面啊～', '露露大人，你真的很喜欢拉面啊～')],
    '7': [('你差不多已经习惯学院了吧？', '你差不多已经习惯学园了吧？')],
    '23': [('佐藤你也稍微学学如何吗？', '佐藤你也稍微学学吧？')],
    '28': [('认真点，不要咂舌！', '别那么认真地咂舌！')],
    '29': [('远山先生也请像佐藤一样，', '远山同学也请像佐藤一样，')],
    '30': [('露露，看到的所有东西都太美丽闪耀了吧……' + CRLF + '真是天使笑死我了……',
            '露露大人，看到的所有东西都太美丽闪耀了吧……' + CRLF + '真是天使，笑死……笑死……')],
    '32': [('浩——是学生会所属的能力者之一。', '远山浩——是学生会所属的能力者之一。')],
    '33': [('月兔和学生会的关系说奉承也好说不上融洽，' + CRLF + '但只有这个男人会积极地想与露露大人交往。',
            '月兔和学生会的关系说不上融洽，' + CRLF + '但只有这个男人会积极地想与露露大人接触。')],
    '38': [('真是冷淡的态度啊……好不容易把工作带给你们这些有' + CRLF + '空的学生支援团体呢',
            '真是冷淡的态度啊……好不容易把工作带给你们这些' + CRLF + '有空的学生支援团体呢')],
    '40': [('但明显对月兔和露露大人抱有敌忾心。', '但明显对月兔和露露大人抱有敌意。')],
    '41': [('那就很可怕。', '那就很棘手了。')],
    '44': [('嘛……这个情况下应该是兔子的手…', '嘛……这种情况下是兔子的手吧？')],
    '47': [('……最近，你知道有些不良分子擅自占' + CRLF + '用空置的社团活动室已经成为问题吗？',
            '……最近，你知道有些不良分子擅自' + CRLF + '占用空置的社团活动室已经成为问题吗？')],
    '54': [('遭受伤害的人没有任何罪吗？', '受害者是没有罪的哦？')],
    '55': [('哼……如果什么事情都能用漂亮话解决的' + CRLF + '话，警察和风纪委员就不需要了呢？',
            '哼……如果什么都能用漂亮话解决的话，' + CRLF + '警察和风纪委员就不需要了呢？')],
    '58': [('没想到，你们将成为我的食物呢', '不对，你们将成为我的饵食呢')],
    '63': [('你也忍不住想咬一口吧？对吧，', '你也忍不住想咬一口吧？对吧，阿式前辈？')],
    '64': [('然后在他们出手的时候当场逮住吗…', '然后在他们出手时当场逮住吗……')],
    '65': [('等等，那种危险的角色……他又不是风纪委员，' + CRLF + '把它推给阿式达不奇怪吗？',
            '等等，那种危险的角色……他又不是风纪委员，' + CRLF + '把它推给阿式他们很奇怪吧？')],
    '66': [('呼……前辈没关系的，', '呼……远山前辈没关系的，')],
    '71': [('就应该在这种时候派上用场……', '就应该在这种时候派上用场，不然只是吃白饭的……')],
    '72': [('那只是说明你不懂阿式达的努力吧？', '那只是说明你不懂阿式他们的努力吧？')],
    '73': [('没关系的……' + CRLF + '如果那能帮助到学园的学生们的话，',
            '没关系的，远山同学……' + CRLF + '如果那能帮助到学园的学生们的话，月兔很乐意协助。')],
    '78': [('同右～就是了', '同上～就是了')],
    '79': [('啊呀？朝仓先生有什么不满吗？', '啊呀？朝仓同学有什么不满吗？')],
    '84': [('佐藤……你真不擅长跟进啊', '佐藤……你真不会打圆场啊')],
    '86': [('非常抱歉，濑川先生／女士', '非常抱歉，濑川同学')],
    '87': [('哼……！作战的执行是在明天放学后…' + CRLF + '…详细情况稍后再传达给你',
            '哼……！作战的执行是在明天放学后……' + CRLF + '详细情况稍后再传达给你')],
    '92': [('朝仓……' + CRLF + '您为什么对濑川先生说那种无…',
            '朝仓……' + CRLF + '为什么对濑川同学出言不逊？')],
    '94': [('啊！', '佐藤！')],
    '97': [('在被便利地利用之后，总有一天会被风' + CRLF + '纪委员会吸收，最糟的情况下会被当作弃子',
            '在被随意利用之后，总有一天会被' + CRLF + '风纪委员会吸收，最糟会沦为弃子')],
    '102': [('就算自己投入火中也要去救……', '就算投身火中也要救……这就是月兔')],
    '103': [('……这是有名的说话呢', '……这是有名的传说呢')],
    '106': [('……真是比不上啊，阿式还是', '……真是比不上啊，比不上阿式')],
    '107': [('你为什么要做到这种地步…', '你为何要做到这种地步……')],
    '108': [('嘛，当露露大人危险的时候我们会去救他！', '嘛，当露露大人危险的时候我们会去救她！')],
    '110': [('呵呵，有像这样可靠的骑士们在…' + CRLF + '…朝仓也明白了吗？',
             '呵呵，有像这样可靠的骑士们在' + CRLF + '……朝仓也明白了吗？')],
    '118': [('啊，等一下！', '啊，朝仓，等下！')],
    '125': [('随便你，喝吧……难道你只喝黑咖啡之类的，', '别啰嗦，快喝吧……难道你只喝黑咖啡之类的，')],
    '131': [('当怪人……好不容易开的讲演会也那样', '当怪人……好不容易开的演讲会也那样')],
    '139': [('……你的话，我一点也听不懂', '……你的话，真是不得要领')],
    '141': [('如果小母高兴的话，孩子也会高兴吧？', '如果妈妈高兴的话，孩子也会高兴吧？')],
    '145': [('我说了句怪话！果然这种台词不是露' + CRLF + '露大人说的话就不合适啊',
             '我说了句怪话！果然这种台词不是' + CRLF + '露露大人说的话就不合适啊')],
    '151': [('现在就在这里，你想被消掉…', '就在这里，你想被消掉吗？')],
    '153': [('我和田中应该都是对露露大人可爱得唯唯诺诺的…', '我和田中对露露大人的可爱都唯唯诺诺……')],
    '163': [('我也会不惜舍弃自己的生命去救他。', '我也会不惜舍弃自己的生命去救她。')],
    '165': [('我们拥有的情感，毕竟也只是人为制造的东' + CRLF + '西而已。只是根据能力被赋予了『性格』而已。',
             '我们拥有的情感，毕竟也只是人为制造的' + CRLF + '东西而已。只是根据能力被赋予了『性格』而已。')],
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
