# -*- coding: utf-8 -*-
"""生成 text_30_12 的 A 线校润 fix 文件（79 条，匣子崩溃后的告别与启程）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_30_12'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 匣子崩溃后的告别与启程：断词跨行、错别字、漏译、误译、代词、专名、标点、全角数字
    '7': [('匣子，崩坏……！？', '匣子，崩溃……！？')],
    '10': [('梅恩弗莱姆也已经完成了恢复作业', '梅恩弗雷姆也已经完成了修复工作')],
    '16': [('呃……会长……大家都怎么样了！？', '御月……会长……大家都怎么样了！？')],
    '21': [('他们是一群热闹的人…' + CRLF + '……多亏了那些人，我觉得自己能够改变自己。',
            '他们是一群热闹的人……。' + CRLF + '多亏了那些人，我觉得自己能够改变自己。')],
    '25': [('我觉得，无论是管家……会长，还是英理…' + CRLF + '…大家，都只能说是受害者。',
            '我觉得，无论是管家……会长，还是英理……' + CRLF + '大家都只能说是受害者。')],
    '27': [('连私也不明白', '连我也不明白')],
    '30': [('也不能单方面地把那个试图拯救世' + CRLF + '界的梅恩弗雷姆认定为反派。',
            '也不能单方面把试图拯救世界的' + CRLF + '梅恩弗雷姆定为反派。')],
    '33': [('必须告诉远山先生/女士', '必须告诉远山先生。')],
    '37': [('御月同学在最后的那一瞬间…' + CRLF + '…成功地制造出了病毒的抗体',
            '御月同学在最后的那一瞬间……' + CRLF + '成功地制造出了病毒的抗体')],
    '40': [('这是在400个箱子中，仍然没有人达成的事情', '这是在４００个匣子中，仍然没有人达成的事情')],
    '43': [('回收到梅框架里……是为了什么！？', '被梅恩弗雷姆回收……是为了什么！？')],
    '46': [('听了那个话，远山先生/女士打算怎么办？', '听了那番话，远山先生打算怎么办？')],
    '49': [('现在我能做的事情，说出来的话，', '现在我要做的事，不用说，早就定了吧？')],
    '52': [('总之先问问阿式怎么去梅N帧，', '总之先问问阿式怎么去梅恩弗雷姆，')],
    '53': [('啊，对了对了。顺便把那个叫疫苗的东' + CRLF + '西也完成了，也得帮帮现实世界啊！',
            '啊，对了对了。顺便把那个疫苗也' + CRLF + '完成，也得帮帮现实世界啊！')],
    '56': [('这一定会是一段辛苦的旅程…', '这一定是一段辛苦的旅程……')],
    '58': [('真的，很有趣的人…' + CRLF + '…那我们走吧',
            '真的，很有趣的人……' + CRLF + '那我们走吧')],
    '61': [('到了那边会有吃…', '到那边有吃的吗？')],
    '62': [('要不要来一份油拉面大盛呢？', '要不要来份酱油拉面大碗的？')],
    '76': [('对对，你会被剥夺吃饭的机会的哦？', '对对，不乖的话可就不给饭吃哦？')],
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
