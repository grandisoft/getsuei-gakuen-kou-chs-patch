# -*- coding: utf-8 -*-
"""生成 text_14_01_rr 的 A 线校润 fix 文件（带行数/长度/替换命中自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_14_01_rr'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

# 错别字/病句/生硬直译/断句
OVERRIDE = {
    # [102]「マジ、かよ」= 真的假的，原译「真的，假的」生硬
    '102': '真的假的……',
    # [120] 错别字「莫明其妙」→「莫名其妙」，并重排断句
    '120': '只要毁掉元凶之匣，那些莫名其妙的\r\n久远院的阴谋就能被阻止。',
    # [187]「歩き出す」统一译「迈开步子」，避免「走起来」直译
    '187': '我和阿式并肩迈开步子。\r\n那距离……异常地近。',
    # [207] 原译两行都以「用」开头，重复，删去行末的「用」
    '207': '唉……真是的，总是\r\n用为难的态度做难办的事……',
    # [228] 顿号改逗号，中文断句更自然
    '228': '御月是怎么误解的，\r\n我瞬间就明白了。',
}
fix.update(OVERRIDE)

# 全角空格缺失：精确片段替换
# [026][052][218][230] 为日文行尾语气停顿，中文排版不加，跳过
SPACE_FIX = {
    '8': [('可以吗？呵呵', '可以吗？　呵呵')],
    '11': [('……？怎么了', '……？　怎么了')],
    '128': [('什！？露露大人！您在说什么傻话', '什！？　露露大人！　您在说什么傻话')],
    '165': [('……是吧？懂了吧', '……是吧？　懂了吧')],
    '196': [
        ('不是吧！？这就是你的目的！？为什么！？', '不是吧！？　这就是你的目的！？　为什么！？'),
        ('啊可恶！别用快哭的眼神看我', '啊可恶！　别用快哭的眼神看我'),
    ],
    '202': [('怎么办……怎么办！？怎么办！？', '怎么办……怎么办！？　怎么办！？')],
    '224': [('太慢了！你昨天干什么去', '太慢了！　你昨天干什么去')],
}
miss = []
for k, pairs in SPACE_FIX.items():
    for old, new in pairs:
        if old not in fix[k]:
            miss.append((k, old))
        else:
            fix[k] = fix[k].replace(old, new, 1)
if miss:
    print('替换未命中:', miss)
    raise SystemExit(1)

# 日文行以「……。」结尾、译文行只写「……」时，自动补回句号
# [212] 译文已与日文等长，补句号会超长，跳过
SKIP = {'212'}
changes = 0
for k, zh in fix.items():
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

json.dump(fix, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('已生成 fix_%s.json %d 条，变更 %d 条（整段 %d + 替换 %d + 句号 %d）' % (
    NAME, len(fix), changes + len(OVERRIDE) + len(SPACE_FIX), len(OVERRIDE), len(SPACE_FIX), changes))
