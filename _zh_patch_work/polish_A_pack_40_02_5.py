# -*- coding: utf-8 -*-
"""生成 text_40_02_5 的 A 线校润 fix 文件（118 条，执行老师重伤与被吞噬的心志）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_40_02_5'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 断词跨行、错别字、漏译、误译、代词、专名、标点（句首逗号、单省略号、跨行省略号）
    '9': [('在夜晚独特的宁静和停滞的空气中' + CRLF + '，我感到一种尖锐的、像耳鸣一样的感觉。',
           '在夜晚独特的宁静和停滞空气中，' + CRLF + '我感到一种尖锐的、像耳鸣一样的感觉。')],
    '14': [('在狭小的洗手间内回响，很难分辨声音的来源。' + CRLF + '但是，当你悄悄向房间深处走去……',
            '在狭小的洗手间内回响，很难分辨声音的来源。' + CRLF + '但是，当我悄悄向房间深处走去……')],
    '15': [('我看到里面有一个单独的房间，门是关着的。',
            '我看到里面有一个隔间，门是关着的。')],
    '23': [('坐在包间地板上的满身是血的执行前辈。' + CRLF + '他的眼神空洞，无力地注视着肮脏的地板——',
            '坐在包间地板上的满身是血的执行老师。' + CRLF + '她的眼神空洞，无力地注视着肮脏的地板——')],
    '24': [('！执行前辈……！？' + CRLF + '不、不啊啊啊啊！！！',
            '！执行老师……！？' + CRLF + '不、不啊啊啊啊！！！')],
    '32': [('我居然把诅咒的截图发给了我们这些' + CRLF + '『Shadomira』的爱好者朋友',
            '我居然把诅咒的截图发给了我们这些' + CRLF + '『暗之蜃景』的爱好者朋友')],
    '38': [('——执行前辈的哥哥大人……是说…' + CRLF + '…那个，传说中的前学生会长，执行莲先生的事吧。',
            '——执行老师的哥哥……是说……' + CRLF + '那个，传说中的前学生会长，执行莲先生的事吧。')],
    '39': [('虽然听说过她多年来' + CRLF + '一直下落不明……',
            '虽然听说过他多年来' + CRLF + '一直下落不明……')],
    '41': [('我只是想让大家都知道' + CRLF + '『影见』的好……而已',
            '我只是想让大家都知道' + CRLF + '『暗之蜃景』的好……而已')],
    '42': [('哥哥……哥哥……你来了吗……' + CRLF + '想要……一起……看动画',
            '哥哥……哥哥……你来了吗' + CRLF + '……想要一起……看动画')],
    '43': [('——不行，意识好像混乱了。' + CRLF + '首先必须让他恢复气力……！',
            '——不行，意识好像混乱了。' + CRLF + '首先必须让她恢复气力……！')],
    '44': [('前辈！请振作起来' + CRLF + '前辈的哥哥不在这里！',
            '执行老师！请振作起来' + CRLF + '执行老师的哥哥不在这里！')],
    '45': [('这是灾兽的攻击，没有人是错的……' + CRLF + '即使依代的伤害扩散，也无妨，',
            '这是灾兽的攻击，没有人是错的。' + CRLF + '……即使依代的伤害扩散，也无妨，')],
    '48': [('我以最快的速度说出了所有能想到的希望。' + CRLF + '微微闭上的前辈的眼中，闪现出一丝光芒。',
            '我以最快的速度说出了所有能想到的希望。' + CRLF + '微微闭上的执行老师的眼中，闪现出一丝光芒。')],
    '50': [('是的……前辈，请告诉我……' + CRLF + '发生了什么事？为什么会有皐月的手机？',
            '是的……执行老师，请告诉我……' + CRLF + '发生了什么事？为什么会有皐月的手机？')],
    '52': [('一楼，女厕所……执行前辈受了重伤' + CRLF + '出血量很大……请立即去医院',
            '一楼，女厕所……执行老师受了重伤' + CRLF + '出血量很大……请立即去医院')],
    '53': [('一边联系后援会一边询问的话……' + CRLF + '执行前辈稍微坐直了身体。',
            '一边联系后援会一边询问的话……' + CRLF + '执行老师稍微坐直了身体。')],
    '55': [('走进正门，正好经过职员室前…' + CRLF + '…我看到了麻生妹妹',
            '走进正门，正好经过职员室前' + CRLF + '……我看到了麻生妹妹')],
    '56': [('拿着那张DVD，一边站在走廊上……',
            '拿着那张DVD，站在走廊上……')],
    '59': [('等一下麻生妹妹，' + CRLF + '看……这是你的手机吧？',
            '等等麻生妹妹，你不对劲' + CRLF + '看……这是你的手机吧？')],
    '61': [('喂……怎么了？' + CRLF + '麻生妹妹',
            '喂……怎么了？' + CRLF + '交换，麻生妹妹')],
    '63': [('学长……那个，<DQ>麻生妹妹<DQ>这个叫法……' + CRLF + '能不能别用了……？',
            '学姐……那个，<DQ>麻生妹妹<DQ>这个叫法……' + CRLF + '能不能别用了……？')],
    '66': [('啊啊……讨厌…' + CRLF + '…讨厌讨厌讨厌讨厌！',
            '啊啊……讨厌……' + CRLF + '讨厌讨厌讨厌讨厌！')],
    '68': [('姐姐！我讨厌你！……' + CRLF + '那种称呼！！',
            '姐姐！我讨厌你！' + CRLF + '……那种称呼！！')],
    '78': [('我也是，律…' + CRLF + '…因为必须要对你进行惩罚呢',
            '我也是，律……' + CRLF + '因为必须要对你进行惩罚呢')],
    '81': [('你不是笨蛋……你是个能体贴人的孩子，总是…' + CRLF + '…其实，你一直在为给大家添麻烦而担心吧？',
            '你不是笨蛋……你是个能体贴人的孩子，总是' + CRLF + '其实，你一直在为给大家添麻烦而担心吧？')],
    '82': [('今天，我来吃掉你' + CRLF + '那样的心吧',
            '今天，我来吃掉' + CRLF + '你那样的心吧')],
    '86': [('是肚子上的刀伤吗？……我会让你受得' + CRLF + '暴力到几乎忘记那点小伤的程度',
            '是肚子上的刀伤吗？……我会狠狠地' + CRLF + '折磨你，让你忘了那点小伤')],
    '87': [('好了，这里会被别人看见……去洗手吧',
            '好了，这里会被别人看见……去洗手间吧')],
    '91': [('……竟然做出这么残酷的…',
            '……这么残酷的事……！')],
    '92': [('但是嘛，御月……总觉得……' + CRLF + '心里的一块心结似乎被吞掉了不见……',
            '但是嘛，御月……总觉得……' + CRLF + '心里的一块心结似乎被吞掉了不见……心情也好了些')],
    '94': [('当我注意到时，执行前辈的脚尖…' + CRLF + '…开始微微透了起来。',
            '当我注意到时，执行老师的脚尖……' + CRLF + '开始微微透了起来。')],
    '95': [('哥哥的脸……虽然没怎么看清……' + CRLF + '但是是温柔的笑容呢……',
            '哥哥的脸……虽然没怎么看清……' + CRLF + '却是温柔的笑容呢……')],
    '96': [('——不行！前辈！如果心意动摇……' + CRLF + '精神就会被吞噬掉！',
            '——不行！执行老师！如果心意动摇……' + CRLF + '精神就会被吞噬掉！')],
    '100': [('前辈坐着的地板瓷砖，看起来和纤细的' + CRLF + '下半身重叠在了一起。',
             '执行老师坐着的地板瓷砖，看起来和纤细的' + CRLF + '下半身重叠在了一起。')],
    '101': [('前辈……拜托了……！',
             '执行老师……拜托了……！')],
    '105': [('当刺眼的光芒包围四周时。那里，' + CRLF + '只剩下黑色的影子……前辈的身影已经消失了。',
             '当刺眼的光芒包围四周时。那里，' + CRLF + '只剩下黑色的影子……执行老师的身影已经消失了。')],
    '110': [('虽然电灯亮着，但不知为什么，在校园' + CRLF + '里无论走到哪里都感觉不到有人。',
             '虽然电灯亮着，但不知为什么，校园内' + CRLF + '无论走到哪里都感觉不到有人。')],
    '111': [('这个时间的话，' + CRLF + '老师和社团的孩子们应该…',
             '这个时间，老师和社团的孩子' + CRLF + '应该都还在……')],
    '113': [('根据前辈说，' + CRLF + '皐月说要去保健室。',
             '根据执行老师说，' + CRLF + '皐月说要去保健室。')],
    '115': [('陷阱的可能性也很高。……不过。' + CRLF + '失去了重要的前辈，现在充满我的，是',
             '陷阱的可能性也很高。……不过。' + CRLF + '失去了重要的执行老师，现在充满我的，是')],
    '116': [('即使把灾兽撕成八片也不够' + CRLF + '的斗志。',
             '即使把灾兽撕成八片也不够解恨的' + CRLF + '斗志。')],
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
