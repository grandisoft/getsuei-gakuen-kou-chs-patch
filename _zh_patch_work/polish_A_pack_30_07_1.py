# -*- coding: utf-8 -*-
"""生成 text_30_07_1 的 A 线校润 fix 文件（198 条，程序世界的真相与匣之改造）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_30_07_1'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 程序世界的真相与匣之改造：断词跨行、错别字、漏译、误译、代词、专名、标点、全角数字
    '3': [('这、这是怎么回事！' + CRLF + '？到底发生了什么！？',
           '这、这是怎么回事！？' + CRLF + '到底发生了什么！？')],
    '27': [('总之，他们并不是死了……', '再说，他们并不是死了……')],
    '33': [('我只是粗暴地，用阿式的方式把话语冲了过去……',
            '我只是粗暴地，把话语砸向了阿式……')],
    '34': [('也说不出口因为我和她的话语都被系统审查了',
            '也说不出口，因为我和她的话语都被系统审查了')],
    '46': [('兼城先生的本体，至今仍在『外面』沉睡。',
            '兼城同学的本体，至今仍在『外面』沉睡。')],
    '49': [('消失……？消失是、什么意思……？', '消失……？什么叫消失……？')],
    '50': [('梅恩弗雷姆刚刚决定冻结第18' + CRLF + '7实验城市的服务器，并废弃实验设施',
            '梅恩弗雷姆刚刚决定冻结' + CRLF + '第１８７实验城市的服务器，并废弃实验设施')],
    '51': [('大约在现在起5小时57分钟后', '大约在现在起５小时５７分钟后')],
    '52': [('即便是那种事，也不能随便就决定…', '即便是那种事，也不能随便决定……')],
    '54': [('我为了看清那个，来到了这个 town。', '我为了看清那个，来到了这个城镇。')],
    '68': [('不过……！', '但、但是……！')],
    '78': [('如果这么说的话，能传达出那种微妙的感觉…',
            '如果这么说的话，能传达出那种微妙的感觉？')],
    '91': [('这里是2113年的日本' + CRLF + '这是15年前，外部世界的影像',
            '这里是２１１３年的日本' + CRLF + '这是１５年前，外部世界的影像')],
    '93': [('由于大约三十年前发生的世界大战的影' + CRLF + '响，地球上曾经繁荣的任何城市都变成了相同的样子',
            '由于大约三十年前发生的世界大战的' + CRLF + '影响，地球上曾繁荣的任何城市都变成了相同的样子')],
    '96': [('事情的开始是在2078年，在某个' + CRLF + '国家的小镇上流行的一种奇怪的病是导火索。',
            '事情始于２０７８年，在某个国家的' + CRLF + '小镇上流行的一种奇怪的病是导火索。')],
    '98': [('消除人的自我，' + CRLF + '然后变得凶暴——那简…',
            '消除人的自我，变得凶暴——' + CRLF + '那简直就像……。')],
    '104': [('遗憾的是，针对' + CRLF + '这种疾病的疫苗到2128年现在仍未被发现',
             '遗憾的是，针对这种疾病的' + CRLF + '疫苗到２１２８年现在仍未被发现')],
    '106': [('不，研究仍在数百个实' + CRLF + '验设施中继续进行',
             '不，数百个实验设施中的' + CRLF + '研究仍在继续进行')],
    '112': [('的地方，第187实验都市……', '的地方，第１８７实验都市……')],
    '114': [('而制作的』是真的吗，是假的吗', '而制作的』是假的吗')],
    '116': [('与其在痛苦的现实中生活，' + CRLF + '…这样想并选择永住的人络绎不绝',
             '与其在痛苦现实中生活，不如在虚拟世界' + CRLF + '幸福地生活……这样想并选择永住的人络绎不绝')],
    '118': [('被称为『匣』，每个匣中都在进行各自的实验',
             '称为『匣子』，每个匣子中都在进行各自的实验')],
    '119': [('匣……等一下，那么说她睡在月英学园里，', '匣子……等一下，那么说她睡在月英学园里，')],
    '120': [('正是她……就是盒子本身', '正是她……就是匣子本身')],
    '122': [('准确地说，她是这个桃生町这个盒子的中枢',
             '准确地说，她是这个桃生町这个匣子的中枢')],
    '124': [('操纵灾兽让他与学生会战斗这件事本身就是实验，',
             '操纵灾兽让它与学生会战斗这件事本身就是实验？')],
    '127': [('这里，是幼儿园之类的地方…', '这里，是幼儿园之类的地方？')],
    '132': [('嗯……啊，那、那个……', '嗯……啊，那、那个！？')],
    '134': [('这里曾经有13个孩子', '这里曾经有１３个孩子')],
    '145': [('对了，就像学院地下的『匣子』一样。', '对了，就像学园地下的『匣子』一样。')],
    '152': [('这里，是为了将那些孩子的大脑与梅框架直接连接，' + CRLF + '创造名为『匣』的虚拟空间的设施……',
             '这里是将那些孩子的大脑与梅恩弗雷姆直接连接的' + CRLF + '创造名为『匣子』的虚拟空间的设施……')],
    '155': [('第187实验都市，是从那些孩子们的', '第１８７实验都市，是从那些孩子们的')],
    '156': [('也就是说，箱子是……由人类的大脑制成的', '也就是说，匣子是……由人类的大脑制成的')],
    '157': [('————唔！！？', '————！？')],
    '158': [('开玩笑吧……那样的事，难道可以被允许吗…' + CRLF + '…那他们的人生怎么办啊！？',
             '开玩笑吧……那样的事，难道可以被允许吗……' + CRLF + '那他们的人生怎么办啊！？')],
    '161': [('…在那里的是……', '在那里的是……')],
    '168': [('这……这是人类会做的事吗……' + CRLF + '。太过分了……太残酷了……',
             '这……这是人类会做的事吗……。' + CRLF + '太过分了……太残酷了……')],
    '169': [('这些孩子只是其中一个箱子…' + CRLF + '…还有大约400个类似的设施',
             '这些孩子只是其中一个匣子……' + CRLF + '还有大约４００个类似的设施')],
    '170': [('在所有那些盒子里，', '在所有那些匣子里，')],
    '171': [('与被称为具现化病毒的灾兽的' + CRLF + '存在继续战斗的实验，将会持续到抗体完成为止',
             '与被称为具现化病毒的灾兽的存在' + CRLF + '继续战斗的实验，将会持续到抗体完成为止')],
    '172': [('每当他们在灾兽中失败时，' + CRLF + '就会重新构造世界并反复进行实验……',
             '每当他们败给灾兽时，' + CRLF + '就会重构世界反复实验……那是看不到尽头的地狱')],
    '176': [('从这里开始就只能是推测的范围了…', '从这里开始就只能是推测的范围……')],
    '179': [('那是……因为你曾经和她们一' + CRLF + '起在那所孤儿院生活过吧',
             '那是……因为你曾经和她们' + CRLF + '一起在那所孤儿院生活过吧')],
    '184': [('在孤儿院生活的，是那个人……！？', '在孤儿院生活的，是那个管家……！？')],
    '186': [('孤儿院的记录里确实写着13个人', '孤儿院的记录里确实写着１３个人')],
    '187': [('13人……确实，眼前的胶囊是12个。', '１３人……确实，眼前的胶囊是１２个。')],
    '189': [('所谓的茜，是学院长……吧？', '所谓的茜，是学园长……吧？')],
    '192': [('但难道不只是单纯的复仇…', '但难道不只是单纯的复仇？')],
    '194': [('作为大师的他不可能不知道这件事。' + CRLF + '总觉得他的行为……好像有什么暗面。',
             '作为主人的他不可能不知道这件事。' + CRLF + '总觉得他的行为……好像有什么隐情。')],
    '195': [('而且，还制作了御月大河先生的复印件——', '而且，还制作了御月大河先生的复制体——')],
    '198': [('为了……毁掉匣。', '为了……毁掉匣子。')],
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
