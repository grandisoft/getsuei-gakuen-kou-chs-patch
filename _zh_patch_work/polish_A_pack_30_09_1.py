# -*- coding: utf-8 -*-
"""生成 text_30_09_1 的 A 线校润 fix 文件（196 条，灾兽包围与主框架决战）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_30_09_1'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 灾兽包围与主框架决战：断词跨行、错别字、漏译、误译、代词、专名、标点
    '2': [('……不，等等。' + CRLF + '…不只是眼前，而是放眼望去。',
           '……不，等等。' + CRLF + '……不只是眼前，而是放眼望去。')],
    '10': [('御月、' + CRLF + '朝仓！你们也确实来了啊', '御月、朝仓！' + CRLF + '你们也确实来了啊')],
    '11': [('居然因为动摇到连那种事情都不明白，真是可悲', '居然动摇到连那种事都不明白，真是丢人')],
    '15': [('就算你这么冷静地说那是自然产生的。', '就算你这么冷静地说大概出了误差。')],
    '20': [('不要浪费多余的体力' + CRLF + '你的力量，最后会需要',
            '不要浪费多余的体力' + CRLF + '你的力量，最后会用得上。')],
    '21': [('梅Unframe的障碍已经上升到31%', '主框架的故障率已上升到31%。')],
    '23': [('不过、不过一定要想办法解决', '不过，不过一定要想办法解决')],
    '27': [('听好了，我只说一遍…' + CRLF + '…相信我', '听好了，我只说一遍' + CRLF + '……相信我')],
    '34': [('有着大嘴和锋利的牙齿。', '大嘴、利牙，还有巨大的翅膀。')],
    '41': [('什么啊，那…' + CRLF + '…果然是骗人的吧……', '什么啊，那……' + CRLF + '果然是骗人的吧……')],
    '43': [('那家伙，是用自己的生命来换取保护我们…' + CRLF + '…不，保护这个世界的吗……',
            '那家伙，是用自己的生命来换取保护我们……' + CRLF + '不，是想保护这个世界的吗……。')],
    '50': [('我不知道剩下多少时间……', '不知道……但总之得抓紧才行。')],
    '52': [('哈……哈……哈……！到这里了…' + CRLF + '…在这深处，那些家伙——',
            '哈……哈……哈……！' + CRLF + '到了……这深处，那些家伙——')],
    '54': [('哎呀哎呀，你这性格真是一点也没改，' + CRLF + '像人偶一样的东西，把分弁吧',
            '哎呀哎呀，你还是屡教不改啊，' + CRLF + '人偶就该懂点分寸。')],
    '56': [('也就是说，这里真的，是最后的高峰。', '也就是说，这里真的，是最后的高潮。'),
           ('前面深处，有箱子……！', '这深处有匣子……！')],
    '57': [('那个男人，是里面……', '那个男人，在里面吗？')],
    '59': [('啊，如果有事的话，要不要告诉你呢？', '啊，如果有事的话，要不要我转告呢？')],
    '61': [('啊，' + CRLF + '不过也许你是想为被杀的同伴报…',
            '啊，不过也许你是想为被杀的同伴' + CRLF + '报仇吧？')],
    '63': [('不过现在，我倒是正好需要你啊、光', '不过现在，我倒是正好需要你啊，光')],
    '64': [('奴的眼睛，明显地变了。', '那家伙的眼睛，明显变了。')],
    '65': [('即使你让梅框架的系统瘫痪，', '即使你让主框架的系统瘫痪，')],
    '69': [('――――！？不可能，明明数据应该已' + CRLF + '经删除……不，更重要的是……！？',
            '――――！？荒唐，明明数据应该' + CRLF + '已经删了……不，更重要的是……！？')],
    '70': [('难道你……记得英理的记忆……！？', '难道你……继承了英理的记忆……！？')],
    '72': [('糟糕……怎么可能会有那…', '荒唐……怎会有那种事……')],
    '79': [('不要……不要……不要……', '不要……不要……不要…………')],
    '80': [('为什么……经历那么惨的大家根本不' + CRLF + '可能会有那种想法……',
            '为什么……经历那么惨的大家' + CRLF + '根本不可能有那种想法……')],
    '81': [('不……不是……！' + CRLF + '你只是一个玩偶……！',
            '不对……你不是英理……！' + CRLF + '你只是一个玩偶……！')],
    '86': [('在奴触碰屏幕之前，只有击倒它——', '在那家伙触碰屏幕之前，只有击倒它——')],
    '89': [('糟糕，为什么！！？', '荒唐，为什么！！？')],
    '90': [('可恶，可恶可恶！！果然还是应该消掉它的！', '可恶，可恶可恶！果然还是应该消掉它的！')],
    '91': [('人偶……？我想到的是…' + CRLF + '…难道说，是阿式的事吗？',
            '人偶……？我想到的是……' + CRLF + '难道说，是阿式的事吗？')],
    '97': [('那家伙就是你的' + CRLF + '本性吗？变化真大啊',
            '那就是你的本性吗？' + CRLF + '变化真大啊')],
    '100': [('但是……在我眼里，你却显得如此怜', '但是……在我眼里，你却显得那么可怜。')],
    '105': [('奴隶的指尖，快速地在空间中触碰着。', '那家伙的指尖，快速地在空间中触碰着。')],
    '112': [('但是，那无疑是一种威胁。' + CRLF + '大概能一击将我化为灰烬的威胁，',
             '但是，那无疑是威胁。大概会把我' + CRLF + '一击化为灰烬，转眼间逼近眼前。')],
    '120': [('学、前辈……！！？', '前、前辈……！！？')],
    '123': [('在火焰即将直击的瞬间，' + CRLF + '将所有的火焰全部承受在了自己身上。',
             '火焰直击前，变身成市能濑当家灾兽的我，' + CRLF + '将所有的火焰全部承受在了自己身上。')],
    '127': [('晃眼……？这是什么事！？', '障眼法……？这是什么意思！？')],
    '136': [('——什、什么！？在我行动之前就【0】了……', '——什、什么！？在我行动之前就躲开了……')],
    '138': [('可……！？这，这动作是……！？', '唔……！？这，这动作是……！？')],
    '142': [('那个叫兼城的女人很烦人，到处打听探查。', '那个叫兼城的女人烦人地到处打探。')],
    '143': [('如果被察觉到真实身份并向梅框架报告的话，', '如果被察觉到真实身份并向主框架报告的话，')],
    '144': [('于是，我尝试创造了一个具' + CRLF + '有明显不同参数和特殊能力的角色',
             '于是，我尝试创造了一个' + CRLF + '具有明显不同参数和特殊能力的角色')],
    '145': [('结果怎么样呢，他像很好玩的样子一样扑了' + CRLF + '上去，还特意假扮成学校的学生开始调查',
             '结果呢，他像发现好玩东西一样扑了上去，' + CRLF + '还特意假扮成学园的学生开始调查。')],
    '148': [('嘛，大概就是这样的……造你的理由是…', '嘛，大概就是这样的……造你的理由嘛——')],
    '150': [('对那个夺走我家人的人一边媚怒谄恨，' + CRLF + '一边忍耐，直到现在的地位，整整坚持了15年',
             '对那个夺走我家人的人阿谀奉承，' + CRLF + '才熬到今天这个地位，整整忍耐了15年。')],
    '161': [('就在前方大约二三十厘米的地方，', '就在前方二三十厘米处，被像墙一样的东西挡住了。')],
    '162': [('是说是屏障吗！？', '是屏障吗！？')],
    '164': [('吵死了……你不是作弊吗', '吵死了……你不是作弊吗？')],
    '176': [('哈哈哈……难道你以为你能控制我的力量吗？', '哈哈哈……难道你以为你能复制我的力量吗？')],
    '185': [('啊啊啊啊啊啊！！不行…' + CRLF + '…能力，不能使用！？',
             '啊啊啊啊啊啊！！' + CRLF + '不行……能力，不能使用！？')],
    '188': [('——前辈啊啊啊！！', '——远山前辈啊啊啊！！')],
    '190': [('被选为被験体的你的力量是……', '被选为实验体的你的力量……')],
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
