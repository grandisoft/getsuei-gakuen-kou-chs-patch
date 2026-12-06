# -*- coding: utf-8 -*-
"""生成 text_30_10 的 A 线校润 fix 文件（150 条，匣子崩溃与英理的真相）。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_pack_text_30_10'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

queue = json.load(open(QF, encoding='utf-8'))
state = json.load(open(SF, encoding='utf-8'))
fix = {str(i + 1): state[jp] for i, jp in enumerate(queue)}

CRLF = chr(13) + chr(10)

REPLACE = {
    # 匣子崩溃与英理的真相：断词跨行、错别字、漏译、误译、代词、专名、标点、全角数字
    '2': [('哈……哈……呜、唔…' + CRLF + '…我，还活着吗……？',
           '哈……哈……呜、咕……' + CRLF + '我，还活着吗……？')],
    '4': [('该死，这到底是怎么回事，这种头痛……' + CRLF + '！而且，手脚也很沉……我的身体到底怎么了！？',
           '该死，这到底是怎么回事，这种头痛……！' + CRLF + '而且，手脚也很沉……我的身体到底怎么了！？')],
    '7': [('呜、唔……讨、讨厌……', '呜、唔……该、死……')],
    '8': [('嗯，因为能力过剩而滥用，已经相当不堪了呢' + CRLF + '身体的崩溃似乎已经开始了吧？',
           '嗯，滥用超出承受力的能力，已经相当受损了' + CRLF + '肉体似乎已经开始崩溃了吧？')],
    '9': [('肉体的，崩坏……！？', '肉体，崩坏……！？')],
    '11': [('这是……怎么一回事……！', '这是……怎么回事……！？')],
    '12': [('本来，你这连受试者都算不上的人的' + CRLF + '容量，与其他能力者相比极端地贫乏',
            '本来，连受试者都不是的你的容量' + CRLF + '与其他能力者相比极端贫乏')],
    '13': [('在那里，' + CRLF + '试着强行塞入远远超过容量的高密度数据',
            '在那里，试着硬塞进远超容量的' + CRLF + '高密度数据，看看会怎样')],
    '19': [('那么就在那世界向人偶道歉吧……', '那么就在那世界向玩偶道歉吧……')],
    '22': [('——！！？这是……什么！' + CRLF + '这个声音是……校长吗！？',
            '——！！？这是……什么！？' + CRLF + '这声音是……学园长吗！？')],
    '26': [('学园长的身体上，插着紫色的' + CRLF + '细长物体。',
            '学园长的身体上，插着一根紫色' + CRLF + '细长的物体。')],
    '27': [('虽然不太明白校长竟然和御月一模一样，但、' + CRLF + '这是怎么回事……！？',
            '虽然不太明白学园长为何和御月一模一样' + CRLF + '但、这到底怎么回事……！？')],
    '29': [('会长的假货混蛋……也就是说是同伙反目吗！' + CRLF + '？不，情况有点不对。',
            '伪会长混蛋……也就是说是同伙反目吗！？' + CRLF + '不，情况有点不对。')],
    '30': [('假的身体正在被像紫色史莱姆一' + CRLF + '样的液体吞没。',
            '伪会长的身体被紫色史莱姆般的' + CRLF + '液体吞没了。')],
    '33': [('连这个号称匣之大师的家伙都不明白吗？', '连这个号称匣子大师的家伙都不明白吗？')],
    '34': [('不过有一件事是可以确定的…' + CRLF + '…那家伙似乎并不是我们的同伴。',
            '不过有一件事是可以确定的……' + CRLF + '那家伙似乎并不是我们的同伴。')],
    '38': [('把学校长吸进体内了！？', '把学园长吸进体内了！？')],
    '43': [('全身的毛孔都竖了' + CRLF + '起来。那到底是什么惊人的怪物……',
            '全身毛孔都竖起来了。' + CRLF + '那到底是什么惊人的怪物……。')],
    '46': [('……诶？' + CRLF + '刚才的声音……',
            '……诶？' + CRLF + '刚才那声音是谁？')],
    '47': [('不是那个冒牌货。', '不是那个伪会长。')],
    '49': [('——前辈！', '——远山前辈！')],
    '50': [('啊！太好了，你安然无恙啊！', '御月！太好了，你安然无恙啊！')],
    '55': [('——诶！？英理也就是说，是御月的……！？' + CRLF + '是在那个研究所里被催眠的12个孩子之一吗！',
            '——诶！？英理，也就是说，是御月的……！？' + CRLF + '是在那个研究所里被催眠的１２个孩子中的１人吗！')],
    '58': [('那么，会长的假冒者就是被那个英理的', '那么，伪会长就是被那个英理的')],
    '62': [('有什么东西，' + CRLF + '——糟了！！', '有什么要来了！？' + CRLF + '——糟了！！')],
    '64': [('从巨大生物的全身，不知道是不是它的体液…' + CRLF + '…紫色的液体高速喷出，掠过头顶。',
            '从巨大生物的全身，不知是不是它的体液……' + CRLF + '紫色的液体高速喷出，掠过头顶。')],
    '65': [('被无数次射出的那液体，' + CRLF + '飞向站在身后的管家那里——',
            '那液体被接连射出，掠过我和御月' + CRLF + '的头顶，飞向身后的管家那里——')],
    '68': [('糟糕……' + CRLF + '行使匣子全部权限的主人保护……',
            '糟糕……行使匣子全部权限的' + CRLF + '主人保护……！？')],
    '69': [('——————什么—…', '————呃啊！！？')],
    '75': [('一直被关在里面，被人类随意利用，' + CRLF + '多次多次地做实验……',
            '一直被关在里面，被人类随意利用，' + CRLF + '一次又一次地做实验……')],
    '76': [('那已经是15年了……那当然让人恨啊……', '那已经是１５年了……那当然让人恨啊……')],
    '85': [('——！？' + CRLF + '刚才的声音是…', '————！？' + CRLF + '声音是……。')],
    '87': [('等、等一下，你说要帮我们，', '喂、喂喂，说要救人是真的吗？')],
    '90': [('对不起，御月，看来我已经无法再使用' + CRLF + '双邑的能力了。',
            '对不起，御月，我已经无法再使用' + CRLF + '双邑的能力了。')],
    '92': [('太可怕…', '可怕……')],
    '97': [('别说话了！' + CRLF + '如果就这样静静地待着，',
            '别说话了！' + CRLF + '就这样静静待着就会好起来的')],
    '98': [('英理真温柔啊……对我这种人…' + CRLF + '…还……会……温柔吗……？',
            '英理真温柔啊……对我这种人……' + CRLF + '还……会……温柔吗……？')],
    '103': [('当我把目光投向管家的身体时，' + CRLF + '能够从伤口看到像电子电路般的光……不，',
             '我望向管家的身体，伤口处透出像电子' + CRLF + '电路般的光……不，光正逐渐扩散。')],
    '106': [('数据的，被强制削除了…' + CRLF + '…已经……崩溃，开始了……看',
             '数据被强制删除了……' + CRLF + '已经……崩溃开始了……看')],
    '107': [('被这么一说，', '闻言环顾四周。')],
    '113': [('无论怎样挣扎，这个城镇……' + CRLF + '再过不久……就要……结束了……',
             '无论怎样挣扎，这个城镇……' + CRLF + '再过不久……就要结束了……！')],
    '117': [('……' + CRLF + '你真是……一个奇怪的家伙……',
             '…………' + CRLF + '你真是……一个奇怪的家伙……')],
    '118': [('是啊……这个镇的崩溃，已经无法阻止了……' + CRLF + '梅恩弗雷姆和其他的匣子……也许还能救得回来',
             '是啊……这个镇的崩溃，已经无法阻止了……' + CRLF + '主框架和其他的匣子……也许还能救得回来')],
    '120': [('但是……无论如何，你们的死都无法避免……' + CRLF + '即便如此……还要……做吗…',
             '但是……无论如何，你们的死都无法避免……' + CRLF + '即便如此……还要……做吗……？')],
    '121': [('也就是说……无论如何发展，' + CRLF + '但这个虚拟空间的其他城镇……可能还能保护住？',
             '也就是说……无论如何，我们和桃生町都会死，' + CRLF + '但这个虚拟空间的其他城镇……也许还能守住？')],
    '126': [('……很简单……在他开始攻击梅框' + CRLF + '架之前……粉碎他……用那个，护手……',
             '……很简单……在他开始攻击主框架' + CRLF + '之前……粉碎他……用那个护手……')],
    '132': [('再也无法回到肉体……' + CRLF + '一切，都归于虚无…',
             '再也无法回到肉体……' + CRLF + '一切都归于虚无……')],
    '135': [('这、这到底是怎么回…', '这、这是怎么回事！？')],
    '136': [('对不起，英理……' + CRLF + '我想让你看到天空……',
             '对不起，英理……' + CRLF + '我想让你看到天空——')],
    '138': [('刚觉得光芒迸射，那里已经没有管家的' + CRLF + '身影了。',
             '光芒迸射的瞬间，那里已经没了' + CRLF + '管家的身影。')],
    '142': [('嘿……我在想，那个人……' + CRLF + '是不是想让前辈阻止自己呢？',
             '嘿……我在想，那个人是不是想让' + CRLF + '远山前辈阻止自己呢？')],
    '145': [('也许，我希望自己的分身远山前辈…' + CRLF + '…能告诉我我错了……',
             '也许，我希望自己的分身远山前辈……' + CRLF + '能告诉我我错了……')],
    '146': [('即便如此，现在也已经没有什么可以对' + CRLF + '你说的了……。',
             '即便如此，现在也已经没什么能对' + CRLF + '你说的了……。')],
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
