# -*- coding: utf-8 -*-
"""生成 text_10_6-05_3 的 A 线校润 fix 文件（带行数/长度自检）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_10_6-05_3'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

OVERRIDE = {
    '17': '去死吧，灾兽啊啊啊啊！',
    '22': '喂，大河！　\r\n别碍事！',
    '24': '哇！？　你这家伙……眼神跟\r\n烂鱼一样！　别怂啊大河！',
    '31': '唔啊！？　……你说什么？',
    '35': '刚才那是……喂，转校生，\r\n你是不是吹牛了？　嗯！？',
    '45': '相对地，御月那次因为她在校舍里游荡，\r\n操控线已经拉得很长很长。',
    '49': '好，明白了，那就随便吧！\r\n接下来本大爷也认真了！　现在就全力上！',
    '50': '别得意啊大河！　你要是能读透，\r\n就来试试啊啊啊啊啊啊啊！',
    '54': '等等，后堂前辈！\r\n麻生，能行吗！？',
    '72': '疼的是腹部、胸口、右臂、右腿、左臂、左腿、头……\r\n喂！　这不几乎全身吗！',
    '75': '麻生，借用一下！',
    '80': '可恶！　你这家伙！',
    '104': '可恶！　要是事先试过就不会这样了……',
    '107': '我从铁网里脱身落地。\r\n无视腹部传来的疼痛，站了起来。',
    '111': '麻生！　躲开！',
    '113': '唔哈！？　啊……啊啊……',
    '115': '麻生！　快干涉！',
    '118': '好！　你做得很好！\r\n这样副会长就——！',
    '126': '对目标距离越近越有效，\r\n这是精神干涉之间不规则的碰撞。',
    '145': '——杀？　恨？',
    '171': '合体完成！　太棒了啊啊！',
    '172': '啊！？　你、你是转校生！？\r\n干嘛来妨碍本大爷打架！',
    '175': '后堂前辈！　上副会长！\r\n你要解决灾兽吧！？',
    '177': '嘛，跟大河打也打腻了！　\r\n行啊？　我就把它砸烂！',
    '178': '超人一号，刚跳跃。',
    '180': '超人二号，柔跳跃。',
    '182': '传入我这个操控者脑中的会长数据，\r\n根本不是吓人一跳的级别。',
    '187': '逼近：会长和后堂前辈。\r\n超人二对超人一。',
    '200': '后堂前辈！　最后一击拜托了——！',
    '207': '麻生，没事吧？\r\n很痛吧？　抱歉，我来晚了。',
    '208': '诶？　会长……呃，啊、咦？\r\n咦咦？　……浩……前辈？',
    '213': '喂，转校生，敢对本大爷呼来喝去，\r\n胆子不小啊？　嗯？',
    '215': '等！？　那太危险了！\r\n会被压扁！　真的会被压扁！？',
    '216': '我会死的！　真的会死！',
    '218': '糟了！？　对、对不起，一时冲动！　\r\n我下跪什么都行，请饶了我！　',
    '263': '但也没办法吧！？　\r\n能正常贴住的面积只有这里！',
    '269': '呜哦！？　可恶，我怎么会输啊啊啊！　\r\n住手，副会长啊啊！',
    '280': '副会长！　打倒背上的灾兽！',
    '292': '等……呜……好、好重！　\r\n哇啊啊啊啊！？',
    '305': '那个……在你们忙的时候非常抱歉，\r\n不过……麻生？　我很难受。',
    '307': '喂，等等，别这样，\r\n我会被压扁……压扁了！？　',
    '308': '等！？　麻生！　麻生同学！？\r\n住手，停下！　求你了！',
    '313': '所以求你了麻生！　麻生同学！',
    '314': '注意到！　我就在这里！\r\n别沉浸了，注意到我！　我要被压扁了！',
    '315': '……诶？　咦……啊，浩前辈……！？',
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
