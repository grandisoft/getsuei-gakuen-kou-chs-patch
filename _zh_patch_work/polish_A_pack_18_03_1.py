# -*- coding: utf-8 -*-
"""生成 text_18_03_1_ak 的 A 线校润 fix 文件（206 条，第 18 章 3-1 节，伪会长陷阱与屠杀骗局）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_18_03_1_ak'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    '4': [('真的灾兽会出现在这里吗？' + CRLF + '如果重点错位的话……',
           '灾兽真的会出现在这里吗？' + CRLF + '如果地点搞错了的话……')],
    # 漏译「ハザードの数十は楽に倒せる戦力」
    '8': [('嘛，只要有会长和御月在场，' + CRLF + '…实际上就是两个人。',
           '嘛，光有会长和御月在，就能轻松' + CRLF + '解决几十只灾兽……实际上算两个人。')],
    # 「大体」= 总之；「腰を据える」= 沉住气
    '11': [('大体远山前辈注意力不够' + CRLF + '也需要更稳重一些',
            '总之远山前辈就是注意力不够' + CRLF + '也得更沉得住气才行')],
    # 「挙動不審者」谐音梗：必须带「者」
    '13': [('前辈，你是行为可疑的人吗？', '前辈，你是行为可疑者吗？')],
    # 「随/时」跨行断裂
    '16': [('喉干得发渴，稍一松懈就好像随' + CRLF + '时会倒下般，已经非常疲惫。',
            '喉咙干得冒烟，稍一松懈' + CRLF + '就像随时会倒下，已经非常疲惫。')],
    '19': [('皐月的眼睛也没有任何反应，', '连皐月小姐的眼睛也没看到任何反应')],
    '29': [('我、我……吗？', '我、我来当灾兽……吗？')],
    '33': [('这是为了什么的提问呢。', '这是为了什么而问的呢。')],
    '39': [('那真的『是灾兽吗』……呢。', '那真的『是灾兽吗』……')],
    '47': [('故意……让人来助威？', '故意……让敌人叫来援军？')],
    '48': [('斩一个人……如果其他人来的话，' + CRLF + '下一只猎物来的话，又斩一个人…',
            '斩掉一个……别人来了再斩一个……' + CRLF + '下一只猎物来了，再斩一个……')],
    '54': [('然后，直觉感受。', '然后，直觉告诉我。')],
    '58': [('离开御月！他……', '离远点御月！他……')],
    # 省略号跨行断裂
    '59': [('我早就知道了，远山…' + CRLF + '…你那时候就在拉门的另一边',
            '我早就知道了，远山……' + CRLF + '你那时候就在拉门的另一边')],
    # 「ふ、」慌乱非「哼」
    '63': [('哼，你们两个从刚才开始到底在说什么啊！', '你、你们两个从刚才开始到底在说什么啊！')],
    '68': [('为……为什么会有那种事……', '为……为什么，那种事……')],
    # 「总裁」误译
    '70': [('明显不同于平时的，总裁阴暗、扭曲的语气。', '明显不同于平时的，阴暗、扭曲的会长语气。')],
    '71': [('我本该先杀了你', '我必须先杀了你')],
    # 「認識」= 意识到
    '74': [('比我认出那句话还要快——', '在我意识到那句话之前——')],
    # 「干得好」方向反
    '77': [('干得好……真的。', '他真的干了……。')],
    # 「我斩下」→ 会长斩下；「霧散」漏译
    '81': [('会长会怎么看我呢。刚才，' + CRLF + '我斩下的御月，正在慢慢倾倒。',
            '在会长眼里看起来如何呢。刚才，' + CRLF + '他自己斩下的御月，正慢慢倾倒。')],
    '82': [('在即将倒下的瞬间晃动，', '将倒未倒之际摇曳、消散的光景。')],
    # 截断修复
    '84': [('真可惜啊……' + CRLF + '你看到的御月从一开始全…',
            '真可惜啊……你看到的御月' + CRLF + '从一开始就全是假的哦！')],
    # 「能/力」跨行断裂
    '85': [('是吗是吗……确实你可以把别人的能' + CRLF + '力复制吧……',
            '是吗是吗……确实你能复制' + CRLF + '别人的能力吧……')],
    # 「我自/己」断裂 + 术语蜃景
    '90': [('会长应该已经确认过我自' + CRLF + '己是否是海市蜃楼了吧。',
            '会长应该已经确认过我' + CRLF + '是不是蜃景了吧。')],
    # 「灾/兽」跨行断裂
    '94': [('看似轻轻一挥，实际上却是一把能够将数个灾' + CRLF + '兽一齐横扫的沉重而锐利的刀刃。',
            '看似轻轻一挥，实际上却是能把数只' + CRLF + '灾兽一起横扫的沉重锐利刀刃。')],
    '95': [('如果被击中，毫无疑问会立即' + CRLF + '死亡。 现在，我并没有使用海市蜃楼。',
            '被击中，毫无疑问立即死亡。' + CRLF + '而现在，我并没有使用蜃景。')],
    '97': [('奴应该已经确信了。' + CRLF + '没办法躲开这一击的是我。',
            '他应该已经确信了。' + CRLF + '我没有躲开这一击的手段。')],
    '99': [('——如果我复制的是，委员长的能力就好了。', '——如果我复制的是委员长的能力就好了。')],
    '93': [('——那是一击撕裂黑夜的打击。', '——那是撕裂暗夜的一击。')],
    # 省略号跨行断裂 + 「会上」→会长
    '110': [('决定性的证据，就是…' + CRLF + '…现在的你自己，会上！！',
             '决定性的证据，就是……' + CRLF + '现在的你自己，会长！！')],
    '119': [('看起来用了蜃景也是布置好的。', '装作用了蜃景也是安排好的。')],
    '137': [('不明何物正在支配着我……', '某种不明之物正支配着我……')],
    '140': [('明显的三文戏。', '明显的三流戏码。')],
    # 「英理さん」= 御月小姐
    '147': [('御月同学，冷静点。' + CRLF + '我理解你的感受，但你不能把个人感受放在首位。',
             '御月小姐，冷静点。' + CRLF + '心情可以理解，但不能让私情占上风哦')],
    # 省略号跨行断裂
    '149': [('咕！身、身体…' + CRLF + '…是谁在操纵我……啊啊啊……！！',
             '咕！身、身体……' + CRLF + '谁在操纵我……啊啊啊……！！')],
    # 音译错误「二，二……先生」
    '154': [('二，二……先生……', '哥……哥…………')],
    # 术语蜃景
    '156': [('就像刚才重现的海市蜃楼一样，御月的身体倾斜，', '就像刚才重现的蜃景一样，御月的身体倾斜，')],
    # 「石突き」= 柄尾；「鳩尾」= 心窝
    '159': [('长刀的刀尖准确地打在了我的膻中。', '长刀的柄尾准确打中了我的心窝。')],
    '163': [('高兴吧，那是S席。好好地记在脑子里吧？', '高兴吧，那是S席。好好刻在眼里吧？')],
    '165': [('中心有一个狂舞的男人。', '在那中心狂舞着一个男人。')],
    '168': [('一边撕裂、一边刺穿、一边收割。', '撕裂着、刺穿着、收割着。')],
    '169': [('凶刃会一个接一个地确实夺取性命，', '凶刃一个接一个地确实夺走性命，')],
    # 「没有人能被救」方向反
    '177': [('没有人……没有人能被救！！' + CRLF + '为什么会这样！！跑到这一步了！？',
             '谁都没……谁都没能救下！！' + CRLF + '为什么会这样！！都到这一步了！？')],
    '180': [('没有人，谁也救不了……', '谁都没能，谁都没能救下……')],
    '187': [('相反，他似乎想说不够。', '反倒像是在说不够过瘾。')],
    # 杀的是「你」
    '189': [('我现在就能当场杀了他。', '现在就当场杀了你也行。')],
    '193': [('至少为了回报一击，', '至少为了还上一箭，')],
    '200': [('不，讨厌啊……', '不，我拒绝……')],
    '201': [('有让你活下去的理由', '我留你活口是有原因的。')],
    '206': [('……我只是笨拙地，在原地倒下了。', '……我只是狼狈地，在原地倒下了。')],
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