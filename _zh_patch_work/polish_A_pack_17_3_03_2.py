# -*- coding: utf-8 -*-
"""生成 text_17_3-03_2_ky 的 A 线校润 fix 文件（182 条，第 17 章 3-3 节后半，英理恢复神智、见到会长遗体与伪会长袭击）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_17_3-03_2_ky'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

CRLF = chr(13) + chr(10)

CRLF = chr(13) + chr(10)

REPLACE = {
    # 「俺達は……」被截断
    '20': [('我们…', '我们……')],
    # 「捉えた」= 命中
    '29': [('御月的护手抓住了后堂前辈的侧腹，', '御月的护手命中后堂前辈的侧腹，')],
    # 「つつも」转折
    '33': [('后堂前辈忍着痛苦的表情，' + CRLF + '轻轻抱住了御月的肩膀。',
            '后堂前辈虽然露出痛苦表情，' + CRLF + '却轻轻抱住了御月的肩膀。')],
    # 「ゴドーさん」是男性后堂前辈
    '36': [('后……后堂前辈！？', '后……后堂先生！？')],
    # 「搭上」避免两个「在」
    '42': [('后堂前辈轻轻把手放在挂在', '后堂前辈轻轻把手搭上挂在')],
    # 「なのにどうしてお前は！」悬空
    '55': [('可你为什么要这样！', '可你为什么！')],
    # 术语：荣斗弟
    '75': [('荣斗小弟……快给他治吧。', '荣斗弟……快给他治吧。')],
    # 「これで」= 这样一来
    '81': [('这样一定，', '这样一来，')],
    # 「来て」去小屋
    '88': [('能一起……来吗？', '能一起……去吗？')],
    # 「そう求めてくれるなら」
    '91': [('如果你需要我。', '如果你开口请求的话。')],
    # 「なんでまた」= 怎么又
    '95': [('你怎么就信了那种话啊。', '你怎么又信了那种话啊。')],
    # 「色々、あって」= 发生了各种事
    '96': [('有各种原因……总之……对不起', '发生了各种事……总之……对不起')],
    # 「ずっとずっと」叠词
    '97': [('是不是因为一直被讨厌呢。', '是不是因为一直一直被讨厌呢。')],
    # 「きっと」= 一定
    '100': [('接下来说不定就会崩溃大哭。', '接下来一定会崩溃大哭。')],
    # 「哭く」= 哭
    '118': [('要叫就叫得动听点啊。', '要哭就哭得动听点啊。')],
    # 「と思えば」= 一想到
    '124': [('真是的，还以为演戏逼一下就顺势上钩……', '真是的，一想到演戏一逼她就顺势上钩……')],
    # 「今も。」忠实截断，超长 15>14
    '127': [('演猴戏给学园长看时也是，现在。', '给学园长演猴戏时也是，现在。')],
    # 「泳がせた甲斐」= 没白费
    '136': [('放任你果然值得，远山', '放任你果然没白费，远山')],
    # 「もうひと捻り」= 再拧一下
    '137': [('似乎还能再加工一下……', '似乎还能再拧一下……')],
    # 「高笑う」= 放声大笑
    '116': [('伪会长露出扭曲的笑容大笑。', '伪会长露出扭曲笑容放声大笑。')],
    # 「動けよ」倒装更有劲
    '154': [('可恶……我的身体动啊！', '可恶……动起来啊我的身体！')],
    # 「別に用意した方」= 另外准备一份
    '156': [('辉煌的舞台，还是另做准备比较好。', '辉煌的舞台，还是另外准备一份比较好。')],
    # 伪会长自称「俺」非「オレ様」
    '161': [('是本大爷放你一马，恭一郎', '是我在放你一马，恭一郎')],
    # 术语：荣斗弟
    '163': [('那时，姗姗来迟的荣斗小弟', '那时，姗姗来迟的荣斗弟')],
    '164': [('转身面对荣斗小弟的伪会长冷笑一声。', '转身面对荣斗弟的伪会长冷笑一声。')],
    # 「間引く」= 间苗，呼应削减数量
    '165': [('就在这里先除掉吧。', '就在这里先间苗吧。')],
    '167': [('茫然的荣斗小弟，', '茫然的荣斗弟，')],
    # 术语：袈裟斩
    '170': [('护住弟弟的姐姐……被斜着劈开了。', '护住弟弟的姐姐……被袈裟斩劈开了。')],
}


miss = []
for k, pairs in REPLACE.items():
    for old, new in pairs:
        if old not in fix[k]:
            miss.append((k, old))
        else:
            fix[k] = fix[k].replace(old, new, 1)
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