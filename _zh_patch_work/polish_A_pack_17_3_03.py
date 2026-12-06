# -*- coding: utf-8 -*-
"""生成 text_17_3-03_ky 的 A 线校润 fix 文件（主包 184 条，第 17 章 3-3 节，与 _1/_2 分卷 jp 大量共享键，仅甄别残留问题）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_17_3-03_ky'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 「栄斗さん」= 荣斗小姐（圭，姐姐）术语残留 + 清除杂散反斜杠
    '7': [('荣斗快下来！不如说快来救我！', '荣斗小姐快下来！不如说快来救我！'),
          (CRLF + '\\荣斗', CRLF + '荣斗')],
    # 行尾省略号补全（与原文……。对齐）
    '38': [('就在那一瞬…', '就在那一瞬……')],
    # 「ヤバい」= 不妙
    '43': [('那很危险，请立刻治疗！', '那可不妙，请立刻治疗！')],
    # 「少なからず」= 相当程度（原译方向反了）
    '67': [('我的叫喊至少在某种程度上传到了御月，', '我的叫喊相当程度地传到了御月那里，')],
    # 「ただ俺は黙って」拗口重排
    '104': [('但是……现在我只默默' + CRLF + '绷紧心神。',
             '但是……现在，我只要沉默' + CRLF + '把心神绷紧就好。')],
    # 「衝撃地面を滑った」= 因冲击在地面滑行 + 清除杂散反斜杠
    '155': [('挨了伪会长一记踢，在地面滑出的后堂前辈，', '挨了伪会长一记踢、顺势在地面滑行的后堂前辈，'),
            (CRLF + '\\终于', CRLF + '终于')],
    # 「踵を返す」= 转身走人（术语统一）
    '159': [('伪会长要转身……走了？', '伪会长要转身……走人？')],
    # 清除翻译侧遗留的杂散反斜杠（全库仅此 7 处，均在 CRLF 之后）
    '2': [(CRLF + '\\嗯', CRLF + '嗯')],
    '4': [(CRLF + '\\只要', CRLF + '只要')],
    '6': [(CRLF + '\\每次', CRLF + '每次')],
    '9': [(CRLF + '\\和会长', CRLF + '和会长')],
    '11': [(CRLF + '\\再伸', CRLF + '再伸')],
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
print('跳过（已应用或未命中）:', len(miss), '条')
for k, old in miss:
    print('  [%s] %r' % (k, old))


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
