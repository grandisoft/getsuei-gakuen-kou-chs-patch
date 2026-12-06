# -*- coding: utf-8 -*-
"""text_20_01 定点润色：修掉 10 处生硬直译。

流程：polish_apply --name pack_text_20_01 → mt_apply --all
      → build_all_final.py text_20_01 → 装包 → 校验
"""
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = 'text_20_01'
QUEUE = os.path.join(HERE, 'polish', 'queue_pack_%s.json' % PACK)
OUT = os.path.join(HERE, 'polish', 'fix_pack_%s.json' % PACK)
RUBY = re.compile(r'<ruby>(.*?)<.*?/ruby>')

# 序号 -> 新译文（\r\n 分行，行数与日文一致）
FIX = {
    15: '两个人，好想看……天空',
    37: '送饭来的女子，\r\n又在我面前放上新的一份。',
    55: '人都有……另一面。\r\n在虚伪表情的面具下，藏着真实的脸。',
    62: '那些都不用\r\n无条件的爱不需要代价，孩子',
    67: '让这样的身体忍耐，实在太难……',
    111: '如果可以的话，不过……\r\n……你们的名字也告诉我吧，我会很高兴',
    137: '这到底是什么意思啊。\r\n我的脑袋乱成一团。',
    158: '结果，我们不许离开这座孤儿院。',
    166: '连英理也许都能，把过去的苦难\r\n像谎言一样抹去，变得幸福。',
    168: '那么称心如意的事……\r\n绝对不会有这种事……',
}


def main():
    write = '--write' in sys.argv
    q = json.load(io.open(QUEUE, encoding='utf-8'))
    bad = []
    for n, zh in sorted(FIX.items()):
        if not (1 <= n <= len(q)):
            bad.append((n, '序号越界', zh))
            continue
        jp = q[n - 1]
        a = re.split(r'\r\n', RUBY.sub(r'\1', jp))
        b = re.split(r'\r\n', zh)
        if len(a) != len(b):
            bad.append((n, '行数 %d vs %d' % (len(a), len(b)), zh))
            continue
        for k, (x, y) in enumerate(zip(a, b), 1):
            if len(y) > len(x):
                bad.append((n, '第%d行超长 %d>%d' % (k, len(y), len(x)), y))
    print('%s：改 %d 条' % (PACK, len(FIX)))
    if bad:
        print('校验失败：')
        for x in bad:
            print('  ', x)
        return
    print('校验通过')
    if write:
        with io.open(OUT, 'w', encoding='utf-8') as fp:
            json.dump({str(k): v for k, v in FIX.items()}, fp, ensure_ascii=False, indent=1)
        print('已写 %s' % OUT)
    else:
        print('[预演] 加 --write 落盘')


if __name__ == '__main__':
    main()
