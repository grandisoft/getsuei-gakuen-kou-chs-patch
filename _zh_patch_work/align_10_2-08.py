# -*- coding: utf-8 -*-
"""由三个子包（15_03_1/2/3_st）的最终译文，按日文原文序列对齐生成合并包 15_03_st 的 fix。

合并包与子包是同一段剧情的两个版本，字面有差（コピー/複写、力/能力、幸枝/幸恵 等），
先用 difflib 对日文行做序列对齐，再对 replace 块按顺序 1:1 配对。

    python align_18_02.py            # 只报告
    python align_18_02.py --write    # 写出 polish/fix_pack_text_15_03_st.json
"""
import difflib
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = 'text_10_2-08'
SUBS = ['text_10_2-08_1', 'text_10_2-08_2']


def load_all():
    idx = json.load(open(os.path.join(HERE, 'script', 'index.json'), encoding='utf-8'))
    p2 = os.path.join(HERE, 'script', 'index2.json')
    if os.path.exists(p2):
        idx += json.load(open(p2, encoding='utf-8'))
    tr = json.load(open(os.path.join(HERE, 'tm.json'), encoding='utf-8'))
    bdir = os.path.join(HERE, 'batches')
    for fn in sorted(os.listdir(bdir)):
        if fn.endswith('.json'):
            try:
                d = json.load(open(os.path.join(bdir, fn), encoding='utf-8'))
            except Exception:
                continue
            for k, v in d.items():
                if v and not tr.get(k):
                    tr[k] = v
    return idx, tr


def queue(pack):
    return json.load(io.open(os.path.join(HERE, 'polish', 'queue_pack_%s.json' % pack),
                             encoding='utf-8'))


def fixmap(pack):
    p = os.path.join(HERE, 'polish', 'fix_pack_%s.json' % pack)
    if not os.path.exists(p):
        return {}
    d = json.load(io.open(p, encoding='utf-8'))
    return {int(k): v for k, v in d.items()}


def norm(s):
    s = re.sub(r'<ruby>(.*?)<.*?/ruby>', r'\1', s)
    return s.replace('\r\n', '')


# 合并包独有 / 行结构不同的条目，人工补译
EXTRA = {
    49: "说完，御月把封住麻生嘴边的\r\n胶带拿在手里。",
    53: "没事的皐月，\r\n交给我！",
    111: "简直像鸟……不，与其说翼，更像蝙蝠的翅膀。",
    112: "灾兽黑亮的大眼睛闪着光——",
    144: "…………唔！？",
    171: "降到三楼，我再次回到走廊。\r\n不能就那么一直往下走。",
    172: "不知道御月和麻生逃到了哪儿，\r\n我下去可能正好撞上她们。",
    202: "【声】",
    232: "————什",
    233: "怎么会……为什么……。\r\n为什么那里还有一只……。",
    237: "————唔！！",
    375: "难道……远山，前……辈？",
    377: "看来这就是我的力量。\r\n回想起来，复现麻生能力时就该察觉。",
    378: "不知为何……。\r\n我似乎能把别人的力量化为己有。",
    379: "连灾兽的力量也……。",
    380: "这么一想，很多地方就说通了……。",
    413: "问问御月怎么办。",
    414: "先把麻生解开。",
}


def main():
    _, tr = load_all()

    # 拼出子包序列（JP + ZH）
    sub_jp, sub_zh = [], []
    for s in SUBS:
        q, f = queue(s), fixmap(s)
        for i, jp in enumerate(q, 1):
            zh = f.get(i) or tr.get(jp)
            if not zh:
                continue
            sub_jp.append(jp)
            sub_zh.append(zh)
    tq = queue(TARGET)
    print('子包合计 %d 条，合并包 %d 条' % (len(sub_jp), len(tq)))

    a = [norm(x) for x in tq]
    b = [norm(x) for x in sub_jp]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)

    aligned, miss = {}, []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1):
                aligned[i1 + k + 1] = sub_zh[j1 + k]
        elif tag == 'replace' and (i2 - i1) == (j2 - j1):
            for k in range(i2 - i1):
                aligned[i1 + k + 1] = sub_zh[j1 + k]
        else:
            for i in range(i1, i2):
                miss.append(i + 1)

    for i, zh in EXTRA.items():
        aligned[i] = zh

    bad = []
    for i, zh in sorted(aligned.items()):
        jr = re.split(r'\r?\n', tq[i - 1])
        zr = re.split(r'\r?\n', zh)
        if len(jr) != len(zr):
            bad.append((i, '行数', len(jr), len(zr), zh))
            continue
        for ja, za in zip(jr, zr):
            vis = re.sub(r'<ruby>(.*?)<.*?/ruby>', r'\1', ja)
            if len(za) > len(vis):
                bad.append((i, '超长', len(vis), len(za), za))

    print('命中 %d / %d，结构异常 %d，未对齐 %d'
          % (len(aligned), len(tq), len(bad), len(miss)))
    for x in bad:
        print('  BAD', x)
    for i in miss:
        print('  MISS [%d] %s' % (i, tq[i - 1].replace('\r\n', ' / ')))
    for i, kind, *rest in bad:
        print('  JP [%d] %s' % (i, tq[i - 1].replace('\r\n', ' / ')))

    if '--write' in sys.argv:
        json.dump({str(k): v for k, v in sorted(aligned.items()) if k not in
                   {x[0] for x in bad}},
                  io.open(os.path.join(HERE, 'polish', 'fix_pack_%s.json' % TARGET),
                          'w', encoding='utf-8'),
                  ensure_ascii=False, indent=0)
        print('written polish/fix_pack_%s.json' % TARGET)


main()
