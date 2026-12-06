# -*- coding: utf-8 -*-
"""生成 text_30_07_2 的 A 线校润 fix 文件（132 条，主机被黑与旧友归来）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_30_07_2'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 主机被黑与旧友归来：断词跨行、错别字、漏译、误译、代词、专名、标点、全角数字
    '2': [('这里，是以前住的山间小屋…' + CRLF + '回来了……！？',
           '这里，是以前住的小屋……？' + CRLF + '是回来了吗……！？')],
    '14': [('难道，梅框架里有什么……！？', '难道，主机里有什么……！？')],
    '19': [('我们对主机以及作为上位存在的露露' + CRLF + '大人的链接是有限制的……！',
            '我们对主机以及上位存在的露露大人的' + CRLF + '链接是有限制的……！')],
    '20': [('也就是说这到底是怎么回…', '总之这到底怎么回事！？')],
    '28': [('没错。' + CRLF + '就是那个，', '没错。' + CRLF + '就是那个朝仓。')],
    '30': [('合……不对！只是暂时的融合！' + CRLF + '我是接受了露露大人的命令…',
            '合……不对！只是暂时的融合！' + CRLF + '我奉露露大人之命——')],
    '34': [('这个盒子里的梅' + CRLF + '帧被黑了！！', '这个匣子里的主机' + CRLF + '被黑了！！')],
    '36': [('笨蛋！一个偏僻乡村的终端，' + CRLF + '怎么可能有能力入侵梅帧！！',
            '笨蛋！一个偏僻乡村的终端，' + CRLF + '怎么可能有能力入侵主机！！')],
    '38': [('你是……系统情报部的监察官……！？' + CRLF + '啊……梅框架的一部分出现了错误……',
            '你是……系统情报部的监察官……！？' + CRLF + '啊……主机的一部分出现了错误……')],
    '39': [('大约7%的地区发生了系统故障', '大约７％的地区发生了系统故障')],
    '40': [('虽然详细情况仍在调查中，但已宣布' + CRLF + '我们正受到来自第187实验城市的黑客攻击',
            '虽然详细情况仍在调查中，但已宣布' + CRLF + '我们正受到来自第１８７实验城市的黑客攻击')],
    '43': [('那么露露大人的异变，', '那露露大人的异变也是影响所致……')],
    '44': [('可、可是啊！从这种偏远地区对梅Nfr' + CRLF + 'ame进行黑客攻击，到底是谁……',
            '可、可是啊！从这种偏远地区对主机' + CRLF + '进行黑客攻击，到底是谁……')],
    '52': [('等……她竟然连那种事情都教了你！' + CRLF + '？那可是绝对不能做的重罪之一……',
            '等……她竟然连那种事都教了你！？' + CRLF + '那可是绝对不能做的重罪之一……')],
    '56': [('他们的大脑直接连接着梅框架，' + CRLF + '所以至少要让梅框架瘫痪……啊',
            '他们的大脑直接连接着主机，' + CRLF + '所以至少要让主机瘫痪……啊')],
    '57': [('就是那个……' + CRLF + '他的目的！他打算解放正在沉睡的孩子们！',
            '那是……他的目的！' + CRLF + '他打算解放正在沉睡的孩子们！')],
    '65': [('结果不过是大人根据自己的' + CRLF + '方便利用了孩子而已吧！',
            '结果不过是大人们为了方便' + CRLF + '利用孩子而已吧！')],
    '74': [('每一个人都疯了……！' + CRLF + '现实世界的人类，真的在相信那种东西吗？',
            '每一个人都疯了……！' + CRLF + '现实世界的人类，真的在依赖那种东西吗？')],
    '76': [('那现实可能很残酷。' + CRLF + '疫苗也必须完成吧。',
            '那现实可能真的很痛苦。' + CRLF + '疫苗也必须完成吧。')],
    '80': [('难道，远山君…' + CRLF + '…打算去吗……？',
            '难道，远山君……' + CRLF + '打算去吗……？')],
    '83': [('奴隶也有值得同情的地方。' + CRLF + '他的家人被夺走，长时间一个人战斗过吧。',
            '那家伙也有值得同情之处。' + CRLF + '他的家人被夺走，长时间一个人战斗过吧。')],
    '85': [('那些孩子的话，如果处理不当，' + CRLF + '可能连醒不过来……',
            '那些孩子的话，如果处理不当，' + CRLF + '可能醒不过来……。')],
    '87': [('我能理解你的心情，但正因为如此就把许多生' + CRLF + '命置于危险之中，我还是觉得不对。',
            '我能理解你的心情，但因此就把许多生命' + CRLF + '置于危险之中，我还是觉得不对。')],
    '93': [('那么，我就会拼命地挣扎到最后一刻。如果白白' + CRLF + '被打败的话，对大家也说不出任何理由了。',
            '那么，我会拼命挣扎到最后一刻，就算白白' + CRLF + '被打败，也对大家说不过去。')],
    '96': [('浩~~……' + CRLF + '我一直没能对你说实话……对不起啊',
            '浩～～……' + CRLF + '我一直没能对你说实话……对不起啊')],
    '99': [('喂，我们去游戏厅吧！' + CRLF + '我们可是班级梅的强者啊！',
            '喂，我们去游戏厅吧！' + CRLF + '我们可是同班同学啊！')],
    '103': [('露露大人命令我采取分行动，' + CRLF + '直到再次融合之前，我可以按照自己的意志行动。',
             '露露大人命令我分别行动，' + CRLF + '在再次融合前，我可以按自己的意志行动。')],
    '105': [('嗯……啊～，嗯……' + CRLF + '我想……还是一步步彻底找找看好了…',
             '嗯……啊～，嗯……' + CRLF + '我想……还是逐个彻底找找看好了……')],
    '106': [('连到这种程度都无法逻辑地思考事' + CRLF + '情的程序，也很少见啊',
             '连这种程度的事都无法逻辑思考的' + CRLF + '程序也很少见啊')],
    '111': [('……啊', '…………啊')],
    '114': [('至少，如果正常行事的话，胜算为零。' + CRLF + '必须想点什么作战策略……',
             '至少，如果正常行事的话，胜算为零。' + CRLF + '必须想个什么对策……')],
    '119': [('过于熟悉的声音。 然而，' + CRLF + '又是极度令人怀念的声音。',
             '过于熟悉的声音。然而，' + CRLF + '又是极度令人怀念的声音。')],
    '123': [('水、木……？' + CRLF + '你、为什么……', '御、御月……？' + CRLF + '你、为什么……')],
    '124': [('嗯～有各种各样的事情…' + CRLF + '…或者说我自己也不太明白……',
             '嗯～有各种事情……' + CRLF + '或者说我自己也不太明白……')],
    '125': [('……？远山前辈？' + CRLF + '不高兴……吗？',
             '…………？远山前辈？' + CRLF + '不高兴……吗？')],
    '129': [('御月……御月……啊！！' + CRLF + '我、我以为你也……消失了……！！',
             '御月……御月…………啊！！' + CRLF + '我、我以为你也……消失了……！！')],
    '131': [('前辈……', '远山前辈……')],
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
