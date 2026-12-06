# -*- coding: utf-8 -*-
"""生成 text_30_04_2 的 A 线校润 fix 文件（143 条，后堂交手与执行委员长登场）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_30_04_2'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 后堂交手与执行委员长登场：断词跨行、错别字、漏译、误译、代词、标点与术语统一
    '3': [('刚才的头…', '刚才头痛？')],
    '7': [('——喂，你就是那个狡猾的人吗？', '——喂，你就是那个可疑的家伙吗？')],
    '8': [('第二个守卫是，前辈们，风纪委员吗……', '第二个守卫是后堂前辈他们，风纪委员吗……')],
    '16': [('对了，这个妈妈要是不做什么就回家了——',
            '对了，就这样什么都不做回家的话——')],
    '24': [('可、死……糟糕……真的，好困…' + CRLF + '……困……',
            '可、可恶……糟糕……真的，好困……' + CRLF + '困……………………')],
    '26': [('如果是精神干涉的话，我们这边也……！',
            '精神干涉的话，我这边也……！！')],
    '29': [('不好意思……借用一下你那个有问题的能力。',
            '不好意思，麻生……借一下你那个有名的能力。')],
    '33': [('什……什么啊！' + CRLF + '？喂喂，振作点啊！',
            '什……什么啊！？' + CRLF + '喂喂，振作点啊！')],
    '36': [('这样就足够拖住他了。', '这样就足够拖住她了。')],
    '37': [('然后，只剩下两个…', '然后，只剩两个——')],
    '39': [('什——！？', '喂——！？')],
    '44': [('让我的心如此激动，已经很久没有这种…',
            '让我的心如此激动，久违了呢？')],
    '45': [('一边这么说，前辈就在胸前把拳头',
            '一边这么说，后堂前辈就在胸前把拳头')],
    '47': [('说起来，前辈，好像用赤手把树连根拔起，',
            '说起来，前辈，好像用空手把树连根拔起，')],
    '53': [('腹部击……！', '腹部重击……！')],
    '56': [('抓住了我的影子。', '他的影子伸来抓住我的影子。')],
    '65': [('虽然没有消失腹部，', '虽然腹部并没有消失，')],
    '66': [('不是比我认识的后堂前辈的冲击力还要…',
            '不是比我知道的后堂前辈拳力更强吗？')],
    '71': [('前辈停下了话。', '后堂前辈停下了话。')],
    '72': [('抓住了前辈的影子。', '抓住后堂前辈的影子。')],
    '74': [('面对惊讶的前辈，这次轮到我冲了过去。',
            '冲着发愣的后堂前辈，这次轮到我冲了过去。')],
    '76': [('像仁王立一样，高兴地这么说的前辈。',
            '像仁王立一样，高兴地这么说的后堂前辈。')],
    '77': [('那么，就承蒙您的' + CRLF + '好意了，我会全力以赴的！',
            '那么，就承蒙您的好意' + CRLF + '我会全力以赴的！')],
    '78': [('用尽全力握紧拳头，把全力一击的直拳打' + CRLF + '进后堂前辈的腹部。',
            '用尽全力握紧拳头，把全力一击的直拳' + CRLF + '打进后堂前辈的腹部。')],
    '82': [('被我的拳头正面击中的前辈，',
            '被我的拳头正面击中的后堂前辈，')],
    '84': [('——吓一跳！？', '——呜噗！？')],
    '87': [('但是，似乎因为腿部的问题，',
            '但是，似乎腿部受了伤，站不太稳。')],
    '91': [('看来后堂前辈似乎在努力用气' + CRLF + '合爬起来。',
            '看来后堂前辈似乎要靠气合' + CRLF + '爬起来。')],
    '92': [('这个人的情况，真的靠气合就' + CRLF + '好像能应付过去，真可怕……。',
            '这个人的情况，真的靠气合' + CRLF + '好像就能应付，真可怕……。')],
    '93': [('栄斗弟弟的姐姐按住了。', '荣斗弟弟的姐姐按住了。')],
    '94': [('什、什！？圭！？你在干什么！？',
            '什！？诶、小圭！？你在干什么！？')],
    '97': [('虽然前辈的腿已经吃不消了，但能轻松地制服对方，',
            '虽然后堂前辈腿已吃不消，但能轻松制服，')],
    '98': [('嘛，我可不想再理那个人们了。',
            '嘛，我可不想再跟那些人打交道了。')],
    '100': [('啊，喂，等一下，' + CRLF + '你这家伙！别跑，喂啊啊啊！！',
             '啊，喂，等等，你这家伙！' + CRLF + '别跑，喂啊啊啊！！')],
    '102': [('匣沉睡的月英学园地下巨洞。',
             '匣子沉睡的月英学园地下大空洞。')],
    '106': [('不，光是那位会长，绝对不可能那样做。',
             '不，唯独那位会长，绝不会那样做。')],
    '118': [('可恶，是海市蜃楼吗！？', '可恶，是蜃景吗！？')],
    '119': [('立刻站起来的我面前站着的委员长。',
             '刚站起来的我面前，挡着委员长。')],
    '120': [('你……是转学生的远山吗！？为什么是你…' + CRLF + '…难道，你就是灾兽吗！？',
             '你……是转学生的远山吗！？为什么是你……' + CRLF + '难道，你就是灾兽吗！？')],
    '128': [('噗——，噗噗…', '噗——，噗噗！')],
    '129': [('什……你没疯吧，刚！' + CRLF + '？放这个人走的话，箱子就——',
             '……你疯了吗，刚！？' + CRLF + '放这个人走的话，匣子就——')],
    '135': [('告诉我一件事，', '远山，告诉我一件事，')],
    '136': [('委员长用认真的眼神听我说。',
             '委员长用认真的眼神追问。')],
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