# -*- coding: utf-8 -*-
"""生成 text_40_02_2 的 A 线校润 fix 文件（150 条，派对夜的诅咒录像与腹痛疑云）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_40_02_2'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 派对夜的诅咒录像与腹痛疑云：断词跨行、错别字、漏译、误译、代词、专名、标点、全角数字
    '7': [('满满倒入的汽水进行盛大的干杯。', '倒满汽水，热烈干杯。')],
    '8': [('前辈的兴奋度', '执行老师的兴奋度')],
    '10': [('执行前辈兴高采烈地放起了CD', '执行老师兴高采烈地放起了CD')],
    '11': [('顺便问一下，你们……那身衣服是怎么回…', '顺便问下，你们……那身衣服怎么回事？')],
    '16': [('为什么执行前辈会露出那样的表情呢', '为什么执行老师会露出那样的表情呢')],
    '17': [('兼城前辈也用疑惑的目光看着我和皐月。……' + CRLF + '真的，有那么奇怪吗？',
            '兼城前辈也用疑惑的目光看着我和皐月。' + CRLF + '……有那么奇怪吗？')],
    '21': [('好歌呢，执行前辈', '好歌呢，执行老师')],
    '24': [('前辈真的很爱这部作品。' + CRLF + '摆在这里的所有东西，都是宝物吧。',
            '执行老师真爱这部作品。' + CRLF + '摆在这里的所有东西，都是宝物吧。')],
    '26': [('如果你愿意的话，我也可以借给你哦？' + CRLF + '先了解一下人物，会更能享受角色歌曲。',
            '要借的话我可以借你哦？不过先看正篇' + CRLF + '掌握人物后再看角色歌才更有意思。')],
    '27': [('我会先从第一话开始…', '我会先从第一话开始！')],
    '28': [('嗯！……作为心灵与身体的营养，' + CRLF + '『影见』会成为你们人生的道标吧',
            '嗯！……『暗之蜃景』正是身心所需的营养，' + CRLF + '『暗之蜃景』会成为你们人生的道标吧')],
    '31': [('前辈探身向前，问道。', '执行老师探身向前，问道。')],
    '33': [('因为害怕所以赞…', '因为害怕，赞成！')],
    '35': [('就算是我，也不想看的诅咒DVD，' + CRLF + '如果可能的话……',
            '就算是我，诅咒DVD什么的，' + CRLF + '也尽量不想看……')],
    '36': [('不过执行前辈', '不过执行老师')],
    '39': [('前辈拿出来的是像业用那样' + CRLF + '装在白色包装里的光盘。',
            '执行老师拿出来的是装在白色包装里的' + CRLF + '像业务用那样的光盘。')],
    '40': [('『13』', '『13』')],
    '41': [('前辈，刚才说的', '执行老师，刚才说的')],
    '42': [('这一十三话啊', '这第十三话啊')],
    '43': [('即使是地面波，更不用说DVD，' + CRLF + '第一季度也只包含到第十二话的结束，',
            '不要说电视播出，连零售DVD里，' + CRLF + '第一季也只到虎头蛇尾的第十二话。')],
    '45': [('过去真的有过自杀学生为题材的那一集吗', '过去真有学生自杀为题材的那一集。')],
    '46': [('参与这一集的工作人员，' + CRLF + '由于原因不明…',
            '参与这一集的工作人员，因原因不明的' + CRLF + '疾病或事故……')],
    '48': [('嘿，小律……' + CRLF + '果然还是别做了？', '嘿，小律' + CRLF + '……果然还是别做了？')],
    '49': [('脸色非常苍白的兼城前辈（以及，' + CRLF + '执行前辈继续说道。',
            '脸色铁青的兼城前辈（大概还有我）在旁，' + CRLF + '执行老师继续说道。')],
    '50': [('之后不幸仍缠着相关人', '之后不幸仍缠着相关人员')],
    '51': [('虽然长期以来只是粉丝之间传说真假，', '虽然长期只在粉丝间流传着真假，')],
    '52': [('前辈以恭敬的手势', '执行老师以恭敬的手势')],
    '53': [('上面用红字写着<DQ>禁止复制<DQ>。', '上面用红字写着<DQ>严禁复制<DQ>。')],
    '55': [('早上起来，『影见』爱好者的伙伴' + CRLF + '把信投进了信箱……我也很惊讶',
            '早上起来，『暗之蜃景』的爱好者朋友' + CRLF + '寄到了我的信箱……我也很惊讶')],
    '57': [('那个，我觉得比起诅咒，' + CRLF + '这东西普通得就很难吃……',
            '那个，比起诅咒更觉得不妙……' + CRLF + '是不是该还给制作公司啊？')],
    '60': [('但是如果你爱『暗之蜃景』…', '但爱『暗之蜃景』的话还是别看……')],
    '62': [('执行前辈开始陷入烦恼', '执行老师开始陷入烦恼')],
    '64': [('可以说是懊悩了', '可以说是懊恼了')],
    '67': [('执行前辈发出了奇怪的叫声。', '执行老师发出了怪叫。关键的十二点逼近了。')],
    '68': [('前辈，快点！', '执行老师，快点！')],
    '74': [('剩下两、一秒……嗖！', '还有两秒、一秒……好！')],
    '77': [('呵呵呵，正好呢……' + CRLF + '好了，关键场景马上就到了哦',
            '呵呵呵，正好呢' + CRLF + '……好了，关键场景马上就到了哦')],
    '78': [('在开始后 04:02:07 发生' + CRLF + '仔细看着我……',
            '在开始后 04:02:07 发生' + CRLF + '好好盯着看……')],
    '87': [('前辈的脸一下子变得苍白。' + CRLF + '与此同时，我也对一种违和感……感到了……触及。',
            '执行老师的脸一下子发青。' + CRLF + '同时我也逐步察觉到了某种违和感……')],
    '90': [('乍一看，画面上没有任何异常。但……' + CRLF + '大家的声音都有些尖锐。',
            '乍一看，画面上没有任何异常。但是' + CRLF + '……大家的声音都有些发尖。')],
    '94': [('本以为在暗淡的屏幕上只是自己的倒影……' + CRLF + '但是，即使移动身体，影像也丝毫不动。',
            '本以为只是自己映在暗淡屏幕上的倒影' + CRLF + '……即使动身体，影像也丝毫不动。')],
    '95': [('非但如此。他瞪大眼睛狠狠地盯着我看…' + CRLF + '…嘴角不自然地扭曲，开始笑了。',
            '非但如此。猛地睁大眼睛瞪着我们' + CRLF + '……嘴角不自然地扭曲，开始笑了。')],
    '96': [('咧……地。', '咧嘴笑……')],
    '103': [('Kyaa！', '呀啊！？')],
    '108': [('执行前辈用遥控器关掉电视的电源。', '执行老师用遥控器关掉电视的电源。')],
    '112': [('前辈！光盘！', '执行老师！光盘！')],
    '113': [('执行前辈已经拿着遥控器了', '执行老师已经拿着遥控器了')],
    '115': [('前辈立刻执行了取出DVD的动作。', '执行老师立刻取出了DVD。')],
    '118': [('魔气的迹象似乎减弱了。我叹了口气，', '魔气似乎减弱了。我叹口气，解除了架势。')],
    '119': [('一瞬感到某种恶意。从黑' + CRLF + '暗中窥视的邪恶目光。',
             '一瞬间感到的某种恶意。' + CRLF + '暗中窥视的邪恶视线。')],
    '120': [('这可能是这个世界上不应' + CRLF + '存在的东西。',
             '这可能是这世上不该存在的' + CRLF + '东西吧。')],
    '121': [('前辈……', '执行老师……')],
    '122': [('嗯，御月也终于理解了『Shadowmi' + CRLF + 'ra』的魅力……那就带回去吧',
             '嗯，御月也终于理解『暗之蜃景』的' + CRLF + '魅力了吗……那就带回去吧')],
    '126': [('英理小姐，请等等！！', '英理，请等等！！')],
    '128': [('不，没关系……你回去吧', '不，没关系……泉你也回去吧')],
    '131': [('视野变得一片白色，肚子深处疼得几乎要失' + CRLF + '去意识。',
             '视野变得一片发白，肚子深处疼得' + CRLF + '几乎要失去意识。')],
    '132': [('从今天早上开始，剧烈的腹痛一波又一波地袭' + CRLF + '来。明明什么不好的东西都没吃……',
             '从今天早上开始，剧烈的腹痛一波波袭来。' + CRLF + '明明什么不好的东西都没吃……')],
    '134': [('当我汗水流进眼睛清醒过来时，邻座的皐月', '当我冷汗流进眼睛清醒过来时，旁边的皐月')],
    '135': [('笔记……会被照到的……', '笔记……会印上去的……')],
    '136': [('啊……铅笔的字印在脸上了。得起床了……', '啊……自动铅笔的字印在脸上了。得起来了……')],
    '138': [('出了一身汗……脸色也…', '汗好多……脸色也……')],
    '139': [('那个说着话的皐月也陷入了麻烦。' + CRLF + '脸颊上还有自动铅笔的镜像字迹。',
             '说着这话的皐月也够呛。凌乱的刘海和' + CRLF + '歪斜的眼镜，脸颊上是自动铅笔的镜像字。')],
    '143': [('皐月拼命地' + CRLF + '挥舞着头，嗡嗡嗡嗡响。', '皐月' + CRLF + '嗡嗡嗡嗡地拼命摇头。')],
    '144': [('非科学的，这种绝对不对劲', '太不科学了，这绝对不对劲')],
    '149': [('皐月，你没事吧？' + CRLF + '我在想今天早点…', '皐月，你没事吧？我想今天早退，' + CRLF + '不过……')],
    '150': [('陪伴左右……', '我陪你去……')],
}


miss = []
for k, pairs in REPLACE.items():
    for old, new in pairs:
        if new in fix[k]:
            continue
        if old not in fix[k]:
            miss.append((k, old))
        else:
            fix[k] = fix[k].replace(old, new, 1)
print('跳过（new 已存在）: 0 条应为常态')
if miss:
    print('替换未命中:', miss)
    raise SystemExit(1)


def space_anchors(jp):
    anchors = []
    i = 0
    n = len(jp)
    while i < n:
        if jp[i] == '\u3000':
            k = i + 1
            while k < n and jp[k] == '\u3000':
                k += 1
            if k >= n:
                break
            j = i - 1
            while j >= 0 and jp[j] == '\u3000':
                j -= 1
            if j >= 0:
                anchors.append(jp[j])
            i = k
        else:
            i += 1
    return anchors


def insert_spaces(zh, anchors, limit):
    out = zh
    pos = 0
    done = 0
    for a in anchors:
        k = out.find(a, pos)
        if k < 0:
            continue
        if k + 1 < len(out) and out[k + 1] == '\u3000':
            pos = k + 1
            continue
        if len(out) + 1 > limit:
            pos = k + 1
            continue
        out = out[:k + 1] + '\u3000' + out[k + 1:]
        pos = k + 2
        done += 1
    return out, done


report = []
SPACE_SKIP = set()
for k, zh in list(fix.items()):
    if k in SPACE_SKIP:
        continue
    jp = queue[int(k) - 1]
    a = re.split(r'\r?\n', jp)
    b = re.split(r'\r?\n', zh)
    if len(a) != len(b):
        continue
    if sum(x.count('\u3000') for x in a) <= sum(y.count('\u3000') for y in b):
        continue
    newb = []
    hit = 0
    for x, y in zip(a, b):
        if x.count('\u3000') > y.count('\u3000'):
            anchors = space_anchors(x)
            ny, d = insert_spaces(y, anchors, len(x))
            hit += d
            newb.append(ny)
        else:
            newb.append(y)
    if hit:
        newb = [y.rstrip('\u3000') for y in newb]
        newzh = '\r\n'.join(newb)
        fix[k] = newzh
        report.append((k, zh, newzh))

SKIP = set()
changes = 0
for k, zh in list(fix.items()):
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
            if len(y) + 1 <= len(x):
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

print('=== 空格改动明细 ===')
for k, old, new in report:
    print('[%s]' % k)
    print('  OLD:', repr(old))
    print('  NEW:', repr(new))

json.dump(fix, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('已生成 fix_%s.json %d 条，替换 %d 条，空格改动 %d 条，句号改动 %d 条'
      % (NAME, len(fix), len(REPLACE), len(report), changes))
