# -*- coding: utf-8 -*-
"""生成 text_17_3-01_ky 的 A 线校润 fix 文件（234 条，第 17 章 3-1 节，浩苏醒游说众人、濑川黑化初现）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_17_3-01_ky'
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
    # 「極秘」= 绝密
    '24': [('极秘事项', '绝密事项')],
    # 被污染的是能力者
    '26': [('灾兽的思绪会逆流，有时会被污染。', '灾兽的思绪会逆流，而人有时被污染。')],
    # 「这也过分得有个限度吧」语病
    '31': [('这也过分得有个限度吧。', '这也未免太过分了吧。')],
    # 「ぐにゃり」= 咕扭
    '54': [('『咯吱』', '『咕扭』')],
    # 「チャイム」= 铃声
    '64': [('钟声响起的一瞬', '铃声响起的瞬间')],
    # 「仇の可能性濃厚」
    '86': [('很有可能就是姐姐的仇人啊？', '很可能就是害死姐姐的凶手啊？')],
    # 「我忙选举的准备」生硬
    '88': [('请不要妨碍我，我忙选举的准备', '请不要妨碍我，我在忙着准备选举')],
    # 「ピリピリ」= 神经紧绷
    '90': [('大家都绷得紧紧的？别开玩笑了', '大家都神经紧绷着呢？别开玩笑了')],
    # 「つーか」= 就是说
    '104': [('别管了快过来，就是说过来', '别管了快过来，就是说，过来')],
    # 「またいつかのように」= 像那次一样
    '105': [('但如果能像某时那样再变回来。', '但愿能像那次一样再变回来。')],
    # 「協力なり相談に乗るなり」
    '106': [('然后，如果能给我协助或商量。' + CRLF + '说不定能看到一点突破口。',
             '然后，若能搭把手或听我商量，' + CRLF + '说不定就能看到一点突破口。')],
    # 「藁にもすがる」= 连稻草都想抓
    '107': [('抱着稻草也抓的心思，', '连稻草都想抓，')],
    # 「誰かから聞いて」是提案
    '143': [('那要找谁问后堂前辈的号码，', '要不，找人打听后堂前辈的号码，')],
    '144': [('谁知道那家伙的号码啊。', '可谁有那家伙的号码啊。')],
    # 漏「后堂」
    '158': [('和前辈电话打不通，', '和后堂前辈电话打不通，')],
    # 「メンドくさ」= 麻烦死了
    '187': [('唉……啊，真麻烦', '唉……啊，麻烦死了')],
    # 重排跨行断词
    '231': [('后堂前辈他们也不' + CRLF + '知能一直逃到什么时候。',
             '后堂前辈他们，' + CRLF + '也不知道能逃到什么时候。')],
    # 「超級」= 顶级
    '30': [('那净天眼受精神干涉的危险性就是超高级。', '净天眼受精神干涉，危险性是顶级。')],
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