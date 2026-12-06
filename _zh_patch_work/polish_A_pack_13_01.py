# -*- coding: utf-8 -*-
"""生成 text_13_01_yk 的 A 线校润 fix 文件（带行数/长度/替换命中自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_13_01_yk'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

# 病句/断句/破折号等整段修正
OVERRIDE = {
    # [030]「良い意味はない」不是好意/好话，原译「不是好意思」生硬
    '30': '当然，不是什么好话。',
    # [034] 日文为四破折号＋全角空格，对齐并补空格
    '34': '————！？　难道……\r\n他知道御月灾兽化的事吗！？',
    # [087] 日文行末带问号
    '87': '接下来的话，听的人也有风险？\r\n你有觉悟吗？',
    # [155] 原译把「游戏」拆到下一行开头，断句断裂，重排
    '155': '我也不是为了陪他玩游戏\r\n才来到这里的。',
    # [202]「殺す、ね……」自言自语修正措辞，原译「杀了我，呢」生硬
    '202': '杀了我……不，该说『消除』\r\n才是准确的表达吧。',
    # [230] 原译「险得让人忘掉」为病句，重排
    '230': '那个笑容扭曲而凶险，\r\n让人几乎忘了他是会长和御月的弟弟。',
}
fix.update(OVERRIDE)

# 全角空格缺失：精确片段替换
SPACE_FIX = {
    '13': [('诶？我说错什么了', '诶？　我说错什么了')],
    '16': [('比我小吧……？大概', '比我小吧……？　大概')],
    '19': [('御月雄喜……嗯？御月', '御月雄喜……嗯？　御月')],
    '52': [('怎么了？进来吧', '怎么了？　进来吧')],
    '130': [('这还用问？全镇人', '这还用问？　全镇人')],
    '146': [('游戏吗……？还是说', '游戏吗……？　还是说')],
    '172': [('不只你一个？无论', '不只你一个？　无论')],
    '228': [('啊？这还用问', '啊？　这还用问')],
    # [175] 行超长，压缩后由自动补句号处理
    '175': [('但好像也触犯各种法律……', '似乎也触犯各种法律……')],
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
# [024] 译文已与日文等长，补句号会超长，跳过
changes = 0
for k, zh in fix.items():
    if k == '24':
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
