# -*- coding: utf-8 -*-
"""由三个子包（15_03_1/2/3_st）的最终译文，按日文原文序列对齐生成合并包 15_03_st 的 fix。

合并包与子包是同一段剧情的两个版本，字面有差（コピー/複写、力/能力、幸枝/幸恵 等），
先用 difflib 对日文行做序列对齐，再对 replace 块按顺序 1:1 配对。

    python align_17_3-03.py            # 只报告
    python align_17_3-03.py --write    # 写出 polish/fix_pack_text_15_03_st.json
"""
import difflib
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = 'text_17_3-03_ky'
SUBS = ['text_17_3-03_1_ky', 'text_17_3-03_2_ky']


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
2: '我是睦美的血亲……那能力，你知道吧？\r\n\嗯，情况大致是从这人嘴里问出来的',
4: '像那家伙那样生出好几头大型灾兽的，\r\n\只要打掉根源应该就能赢……',
6: '边退边击退袭来的灾兽，\r\n\每次御月都会削减数量。',
7: '在丘上遇到灾兽了！\r\n\荣斗快下来！不如说快来救我！',
9: '他手里是带鞘的刀。\r\n\和会长一样……不，肯定是已死的会长的遗物。',
11: '脚下伸出的影子碰到灾兽即杀，\r\n\再伸再触又杀。',
155: '挨了伪会长一记踢，在地面滑出的后堂前辈，\r\n\终于跪倒。',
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
