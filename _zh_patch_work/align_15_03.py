# -*- coding: utf-8 -*-
"""由三个子包（15_03_1/2/3_st）的最终译文，按日文原文序列对齐生成合并包 15_03_st 的 fix。

合并包与子包是同一段剧情的两个版本，字面有差（コピー/複写、力/能力、幸枝/幸恵 等），
先用 difflib 对日文行做序列对齐，再对 replace 块按顺序 1:1 配对。

    python align_15_03.py            # 只报告
    python align_15_03.py --write    # 写出 polish/fix_pack_text_15_03_st.json
"""
import difflib
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = 'text_15_03_st'
SUBS = ['text_15_03_1_st', 'text_15_03_2_st', 'text_15_03_3_st']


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
4: '【远山 浩】',
7: '【御月英理】',
13: '【麻生皐月】',
169: '…………诶？',
182: '【麻生幸惠】',
194: '果然这家店很可疑……。',
195: '住宅区里能有这种店吗。\r\n各种社会和法律许可方面都让人担心。',
215: '居然是角色塑造。这家店难道\r\n会把店员叫成演员之类的吗？',
239: '那就……。',
273: '然后……。',
307: '喂喂，指名费我可是把所有人的份都付了\r\n把所有人都叫过来嘛～',
322: '……那就不必再增加女孩了\r\n侦察的话，一个人就够了吧？',
342: '说着，幸惠姐把吧台里的\r\n餐具柜像忍者屋一样旋转了一圈。',
343: '背面的架子上排满了各种酒瓶。',
351: '店里的样子转眼就变成了电视剧里\r\n常见的那种酒吧或小酒馆。',
356: '按理说应酬客人喝了不少，\r\n但看她的样子完全没事。',
438: '因为是绝密不能说。可她知道让她用了会怎样，\r\n所以必须阻止。',
439: '连那次需要监视麻生的怀疑也是。\r\n正因为知道精神灾兽化这个真相。',
623: '我觉得再差一点就能完全复制麻生的力量了，\r\n所以……让我派上用场吧',
624: '我再次复制麻生的能力。',
639: '麻生眼里泛着水光，答应了。\r\n她好像明白了，这比什么都好。',
641: '这时，御月突然夸张地清了清嗓子，\r\n把好气氛漂亮地一刀切断了。',
643: '你到底是想帮忙还是想捣乱，',
644: '真心话是哪一边啊……。',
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
