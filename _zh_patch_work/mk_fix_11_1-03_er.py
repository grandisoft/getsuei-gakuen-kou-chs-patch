# -*- coding: utf-8 -*-
"""生成 polish/fix_pack_text_11_1-03_er.json 并校验行数/长度。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'text_11_1-03_er'
Q = json.load(open(os.path.join(HERE, 'polish', 'queue_pack_%s.json' % NAME), encoding='utf-8'))

ZH = [
    '【远山 浩】',
    '哈、哈、哈、哈……！！',
    '暗夜里回响着我的喘息，和踏沙的脚步声。|还有拍岸的浪声。',
    '不，不止这些。',
    '震动空气的灾兽咆哮|打在我背上。',
    '直直锁定我追来的野兽。|而且至少五只。',
    '不是我一个人能对付的数量。',
    '哈、哈，可恶……御月在哪！？',
    '可恶，完全大意了……|没想到会一口气冒出来……！',
    '被迫组队的我和御月在樱之原巡视，|然后……灾兽突然冒出来了。',
    '不，当然并非没有预料到。|只是心里某处有些松懈吧。',
    '因为最近它们完全没露面，|我心里某处就想着今天也安全吧。',
    '结果我和御月被分开，|这边只能像这样拼命逃。',
    '总之，得想办法和御月会合……|哈、哈……麻生，听得见吗！？',
    '【麻生皐月】',
    '浩前辈！情况怎么样！？',
    '不能说……状况很好……！|支援……大概多久……能到……！？',
    '边跑边觉得肺都要炸出来，|勉强挤出声音。',
    '姐姐和律前辈那组，大概|还有五分钟就到樱之原！',
    '明……白……！！',
    '五分钟啊……已是被逼入绝境。|不可能撑那么久。',
    '那我就没余力等支援了。|果然只能想办法和御月会合。',
    '————！？',
    '咆哮伴着寒意窜上背脊。|是分开前从御月那儿复制来的能力。',
    '急转身，抢到正后方灾兽的|意料之外。这样逃不掉，但是……！',
    '哪怕几秒，也能拖住时间……！|趁这空隙冲进樱之原……！',
    '像在树缝间穿行一样全速奔跑。',
    '而那些树木的远方。|一个小人影逐渐变大——',
    '哈、哈、哈……看见……了……！|——御月啊啊啊！！',
    '【御月英理】',
    '——真是的，太慢了',
    '架起护手的御月正视前方，|与我擦身而过时，对灾兽——',
    '————诶？',
    '我凭直觉慌忙蹲下。|紧接着，掠过我的头顶——',
    '我起身时，逼近身后的灾兽们已经|全部倒在地上，一动不动。',
    '刚才好险！|我要没躲开就砸到头了！？',
    '反正都要死，早点死了不就好了。',
    '…………诶？|这家伙刚说什么……？',
    '御月脚下，灾兽们的肉片|化作黑雾。',
    '黑雾盘旋，御月立在中央。',
    '可那身影，是我的错觉吗……|总觉得有些诡异。',
    '御月……？|没事吧……？',
    '我不由出声叫她。',
    '诶？倒是你，没事吗？|看起来好像没受伤……',
    '回答的御月表情极平常。|刚才的是我多心了吗……？',
    '…………|是啊，一定是错觉。',
    '【麻生 明】',
    '你们两个都没事！？',
    '【执行 律】',
    '灾兽们……什么啊，已经打完了吗',
    '过了一会儿，副会长和委员长到。|两人都没看到我刚才看到的御月。',
    '我也觉得大概只是多心。|所以决定什么都不说。',
    '对我来说，我知道的御月就是一切……',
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
