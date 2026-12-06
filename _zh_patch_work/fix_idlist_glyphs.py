# -*- coding: utf-8 -*-
"""
把 data/text/jpn/jpn_idlist.txt 里系统字体现有字库不含的字符，
替换成字库内已有的同形/近义字，做到 100% 有字形。

不触碰 jpn_glyph.abc / jpn_glyph.hip —— 这两个文件是 HIP 容器里的私有编码，
重烘焙成 TGA 会让游戏直接崩溃（2026-12-05 已实测）。

用法：
    python fix_idlist_glyphs.py            # 预演
    python fix_idlist_glyphs.py --write    # 落盘（自动备份 .bak）
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_sysfont import load, has  # noqa: E402

IDLIST = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      '..', 'data', 'text', 'jpn', 'jpn_idlist.txt')

# 整行精确替换：原句 -> 新句（含「琴」「棹」等字库确实没有的字，只能改写）
LINE_FIX = {
    # 版权声明三行
    '未經權利人許可複製、分發遊戲軟件，': '未経権利人許可複製、分発遊戯軟件，',
    '或通過互聯網進行傳播、分發、上傳，': '若通過網際網路進行伝播、分発、上伝，',
    '以及明知違法仍進行下載的行爲，均爲法律所禁止。':
        '以及明知違法尚進行下載的行為，均為法律所禁止。',
    # BGM 标题
    '23.羈絆': '23.絆',
    '14.咖啡廳': '14.珈琲店',
    '38.皐月的鋼琴': '38.早月的演奏',
    '40.於是月兒閃耀（小提琴版）': '40.月児光輝（演奏版）',
    '41.於是月兒閃耀': '41.月児光輝',
    # 人物 / 其它
    '黑幫 梶田': '黒道 梶田',
    '黑幫梶田': '黒道梶田',
    '阿吉爾斯': '阿吉列士',
    '瀨川 瑪麗亞': '瀬川 麻里阿',
    '瑪麗亞': '麻里阿',
    '胖男生': '大個子男生',
    '泰加': '太加',
    '兼城 泉': '兼城 源',
    '執行 棹': '執行 櫂',
    '皐月': '早月',
    '茜': '紅',
    '京': '景',
}

# 单字替换：繁体/简体 -> 字库内已有的日文同形字
CHARS = {
    '內': '内', '學': '学', '會': '会', '兒': '児', '來': '来',
    '傳': '伝', '萬': '万', '雙': '双', '讓': '譲', '禮': '礼',
    '輕': '軽', '絕': '絶', '經': '経', '覺': '覚', '觸': '触',
    '戰': '戦', '發': '発', '氣': '気', '惡': '悪', '樓': '楼',
    '榮': '栄', '權': '権', '爲': '為', '瀨': '瀬', '戲': '戯',
    '鬥': '闘', '黑': '黒', '惠': '恵', '晚': '晩', '兔': '兎',
    '冰': '氷', '琉': '流', '擇': '択', '皐': '早', '\ufeff': '',
}

NL = '\r\n'


def fix_line(ln):
    if ln in LINE_FIX:
        return LINE_FIX[ln]
    out = ln
    for a, b in CHARS.items():
        out = out.replace(a, b)
    return out


def missing(text, table, area, nc):
    seen = {}
    for ch in text:
        if ord(ch) >= 0x20 and not has(table, area, ch):
            seen[ch] = seen.get(ch, 0) + 1
    return seen


def main():
    nc, table, k, area = load()
    raw = open(IDLIST, 'rb').read()
    txt = raw.decode('utf-16-le')
    lines = txt.split(NL)

    before = missing(txt, table, area, nc)
    print('替换前：缺字 %d 种 / %d 处  %s'
          % (len(before), sum(before.values()), ''.join(sorted(before))))

    new_lines = []
    hits = 0
    for ln in lines:
        nb = fix_line(ln)
        if nb != ln:
            hits += 1
        new_lines.append(nb)
    new = NL.join(new_lines)

    left = missing(new, table, area, nc)
    print('替换后：缺字 %d 种 / %d 处  %s'
          % (len(left), sum(left.values()), ''.join(left) or '(无)'))
    print('改动行数 %d' % hits)

    if left:
        for i, ln in enumerate(new_lines):
            m = [c for c in dict.fromkeys(ln)
                 if ord(c) >= 0x20 and not has(table, area, c)]
            if m:
                print('  %4d %r 缺:%s' % (i, ln, ''.join(m)))
        print('\n仍有缺字，未落盘。')
        return 1

    if '--write' not in sys.argv:
        print('\n预演模式，未落盘。加 --write 生效。')
        return 0

    bak = IDLIST + '.bak'
    if not os.path.exists(bak):
        shutil.copy2(IDLIST, bak)
        print('备份 ->', os.path.basename(bak))
    data = new.encode('utf-16-le')
    open(IDLIST, 'wb').write(data)
    print('已写入 %d 字节（原 %d，差 %+d）'
          % (len(data), len(raw), len(data) - len(raw)))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
