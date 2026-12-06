# -*- coding: utf-8 -*-
"""生成 text_30_04_1 的 A 线校润 fix 文件（170 条，灾兽化与副会长交手）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_30_04_1'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 灾兽化与副会长交手：断词、误译、代词性别、术语与漏译
    '5': [('没办法，只好穿着校服出门，但说' + CRLF + '实话，比想象中还要冷。',
           '没办法，只好穿着校服出门，' + CRLF + '但说实话比想象中还要冷。')],
    '6': [('不管是新闻什么的都应该准备好。' + CRLF + '太冷了，现在正大后悔中。',
           '早知道塞几张报纸进去就好了。' + CRLF + '太冷了，现在后悔得要命。')],
    '12': [('这种独特的气氛，我很熟悉。', '这种独特的空气，我很熟悉。')],
    '15': [('脑海中闪过的是，至今为止的记忆' + CRLF + '。无数个夜晚，让自己认识到了无力感。',
            '脑海中闪过的是至今为止的记忆。' + CRLF + '无数个夜晚，让我认识到自己的无力。')],
    '21': [('那时候都是让你把全部打倒的……', '那时候全是御月帮我打倒的……')],
    '22': [('那么了，抱歉，但我得让你们自己确认一下了', '好了，不好意思，借你们来确认一下。')],
    '23': [('回想起来，从今天早上醒来的' + CRLF + '时候开始。身体里就有些不对劲。',
            '回想起来，从今早醒来开始，' + CRLF + '身体里就有些不对劲。')],
    '25': [('再次，灾兽怒吼。同时，' + CRLF + '两体灾兽跃起，扑了过来。',
            '再次，灾兽怒吼。同时，' + CRLF + '两只灾兽跃起，扑了过来。')],
    '35': [('从达的角度来看，我肯定漏洞百出。' + CRLF + '那是源自从容的疏忽。',
            '在灾兽看来，我肯定破绽百出。' + CRLF + '那是出于从容的破绽。')],
    '37': [('是出于恐惧，还是仅仅因为杀意，' + CRLF + '剩下的四具身体蹬地，同时跃向前来。',
            '是出于恐惧，还是仅仅因为杀意，' + CRLF + '剩下的四只蹬地，同时扑了过来。')],
    '39': [('五体的灾兽完全化为黑色的雾并消散所花的时间，' + CRLF + '大约是30秒。',
            '五只灾兽完全化为黑雾消散，' + CRLF + '所用时间大约是30秒。')],
    '48': [('我能感受到，那只戴着护手的' + CRLF + '右手充满了杀意。',
            '我能感受到，御月那只戴着护手的' + CRLF + '右手充满了杀意。')],
    '49': [('语言能通的话，' + CRLF + '并不意味着灾兽呢',
            '语言能通的话，' + CRLF + '看来你不是灾兽呢。')],
    '53': [('大概就算解释也不会被相信' + CRLF + '……现在的你。',
            '大概就算解释也不会被相信……' + CRLF + '现在的你。')],
    '58': [('在这种情况下，从我嘴里脱口而' + CRLF + '出的是响亮的笑声。',
            '在这种情况下，从我嘴里' + CRLF + '脱口而出的是响亮笑声。')],
    '62': [('再次，自觉。' + CRLF + '知道这个世界上接下来将要发生的事情。',
            '我再次意识到了。' + CRLF + '只有我知道这个世界接下来会发生的事。')],
    '65': [('从现在起你将被假的会长杀死——', '从现在起你将被伪会长杀死——')],
    '68': [('从现在开始，超等级的灾兽会瞄准箱子，' + CRLF + '所以把风纪委员全都召集起来，',
            '从现在开始，超等级的灾兽会瞄准匣子，' + CRLF + '所以把风纪委员全都召集起来，拼死守护。')],
    '70': [('说到这儿，御月停止了言语的编织。' + CRLF + '大概是注意到了我的『变化』吧。',
            '说到这里，御月不说话了。' + CRLF + '大概是注意到了我的『变化』吧。')],
    '77': [('果然是灾兽啊……' + CRLF + '那样的话不好意思，我就在这里杀了…',
            '果然是灾兽啊……不好意思，' + CRLF + '那我就杀了你……！')],
    '89': [('但是，这张张开的嘴里进雪来，' + CRLF + '可能会相当难受……',
            '不过雪落进这张开着的嘴里，' + CRLF + '可能相当难受……')],
    '92': [('即使从樱之原全速跑到学校也要花20分钟。' + CRLF + '可是，似乎从那之后不到3分钟就到了。',
            '即使从樱之原全速跑到学园也要花20分钟。' + CRLF + '可是，似乎从那之后不到3分钟就到了。')],
    '95': [('刚才，好像在门附近有什么东西闪了一下…', '刚才门附近好像有什么东西闪了一下……')],
    '97': [('好险啊啊啊！！' + CRLF + '刚才那个……是手里剑飞过来了吗！？',
            '好险啊啊啊！！' + CRLF + '刚才那个……是苦无飞过来了吗！？')],
    '106': [('真令人吃惊……化成那个样子的人居然还能恢复原状…' + CRLF + '而且，好像自我也没有丧失呢',
             '真令人吃惊……灾兽化的人居然还能恢复原状……' + CRLF + '而且，好像也没有失去自我呢。')],
    '111': [('无论我怎么回答，他已经把我当作敌人了。' + CRLF + '作为危险因子，他打算在这里杀掉我。',
             '无论我怎么回答，她已经把我当作敌人了。' + CRLF + '作为危险因子，她打算在这里杀掉我。')],
    '121': [('啊——原来如此。如果我是灾兽的话，' + CRLF + '如果是人类的话，尸体就会原封不动地留下。',
             '啊——原来如此。我是灾兽的话，死了就化成雾，' + CRLF + '如果是人类的话，尸体就会原封不动地留下。')],
    '122': [('话说回来，不管哪种情况，你都是满心想杀人啊！', '等等，不管怎样你都是摆明了要杀我啊！')],
    '126': [('——就在我觉得『啊』的一瞬间，那把手里剑已经逼近' + CRLF + '了我的眼前。',
             '——就在我觉得『啊』的一瞬间，那把苦无已经逼近' + CRLF + '了我的眼前。')],
    '131': [('也就是说，在这个距离要投中这个苦无是不可能的。' + CRLF + '——副会长应该是这么想的。',
             '也就是说，在这个距离要避开这把苦无是不可能的。' + CRLF + '——副会长应该是这么想的。')],
    '132': [('所以我，在副会长挥起手臂的瞬间，' + CRLF + '已经向身体发出了『避配合』的指令。',
             '所以我，在副会长挥起手臂的瞬间，' + CRLF + '已经向身体发出了『闪避』的指令。')],
    '135': [('但是副会长一点也没有动摇的样子，' + CRLF + '就那样旋转了全身…',
             '但是副会长一点也没有动摇的样子，' + CRLF + '就那样旋转全身——')],
    '140': [('连副会长也这次似乎动摇了。或者说，' + CRLF + '看来刚才的事情被他察觉了吧。',
             '连副会长这次似乎也动摇了。' + CRLF + '或者说，刚才的事被她察觉了吧。')],
    '147': [('那变成确信是在刚才和灾兽战斗' + CRLF + '的时候。',
             '刚才和灾兽战斗时，' + CRLF + '我确信了。')],
    '150': [('只能复制一个能力……的限制，' + CRLF + '不知为什么，已经漂亮地消失了。',
             '只能复制一个能力……的限制，' + CRLF + '不知为什么，已经彻底消失了。')],
    '151': [('即。' + CRLF + '现在我一人等于学生会＋风纪委员＋灾兽。',
             '也就是。' + CRLF + '现在我一人等于学生会＋风纪委员＋灾兽。')],
    '152': [('为什么会变成这种情况尚不清楚，' + CRLF + '但总之这个家伙，完全是作弊。',
             '为什么会变成这样尚不清楚，' + CRLF + '但总之这家伙，完全是开挂。')],
    '153': [('副会长是超人，非常强，我虽然明白这一点，' + CRLF + '但老实说没有输的感觉。',
             '副会长是超人，非常强，我虽然明白，' + CRLF + '但老实说我不觉得会输。')],
    '155': [('难道他已经意识到扔苦无对我没用吗，' + CRLF + '这次副会长拿着武器冲了过来。',
             '难道她已经意识到扔苦无对我没用吗，' + CRLF + '这次副会长拿着武器冲了过来。')],
    '156': [('然后，这具身体唯一不能钢铁化的部位…' + CRLF + '…也就是剑突，以针眼般的精确度刺过来。',
             '然后，这具身体唯一不能钢铁化的部位……' + CRLF + '也就是剑突，她以针眼般的精度刺了过来。')],
    '157': [('但是副会长发现站在那里的『我』' + CRLF + '是海市蜃楼的时候，是在刺击动作结束之后。',
             '但是副会长发现站在那里的『我』' + CRLF + '是蜃景时，是在刺击动作结束之后。')],
    '160': [('在完美的时机，反击的下勾拳击中了身体，' + CRLF + '副会长忍不住当场从膝盖崩溃倒下。',
             '完美的时机打出一记反击的腹拳，' + CRLF + '副会长再也撑不住，当场跪倒在地。')],
    '164': [('明明应该完全无法呼吸，但副会长趴在地' + CRLF + '上仍然试图抓住我的裤子。',
             '明明应该完全无法呼吸，但趴在地上的' + CRLF + '副会长仍试图抓住我的裤子。')],
    '166': [('不过，对不起…' + CRLF + '…我也只能想到这个办法了',
             '不过，对不起……' + CRLF + '我也只能想到这个办法了。')],
    '168': [('看来，到目前为止经历的几十场、' + CRLF + '似乎确实在我的体内萌芽了。',
             '看来，至今经历的几十场、几百场战斗的记忆，' + CRLF + '确实在我体内萌芽了。')],
    '170': [('那些，身体里浸透的经验会教给你。' + CRLF + '即使不去思考，全身也会自动行动。',
             '那些，早已浸透身体的经验会告诉我。' + CRLF + '即使不去思考，全身也会自动行动。')],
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