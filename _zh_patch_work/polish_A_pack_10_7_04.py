# -*- coding: utf-8 -*-
"""生成 text_10_7-04 的 A 线校润 fix 文件（带行数/长度自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_10_7-04'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

OVERRIDE = {
    '12': '哦……麻烦的香气全开了。\r\n怎么回事。莫名地不想出去。',
    '28': '啊啊，这预感不太妙……。\r\n感觉会是件极其无聊的事。',
    '36': '不阻止的话，学生会战力要掉，\r\n那种气息扑面而来！',
    '54': '笑着说『双邑君也来了哦』的阿姨，\r\n把我带到了委员长房间。',
    '83': '啪啪，委员长拍了拍身后的地板。\r\n…………要我坐那儿？',
    '89': '哎！　真磨人！\r\n快点坐下！　Hurry up！',
    '104': '看啊远山！　来了！　来了！\r\n是传说中的台词！『别管我，先走』！',
    '108': '虽说免不了有点傻气，\r\n可就像在看可爱的妹妹一样。',
    '109': '虽觉无奈，虽然叹气。\r\n……却不由得嘴角上扬。',
    '120': '从早上……通宵……。\r\n24小时耐久动画马拉松，就是它。',
}
fix.update(OVERRIDE)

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
        bad.append((k, '空'))
if bad:
    for k, why in bad:
        print('[%s] %s' % (k, why))
        print('  JP:', queue[int(k) - 1].replace('\r\n', ' ⏎ '))
        print('  ZH:', fix[k].replace('\r\n', ' ⏎ '))
    raise SystemExit(1)

json.dump(fix, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('已生成 %s %d 条，变更 %d 条' % (os.path.basename(OUT), len(fix), len(OVERRIDE)))
