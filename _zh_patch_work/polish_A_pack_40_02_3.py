# -*- coding: utf-8 -*-
"""生成 text_40_02_3 的 A 线校润 fix 文件（107 条，诅咒DVD引发的失踪事件）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_40_02_3'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 诅咒DVD引发的失踪事件：断词跨行、错别字、漏译、误译、代词、专名、标点、全角数字
    '4': [('——昨天呢，' + CRLF + '回家后我让雄喜分析了那个DVD',
           '——昨天呢，回家后' + CRLF + '我让雄喜分析了那个DVD')],
    '6': [('啊？咒怨的DVD吗？' + CRLF + '你不是笨吗？',
           '啊？诅咒的DVD吗？' + CRLF + '你是不是傻？')],
    '7': [('但是呢，实际上我在这张DVD里看到了奇怪的东西…',
           '但是呢，我在这张DVD里看到了奇怪的东西……')],
    '13': [('如果不是你的话，不行的', '如果不是你的话，就不行')],
    '14': [('停止了塞满糖果的手，', '停下往嘴里塞零食的手，')],
    '15': [('难得这么高尚啊……好吧，我知道了，' + CRLF + '把盘子给我',
            '难得这么懂事啊……好吧，我明白了' + CRLF + '把光盘给我')],
    '17': [('话说，你肚子疼吗？肚子咕咕叫得厉害呢，',
            '话说，你肚子疼吗？肚子咕咕叫得厉害。')],
    '22': [('一回回到家，就被雄喜嘲笑了。', '要是回到家，就会被雄喜嘲笑。')],
    '23': [('如果所谓的诅咒根本不存在' + CRLF + '，所有这一切只是自己的错觉。',
            '如果根本就没有诅咒，' + CRLF + '这一切就都只是我的错觉。')],
    '24': [('这个腹痛，也可能只是昨晚的' + CRLF + '零食吃坏了肚子。',
            '这个腹痛，也许只是昨晚' + CRLF + '零食吃坏了肚子。')],
    '25': [('我一边在希望的想象中寻求救赎—' + CRLF + '—与皐月分别后，回到了家。',
            '我一边在希望的想象中寻求救赎——' + CRLF + '与皐月分别后，回到了家。')],
    '27': [('回到家后。首先，感觉到屋内比平时更' + CRLF + '加寂静的空气有些不对劲。',
            '回到家后。首先，感觉到屋内' + CRLF + '比平时更加寂静，有些不对劲。')],
    '33': [('？这，这黑色的雾……？是从房间里……？' + CRLF + '雄喜？我进去了吗？',
            '咦？这黑色的雾……？是从房间里……？' + CRLF + '雄喜？我要进去了？')],
    '37': [('雄喜也……第一次意识到自己将他' + CRLF + '卷入了诅咒的灾害之中。',
            '雄喜也……被卷入了诅咒的事件中，' + CRLF + '我才在这里第一次意识到。')],
    '38': [('雄喜无论在哪里都找不到……' + CRLF + '不管是在家里，',
            '雄喜无论在哪里都找不到……' + CRLF + '家里家外都没有。')],
    '42': [('联系了执行前辈和皐月。', '联系了执行老师和皐月。')],
    '44': [('无论如何，都无法联系上……', '就连泉也联系不上……')],
    '45': [('前辈面色沉痛地开口。', '执行老师面色沉痛地开口。')],
    '48': [('你说的事情，不一样……！', '和之前说的不一样……！')],
    '49': [('情不自禁地向执行前辈发泄了出来。', '情不自禁地向执行老师发泄了出来。')],
    '50': [('在前辈严肃的表情的眼角，', '执行老师严肃的表情眼角，')],
    '51': [('不行，前辈并没有错。', '不行，执行老师并没有错。')],
    '52': [('前辈，对不起……' + CRLF + '说得有点奇怪情绪激动了',
            '执行老师，对不起……' + CRLF + '说得奇怪，情绪激动了。')],
    '56': [('诅咒在成长……！' + CRLF + '那个时间限制已经解除的DVD很危险，',
            '诅咒在成长……！时间限制已经解除，' + CRLF + '那张DVD很危险，要注意保管。')],
    '58': [('接下来可能就是这三个人中的某一…', '接下来可能是这三个人之一……')],
    '61': [('『Shadomira』', '『暗之蜃景』')],
    '62': [('说着，执行前辈转身从屋顶走' + CRLF + '了下去。',
            '说着，执行老师转身从屋顶' + CRLF + '走了下去。')],
    '63': [('刚才我多嘴的一句话，希望你不要因此' + CRLF + '感到责任，去做不明智的事……。',
            '刚才我多嘴的一句话，希望你不要' + CRLF + '因此感到责任，去做傻事……。')],
    '64': [('英理' + CRLF + '那张ＤＶＤ，现在在学生会室吧',
            '英理……' + CRLF + '那张DVD，现在在学生会室吧？')],
    '68': [('学生会室里放着便携式DVD' + CRLF + '播放器。',
            '学生会室里放着便携式' + CRLF + 'DVD播放器')],
    '71': [('——哥哥！！不要啊啊啊！！', '——哥哥！！　不要啊啊啊！！')],
    '76': [('为什么会看到啊……！', '为什么看了啊……！')],
    '80': [('第13话', '第13话')],
    '82': [('第13话', '第13话')],
    '85': [('@Door：没有工作人员失踪或去' + CRLF + '世这样的事实呢',
            '@Door：没有工作人员失踪' + CRLF + '或去世这样的事实呢')],
    '86': [('到底，究竟是什么……？', '究竟是什么……？')],
    '87': [('@Magare：在让小律看了第' + CRLF + '13话的截图的第二天，',
            '@Magare：在让小律看了第13话' + CRLF + '的截图的第二天，')],
    '89': [('一起看电视的朋友', '一起看剧的朋友')],
    '93': [('……嗯，御月来的吗', '……唔，御月来的吗')],
    '98': [('什、什么！？那、', '什、什么！？那么会长呢？')],
    '101': [('果然很奇怪……当我和英理小姐冲' + CRLF + '进学生会办公室时，',
             '果然很奇怪……当我和英理' + CRLF + '冲进学生会室时，')],
    '102': [('大河会长看到的场景并不是那一幕…' + CRLF + '…！',
             '大河会长看到的场景并不是' + CRLF + '那一幕……！')],
    '103': [('……明白了，是学生会办公室…' + CRLF + '等着，我马上去！',
             '……明白了，是学生会室……' + CRLF + '等着我，我马上去！')],
    '107': [('因为我播放了那种DVD……！' + CRLF + '我最喜欢的『Shadowmira』，',
             '因为我播放了那种DVD……！我最喜欢的' + CRLF + '『暗之蜃景』，成了世界的敌人……')],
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
