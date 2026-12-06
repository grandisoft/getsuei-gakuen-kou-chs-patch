# -*- coding: utf-8 -*-
"""生成 text_40_02_1 的 A 线校润 fix 文件（161 条，中二动画与怪谈之夜）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_40_02_1'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 中二动画与怪谈之夜：断词跨行、错别字、漏译、误译、代词、专名、标点、全角数字
    '2': [('皆要吃惊…', '大家要吃惊了！')],
    '6': [('屋顶或者餐厅之类的地方…', '屋顶或餐厅之类的地方……')],
    '8': [('——被前辈在深夜发来的邮件叫来，', '——被执行前辈在深夜发来的邮件叫来，')],
    '10': [('这是怎么回' + CRLF + '事啊，连会长大人也不在呢',
            '这是怎么回事' + CRLF + '啊，连会长大人也不在呢')],
    '11': [('但是两个人一听就跑掉了。', '两人一听就跑掉了。')],
    '21': [('——『暗之蜃景』居然存在传说中的…', '——『暗之蜃景』居然存在传说中的一集！！')],
    '22': [('诶？沙多米拉？……那、那是什么？', '诶？暗之蜃景？……那、那是什么？')],
    '25': [('因为，本来就理所当然应该知道嘛…', '因为，本来就理所当然该知道嘛……')],
    '28': [('我被前辈的猛烈头槌打在了侧腹，', '我被执行前辈的猛烈头槌打在了侧腹，')],
    '29': [('你还是人吗！', '你这家伙还是人吗！')],
    '31': [('重要的事情，大多数都是可以从这里学到的…', '重要的事情，大多都能从这里学到哦？')],
    '41': [('『<DQ>暗之蜃景<DQ>暗之蜃景』总是正确的',
            '『<DQ>暗之蜃景<DQ>暗影蜃景』总是正确的')],
    '47': [('否定『暗之蜃景…' + CRLF + '…那就是否定我的……！杀——',
            '否定『暗之蜃景』的人……' + CRLF + '那就是否定我的人……！杀——')],
    '49': [('只能是『影见』那种崇高作品观的', '只能是『暗之蜃景』那种崇高作品观的')],
    '51': [('（好、救下我了……' + CRLF + '前辈，谢谢你……）',
            '（呼、得救了……' + CRLF + '兼城前辈，谢谢你……）')],
    '55': [('前辈把一条腿搭在椅子上，勉强', '执行前辈把一条腿搭在椅子上，勉强')],
    '62': [('……这是，『暗之蜃景』的某一集通过截图…' + CRLF + '…打印出来的照片',
            '……这是，圣典『暗之蜃景』某一集的画面截图……' + CRLF + '打印出来的照片。')],
    '63': [('好像拍到了像古老衣柜门一样的东西……？',
            '好像拍到了像古老衣柜门一样的东西……透光？')],
    '68': [('奇异的画面映了进来！…' + CRLF + '…这个，要播放传说中的『第十三话』吗！',
            '奇异的画面映了进来！' + CRLF + '……这个，要播放传说中的『第十三话』吗！')],
    '72': [('计划成功了，当我在房间里准备好汽水和Pock' + CRLF + 'y，正在看这张DVD的时候，',
            '计划成功了，我在房间里准备好汽水和波奇' + CRLF + '看这张DVD的时候，')],
    '74': [('之后！从厕回来时，', '之后！从厕所回来时，')],
    '76': [('前辈有时会展示一些奇怪的坚持。', '执行前辈有时会展示一些奇怪的坚持。')],
    '79': [('像在看什么令人微笑的东西一样的眼…', '像在看令人微笑的东西一样的眼神？')],
    '80': [('不、没什么……' + CRLF + '！真厉害呢',
            '不、没什么……！' + CRLF + '真厉害呢')],
    '83': [('——前辈真可爱啊。', '——执行前辈真可爱啊。')],
    '95': [('所谓的『灵界』是另一个次元……', '所谓『灵界』的异次元……冥府之门将开启！')],
    '98': [('但我不擅长鬼魂或者诅咒之类的话题。',
            '但我不擅长鬼魂诅咒之类的话题。和灾兽威胁不同。')],
    '101': [('对自信满满地说话的前辈，', '对自信满满地说话的前辈，我掩饰不住困惑。')],
    '102': [('……竟然有灵魂、异次元和魔界吗？（悄悄地）',
             '……灵魂、异次元和魔界明明都存在？（小声）')],
    '104': [('太甜了！……真的太甜了，律前辈……！', '太天真了！……你太天真了，律前辈……！')],
    '107': [('前辈所说的地狱啊灵魂啊之类的，全都是，',
             '前辈所说的冥府啊灵魂啊之类的，全都是，')],
    '108': [('这是有信心的人自以为是，还是完全的谎言！',
             '这是信仰虔诚的人的执念，还是完全的谎言！')],
    '111': [('承受压力的大脑判断神经会无意识地打' + CRLF + '开过去记忆的抽屉，',
             '承受压力的大脑判断神经会无意识地' + CRLF + '打开过去记忆的抽屉，')],
    '113': [('1973年的美国……', '1973年的美国……')],
    '115': [('因为是『Shadow Mera』嘛！', '因为是『暗之蜃景』嘛！')],
    '121': [('大家一起验证『影见』吧', '大家一起验证『暗之蜃景』吧')],
    '126': [('前辈，我不愿意。', '执行前辈，不要。')],
    '132': [('前辈的语气，逐渐从命令变成了', '执行前辈的语气，逐渐从命令变成了')],
    '136': [('也就是说吗？这不正是上天赐予我们为了潜入' + CRLF + '『Shadowmira』的世界的机会吗！',
             '也就是说吗？这不正是上天赐予我们潜入' + CRLF + '『暗之蜃景』世界的机会吗！')],
    '139': [('一位普通的女高中生都能被这部动画迷得' + CRLF + '如此入迷，这到底是一部怎样的超大作呢。',
             '一位普通的女高中生都对它如此着迷，' + CRLF + '这动画究竟是怎样的超大作呢。')],
    '142': [('这种不可思议的现象确实在发…', '这不可思议的现象确实在发生！')],
    '145': [('即便如此，我还是认为这是公私不分，前辈。',
             '即便如此，我认为这是公私不分，执行前辈。')],
    '147': [('如果真的进入了二维这种异次元…', '要是真进入了二维这种异次元……')],
    '150': [('双臂交叉，得意洋洋地喷着鼻息的前辈。',
             '双臂交叉，得意洋洋地喷着鼻息的执行前辈。')],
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
