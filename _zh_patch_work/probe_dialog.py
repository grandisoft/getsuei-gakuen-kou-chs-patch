"""临时：启动游戏，读取全屏询问弹窗内所有子控件文本，确认署名与换行。"""
import ctypes, ctypes.wintypes as wt, subprocess, time, os

GAME = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"
EXE = os.path.join(GAME, "Getsuei.exe")
u32 = ctypes.WinDLL("user32", use_last_error=True)
EnumWindowsProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
EnumChildProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
pid = None


def texts(hwnd):
    out = []

    def cb(ch, lp):
        n = u32.GetWindowTextLengthW(ch)
        b = ctypes.create_unicode_buffer(n + 1)
        u32.GetWindowTextW(ch, b, n + 1)
        c2 = ctypes.create_unicode_buffer(64)
        u32.GetClassNameW(ch, c2, 64)
        out.append((c2.value, b.value))
        return True

    u32.EnumChildWindows(hwnd, EnumChildProc(cb), 0)
    return out


p = subprocess.Popen([EXE], cwd=GAME)
pid = p.pid
time.sleep(1.5)
found = []


def top(hwnd, lp):
    w = wt.DWORD()
    u32.GetWindowThreadProcessId(hwnd, ctypes.byref(w))
    if w.value == pid:
        c = ctypes.create_unicode_buffer(64)
        u32.GetClassNameW(hwnd, c, 64)
        if c.value == "#32770":
            t = ctypes.create_unicode_buffer(256)
            u32.GetWindowTextW(hwnd, t, 256)
            kids = texts(hwnd)
            if any(k[0] == "Static" for k in kids) or kids:
                found.append((t.value, kids))
    return True


u32.EnumWindows(EnumWindowsProc(top), 0)
for title, kids in found:
    print("dialog title:", repr(title))
    for cls, tx in kids:
        print("   %-10s %r" % (cls, tx))
p.terminate()
try:
    p.kill()
except Exception:
    pass
print("done")
