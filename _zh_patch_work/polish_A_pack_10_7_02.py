# -*- coding: utf-8 -*-
"""生成 text_10_7-02 的 A 线校润 fix 文件（带行数/长度自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_10_7-02'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

OVERRIDE = {
    '22': '喂！　等等远山！\r\n本座！　本座错了！　听本座说，求你！',
    '28': '什么！？　你你你这家伙！\r\n你读了本座的心吗！？',
    '35': '喂！？　这家伙又来了！\r\n可恶！　你果然在本座脑子里动了手脚！',
    '44': '唔？　……只放一样，\r\n所谓简单的答案吗？',
    '49': '是那边吗！？　真的吗！？　认真的！？',
    '58': '喂，等等远山！\r\n你要去哪！　不接吗！',
    '71': '哎呀……？　你难道是……\r\n学生会的远山前辈吗～？',
    '85': '咦？　不过既然要参选，\r\n难道那家伙也是九头龙的血亲？',
    '87': '不过，人群走过之后，走廊上\r\n贴满了选举海报，真是壮观。',
    '94': '诶？　啊，远山前辈。',
    '99': '喂喂，你没事吧？\r\n刚才那家伙你看到了吧？　那架势可真拼。',
    '112': '嗯……我不太明白，\r\n但那种地方总让我觉得格格不入。',
    '113': '嗯？　等等？',
    '116': '御月尴尬地移开视线。\r\n呵呵……？　有什么内情吧？',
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
