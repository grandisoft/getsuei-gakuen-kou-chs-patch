# -*- coding: utf-8 -*-
"""全局修订 A_global_fix2：中文引号“”统一为『』，并修好 6 条被截断/行数不符的译文。"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_global_fix2'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

state = json.load(open(SF, encoding='utf-8'))

# 这 6 条译文只有一行（或直接截断），游戏里会吞掉后半句，必须补全
PAIRS = [
    ('なのにその事実を隠して、麻生にずっと<ruby>能力<ちから/ruby>を\r\n使わせてたなんて、酷いにも程があるだろうに。',
     '明明如此，却隐瞒这个事实，让麻生一直\r\n使用能力，这也太过分了吧。'),
    ('今頃はこいつ、生徒会の<ruby>頭脳<ブレイン/ruby>、なんて呼ばれてても\r\nおかしくなかったのかもしれない。',
     '说不定现在，这家伙被称作学生会的头脑\r\n也不奇怪。'),
    ('それを理解して頂いた上で、<ruby>私<わたくし/ruby>は貴方に\r\n伝えなければなりません……同じ、プログラムとして',
     '在您理解这一点的基础上，我必须\r\n告诉您……作为同样的程序'),
    ('観終わった時の時刻から、何時間『<ruby>闇の蜃気楼<シャドウミラージュ/ruby>』の\r\n世界に浸っていたか知りたかったのだろう。',
     '他大概是想知道，从看完的时候起，自己\r\n在『暗之蜃景』的世界里沉浸了多久。'),
    ('ＴＶで観た事のある動物――<ruby>獏<バク/ruby>にも似た\r\nともすれば可愛らしくも見えるその姿を。',
     '在电视上见过的动物——有点像獏，\r\n甚至显得有些可爱的那个身影。'),
    ('ねぇ……兄さんも、あの<ruby>獏<バク/ruby>型ハザードの\r\n悪夢に打ち勝ったんでしょう？',
     '嘿……哥哥，你也战胜了那个獏型灾兽的\r\n恶梦吧？'),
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

# 全库「“”」→「『』」
n_dq = 0
for jp, v in state.items():
    if jp in handled:
        continue
    if '“' not in v and '”' not in v:
        continue
    nv = v.replace('“', '『').replace('”', '』')
    if nv != v:
        n_dq += 1
        queue.append(jp)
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
    if re.search(r'[“”「」]', zh):
        bad.append((k, '仍含中文引号'))

if bad:
    print('自检失败:')
    for x in bad:
        print(' ', x)
    raise SystemExit(1)

json.dump(queue, open(QF, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(fix, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('已生成 %s：%d 条（其中“”→『』 %d 条）' % (NAME, len(fix), n_dq))
