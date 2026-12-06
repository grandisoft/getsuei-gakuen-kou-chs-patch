# -*- coding: utf-8 -*-
"""生成 polish/fix_pack_text_10_7-03.json 并校验行数/长度。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'text_10_7-03'
Q = json.load(open(os.path.join(HERE, 'polish', 'queue_pack_%s.json' % NAME), encoding='utf-8'))

ZH = [
    '【远山 浩】',
    '打扰了。',
    '我打开学生会室的门。|屋里很安静。',
    '看来还没人来——',
    '——哇！？',
    '突然从正侧边，御月悄悄地冒了出来。|话说你刚才躲在哪啊！',
    '既然在就至少打个招呼！|我以为心脏都要停了！',
    '【御月英理】',
    '诶？啊，嗯……对不起。',
    '这么说着，御月又转来转去，|望着书架找书。',
    '看来我的话她根本没听进去。|这已经不是『有点不对劲』的程度了。',
    '第一次见到御月变成这样。|这果然也和那场选举有关吗？',
    '但是……|我知道她忙，也看得出她累。',
    '即便如此，御月还是打算战斗。|那我就该支持她。',
    '御月，加油啊。',
    '我的话似乎已经完全听不见了，|御月正专心地看着书。',
    '话说，她在看什么书……？',
    '【双邑 刚】',
    '噗！',
    '学生会室的门开了，双邑和委员长，|还有麻生走了进来。',
    '刚才双邑那句大概是『打扰了』。最近，|我居然能靠语感猜出来了，我真厉害。',
    '【执行 律】',
    '嗯，你们俩真早啊。|御月在学习吗？真让人佩服。',
    '御月似乎连委员长她们进来都没察觉，|一直读着某本书。',
    '唔嗯？看来相当专注啊……|这也让人佩服。',
    '【麻生皐月】',
    '专心确实是好事……|但我感觉她有些焦躁，是错觉吗。',
    '但愿不要因为太投入而搞砸。',
    '结果这天灾兽也没有出现。|晚上，我们相当早就解散了。',
]

assert len(ZH) == len(Q), (len(ZH), len(Q))
fix = {}
bad = []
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

if '--write' in os.sys.argv and not bad:
    out = os.path.join(HERE, 'polish', 'fix_pack_%s.json' % NAME)
    json.dump(fix, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('已写', out)
