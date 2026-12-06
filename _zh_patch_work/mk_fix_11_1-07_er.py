# -*- coding: utf-8 -*-
"""生成 polish/fix_pack_text_11_1-07_er.json 并校验行数/长度。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'text_11_1-07_er'
Q = json.load(open(os.path.join(HERE, 'polish', 'queue_pack_%s.json' % NAME), encoding='utf-8'))

ZH = [
    '【御月英理】',
    '……早上好',
    '【麻生皐月】',
    '早上好——！',
    '【远山 浩】',
    '哦……早',
    '……怎么了？|你们俩从早上就没什么精神啊……',
    '先说结论，御月在那之后马上|就变回平时的御月了。',
    '仿佛完全不记得刚才的自己。|和前几天的『那时』一样。',
    '嘛，变回来就先安心吧。|比起那个……我在意的是灾兽。',
    '当然我立刻找御月会长商量了……',
    '应该实行二十四小时体制，加强警备！',
    '【御月大河】',
    '会长，有什么好犹豫的！？|你看到刚才的灾兽了吧！',
    '多地点同时出现灾兽这种事，|以前根本不可能！',
    '规则已经被打破了……那么|不只夜里，早上和白天都该警惕吧！？',
    '今天副会长她们平安，这固然好，|但本来可能是全灭的状况！',
    '……我知道',
    '那为什么不马上行动？|不像会长的作风啊！？',
    '……是久远院的命令|照原来的体制观察情况……这样',
    '这……太荒谬了，这种命令！|拼命的不是久远院，是学生会吧！？',
    '我知道|我也会试着向上面反映。',
    '抱歉远山，能给我点……时间吗',
    '然后，和副会长她们会合后，|会长做了同样的说明，随即解散。',
    '结果我们今天也迎来同样的早晨。|和往常一样……平静的日常。',
    '只是，天都亮了，不安仍未消散。',
    '御月的事，最终也没能说出口。|因为那时御月的样子实在太异常。',
    '我害怕说出真相……。',
    '环境瞬息万变。|即便如此，我们也只能挣扎。',
    '为了哪怕留下一分|积累至今的日常。',
    '咦？英理同学，那只手……怎么了？',
    '麻生忽然提起这事。|一看，御月右手缠着绷带。',
    '啊，嗯……昨晚呢，|好像不小心受了点伤',
    '昨晚……难道是那个时候？|她护着我，挡下了灾兽的爪子……',
    '这么说，她是为我才受的伤。|这样一想，罪恶感立刻涌上来。',
    '啊，先说好，不是远山前辈的错|拜托了，别从早上就一脸快哭。',
    '我、我一脸快哭？',
    '是啊，像快哭的小孩一样|……真的，没事的',
    '听她这么说，我松了口气。|可是……可恶，像被看透了，真不甘。',
    '不过英理同学……你脸色也不太好|如果不舒服，还是别勉强……',
    '真是的，皐月你太爱操心了……|我说没事就是没事！',
    '抱歉，刚才在想事情，现在没事了！|看，今天也笑着打起精神！',
    '选举也近了，得加油才行，嗯！',
    '御月稍微加快脚步走上坡。|那脚步看起来……很轻快。',
    '嘛，她本人都说没事了。|应该真的没事吧。',
    '不过麻生还是一脸不太释然。',
    '如御月所说，选举只剩一周。|不能在这种地方原地踏步。',
    '我们也走吧',
    '是、是啊',
    '今天的一天开始了。',
    '对，一如既往……|而且今后也不会改变的一天。',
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
