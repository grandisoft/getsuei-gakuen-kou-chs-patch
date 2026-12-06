# -*- coding: utf-8 -*-
"""把「已有译文但未落地」的反应句收口。

做三件事（全部在流水线锁内）：
1. 修正 4 条措辞，与 fill_rest 的用字统一（え→诶、ッ→唔、へ→咦）
2. 把这批串并入 script/force_keys.json（让 is_clean_japanese 放行）
3. 写 batches/zz_force_fix.json —— 文件名排最后，build_all_final 按序 update，
   因此一定覆盖 mt_*.json 的旧值，且不触碰任何 A 的中间产物

用法:
    python fix_force_batch.py            # 预演
    python fix_force_batch.py --write    # 落盘
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pipelock  # noqa: E402

STATE = os.path.join(HERE, 'ui_zh', '_state.json')
FORCE = os.path.join(HERE, 'script', 'force_keys.json')
BATCH = os.path.join(HERE, 'batches', 'zz_force_fix.json')

# 措辞统一：え 一律「诶」、促音 ッ 一律「唔」、へ 用「咦」
RETUNE = {
    '……………………え？': '……………………诶？',
    '――――エ？': '——诶？',
    '…………ッ！！': '……唔！！',
    'へ？': '咦？',
}

ADD_FORCE = [
    '…………っ？', '――――――――ッ！！？', 'あ――――', '……………………え？',
    'む…………', 'は…………', 'は――？', '…………ッ！！', '――――エ？',
    'な……！', 'え……', 'へ？', '@AKABECO：いないみたいだね～(@ﾛ@;)ｶﾞｸﾌﾞﾙ',
    '！？\u3000――っ！！', '――っ！', '……っ！', 'は……？',
]


def main():
    write = '--write' in sys.argv
    state = json.load(io.open(STATE, encoding='utf-8'))
    force = set(json.load(io.open(FORCE, encoding='utf-8')))

    print('state %d 条 / force %d 条' % (len(state), len(force)))

    # 1. 措辞统一
    retuned = {}
    for jp, zh in RETUNE.items():
        cur = state.get(jp)
        if cur is None:
            print('  ! state 缺键 %r' % jp)
            continue
        if cur != zh:
            retuned[jp] = (cur, zh)
            state[jp] = zh
            print('  改写 %r: %r -> %r' % (jp, cur, zh))

    # 2. 补 force
    newf = [k for k in ADD_FORCE if k not in force]
    print('  新增 force %d 条' % len(newf))
    force.update(newf)

    # 3. 生成 batches 补丁（只收真正有译文的）
    patch = {}
    for jp in list(ADD_FORCE) + list(RETUNE):
        zh = state.get(jp)
        if zh and zh != jp:
            patch[jp] = zh
    print('  batches 补丁 %d 条' % len(patch))

    if not write:
        print('\n[预演] 加 --write 落盘')
        return

    with pipelock.pipelock():
        with io.open(STATE, 'w', encoding='utf-8') as fp:
            json.dump(state, fp, ensure_ascii=False, indent=0)
        with io.open(FORCE, 'w', encoding='utf-8') as fp:
            json.dump(sorted(force), fp, ensure_ascii=False, indent=1)
        with io.open(BATCH, 'w', encoding='utf-8') as fp:
            json.dump(patch, fp, ensure_ascii=False, indent=1)
    print('\n已写 state / force_keys / %s' % os.path.basename(BATCH))


if __name__ == '__main__':
    main()
