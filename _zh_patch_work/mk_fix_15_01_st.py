# -*- coding: utf-8 -*-
"""text_15_01_st 人工精修：英理队苦战，麻生皐月越权出手被斥。"""
import io, json, re, sys

PACK = 'text_15_01_st'
JP = json.load(io.open('polish/queue_pack_%s.json' % PACK, encoding='utf-8'))

FIX = {
1: '正因为我知道自己会拖后腿，\r\n才复制了双邑的能力',
2: '这能力对身体素质不如\r\n大家的我来说，实在正合适。',
3: '喂……等等麻生，三点钟，\r\n怎么回事？不是单纯的增援吗？',
4: '连埋伏和诱饵都用上了，英理她们也被切断，\r\n正在苦战……援军看来是等不到了。',
5: '皐月，你是操作员\r\n守好自己的本职',
6: '瞬刻间放出的连击撕裂大气，\r\n像暴风一样咆哮。',
7: '是鞋里灌了铅吗，\r\n响起了敲击硬物的声音。',
8: '接下副会长的连击，\r\n正想扑向我的两只灾兽化作黑液飞散。',
9: '看穿了……吗。\r\n硬撑也没用，这个大概驳不过。',
10: '从麻生的状况来看，\r\n御月她们那边似乎也苦战。',
11: '精神上的疲惫甚至让人恶心。\r\n只能硬撑着固化，光站稳就竭尽全力。',
12: '等、等等皐月！\r\n我说了没关系——',
13: '无视副会长的阻止，通讯被切断了。',
14: '皐月，住手！\r\n没有必要用那种力量！',
15: '在麻生控制下的残余灾兽，\r\n只听了最后一句冷酷的命令……',
16: '我环顾四周，那个似乎在操纵灾兽的\r\n面具男人已经不见踪影。',
17: '你在说什么\r\n你……越了你的本分。',
18: '他复制了双邑君的能力\r\n小伤能自己治好。',
19: '这种事请不要再做第二次……你是\r\n操作员，只管守住自己的职责就好。',
20: '……没错\r\n你的职责不在这里。',
21: '那不如就这样算了？\r\n现在吵架也没有任何意义。',
22: '他虽不情愿，还是退开转身走了。',
23: '虽说是为了救我们，但用精神干涉之力\r\n同时操纵了好几体灾兽。',
24: '多用不熟练的力量会累，\r\n我现在正亲身感受到……',
25: '咳……\r\n早、早上好……',
26: '昨夜战斗中一直留着的，双邑的能力。',
27: '那力量太危险\r\n不能随便让人用',
}

bad = []
for idx in sorted(FIX):
    jrows = re.split(r'\r?\n', JP[idx - 1])
    trows = re.split(r'\r?\n', FIX[idx])
    if len(jrows) != len(trows):
        bad.append((idx, '行数', len(jrows), len(trows), FIX[idx]))
        continue
    for a, b in zip(jrows, trows):
        vis = re.sub(r'<ruby>(.*?)<.*?/ruby>', r'\1', a)
        if len(b) > len(vis):
            bad.append((idx, '超长', len(vis), len(b), b))

missing = [i for i in range(1, len(JP) + 1) if i not in FIX]
for b in bad:
    print(b)
print('OK %d / %d' % (len(FIX), len(JP)))
if missing:
    print('MISSING', missing)

if '--write' in sys.argv and not bad and not missing:
    json.dump({str(k): v for k, v in FIX.items()},
              io.open('polish/fix_pack_%s.json' % PACK, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=0)
    print('written polish/fix_pack_%s.json' % PACK)
