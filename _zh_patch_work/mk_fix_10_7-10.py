# -*- coding: utf-8 -*-
"""生成 polish/fix_pack_text_10_7-10.json 并校验行数/长度。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'text_10_7-10'
Q = json.load(open(os.path.join(HERE, 'polish', 'queue_pack_%s.json' % NAME), encoding='utf-8'))

ZH = [
    '【御月英理】',
    '谢谢您，双邑前辈。',
    '【双邑 刚】',
    '噗！',
    '靠双邑的能力伤全好了的御月，|深深地低下了头。',
    '……可下了那种命令的，|那位关键的会长呢。',
    '还悠闲地在樱之原看樱树。',
    '然后，终于确认御月的伤好了，|他才慢慢朝这边走来。',
    '这样，大家应该也清楚了吧。|现在的会长，明显不对劲……。',
    '【御月大河】',
    '嗯……你们还待在这种地方吗？|灾兽已经消失了，今天解散。',
    '这个人……说的什么话……！|对拼上性命的伙伴，连一句慰劳都没有吗！？',
    '不，至少到上周为止还不是这样。|这个周末，会长到底出了什么事？',
    '心中抱着这样的疑问。|但可惜，这里已经宣布解散了。',
    '大家各自回家去了。|但只有会长……朝完全不同的方向走去。',
    '……哥哥？|这种时间，你要去哪里？',
    '……与你无关。|今天会晚归……快点回去。',
    '是、是…………',
    '会长用强硬的语气对御月说完，|又朝住宅区的反方向走去。',
    '到底打算去哪里……？|总觉得，很可疑……。',
    '一瞬间，我也想过要不要尾随会长。|但我一个人什么也做不了。',
    '就算发现了什么。|我也根本比不上会长。',
    '不能去承担那种风险。',
    '其他人怎么看现在的会长，|我并不十分清楚……。',
    '如果明确感到异常的只有我一个，|的话……？',
    '考虑到那种可能，如果我现在胡来……|万一出事，就没人能阻止会长了。',
    '既然如此。|现在我能做的事，只有一件。',
    '那就是找出连会长都敌不过的强力帮手。',
    '怎么了，不回去吗？',
    '【远山 浩】',
    '啊，抱歉让你等……我这就来。',
    '御月或麻生不行。|她们首先会顾虑会长。',
    '双邑……我不太了解。|委员长关键时刻可能会出错。',
    '副会长虽然可靠……但她和会长最近。|也就是说……可能不能信任。',
    '那么，剩下的…………。|无论怎么想，都只有一个人。',
    '好。|明天去找那个人商量吧……。',
    '我一边想着，一边踏上了归途。',
    '我一个人无能为力',
    '偷偷跟上去看看',
]

fix = {}
bad = []
if len(ZH) != len(Q):
    print('条目数不符 %d != %d' % (len(ZH), len(Q)))

for i, (jp, zh) in enumerate(zip(Q, ZH), 1):
    rows_jp = re.split(r'\r?\n', jp)
    rows_zh = zh.split('|')
    if len(rows_jp) != len(rows_zh):
        bad.append((i, '行数 %d!=%d' % (len(rows_zh), len(rows_jp))))
        continue
    over = [(a, b) for a, b in zip(rows_jp, rows_zh) if len(b) > len(a)]
    if over:
        bad.append((i, '超长 %r(%d)>%r(%d)' % (over[0][1], len(over[0][1]), over[0][0], len(over[0][0]))))
        continue
    if any(not r.strip() for r in rows_zh):
        bad.append((i, '空行'))
        continue
    fix[str(i)] = '\r\n'.join(rows_zh)

print('可应用 %d / %d' % (len(fix), len(Q)))
for i, why in bad:
    print('  [%d] %s' % (i, why))
    print('    JP:', Q[i - 1].replace('\r\n', ' ⏎ '))
    print('    ZH:', ZH[i - 1].replace('|', ' ⏎ '))

if '--write' in os.sys.argv and not bad and len(ZH) == len(Q):
    out = os.path.join(HERE, 'polish', 'fix_pack_%s.json' % NAME)
    json.dump(fix, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('已写', out)
