"""修改 Getsuei.exe 内嵌 ANSI(Shift-JIS) 文本：
  1) 全屏询问弹窗正文前加 "Grandisoft汉化" + 换行
  2) 窗口标题(同时是窗口类名/注册表键名) 由 Shift-JIS 改为 GBK 中文

两处均原地覆盖、不得越过各自的字符串槽（槽后紧跟其它字符串/数据），文件大小不变。
用法: python patch_exe_text.py [--write]
"""
import os, sys, shutil

EXE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Getsuei.exe')
EXE = os.path.abspath(EXE)
BAK = EXE + '.zhbackup'

# 槽位 = 从字符串起点到下一个数据起点（含 NUL 终止符的可用总字节数）
SLOTS = {
    0x21a014: 0x21a024,   # 弹窗标题
    0x21a024: 0x21a04c,   # 弹窗正文（后面是 w\0\0\0 a\0\0\0 + assert.txt）
    0xd8ad94: 0xd8ada4,   # 窗口标题/类名（后面是 S\0\0\0 M\0\0\0 D\0\0\0）
}

# 新的文本（GBK 编码；\r\n 为 MessageBox 换行）
NEW = {
    0x21a014: '画面模式设置',
    0x21a024: '要以全屏模式启动吗？\r\n--Grandisoft汉化',
    0xd8ad94: '月英学园 -浩-',
}


def main():
    write = '--write' in sys.argv
    data = bytearray(open(EXE, 'rb').read())
    print('exe %s  %d bytes' % (EXE, len(data)))

    plan = []
    for off, text in NEW.items():
        end = SLOTS[off]
        cap = end - off
        enc = text.encode('gbk')
        need = len(enc) + 1
        ok = need <= cap
        plan.append((off, end, cap, enc, ok))
        print('%08x slot=%d need=%d %s' % (off, cap, need, 'OK' if ok else 'TOO LONG'))
        print('    旧: %r' % data[off:end].split(b'\x00')[0])
        print('    新: %r' % enc)
        if not ok:
            print('!! 无法写入：超出槽位，请缩短文案')
            return 1

    if not write:
        print('\n(dry-run，加 --write 落盘)')
        return 0

    if not os.path.exists(BAK):
        shutil.copy2(EXE, BAK)
        print('已备份 ->', os.path.basename(BAK))

    for off, end, cap, enc, ok in plan:
        pad = b'\x00' * (cap - len(enc))
        data[off:end] = enc + pad
        assert len(data[off:end]) == cap

    open(EXE, 'wb').write(data)
    print('已写入，文件大小 %d（不变）' % len(data))
    return 0


if __name__ == '__main__':
    sys.exit(main())
