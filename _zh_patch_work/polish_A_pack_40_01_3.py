# -*- coding: utf-8 -*-
"""生成 text_40_01_3 的 A 线校润 fix 文件（150 条，月兔突入失败与朝仓暴走）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_40_01_3'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 月兔突入失败与朝仓暴走：断词跨行、错别字、漏译、误译、代词、专名、标点、全角数字
    '2': [('第二天的放学后——由风纪委员会和月兔共同执行的' + CRLF + '任务。 这个作战内容，大致如预想般。',
           '第二天的放学后——由风纪委员会和月兔共同执行' + CRLF + '的任务。这个作战内容，大致如预想般。')],
    '6': [('露露你没事吧', '露露大人你没事吧')],
    '8': [('吵死了，你这个笨…', '吵死了你这个笨蛋！')],
    '11': [('突入行动决定时，他也说会给', '突入行动决定时，濑川曾说会给')],
    '17': [('昨天刚发生的事今天就要执行作战吧？', '昨天刚发生的事今天就要执行作战吧？没那闲工夫')],
    '21': [('露露先…', '露露大人')],
    '30': [('可恶……！你们在对我做什么！', '可恶……！你们在对露露大人做什么！')],
    '32': [('这些家伙是传闻中的『露露大人教团』…', '这些家伙是『露露大人教团』的信徒吗？')],
    '34': [('真的叫我『露露大人』啊', '真的叫她『露露大人』啊')],
    '37': [('啊～？我们要『迷路了』或者『' + CRLF + '引导到正确的方向』之类的？我完全不明白意思',
            '啊～？我们要『迷路了』或者' + CRLF + '『引导到正确的方向』之类的？我完全不明白意思')],
    '41': [('就在眼前发出笑声的男人下巴不自然地长，', '就在眼前发出下流笑声的男人下巴不自然地长，')],
    '44': [('哈希' + CRLF + '哎呀',
            '哈嘿诶诶诶诶诶诶诶诶诶诶诶诶诶诶诶诶诶！！' + CRLF + '哎呀诶诶诶诶诶诶诶诶诶诶诶诶诶！？')],
    '49': [('鼻骨像水果一样被压碎的感觉。' + CRLF + '手掌被染成了鲜红色。',
            '鼻骨像水果一样被压碎的感觉。瞬间大量鲜血' + CRLF + '喷出，手掌被染成了鲜红色。')],
    '54': [('朝仓！！……！！', '朝仓！！…………！！')],
    '55': [('露露先生在喊什么', '露露大人在喊什么')],
    '67': [('我应该说过让你试着刺一下…' + CRLF + '…？刃身较短的刀，不适合劈砍',
            '我应该说过让你试着刺一下……？' + CRLF + '刃身较短的刀，不适合劈砍')],
    '89': [('但是你采取的行动会引发最坏的情况…', '但你的行动会引发最坏的情况……！')],
    '92': [('你应该好好考虑一下，露露大人在那种情况' + CRLF + '下为什么没有企图用力量逃脱的理由！',
            '你应该好好考虑一下，露露大人在那种' + CRLF + '情况下为什么没有企图用力量逃脱的理由！')],
    '95': [('啊，露露大人……我只是……', '露、露露大人……我只是……')],
    '100': [('风纪委员会！全部人不要动！！', '是风纪委员！全部人不要动！！')],
    '106': [('濑川……为什么……为什么会发生这种事……？', '濑川小姐……为什么……为什么会发生这种事……？')],
    '107': [('弱小组织急于立功，风纪委员会的工作结果才会变成这种惨状吧？',
             '弱小组织急于立功，擅自插手风纪委员会的工作才变成这种惨状吧？')],
    '110': [('拘束他！！', '把他绑起来！')],
    '111': [('请好好听我说！！', '请好好听我们说！！')],
    '116': [('小心翼翼地，一点一点地折磨他，', '小心再小心，折磨到他无法反抗……')],
    '120': [('双手按住下腹部，倒了下去濑川。', '双手按住下腹部，濑川倒了下来。')],
    '122': [('什、什么啊！濑川先生！！', '什、什么啊！濑川小姐！！')],
    '123': [('露露跑向濑川，抱起他的身体。', '露露大人跑向濑川，抱起她的身体。')],
    '127': [('不要靠近我……你们这些虫…', '别靠近我……你们这些虫……')],
    '128': [('拂去从滑溜溜的刀子上沾上的血，重新' + CRLF + '面对杀气腾腾的风纪委员们摆好姿势。',
             '拂去从滑溜溜的刀子上沾上的血，' + CRLF + '重新面对杀气腾腾的风纪委员摆好架势。')],
    '132': [('按住失去意识的濑川伤口的露露样的手，', '按住失去意识的濑川伤口的露露大人的手，')],
    '137': [('如果想把月兔变成强大的组织，我多次建议愚蠢的' + CRLF + '人们应该向他们展示露露大人的力量。',
             '如果想把月兔变成强大的组织，我多次建议' + CRLF + '愚人们应该向他们展示露露大人的力量。')],
    '138': [('然而，露露大人从来不使用力量。他认为，', '然而，露露大人从来不使用力量。她认为，')],
    '140': [('这是由你的甜美引发的事态……', '这是由你的天真引发的事态……')],
    '145': [('我认为，朝仓无论何时都应该被性格' + CRLF + '化为进行合理思考。这为什么会——',
             '我认为，朝仓无论何时都被设定为' + CRLF + '能进行合理思考的性格。这到底是为什么——')],
    '147': [('『是『漏洞』。我也只能认为发生了漏洞。' + CRLF + '否则，无法解释。』',
             '是『漏洞』。我也只能认为发生了漏洞。' + CRLF + '否则，无法解释。')],
    '150': [('那么，在完全变得疯狂之前我应该做' + CRLF + '的事情——那就是——。',
             '那么，在完全变得疯狂之前我' + CRLF + '应该做的事情——那就是——。')],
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
