# -*- coding: utf-8 -*-
"""补译「包内开头几段」这类从未进 index 的正文。

这些槽位不在 script/index*.json 里，所以 mt_apply 分不到包、build 也不会替换。
本脚本按「包名 + 池内索引」定位原文，写进 state / index3 / force_keys /
batches/zz_force_fix.json，再重建即可落地。

用法:
    python fill_pack_head.py            # 预演（校验长度）
    python fill_pack_head.py --write    # 落盘
"""
import io
import json
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'patch_project'))
import pipelock  # noqa: E402
from patch_tools import parse_fpac  # noqa: E402

GAME = os.path.dirname(HERE)
BK = os.path.join(GAME, '_zh_patch_backup', 'data/story/text/jpn')
STATE = os.path.join(HERE, 'ui_zh', '_state.json')
INDEX3 = os.path.join(HERE, 'script', 'index3.json')
FORCE = os.path.join(HERE, 'script', 'force_keys.json')
BATCH = os.path.join(HERE, 'batches', 'zz_force_fix.json')

RUBY = re.compile(r'<ruby>(.*?)<.*?/ruby>')


def vis(s):
    """可见文本（去 ruby 标记后的字符数基准）。"""
    return RUBY.sub(r'\1', s)


def pool_of(pac):
    data = open(os.path.join(BK, pac + '.pac'), 'rb').read()
    info = parse_fpac(data)
    e = [x for x in info['entries'] if x['name'].lower() == 'string.atf'][0]
    blob = data[e['offset']:e['offset'] + e['size']]
    base = struct.unpack_from('<I', blob, 48)[0] + struct.unpack_from('<I', blob, 52)[0]
    body = blob[base:]
    even = len(body) // 2 * 2
    return body[:even].decode('utf-16le', errors='replace').split('\x00')


# 池内索引 -> 译文
T = {
    'text_40_02_1': {
        2: '啊……啊啊啊啊！？　……哇啊啊啊啊！',
        5: '……这是现实吗？　怎么会这样！',
        8: '和昨天映出的东西不一样啊！',
        11: '唔……唔哈哈哈哈！\r\n找到了！　本座找到了！',
        14: '门……终于……！',
        17: '没想到是神展开！　……答案竟然\r\n离本座这么近！　……唔哦哦，召集！　诸位！',
        20: '喂——安静点～',
        23: '呵呵……都晚上了……\r\n还是用邮件联络网吧……！',
        26: '本座终于找到<DQ>门<DQ>了……明天放学后\r\n全体到学生会室集合……就这样',
    },
    'text_30_04_3': {
        0: '不是海市蜃楼，这次确实抵达了。\r\n眼前横亘着最大的难关。',
        6: '记得你说过叫远山吧？　叫我会长的你\r\n实在不像是灾兽……',
        9: '可以的话，你为什么要做这种事\r\n……能告诉我理由吗？',
        12: '理由吗？　可以啊\r\n如果这场战斗之后也行，我就告诉你',
        15: '那是指……要杀你吗？',
        18: '不，是我要赢你',
        21: '呵……有趣的家伙\r\n不管怎样，这场战斗都避不开了',
    },
    'text_40_01_3': {
        2: '啊～！　好担心～！　好担心～！',
        5: '太不像样了佐藤，冷静点',
        8: '田中你不也一直抖腿抖得厉害嘛！\r\n我还以为是地震呢！！',
        14: '相比之下……你还是那么酷呢',
    },
    'text_20_02': {
        113: '双臂比出○和×。执行老师摆完姿势后\r\n重新穿好衣服，离开了我们。',
        123: '…………嗯',
        139: '我把听诊器扔回给执行老师，\r\n双臂比了一个大大的○。',
    },
    'text_20_05': {301: '…………嗯'},
    'text_20_06': {503: '…………嗯'},
    'text_20_06_2': {227: '…………嗯'},
    'text_30_02': {
        2: '不过，这么重新一看\r\n这确实就是鬼屋啊……',
    },
    'text_30_11_2': {
        0: '这比想象的还恶心……\r\n一想到待在灾兽体内就恶心。',
    },
}


def main():
    write = '--write' in sys.argv
    bad = []
    pairs = {}   # jp -> zh
    owner = {}   # jp -> [pac]

    for pac, table in T.items():
        parts = pool_of(pac)
        for idx, zh in table.items():
            if idx >= len(parts):
                bad.append((pac, idx, '索引越界', ''))
                continue
            jp = parts[idx]
            a_lines = re.split(r'\r\n', vis(jp))
            b_lines = re.split(r'\r\n', zh)
            if len(a_lines) != len(b_lines):
                bad.append((pac, idx, '行数 %d vs %d' % (len(a_lines), len(b_lines)), zh))
                continue
            for k, (a, b) in enumerate(zip(a_lines, b_lines), 1):
                if len(b) > len(a):
                    bad.append((pac, idx, '第%d行超长 %d>%d' % (k, len(b), len(a)), b))
            if jp in pairs and pairs[jp] != zh:
                bad.append((pac, idx, '同键异译', zh))
            pairs[jp] = zh
            owner.setdefault(jp, []).append(pac)

    print('条目 %d / 唯一串 %d' % (sum(len(v) for v in T.values()), len(pairs)))
    if bad:
        print('\n校验失败 %d 处：' % len(bad))
        for x in bad:
            print('  ', x)
        return

    print('校验通过')
    if not write:
        print('\n[预演] 加 --write 落盘')
        return

    with pipelock.pipelock():
        st = json.load(io.open(STATE, encoding='utf-8'))
        before = len(st)
        st.update(pairs)

        idx3 = json.load(io.open(INDEX3, encoding='utf-8'))
        have = {(r['pac'], r['jp']) for r in idx3}
        added = 0
        for jp, pacs in owner.items():
            for p in pacs:
                if (p, jp) not in have:
                    idx3.append({'pac': p, 'jp': jp})
                    added += 1

        force = set(json.load(io.open(FORCE, encoding='utf-8')))
        force.update(pairs)

        batch = {}
        if os.path.exists(BATCH):
            batch = json.load(io.open(BATCH, encoding='utf-8'))
        batch.update(pairs)

        with io.open(STATE, 'w', encoding='utf-8') as fp:
            json.dump(st, fp, ensure_ascii=False, indent=0)
        with io.open(INDEX3, 'w', encoding='utf-8') as fp:
            json.dump(idx3, fp, ensure_ascii=False, indent=1)
        with io.open(FORCE, 'w', encoding='utf-8') as fp:
            json.dump(sorted(force), fp, ensure_ascii=False, indent=1)
        with io.open(BATCH, 'w', encoding='utf-8') as fp:
            json.dump(batch, fp, ensure_ascii=False, indent=1)

    print('state %d -> %d  index3 +%d 条  force %d  batch %d'
          % (before, len(st), added, len(force), len(batch)))


if __name__ == '__main__':
    main()
