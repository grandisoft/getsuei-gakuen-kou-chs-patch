# -*- coding: utf-8 -*-
"""生成 text_40_02_6 的 A 线校润 fix 文件（125 条，獏型灾兽吞噬噩梦与学生会和解）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_40_02_6'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 獏型灾兽吞噬噩梦与学生会和解：断词跨行、错别字、漏译、误译、代词、专名、标点
    '2': [('在走廊尽头的黑暗中，' + CRLF + '似乎有什么东西蹲着，像是在窥视这里……能感受到黑暗气息的存在。',
           '在走廊尽头的黑暗中，似乎有什么东西蹲着，' + CRLF + '像是在窥视这边……能感受到黑暗气息的郁积。')],
    '7': [('我没有放下戒备，悄悄地靠近……' + CRLF + '按下了呼叫按钮。',
           '我没有放下戒备，悄悄地靠近……' + CRLF + '按下了接听按钮。')],
    '19': [('死是可怕的' + CRLF + '被人死去更可怕',
            '死是可怕的' + CRLF + '失去哥哥更可怕')],
    '25': [('今天我想让你……' + CRLF + '品尝我的痛苦',
            '今天我想让你……' + CRLF + '把我的痛苦吃掉')],
    '41': [('难道只是因为光线的关系，', '难道只是因为光线的关系，才显得那么庞大？')],
    '46': [('像鲨鱼一样，许多牙齿重叠着生长' + CRLF + '的——灾兽的口中。',
            '像鲨鱼一样，许多牙齿重叠着生长——' + CRLF + '是灾兽的口中。')],
    '54': [('周围，是脸颊泛红的皐月和执行前辈，' + CRLF + '兼城前辈和麻生前辈……',
            '周围，是脸颊泛红的皐月和执行老师，' + CRLF + '兼城前辈和麻生前辈……')],
    '57': [('喂麻生妹妹，好不容易醒来了御月，' + CRLF + '你是想让我再睡吗？',
            '喂麻生妹妹，好不容易醒来了御月，' + CRLF + '你是想让她再睡吗？')],
    '60': [('咳咳……皐月……执行前辈……？' + CRLF + '大家，都平安无事……？为什么？',
            '咳咳……皐月……执行老师……？' + CRLF + '大家，都平安无事……？为什么？')],
    '69': [('御月……此奴啊，只吃人创造的<DQ>恶梦<DQ>，' + CRLF + '吃不下别的东西',
            '御月……这家伙啊，只吃人创造的<DQ>噩梦<DQ>，' + CRLF + '吃不下别的东西')],
    '73': [('将折磨心灵的<DQ>负面情绪<DQ>以恶梦的形式具现' + CRLF + '出来吞食的灾兽——就像童话里的獏一样呢',
            '将折磨心灵的<DQ>负面情绪<DQ>以噩梦的形式具现化' + CRLF + '后吞食的灾兽——就像童话里的獏一样呢')],
    '75': [('刚才的血淋淋惨剧，是发生在我' + CRLF + '所看到的噩梦中的事情……大概就是这么回事吧。',
            '刚才那血淋淋的惨剧，是我所看到的' + CRLF + '噩梦中的事情……大概是这么回事吧。')],
    '76': [('腰一下子没有了力气。皐月和执行前辈，' + CRLF + '虽然平安无事真是太好了。',
            '腰一下子没有了力气。皐月和执行老师，' + CRLF + '虽然平安无事真是太好了。')],
    '77': [('只是不去瞄准<DQ>匣<DQ>，就已经很特殊了，' + CRLF + '竟然还有可能与之共生的个体……',
            '只是不瞄准<DQ>匣子<DQ>，就已经很特殊了，' + CRLF + '竟然还有可能与之共生的个体……')],
    '79': [('因为，让此奴把烦恼吃掉后，' + CRLF + '心情轻松了吧？腹痛也已经清爽了',
            '因为，让这家伙把烦恼吃掉后，' + CRLF + '心情轻松了吧？肚子也已经不疼了')],
    '80': [('掀起衬衫露出肚脐，轻轻拍了拍肚子执行的前辈。' + CRLF + '光滑圆润的样子很可爱。',
            '掀起衬衫露出肚脐，轻轻拍着肚子的' + CRLF + '执行老师。光滑圆润的样子很可爱。')],
    '82': [('被前辈像抱猫一样抱着，' + CRLF + '正好趁这个机会蹭着前辈的脸撒娇。',
            '被执行老师像抱猫一样抱着的灾兽，' + CRLF + '正好趁这个机会蹭着老师的脸撒娇。')],
    '85': [('是啊……因为执行怎么也不肯听——' + CRLF + '那就小心地观察一下经过吧',
            '是啊……因为执行老师怎么也不肯听——' + CRLF + '那就小心地观察一下经过吧')],
    '86': [('哎呀哎呀，哥哥看着执行前辈……' + CRLF + '接着，把目光转向麻生前辈和皐月。',
            '哎呀哎呀，哥哥看着执行老师……' + CRLF + '接着，把目光转向麻生前辈和皐月。')],
    '88': [('不知怎么的，皐月好像比平时更自' + CRLF + '然地和麻生前辈相视而笑。',
            '不知怎么的，皐月好像比平时更自然地' + CRLF + '和麻生前辈相视而笑。')],
    '90': [('——但是执行，' + CRLF + '平时要封印在光盘里',
            '——但执行老师，' + CRLF + '平时要封印在光盘里')],
    '93': [('从刚才开始一直在看着我。你到底' + CRLF + '在看什么啊。',
            '从刚才开始一直在看着我。' + CRLF + '你到底在看什么？')],
    '96': [('呵呵呵……♪' + CRLF + '果然『影子米拉』对心灵和身体都有好处！',
            '呵呵呵……♪' + CRLF + '果然『暗之蜃景』对心灵和身体都有好处！')],
    '97': [('远山也很担心……' + CRLF + '久远院被叫去，没办法，只好去了',
            '远山也很担心……' + CRLF + '被久远院叫去，没办法，只好去了')],
    '100': [('嘿……哥哥，你也战胜了那个獏型灾兽的' + CRLF + '恶梦吧？',
             '嘿……哥哥，你也战胜了那个獏型灾兽的' + CRLF + '噩梦吧？')],
    '102': [('我无法想象哥哥的烦恼和担忧……' + CRLF + '那到底是怎样的噩梦呢？',
             '我无法想象哥哥的烦恼和担忧' + CRLF + '……到底是怎样的噩梦呢？')],
    '111': [('是吗……嘛，如果有什么烦恼的话，' + CRLF + '让它来吃掉会很好……会让你感到舒畅哦？',
             '是吗……嘛，如果有什么烦恼的话，' + CRLF + '让这家伙吃掉会很好……会让你感到舒畅哦？')],
    '113': [('不过……这张光盘是谁寄到我家的…' + CRLF + '…真是个谜团重重的事件……',
             '不过……这张光盘是谁寄到我家的' + CRLF + '……真是个谜团重重的事件……')],
    '114': [('真神奇啊……不过总之，' + CRLF + '我还好不是幽灵或者诅咒呢，呵呵♪',
             '真神奇啊……不过总之，' + CRLF + '幸好不是幽灵或者诅咒呢，呵呵♪')],
    '117': [('哈、哈、哈、哈……' + CRLF + '哈、哈……',
             '呼、呼、呼、呼……' + CRLF + '呼、呼……')],
    '118': [('拼命地继续奔跑，我到达了通往保健室的校舍' + CRLF + '东端。',
             '拼命地继续奔跑，我终于到达了通往保健室的' + CRLF + '校舍东端。')],
    '119': [('走廊尽头，拐过角就是目的的保健室——' + CRLF + '然而，阻止我前进的却是',
             '走廊尽头，拐过角就是要去的保健室——' + CRLF + '然而，阻止我前进的却是')],
    '120': [('前面存在着一种黑暗的预感。', '前方存在着黑暗的预感。')],
    '121': [('哈……哈……' + CRLF + '哈……',
             '呼……呼……' + CRLF + '呼……')],
    '122': [('在夜晚独特的宁静和停滞的空气中' + CRLF + '，我感到一种尖锐的、像耳鸣一样的感觉。',
             '在夜晚独特的宁静停滞空气中，' + CRLF + '我感到一种尖锐的、像耳鸣一样的感觉。')],
    '124': [('走廊尽头，拐过那个角就有目的的保健室——' + CRLF + '然而，让我停下脚步的却是',
             '走廊尽头，拐过那个角就有要去的保健室——' + CRLF + '然而，让我停下脚步的却是')],
    '125': [('这是前方的某种黑色预感。', '前方存在着某种黑暗的预感。')],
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
