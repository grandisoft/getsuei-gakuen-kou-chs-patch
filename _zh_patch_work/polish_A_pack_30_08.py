# -*- coding: utf-8 -*-
"""生成 text_30_08 的 A 线校润 fix 文件（201 条，断词跨行、错别字、漏译、误译、代词、专名、标点）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_30_08'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # text_30_08：断词跨行、错别字、漏译、误译、代词、专名、标点
    '1': [('朝仓说有些准备工作，所以行动将推迟到一小' + CRLF + '时后进行。',
           '朝仓说有些准备工作，因此行动定在' + CRLF + '一个小时后进行。')],
    '2': [('也许这将是我在这个小镇上最' + CRLF + '后能悠闲度过的时光。',
           '也许这将是我在这座小镇上能悠闲' + CRLF + '度过的最后时光。')],
    '9': [('包括以前的世界的事情，', '包括以前那个世界的事，')],
    '10': [('啊——！' + CRLF + '？那个，有点害羞啦！？',
            '呀——！？' + CRLF + '那个，有点害羞啦！？')],
    '14': [('难道说，你是想起了现实世界……' + CRLF + '在孤儿院里的英理的记忆吗……！',
            '难道说你想起了现实世界……孤儿院' + CRLF + '里英理的记忆吗……！？')],
    '22': [('也无所谓啦因为前辈就是前辈嘛……真的，在这里呢',
            '也无所谓啦，因为前辈就是前辈嘛……真的，在这里呢')],
    '26': [('喂……在外面的世界里，' + CRLF + '我和御月到底是什么关系？',
            '喂……在外面，那家伙——不，' + CRLF + '我和御月到底是什么关系？')],
    '30': [('是吗……外面的世界的我，也叫做光吗那个，' + CRLF + '所谓的御月的梦，到底是什么呢？',
            '是吗……外面的世界的我，也叫做光吗？' + CRLF + '那个，所谓的御月的梦，到底是什么呢？')],
    '33': [('光把只会等待作为奴隶死去' + CRLF + '的我带了出去……',
            '光把那个只会等待作为奴隶死去的' + CRLF + '我带到了外面……')],
    '36': [('连青空都看不到，真残酷啊……', '连蓝天都看不到，真残酷啊……')],
    '37': [('也潜意识里知道了。', '其实潜意识里早就知道了。')],
    '38': [('这里是『再现孩子们大脑世界』的地方。', '这里是『再现孩子们脑内世界』的地方。')],
    '42': [('是吗……', '这样啊……')],
    '47': [('是吗……是啊', '这样啊……是啊')],
    '53': [('那是她唯一的愿望。', '那是她仅有的一个。')],
    '54': [('所以我', '所以我。')],
    '55': [('没有不天亮的夜晚', '夜总有天亮的时候')],
    '63': [('啊，朝仓！？你什么时候在那里…', '啊，朝仓！？什么时候在那儿！？')],
    '68': [('什、什么时候我们……手牵手了！？', '什、什么时候……我们牵手了！？')],
    '69': [('御月慌忙地松开了我的手，向后跳了几米。话说，' + CRLF + '现在也不至于非得这么明显地离开吧……',
            '御月慌忙松开我的手，向后跳了几米。' + CRLF + '话说，现在也不至于这么明显地躲开吧……')],
    '70': [('别别别误会，这这这这这个……', '别别别误会，这、这、这、这是……')],
    '71': [('不，咬得太多了。', '不，咬到舌头了。')],
    '75': [('达达达达达达达达，谁和这种人……', '哒哒哒哒哒哒哒哒，谁和这种人……')],
    '77': [('哦，冷静御月！', '喂，冷静点御月！')],
    '84': [('吵……！', '吵死了……！')],
    '87': [('好，请', '嗯，拜托了')],
    '88': [('阻挡我们的前进', '阻碍我们前进')],
    '99': [('只要对梅框架的黑客攻击还在继续，', '只要对梅恩弗雷姆的黑客攻击还在继续，')],
    '101': [('——沉睡在月英学园地下的，', '——沉睡在月英学园地下的匣子啊')],
    '103': [('是因为哥哥触碰了盒子……', '是因为哥哥触碰了匣子……')],
    '104': [('哥哥……是指那个冒牌的吗！？', '哥哥……是指那个冒牌货吗！？')],
    '107': [('那个，所谓的匣……', '那个，所谓的匣子……'),
            ('简单来说就是我和其他11个人意识的集合体…', '简单来说就是我和其他11人意识的集合体……')],
    '109': [('然后，不知不觉中身体已经再生了…', '然后，不知不觉中身体已经再生了……'),
            ('…连作为匣子的所有记忆一起', '……连同作为匣子时的所有记忆一起')],
    '111': [('这个世界上和兄长的联系很深', '这个世界上和哥哥的联系很深')],
    '112': [('也有可能看到战胜那个会长的假冒者的希望。', '也有可能看到战胜伪会长的希望。')],
    '114': [('那么，访问匣子的人果然是那' + CRLF + '个男人啊……',
             '那么，访问匣子的人果然是' + CRLF + '那个男人啊……')],
    '115': [('仅仅是程序介入梅帧本来就' + CRLF + '是不可能的……',
             '仅仅是程序介入梅恩弗雷姆' + CRLF + '本就不可能……')],
    '117': [('在他访问匣子的时候，他应该无法动弹。', '那家伙访问匣子的时候，应该无法动弹。')],
    '118': [('抓住那个空隙，', '趁那个空隙一口气猛攻')],
    '119': [('喂，你啊，像你和阿式达那样，' + CRLF + '不能指望来自非洲军团的增援吗？',
             '喂朝仓，像你和阿式他们那样，' + CRLF + '不能指望来自梅恩弗雷姆的增援吗？')],
    '120': [('梅框架和箱子之间还设置了多层保护', '梅恩弗雷姆和匣子之间还设置了多层保护')],
    '122': [('以前被加上的保护，是根据露露大人的命' + CRLF + '令由我破坏的……',
             '以前的保护，是根据露露大人的命令' + CRLF + '由我破坏的……')],
    '124': [('阿式达才会出问题……？', '阿式他们才会出问题……？')],
    '125': [('这个计划是相当周密地准备过的…', '这计划是相当周密地准备过的……')],
    '128': [('更让人有底气……', '反而多了三倍，更有底气……')],
    '130': [('这个小镇几乎可以说是灾兽的巢穴。数量恐怕' + CRLF + '不是一千或两千能够形容的。',
             '这座小镇简直可以说是灾兽的巢穴。' + CRLF + '其数量恐怕不止一两千。')],
    '131': [('要到达学校也很困难呢。', '要到达学园也很困难呢。')],
    '132': [('如果再多一个人的话也还能应付…', '再多一个人的话也还能应付……')],
    '136': [('不，刚才去探查看了一下，' + CRLF + '…从空中攻击应该很难吧',
             '不，刚才去探查了一下，' + CRLF + '……从空中攻击应该很难吧')],
    '141': [('如果失败了怎么…', '失败了会怎样……')],
    '142': [('最坏的情况是肉体无法再生，', '最坏时肉体无法再生，成为这虚拟空间的一部分')],
    '146': [('呼……胆子真大', '哼……胆子真大')],
    '147': [('御月轻轻点了点头。当然，' + CRLF + '我们互相对视了。',
             '御月轻轻点头。当然，我也是。' + CRLF + '我们互相对视了。')],
    '153': [('向朝仓、露露借力，你是认真的吗？', '朝仓，借露露大人的力量，你是认真的吗？')],
    '155': [('是吗……在倒下的时候借助阿式的力量，', '这样啊……趁阿式倒下时借他的力量，')],
    '158': [('就是那样的事', '就是这么回事')],
    '161': [('这到底是怎么回事！？', '这、这是怎么回事！？')],
    '165': [('那么，朝仓从一开始就知道那个……', '那么，朝仓从一开始就知道……')],
    '171': [('——等' + CRLF + '一下那样的话你们就——',
             '——等一下' + CRLF + '那样的话你们就——')],
    '172': [('除了那个办法别无' + CRLF + '他法，浩也应该明白的吧',
             '没有别的办法了' + CRLF + '浩也应该明白的吧。')],
    '174': [('我们是好朋友，', '我们是好朋友吧？')],
    '188': [('两个人的身体被金色的光包围着。很快，' + CRLF + '这光变得更加猛烈，并向周围扩散……',
             '两人的身体被金色的光包围着。' + CRLF + '很快，这光变得更加猛烈，向周围扩散……')],
    '193': [('哼……？', '诶……？')],
    '194': [('眼前是巨大的月亮。啊，' + CRLF + '多美的星空啊……',
             '眼前是巨大的月亮。' + CRLF + '啊，多美的星空啊……')],
    '195': [('……不对。嗯，' + CRLF + '这个大概就是说，我现在是在空中漂浮着吧。',
             '……不对。' + CRLF + '嗯，这个大概就是说，我现在在空中漂浮着吧。')],
    '198': [('——噗！！', '——呕！！')],
    '201': [('被那可怕的声音吓得，慌忙抬起了脸。', '被那诡异的声音吓得，慌忙抬起了脸。')],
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
