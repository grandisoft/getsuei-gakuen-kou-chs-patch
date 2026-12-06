"""临时：启动游戏，自动点掉全屏询问弹窗，再读取主窗口标题。
读到的乱码字符按 GBK 编码回去即可还原 exe 里的原始 Shift-JIS 字节。
"""
import ctypes, ctypes.wintypes as wt, subprocess, time, os

GAME = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"
EXE = os.path.join(GAME, "Getsuei.exe")

u32 = ctypes.WinDLL("user32", use_last_error=True)
EnumWindowsProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
WM_COMMAND = 0x0111
IDYES = 6

pid = None


def collect():
    out = []

    def cb(hwnd, lparam):
        wpid = wt.DWORD()
        u32.GetWindowThreadProcessId(hwnd, ctypes.byref(wpid))
        if wpid.value == pid:
            n = u32.GetWindowTextLengthW(hwnd)
            buf = ctypes.create_unicode_buffer(n + 1)
            u32.GetWindowTextW(hwnd, buf, n + 1)
            cbuf = ctypes.create_unicode_buffer(256)
            u32.GetClassNameW(hwnd, cbuf, 256)
            out.append((hwnd, cbuf.value, buf.value, bool(u32.IsWindowVisible(hwnd))))
        return True

    u32.EnumWindows(EnumWindowsProc(cb), 0)
    return out


p = subprocess.Popen([EXE], cwd=GAME)
pid = p.pid
print("started pid", pid)
seen = {}
clicked = False
for t in range(40):
    time.sleep(0.5)
    for hwnd, cls, txt, vis in collect():
        if hwnd not in seen:
            seen[hwnd] = 1
            print("[%.1fs] hwnd=%s class=%r vis=%s text=%r" % (t * 0.5, hwnd, cls, vis, txt))
            try:
                raw = txt.encode("gbk", "replace")
                print("        gbk:", raw.hex(), "-> cp932:", raw.decode("cp932", "replace"))
            except Exception as e:
                print("        enc err", e)
        if cls == "#32770" and not clicked and vis:
            u32.SendMessageW(hwnd, WM_COMMAND, IDYES, 0)
            clicked = True
            print("        -> sent IDYES to dialog")
    if clicked and t > 4:
        break
p.terminate()
time.sleep(0.5)
try:
    p.kill()
except Exception:
    pass
print("done")
