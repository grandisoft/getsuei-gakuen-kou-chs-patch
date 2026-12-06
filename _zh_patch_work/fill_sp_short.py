# -*- coding: utf-8 -*-
"""补译 text_SP 剩余 10 条短句（拟声与短台词）。

    python fill_sp_short.py            # 只校验
    python fill_sp_short.py --write    # 写回 state
"""
import io
import json
import sys

import pipelock

LIST = "fill_sp_short.json"
STATE = "ui_zh/_state.json"

T = {
    83: '别靠过来',
    521: '噗……噗噗噗',
    524: '噗…………',
    527: '噗—噗！！',
    533: '噗……噗！',
    539: '噗—噗噗—噗！！',
    563: '不想说呢。',
    611: '哼！！',
    677: '所以说谎就……',
    680: '——啪！？',
}


def main():
    items = json.load(io.open(LIST, encoding='utf-8'))
    bad = []
    pairs = {}
    for n, it in enumerate(items, 1):
        idx = it['idx']
        zh = T.get(idx)
        if zh is None:
            bad.append((n, idx, '缺失'))
            continue
        zl = zh.split('\r\n')
        if len(zl) != len(it['budget']):
            bad.append((n, idx, '行数', len(it['budget']), len(zl), zh))
            continue
        for a, b, line in zip(it['budget'], [len(x) for x in zl], zl):
            if b > a:
                bad.append((n, idx, '超长', a, b, line))
        pairs[it['jp']] = zh
    for b in bad:
        print(' ', b)
    print("OK %d / %d" % (len(items) - len(bad), len(items)))
    if '--write' in sys.argv:
        assert not bad, '先修好再写'
        with pipelock.pipelock():
            st = json.load(io.open(STATE, encoding='utf-8'))
            before = len(st)
            st.update(pairs)
            json.dump(st, io.open(STATE, 'w', encoding='utf-8'),
                      ensure_ascii=False)
            print('state %d -> %d（新增 %d）' % (before, len(st), len(st) - before))
        # 这批键同样进 index3，让 mt_apply 能带上
        i3 = json.load(io.open('script/index3.json', encoding='utf-8'))
        have = {r['jp'] for r in i3}
        add = [{'pac': 'text_SP.pac', 'jp': it['jp']} for it in items
               if it['jp'] not in have]
        json.dump(i3 + add, io.open('script/index3.json', 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=0)
        print('index3 +%d' % len(add))


main()
