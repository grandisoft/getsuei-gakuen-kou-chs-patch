# -*- coding: utf-8 -*-
"""生成 text_30_05 的 A 线校润 fix 文件（143 条，学园众人的质疑与远山的辩护）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_30_05'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 全篇：断词跨行、错别字、漏译、误译、代词、专名、标点
    '8': [('在那里的是，以前也见过的，那位…' + CRLF + '…所谓的，变成女神模式的阿式。',
           '在那里的是，以前也见过的，那位……' + CRLF + '所谓的，变成女神模式的阿式。')],
    '11': [('嗯……因为又不能置之不理你化' + CRLF + '作那个灾兽做出鲁莽的事情',
            '嗯……因为不能置之不理你再次化作' + CRLF + '那个灾兽做出鲁莽之事的你。')],
    '14': [('『又变成了那个灾兽』，' + CRLF + '阿式刚才确实是这么说的，',
            '『又变成了那个灾兽』，阿式刚才' + CRLF + '确实是这么说的吧！？')],
    '26': [('阿式的事情也很在意……不过，首先，' + CRLF + '能告诉我吗远山，你到底是谁，目的是什么？',
            '阿式的事情也很在意……不过，首先能告诉我吗' + CRLF + '远山，你到底是谁，目的是什么？')],
    '36': [('我是浩，' + CRLF + '曾经是学生会的一员',
            '我是远山浩' + CRLF + '曾经是月英学园学生会的一员')],
    '38': [('时间回溯', '时间跳跃')],
    '39': [('曾多次看到家族操纵灾兽，' + CRLF + '大家都死去的未来。',
            '久远院家操纵灾兽，' + CRLF + '多次看到大家都死去的未来。')],
    '40': [('被杀的是会长的假冒者，' + CRLF + '那家伙试图摧毁这个城镇的一切。',
            '杀人的正是伪会长，' + CRLF + '那家伙企图摧毁这个城镇的一切。')],
    '45': [('久远院家居竟然会让灾兽出现', '久远院家竟然会让灾兽出现！')],
    '47': [('大体，如果是那样的话，' + CRLF + '为什么久远院要让我们学生会来守箱子呢？',
            '说到底，如果是那样的话，' + CRLF + '为何久远院要让我们学生会守匣子？矛盾。')],
    '53': [('那么远山，' + CRLF + '你是从谁那里听到那个事…',
            '那么，远山，' + CRLF + '你是从谁那里听来的？')],
    '60': [('而且也没有关于久远院的阴谋或我的假货的证据',
            '而且也没有关于久远院阴谋或冒充我者的证据。')],
    '69': [('要是他的话，可能会好好地解释给我们听！',
            '要是她的话，可能会好好地解释给我们听！')],
    '75': [('该死，想办法。要想。' + CRLF + '能支持我说法的，其他可以作为证据的东西是…',
            '该死，想办法，快想。' + CRLF + '能证明我说法的，其他证据是……！')],
    '81': [('确实这是传家之刀……' + CRLF + '……可是，你为什么会拿着这个？',
            '确实是御月家传承的小刀……' + CRLF + '可是，你为什么会拿着这个？')],
    '85': [('也就是说，这无他……', '也就是说，正是……')],
    '91': [('……不。现在说这些有什' + CRLF + '么用呢。你早就应该知道会被那样想的吧。',
            '……不。何必现在才说。' + CRLF + '你早就应该知道会被那样想的吧。')],
    '99': [('为什么你这个别人的人，要做到这种地步……',
            '为什么身为外人的你，能做到这种地步……')],
    '100': [('会长，您说过……为了保护自己的' + CRLF + '妹妹免受父亲伤害，您变得坚强了',
             '会长，您说过……为了保护御月，自己的妹妹' + CRLF + '免受父亲伤害，您才变得坚强。')],
    '101': [('所以你即使受伤，也要挺身而出', '所以您即使受伤，也要挺身而出')],
    '102': [('然后那个，你额头上的伤，' + CRLF + '是你的骄傲……我就是这么说的',
             '然后那个，您眼上的伤，' + CRLF + '是您的骄傲……您这么说的。')],
    '104': [('为什么会那样……那个事情应该没有告' + CRLF + '诉任何人远山，你是怎么知道的！？',
             '为什么……那件事应该没告诉过任何人' + CRLF + '远山，你是怎么知道的！？')],
    '106': [('难道，你真的……！？』', '难道，你是真的……！？')],
    '116': [('会长……！？那么…' + CRLF + '…您相信我了吗……！？',
             '会长……！？　那么，' + CRLF + '您相信我了吗……！？')],
    '128': [('哦，好吧，那我们回家吧～' + CRLF + '！啊～打完架后真是饿啊！',
             '哦，好吧，那我们回家吧～！' + CRLF + '啊～打完架后真是饿啊！')],
    '131': [('如果是关心我的事就不' + CRLF + '用担心了看这样，远山已经被绑在背后了',
             '我的事不用担心，' + CRLF + '你看，远山已经被绑在背后了。')],
    '134': [('就是' + CRLF + '这样的理由你们可以安心先回家去吧',
             '就是这样的。' + CRLF + '你们可以安心先回家去了。')],
    '137': [('会长……' + CRLF + '你真的打算带我去那座宅…',
             '会长……你当真要把我带走，' + CRLF + '带到那座宅邸去吗？')],
    '138': [('当然，你都干出那种事了。我作为学生会长，' + CRLF + '有向你报告事态的义务。',
             '当然，你都干出那种事了。' + CRLF + '作为学生会长，我有报告事态的义务。')],
    '141': [('久远院才不会对普通人做那种事', '久远院才不会对普通人做那种事吗？')],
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
