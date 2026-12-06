# -*- coding: utf-8 -*-
"""生成 text_30_03 的 A 线校润 fix 文件（172 条，与兼城摊牌）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_30_03'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 与兼城摊牌：断词、误译、术语统一、标点与漏译
    '2': [('浩，我们回去…' + CRLF + '我带你在这附近转转吧',
           '浩，我们走吧！' + CRLF + '我带你在这附近转转')],
    '10': [('俺一次又一次地进行时间跳跃这件事' + CRLF + '当然佐藤不知道。',
            '我一次又一次地进行时间跳跃这件事' + CRLF + '佐藤当然不知道。')],
    '12': [('这些事情也是。' + CRLF + '并且，把鬼的传说告诉我的也是它。',
            '这些事情也是。' + CRLF + '而且，把鬼的传说告诉我的也是他。')],
    '13': [('嗯～……' + CRLF + '？浩，你难道……？',
            '嗯～……？' + CRLF + '浩，你难道……？')],
    '17': [('……' + CRLF + '？那家伙佐藤怎么了？',
            '……？' + CRLF + '佐藤那家伙怎么了？')],
    '19': [('之后，田中也好，兼城也好，其他班级的' + CRLF + '梅们也都纷纷回家了。',
            '之后，田中也好，兼城也好，其他同学也好，' + CRLF + '也都纷纷回家了。')],
    '20': [('下课后立刻回家。' + CRLF + '月英学园那是理所当然的景象。',
            '下课后立刻回家。' + CRLF + '这在月英学园是理所当然的。')],
    '29': [('我有件事想问你，' + CRLF + '无论如何都想和兼城两个人谈谈。',
            '我有件事想问你，' + CRLF + '无论如何都想和兼城单独谈谈。')],
    '30': [('诶……！？但是我们今天才刚认识……' + CRLF + '而且、心里准备什么的也还没有……！',
            '诶……！？但是我们今天才刚认识……' + CRLF + '而且，心理准备什么的也还没有……！')],
    '31': [('不知为何脸红了兼城。' + CRLF + '啊，这家伙也还是我认识的以前的兼城啊。',
            '不知为何，兼城脸红了。' + CRLF + '啊，这家伙也还是我认识的那个兼城啊。')],
    '33': [('我想知道真相……' + CRLF + '关于这座城市里发生的事情的真相',
            '我想知道真相……' + CRLF + '关于这座城里发生的事情的真相。')],
    '38': [('听了我的话兼城后，沉默了一会儿，' + CRLF + '随后从自己的包里拿出了一样黑色的东西。',
            '兼城听了我的话后，沉默了一会儿，' + CRLF + '随后从包里拿出了一样黑色的东西。')],
    '39': [('那是我在那时兼城的房间里也看' + CRLF + '到的笔记本电脑。',
            '那是那时我在兼城房间里' + CRLF + '见过的笔记本电脑。')],
    '41': [('然后，他用力按下回车键，转过身来，' + CRLF + '脸上带着认真的表情。',
            '然后，用力按下回车键后，' + CRLF + '他一本正经地转过头来。')],
    '43': [('传来的兼城的声音。' + CRLF + '不是我所熟知的、平常的语气。',
            '传来的兼城的声音，' + CRLF + '不是我所熟知的平常语气。')],
    '44': [('那时候的，和兼城是同样的东西。', '和那时候的兼城一样。')],
    '46': [('嗯，如果可能的话，' + CRLF + '我想在没有被其他人听到的地方说。',
            '嗯，如果可能的话，' + CRLF + '我想在没有旁人偷听的地方说。')],
    '49': [('像那样的事情，也施加在了这个教室吧。' + CRLF + '不管怎样，也就是说不用担心被其他人听到吧。',
            '他大概也对这间教室做了同样的事。' + CRLF + '总之，也就是说不用担心被旁人听到吧。')],
    '68': [('因为，除了那之外不可能有别的' + CRLF + '事你竟然知道我一直在盯着你这一事实',
            '因为除此之外别无可能——' + CRLF + '你竟然知道我一直盯着你这件事。')],
    '69': [('马克，你做了吗？' + CRLF + '现在不是还在做吗？',
            '你盯着我？' + CRLF + '现在不是还在盯吗？')],
    '76': [('关于这个城市的真相' + CRLF + '我希望你把兼城所知道的全部都告诉我',
            '关于这个城市的真相' + CRLF + '我希望你把知道的全部都告诉我')],
    '81': [('这是以前……和阿式达说话的时候也有过。' + CRLF + '那个听不懂的奇怪的语言。',
            '这是以前……和阿式他们说话时也有过。' + CRLF + '那个听不懂的奇怪语言。')],
    '87': [('啊，我想帮助大家' + CRLF + '我的班级，还有重要的伙伴们',
            '我想帮助兼城和大家' + CRLF + '我的同学，还有重要的伙伴们')],
    '88': [('——绝不会再让大家死一次', '——绝不会再让大家被杀。')],
    '91': [('转学到这所学校后，' + CRLF + '我第一次找到了自己的归属感。',
            '转学到这所学园后，' + CRLF + '我第一次找到了自己的归属感。')],
    '93': [('终于找到了属于自己的地' + CRLF + '方。 绝不会再让它被破坏了。',
            '终于找到了归处。' + CRLF + '绝不会再让它被破坏了。')],
    '102': [('我、我明白了，所以稍微离开一…' + CRLF + '距、距离太近了！！',
             '我、我明白了，所以稍微离远点！' + CRLF + '距、距离太近了！！')],
    '106': [('果然这个兼城有点可怕。' + CRLF + '只是外表和我认识的兼城一样，',
             '果然这个兼城有点可怕。和我认识的兼城' + CRLF + '只是外表一样，违和感却强得要命。')],
    '108': [('好啊，那正是我想要…', '好啊，正合我意！')],
    '116': [('确实，我一直感到奇怪。' + CRLF + '为什么操纵灾兽的久远院，要让学生会互相争斗呢。',
             '确实，我一直感到奇怪。' + CRLF + '为什么操纵灾兽的久远院，要让学生会去战斗呢。')],
    '122': [('不，他们只是普通的承包现场工人。' + CRLF + '负责实验的是另一个组织。',
             '不，他们只是外包的现场作业人员。' + CRLF + '负责实验的是另一个组织。')],
    '123': [('另一个组织……话题越来越严重了。' + CRLF + '也就是说久远院是在某人的命令下进行那个实验吗？',
             '另一个组织……事情越来越大了。' + CRLF + '也就是说久远院是在某人的命令下进行那个实验吗？')],
    '126': [('可恶……你只是玩弄着' + CRLF + '那些拼命战斗的人，不是吗，这种事……！',
             '可恶……这不就是在玩弄' + CRLF + '那些拼命战斗的大家吗，真是……！')],
    '127': [('即使是久远院的人类，也几乎不知道那个事实吧。在这' + CRLF + '个镇上知道这件事的，大概也只有九头龙的当主们了。',
             '久远院的人也几乎不知道那个事实吧。' + CRLF + '在这座镇上知道的，大概只有九头龙的当主们。')],
    '128': [('那、那……兼城，' + CRLF + '你为什么会知道那种绝密信息…',
             '那、那……兼城，' + CRLF + '为何知道那种绝密信息……？')],
    '129': [('……那是因为，我属于那个『' + CRLF + '另一个组织』的人',
             '……那是因为，我是那个' + CRLF + '『另一个组织』的人。')],
    '130': [('喂，等等……兼城，也就是说，' + CRLF + '的人，换句话说……',
             '喂，等等……兼城是那个' + CRLF + '组织的人，也就是说……。')],
    '135': [('这是难以置信的话。' + CRLF + '兼城居然是那种家伙的同伴。',
             '真是难以置信的话。' + CRLF + '兼城居然是那种家伙的同伴。')],
    '136': [('为什么要让我做那种事啊……', '为什么要做那种事啊……')],
    '140': [('否则，突然把那样的信息告' + CRLF + '诉我是不可能的。',
             '否则，她不可能突然' + CRLF + '把那种信息告诉我。')],
    '141': [('有人趁实验之机想破坏这座镇' + CRLF + '这就是我来桃生町的理由。',
             '有人想趁实验破坏这座镇——' + CRLF + '这就是我来桃生町的理由。')],
    '146': [('大概……我在未来看到了会长的假冒' + CRLF + '者杀了大家，并烧毁了城镇的情景',
             '大概……我在未来看到伪会长' + CRLF + '杀了大家，烧毁了城镇。')],
    '153': [('虽然可以说达到了目的，但最终，' + CRLF + '想知道的事情几乎都不清楚…',
             '虽然可以说达到了目的，但最终，' + CRLF + '想知道的几乎都不清楚……')],
    '158': [('虽然是我自己先问的，' + CRLF + '但你为什么会对一个素不相识的我，',
             '虽然是我自己先问的，' + CRLF + '却对我这个陌生人说到这种程度？')],
    '166': [('然后，实际上操作灾兽的现场' + CRLF + '监督角色是久远院。',
             '然后，实际上操作灾兽的' + CRLF + '现场监督是久远院。')],
    '168': [('那是那个会长的假货。', '就是那个伪会长。')],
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