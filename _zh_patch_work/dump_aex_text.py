# -*- coding: utf-8 -*-
"""导出 data/AE/special/between_the_open.pac 里 aex 的 Shift-JIS 文本串。"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'patch_project'))
from patch_tools import parse_fpac  # noqa: E402

PAC = os.path.join(HERE, '..', 'data', 'AE', 'special', 'between_the_open.pac')


def get_aex():
    raw = open(PAC, 'rb').read()
    for e in parse_fpac(raw)['entries']:
        if e['name'] != 'aex.pac':
            continue
        sub = raw[e['offset']:e['offset'] + e['size']]
        inner = parse_fpac(sub)['entries'][0]
        return sub[inner['offset']:inner['offset'] + inner['size']]
    raise SystemExit('aex.pac not found')


def main():
    b = get_aex()
    print('aex size', len(b))
    out = []
    i = 0
    n = len(b)
    while i < n:
        j = i
        buf = bytearray()
        # 尝试从 i 起解码一段 Shift-JIS
        while j < n:
            c = b[j]
            if 0x20 <= c <= 0x7e or c in (0x0a, 0x0d):
                buf.append(c)
                j += 1
            elif 0xa1 <= c <= 0xdf:          # 半角片假名
                buf.append(c)
                j += 1
            elif 0x81 <= c <= 0x9f or 0xe0 <= c <= 0xfc:
                if j + 1 >= n:
                    break
                try:
                    (b[j] << 8 | b[j + 1]).to_bytes(2, 'big').decode('cp932')
                except Exception:
                    break
                buf += b[j:j + 2]
                j += 2
            else:
                break
        if len(buf) >= 4:
            try:
                s = buf.decode('cp932')
            except Exception:
                s = ''
            if s and any(0x3040 <= ord(ch) <= 0x30ff for ch in s):
                out.append((i, s))
            i = j if j > i else i + 1
        else:
            i += 1
    print('SJIS 含假名串', len(out))
    for off, s in out[:80]:
        print('  %06x %r' % (off, s[:70]))


if __name__ == '__main__':
    main()
