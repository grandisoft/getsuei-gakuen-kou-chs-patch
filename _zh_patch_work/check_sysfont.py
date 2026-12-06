"""检查 data/text/jpn/jpn_glyph.abc（系统字体，独立于剧本包）对字符串表的覆盖。

结构（实测）：
    header 22B (f32@4=字号39.0, f32@16=39.0, u16@20=nc) | 码点表 nc*u16 | 6B trailer |
    quad k*24 | rect k*32 ；nc=65509, k=2860, rest%56==0
码点表是**码点→字形索引**（62651 个码点映射到 0 号空字形）。
判据：table[cp]==0 或该字形 rect 面积为 0  -> 画出来是空白。

用法:
    python check_sysfont.py            # 只看受影响条目
    python check_sysfont.py -v         # 附带每条原文
    python check_sysfont.py --test "文本"   # 检查任意文本（辅助换字规避）
"""
import os, sys, struct

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.abspath(os.path.join(HERE, '..'))
ABC = os.path.join(GAME, 'data', 'text', 'jpn', 'jpn_glyph.abc')
IDL = os.path.join(GAME, 'data', 'text', 'jpn', 'jpn_idlist.txt')


def load():
    d = open(ABC, 'rb').read()
    nc = struct.unpack_from('<H', d, 20)[0]
    table = struct.unpack_from('<%dH' % nc, d, 22)
    rs = 22 + nc * 2 + 6
    k = (len(d) - rs) // 56
    area = []
    for g in range(k):
        x0, x1, y0, y1 = struct.unpack_from('<4i', d, rs + k * 24 + g * 32)
        area.append((x1 - x0) * (y1 - y0))
    return nc, table, k, area


def has(table, area, ch):
    cp = ord(ch)
    if cp >= len(table):
        return False
    g = table[cp]
    return g != 0 and g < len(area) and area[g] > 0


def mark(text, table, area):
    return ''.join('□' if not has(table, area, c) else c for c in text)


def main():
    nc, table, k, area = load()
    print('jpn_glyph.abc  nc=%d  glyphs=%d  可映射码点=%d'
          % (nc, k, sum(1 for v in table if v)))

    if '--test' in sys.argv:
        s = sys.argv[sys.argv.index('--test') + 1]
        print('测试文本 : %s' % s)
        print('缺字标记 : %s' % mark(s, table, area))
        bad = [c for c in s if not has(table, area, c)]
        print('缺字 %d 个: %s' % (len(bad), ''.join(bad)))
        return

    txt = open(IDL, 'rb').read().decode('utf-16-le')
    lines = txt.split('\r\n')
    bad = []
    for i in range(len(lines) - 1):
        key, val = lines[i], lines[i + 1]
        if not key or key.startswith('//'):
            continue
        miss = [c for c in val if ord(c) >= 0x20 and not has(table, area, c)]
        if miss:
            bad.append((key, val, miss))
    print('受影响条目 %d 条' % len(bad))
    for key, val, miss in bad:
        print('  %-30s %s' % (key, mark(val, table, area)))
        print('  %-30s 缺: %s' % ('', ''.join(miss)))
        if '-v' in sys.argv:
            print('  %-30s 原: %s' % ('', val))


if __name__ == '__main__':
    main()
