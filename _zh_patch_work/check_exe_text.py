# -*- coding: utf-8 -*-
"""扫描 Getsuei.exe 里 UTF-16 宽字符串对系统字体(jpn_glyph)的覆盖情况。"""
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_sysfont import load, has  # noqa: E402

EXE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Getsuei.exe')


def good(cp):
    if cp in (0x0a, 0x0d, 0x09):
        return True
    if 0x20 <= cp <= 0x7e:
        return True
    if 0x3000 <= cp <= 0x30ff:      # 日文标点 + 假名
        return True
    if 0x4e00 <= cp <= 0x9fff:      # CJK 统一汉字
        return True
    if 0xff01 <= cp <= 0xff60:      # 全角
        return True
    return False


def main():
    nc, table, k, area = load()
    d = open(EXE, 'rb').read()
    n = len(d)
    runs = []
    i = 0
    cur = []
    start = 0
    while i + 1 < n:
        cp = d[i] | (d[i + 1] << 8)
        if good(cp):
            if not cur:
                start = i
            cur.append(cp)
            i += 2
        else:
            # 只有撞上 0x0000 终止符才收串 —— 严格 NUL 分隔能滤掉
            # 绝大多数「二进制被误读成 UTF-16」的假串
            if len(cur) >= 3 and cp == 0:
                runs.append((start, cur))
            cur = []
            i += 2
    if len(cur) >= 3:
        runs.append((start, cur))

    # 只保留「含假名」的串：二进制误读几乎不可能连续产生假名码点，
    # 这比「CJK 占比」这种判据干净得多。
    strings = []
    for off, cps in runs:
        if not any(0x3040 <= c <= 0x30ff for c in cps):
            continue
        strings.append((off, ''.join(chr(c) for c in cps)))

    print('文本串 %d 条' % len(strings))
    bad = collections.Counter()
    where = collections.defaultdict(list)
    for off, s in strings:
        for ch in s:
            if not has(table, area, ch):
                bad[ch] += 1
                if len(where[ch]) < 3:
                    where[ch].append((off, s[:50]))

    print('缺字 %d 种 / %d 处' % (len(bad), sum(bad.values())))
    for ch, c in bad.most_common(60):
        ex = where[ch][0]
        print('  U+%04X %s x%-3d @%06x %s'
              % (ord(ch), ch, c, ex[0], ex[1]))


if __name__ == '__main__':
    main()
