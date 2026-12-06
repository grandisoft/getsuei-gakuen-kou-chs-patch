# -*- coding: utf-8 -*-
"""生成 text_30_04_3 的 A 线校润 fix 文件（182 条，会长的实力与匣之真相）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_30_04_3'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 会长的实力与匣之真相：断词跨行、错别字、漏译、误译、代词、专名、标点
    '5': [('、是、是的……', '是、是的……')],
    '10': [('我这边来帮你去吧', '那我从这边先上吧')],
    '14': [('首先用这个抓住会长的影子……！然后，' + CRLF + '就在影子与影子重叠的瞬间。',
            '首先用这个抓住会长的影子……！' + CRLF + '然后，就在影子重叠的瞬间。')],
    '15': [('会长的影子，在瞬间消失了。不，' + CRLF + '消失的是会长本人。',
            '会长的影子瞬间消失了。' + CRLF + '不，消失的是会长本人。')],
    '16': [('……去哪里了！？', '……等等，去哪里了！？')],
    '20': [('发出的回旋腿干净地击中了腋腹。', '回旋踢精准地击中了侧腹。')],
    '26': [('发出的斩击，正确地瞄准了我的脖子。', '斩击准确无误地瞄准了我的脖子。')],
    '28': [('只能用手去挡刀刃了。', '只能用手拨开刀背。')],
    '30': [('……尽管如此，我还是轻易地斩击了避，', '……尽管如此，我还是轻易地避开了斩击，'),
           ('随即狠狠地踢地，再次与会长拉开距离。', '随即蹬地，再次与会长拉开距离。')],
    '38': [('比任何人都好。比任何灾兽都好。', '比任何对手都强。比任何灾兽都强。')],
    '39': [('比起到现在为止我战斗' + CRLF + '过的任何人，眼前这个人更强。',
            '比我至今交手过的任何人，' + CRLF + '眼前这个人都要强。')],
    '41': [('这是，关于什…', '你在说什么？')],
    '42': [('这个人都是我的对手。', '都不是这个人的对手。')],
    '44': [('对不起，我会认真去的', '不好意思，我要认真上了。')],
    '45': [('到现在为止也看起来已经很认…', '至今你看起来也很认真啊？')],
    '51': [('——杀掉' + CRLF + '——杀掉，工藤胤也，杀掉',
            '——杀掉' + CRLF + '——杀掉，久远院，杀掉')],
    '53': [('——让仇恨得到报复', '——让怨恨发泄出来')],
    '59': [('不、糟了……被拿走了——', '呀，糟了……被带走了——')],
    '68': [('是不是错觉，比刚才仇恨消散了。', '难道是错觉，仇恨比刚才减轻了。')],
    '70': [('是啊……。对我' + CRLF + '来说，到目前为止遇到的所有人都在支持我。',
            '是啊……。' + CRLF + '我身边有迄今为止遇到的所有人。')],
    '72': [('压制住。充满心的这份憎恨。', '压制住。这份填满内心的憎恨。')],
    '77': [('——远山，浩大！！', '——远山，浩！！')],
    '78': [('完全不同于以前的感觉。' + CRLF + '是通过转移憎恨的矛头实现的。',
            '感觉和以前完全不同。那时靠' + CRLF + '转移憎恨的矛头才勉强保住自我。')],
    '83': [('……不，说奇迹之类的话好像不太合适。御月不，', '……不，说奇迹之类的话好像不太合适。'),
           ('是因为大家的存在才有了这样的结果呢。', '是因为有御月和大家的存在才有今天。')],
    '85': [('没错，我之所以变身，' + CRLF + '曾经拼死复制的，最强的灾兽。',
            '没错，我变身的对象不是别人，' + CRLF + '正是曾拼死复制的最强灾兽。')],
    '86': [('那是与那个冒牌会长进行殊死战斗' + CRLF + '的市能濑涯的东西。',
            '那是与伪会长展开死斗的' + CRLF + '市能濑涯的力量。')],
    '87': [('如果是这个家伙的话，应该能和会长旗鼓相当…', '如果是这个家伙，应该能和会长旗鼓相当——')],
    '89': [('难道是因为连续使用能力，身体已经到了极限吗。', '难道是连续使用能力，身体已经到极限了？')],
    '90': [('再坚持一下，就快到了，', '还差一点，怎能在这里停下！')],
    '97': [('全身全心的疯狂，同时袭向会长。', '倾尽全力的疯狂，同时袭向会长。')],
    '103': [('没有被斩断……伤口也不深。但是，' + CRLF + '被对方使用比必杀技还高一层的手段所震惊，',
             '没有被斩断……伤口也不深。' + CRLF + '但是，对方使出了比底牌更高的一招，我深受震撼。')],
    '107': [('如果现在的办法完全行不通的话，', '如果刚才那招完全没用，还有什么手段——')],
    '109': [('难道……猜中了吗？', '难道……打中了吗？')],
    '111': [('难道完全不能通用吗？' + CRLF + '如果是那样……！',
             '难道完全不起作用吗？' + CRLF + '那样的话……！')],
    '118': [('什……！？', '什么……！？')],
    '122': [('啊……好……全身都疼……', '嘶……呃……全身都疼……')],
    '124': [('所有的一切都是纯白的空间。', '墙壁和地板，全都是纯白的空间。')],
    '125': [('房间中央放着一个像胶囊一样的水箱，里面有一' + CRLF + '个睡着的女孩，长得有点像某个地方的某个人。',
             '房间中央放着一个胶囊般的水槽，里面有' + CRLF + '一个睡着的少女，隐约长得像御月。')],
    '126': [('而这个房间正是我一直以来所追' + CRLF + '求的目的地。',
             '而这个房间正是我一直' + CRLF + '追寻的目的地。')],
    '132': [('？靠，毕竟是勉强自己过度了啊。', '可恶，毕竟是硬撑过头了啊。')],
    '135': [('脚一点力气也没有，', '没法立刻坐起来。')],
    '136': [('停下……不要靠近那个盒子……！', '停下……不要靠近匣子……！')],
    '137': [('……盒子？' + CRLF + '确实，我本以为这个房间里会有盒子。',
             '……匣子？' + CRLF + '确实，我以为这个房间里会有匣子。')],
    '138': [('在我能看到的范围内没有看起来像那东…', '在我能看到的范围内没有类似的东西。')],
    '141': [('是匣吗……？', '是匣子吗……？')],
    '145': [('——什、御月！？', '——御、御月！？')],
    '146': [('可恶，不仅能力不能使用，', '可恶，不仅能力用不了，还没力气！')],
    '147': [('把这个家伙和我一起斩…', '连我一起把这家伙斩了！')],
    '149': [('难道你没说过什么不搞笑的事吗！？', '你刚才说的话，不是开玩笑吧！？')],
    '154': [('——啊！？』', '——啊！？')],
    '157': [('你、你是认真…', '你、你当真！？')],
    '166': [('为什么…' + CRLF + '…为什么你会帮我！！？',
             '为什么……' + CRLF + '你为什么要帮我！！？')],
    '167': [('绝对不会再让你死了……吗……', '绝对不会再让你死了……')],
    '172': [('刀刺入了我的心脏。这样的话，' + CRLF + '无论怎样挣扎也无法得救吧。',
             '刀刺入了我的心脏。' + CRLF + '这样的话，无论怎样挣扎也救不了了。')],
    '179': [('暖洋洋的。暖洋洋的，', '暖洋洋的，真舒服啊。')],
    '182': [('有人气息……', '有人的气息……')],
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
