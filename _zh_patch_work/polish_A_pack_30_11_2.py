# -*- coding: utf-8 -*-
"""生成 text_30_11_2 的 A 线校润 fix 文件（165 条，断词跨行、漏译误译、代词专名与标点统一）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_30_11_2'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 断词跨行、错别字、漏译、误译、代词、专名、标点（单省略号/跨行省略号）
    '7': [('大概只对那个会长' + CRLF + '的假冒品起作用。',
           '大概只对那个伪会长' + CRLF + '起作用。')],
    '14': [('连自己都无法站立，' + CRLF + '真是无比可耻啊……',
            '连用自己的双脚站立都做不到，' + CRLF + '真是丢脸至极啊……')],
    '18': [('因为本质上和我一样的存在吗…', '因为原本和我一样的存在吗……')],
    '19': [('都是从英理中诞生的东西。', '都是诞生自英理的存在。')],
    '27': [('本该包围我们的灾' + CRLF + '兽瞬间就消失了。',
            '本该包围我们的灾兽' + CRLF + '瞬间就消失了。')],
    '29': [('这、这难道是…' + CRLF + '…雄喜！？',
            '这、这难道是……' + CRLF + '雄喜！？')],
    '33': [('从奴隶的体内出来，久违的外面的空气触碰到皮肤。',
            '从那家伙体内出来，久违的外界空气触碰到皮肤。')],
    '39': [('虽然是仿品，那是会长的复制品。' + CRLF + '而操纵它的，是英理的分身英理。',
            '虽说是伪会长，那也是会长的复制品。' + CRLF + '而操纵它的，是英理的分身——另一个英理。')],
    '40': [('对御月来说，两者都应该是不可替' + CRLF + '代的存在。',
            '对御月来说，两者都应该是' + CRLF + '无可替代的。')],
    '41': [('要与那样的对手接下来的战斗御月心情会怎样啊。',
            '接下来要与那样的对手交战，御月心情如何啊。')],
    '43': [('御月！快来了！！', '御月！要来了！！')],
    '47': [('然后，接踵而来的那几十个、', '然后，那几十个逼近的威胁，全都——')],
    '49': [('在御月里，被完全回避。', '全都被御月躲开了。')],
    '55': [('是那副手套是有效武器的证明——', '是那副护手确实有效的证明——')],
    '57': [('什……修好了……！？', '什么……修好了……！？')],
    '60': [('奴似乎没有改变的样子。', '那家伙没有任何变化。')],
    '61': [('像以前一样，以平淡的' + CRLF + '口吻俯视着我们。',
            '像以前一样，语气平淡地' + CRLF + '俯视着我们。')],
    '68': [('你打算把所有人都消灭…', '你打算消灭所有人……')],
    '69': [('——无需什么都不做的家人', '——什么都没做的家人，不需要')],
    '70': [('这个，不懂事的家伙……！', '这个不懂事的家伙……！')],
    '71': [('再次袭来灾兽。' + CRLF + '但是那次攻击不会到达御月。',
            '灾兽再次袭来。' + CRLF + '但那攻击根本碰不到御月。')],
    '76': [('是的，也许正是他，就是这个灾兽的核心。',
            '没错，恐怕那家伙正是这灾兽的核心。')],
    '78': [('不行，那样的话连攻击的机会都得' + CRLF + '不到……！',
            '不行，那样的话连攻击的机会' + CRLF + '都不给我……！')],
    '91': [('怎么回事，只是右手，' + CRLF + '成功地灾兽化…',
            '总算只有右手' + CRLF + '灾兽化成功……')],
    '93': [('心脏、肺、耳、内脏的全部东' + CRLF + '西好像要从嘴里飞出来了一样。',
            '心脏、肺、不，所有内脏' + CRLF + '都像要从嘴里飞出来一样。')],
    '94': [('可我还是无心地动着脚。', '可我还是只顾着挪动双腿。')],
    '95': [('——那个，朝着灾兽瞄准', '——朝着那个灾兽冲过去。')],
    '96': [('字面意思上，是拼尽全力的一击，', '正如字面，是赌上性命的一击。')],
    '100': [('我的命，没有到达他的身体。', '我的命，没能触及那家伙的身体。')],
    '106': [('——我只是想要，理所当然的机会' + CRLF + '——想要选择。',
             '——我只是想要理所当然的机会' + CRLF + '——想要选择权。')],
    '113': [('什么都实现不…', '无法实现……')],
    '116': [('我们，会在这里，消失的命运吗——？', '我们注定要在这里消失吗——？')],
    '119': [('瑞月……你、你还活着……！？', '御月……你、你还活着……！？')],
    '122': [('不能因为我们的随意方便就把它消…', '不能因为我们方便就抹掉它……')],
    '126': [('——你只是数字的列串', '——你不过是一串数字')],
    '127': [('奴的意识，朝向御月……！' + CRLF + '现在，制造破绽的……最后机会……！',
             '那家伙的意识转向御月……！' + CRLF + '现在正是制造破绽……最后的机会……！')],
    '128': [('什……没有什么吗……！？' + CRLF + '有什么能对他的身体造成伤害的武器吗——',
             '什么……没有什么吗……！？' + CRLF + '有没有能伤到那家伙身体的武器——')],
    '129': [('随便……攻击……！……' + CRLF + '动啊，这……身体……！！',
             '随便……攻击……！' + CRLF + '……动啊，这……身体……！！')],
    '131': [('即使只有一瞬间——…', '哪怕只有一瞬间——')],
    '138': [('哥……！？是哥吗！？', '哥哥……！？是哥哥吗！？')],
    '142': [('我要，控制她……现、就在现在……！！' + CRLF + '快……一起来打倒我吧，啊啊啊啊啊……！！',
             '我要，控制住她……趁、趁现在……！！' + CRLF + '快……连我一起砍了，远山啊啊啊啊……！！')],
    '149': [('这把弐眼散水在这个世界上存在两把', '这把弐眼散水，世上共有两把')],
    '152': [('因为现在除了那样，不就没别的可能了吗！', '因为现在除了那样，还能想到别的吗！')],
    '155': [('原来如此……是那样的事情啊，会长……', '原来如此……是这么回事啊，会长……')],
    '157': [('……谢谢你，哥哥……前辈' + CRLF + '接下来的事就交给…',
             '……谢谢你，哥哥……远山前辈' + CRLF + '接下来就交给我……')],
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
