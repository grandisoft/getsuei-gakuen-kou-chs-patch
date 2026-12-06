# -*- coding: utf-8 -*-
"""全局修订 A_global_dq：《月英学园》译文里 <DQ> 引号控制码的对齐修复 + 作品名书名号统一 + 残留假名。

<DQ> 是引擎的引号控制码，日文原文里有 34 处，译文必须一一对应保留（否则引号丢失或控制码被换行截断）。
另有若干处把 <DQ> 直接写成了中文引号「“”」，或把控制码拆到两行，都会导致游戏内显示异常。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_global_dq'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

state = json.load(open(SF, encoding='utf-8'))

PAIRS = [
    # 1 「把『闇』读作…」：原文两个 <DQ>，译文只剩一个且写成了中文引号
    ('<DQ>闇<DQ>の読みとしてはおかしくないですか！？\r\n作った人、間違ったんじゃないの！？',
     '把<DQ>暗<DQ>读成这样不奇怪吗！？\r\n做这个的人，难道没搞错吗！？'),
    # 2 两个 <DQ> 全丢
    ('<DQ>現実<DQ>の歪みには魔が潜む……万が一にも一般人に\r\n危害が及ばぬうちに、解明せねばならんだろう？',
     '<DQ>现实<DQ>的扭曲中潜藏着魔……在万一对普通人\r\n造成危害之前，必须查明才行吧？'),
    # 3 控制码写成小写 <dq>，且第二个被换行截断成「<dq\n>」
    ('……でも私は、本当にこの手の<DQ>呪いのビデオ<DQ>的な\r\nものは苦手なのだ。',
     '……但是我真的很怕这种<DQ>诅咒视频<DQ>之类\r\n的东西。'),
    # 4 控制码被换行截断成「<DQ\n>」
    ('そうこうしている間も、<DQ><ruby>闇の蜃気楼<シャドミラ/ruby><DQ>の\r\nキャラクターソングは流れ続ける。',
     '即便如此，<DQ>暗之蜃景<DQ>的角色歌曲\r\n仍在继续播放。'),
    # 5 用了书名号，<DQ> 全丢
    ('執行先輩、さっき言ってた<DQ>幻の十三話<DQ>……って、\r\nどういうことなのですか？',
     '前辈，刚才说的<DQ>幻之十三话<DQ>……\r\n这是怎么一回事呢？'),
    # 6 写成了中文引号
    ('中にはラベルの貼られていないディスクが一枚。\r\n<DQ>複製厳禁<DQ>と、赤文字で書かれていた。',
     '里面有一张没有贴标签的光盘。\r\n上面用红字写着<DQ>禁止复制<DQ>。'),
    ('珍しいケースだが、\r\nこいつは<DQ>匣<DQ>を狙っていない……',
     '虽然是罕见的情况，\r\n这家伙并没有盯上<DQ>匣<DQ>……'),
    ('――<DQ>意を決して<DQ>。', '——<DQ>下定决心<DQ>。'),
    # 9 「麻生妹」被写成中文引号，且省略号被拆到两行
    ('センパイ……その、<DQ>麻生妹<DQ>って呼び方……\r\nやめて貰えませんか……？',
     '学长……那个，<DQ>麻生妹<DQ>这个叫法……\r\n能不能别用了……？'),
    # 10 「以上は」= 除了…之外，原译“吃掉人的心灵”整句偏离
    ('御月……<ruby>此奴<こやつ/ruby>はな、人の生み出す<DQ>悪夢<DQ>以上は、\r\n心を喰べられぬようなのだ',
     '御月……此奴啊，只吃人创造的<DQ>恶梦<DQ>，\r\n吃不下别的东西'),
    # 11 「御伽噺」没译出来，中文引号代替了 <DQ>
    ('心を苛む<DQ>負の感情<DQ>を、悪夢という形で具現化\r\nさせて喰べるハザード――まるで<ruby>御伽噺<オトギバナシ/ruby>の<ruby>獏<バク/ruby>ね',
     '将折磨心灵的<DQ>负面情绪<DQ>以恶梦的形式具现\r\n出来吞食的灾兽——就像童话里的獏一样呢'),
    ('<DQ>匣<DQ>を狙わないだけでも特殊なのに、\r\n共生ができそうな固体とは……興味深いわ',
     '只是不去瞄准<DQ>匣<DQ>，就已经很特殊了，\r\n竟然还有可能与之共生的个体……'),
    # 13 「まちゅあ」是含糊的怪叫，保留为不表意的惊呼
    ('――まちゅあッッ！？', '——呜哇！？'),
]

queue = []
fix = {}
handled = set()
for jp, zh in PAIRS:
    if jp not in state:
        print('日文键未找到:', repr(jp))
        raise SystemExit(1)
    queue.append(jp)
    handled.add(jp)
    fix[str(len(queue))] = zh

# 作品名统一：中文书名号《》→『』（与全库 353 处『』一致），「暗之蜃气楼」统一为「暗之蜃景」
for jp, v in state.items():
    if '《' not in v or jp in handled:
        continue
    nv = v.replace('《暗之蜃气楼》', '『暗之蜃景』').replace('《暗之蜃景》', '『暗之蜃景』')
    nv = re.sub(r'《([^》]{1,20})》', lambda m: '『%s』' % m.group(1), nv)
    if nv != v:
        queue.append(jp)
        handled.add(jp)
        fix[str(len(queue))] = nv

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
        continue
    if len(re.findall(r'<[Dd][Qq]>', zh)) != len(re.findall(r'<[Dd][Qq]>', jp)):
        bad.append((k, 'DQ数量不符'))
        continue

if bad:
    print('自检失败:')
    for x in bad:
        print(' ', x)
    raise SystemExit(1)

json.dump(queue, open(QF, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(fix, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('已生成 %s：%d 条' % (NAME, len(fix)))
