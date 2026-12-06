# -*- coding: utf-8 -*-
"""text_ending_* 11 个结局包人工精修 + 行数/长度校验。"""
import io
import json
import re
import sys

COMMON = {
    1: '英理路线',
    2: '大河路线',
    3: '雄喜路线',
    4: '露露路线',
    5: '皐月路线',
    6: '律路线',
    7: '后堂路线',
    8: '久远院路线',
    9: '第2章通关',
    10: '第3章通关',
    11: '附赠品',
    12: '继续',
}

EX1 = dict(COMMON)
EX1[11] = '附赠1'
EX1[12] = '附赠2'

C3 = {
    1: '【孩子们】',
    2: '啊哈哈哈哈，等等嘛～',
    3: '喂——，追到这儿来试试～',
    4: '【女性】',
    5: '大家～？　差不多该回家啦～！？',
    6: '诶——！？　我还想玩——',
    7: '没错没错！！',
    8: '喂，不行哦你们\r\n得好好听妈妈的话',
    9: '对对，不听话可就没饭吃哦？',
    10: '我要吃饭——！！',
    11: '呵呵……那我们回去吃饭吧？\r\n海边嘛，明天再来玩吧。',
    12: '好——啦',
}

PACKS = {
    'text_ending_ay': COMMON,
    'text_ending_c2': COMMON,
    'text_ending_c3': C3,
    'text_ending_er': COMMON,
    'text_ending_ex1': EX1,
    'text_ending_ky': COMMON,
    'text_ending_rr': COMMON,
    'text_ending_rt': COMMON,
    'text_ending_st': COMMON,
    'text_ending_tg': COMMON,
    'text_ending_yk': COMMON,
}


def vis(s):
    return re.sub(r"<ruby>(.*?)<.*?/ruby>", r"\1", s)


def main():
    write = "--write" in sys.argv
    total_bad = 0
    for pack, fix in PACKS.items():
        q = json.load(io.open("polish/queue_pack_%s.json" % pack, encoding="utf-8"))
        bad = []
        for i, jp in enumerate(q, 1):
            zh = fix.get(i)
            if zh is None:
                bad.append((i, "缺失"))
                continue
            jl = [len(vis(x)) for x in vis(jp).split("\r\n")]
            zl = [len(x) for x in zh.split("\r\n")]
            if len(jl) != len(zl):
                bad.append((i, "行数", len(jl), len(zl), zh))
                continue
            for a, b, line in zip(jl, zl, zh.split("\r\n")):
                if b > a:
                    bad.append((i, "超长", a, b, line))
        total_bad += len(bad)
        for b in bad:
            print(pack, b)
        print("%s OK %d / %d" % (pack, len(q) - len(bad), len(q)))
        if write and not bad:
            json.dump({str(k): v for k, v in sorted(fix.items())},
                      io.open("polish/fix_pack_%s.json" % pack, "w", encoding="utf-8"),
                      ensure_ascii=False, indent=1)
    print("TOTAL BAD", total_bad)
    if write and not total_bad:
        print("all written")


main()
