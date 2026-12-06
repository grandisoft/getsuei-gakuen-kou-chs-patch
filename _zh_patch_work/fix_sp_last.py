# -*- coding: utf-8 -*-
"""收掉 text_SP 最后一条片假名残留（作品名注释里的 シャドミラ）。"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pipelock  # noqa: E402

JP = '決まっているであろう！　闇の蜃気楼こそ我が人生！（闇の蜃気楼＝シャドミラ）'
ZH = '那还用说！　暗之蜃景才是本座的人生！（暗之蜃景＝ShadowMirage）'

STATE = os.path.join(HERE, 'ui_zh', '_state.json')
FORCE = os.path.join(HERE, 'script', 'force_keys.json')
BATCH = os.path.join(HERE, 'batches', 'zz_force_fix.json')

assert len(JP.encode('utf-16le')) == len(ZH.encode('utf-16le')), 'UTF-16 长度不一致'

with pipelock.pipelock():
    st = json.load(io.open(STATE, encoding='utf-8'))
    st[JP] = ZH
    force = set(json.load(io.open(FORCE, encoding='utf-8')))
    force.add(JP)
    batch = json.load(io.open(BATCH, encoding='utf-8'))
    batch[JP] = ZH
    with io.open(STATE, 'w', encoding='utf-8') as fp:
        json.dump(st, fp, ensure_ascii=False, indent=0)
    with io.open(FORCE, 'w', encoding='utf-8') as fp:
        json.dump(sorted(force), fp, ensure_ascii=False, indent=1)
    with io.open(BATCH, 'w', encoding='utf-8') as fp:
        json.dump(batch, fp, ensure_ascii=False, indent=1)

print('已改：%r -> %r' % (JP, ZH))
