"""临时：启动游戏、点掉全屏询问，抓取整个屏幕若干张，用于查看版权/警告画面。"""
import ctypes, ctypes.wintypes as wt, subprocess, time, os
from PIL import Image  # noqa

GAME = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"
EXE = os.path.join(GAME, "Getsuei.exe")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_shots")

u32 = ctypes.WinDLL("user32", use_last_error=True)
g32 = ctypes.WinDLL("gdi32", use_last_error=True)
EnumWindowsProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)

os.makedirs(OUT, exist_ok=True)


def grab(path):
    w = u32.GetSystemMetrics(0)
    h = u32.GetSystemMetrics(1)
    hdc = u32.GetDC(0)
    mdc = g32.CreateCompatibleDC(hdc)
    bmp = g32.CreateCompatibleBitmap(hdc, w, h)
    g32.SelectObject(mdc, bmp)
    g32.BitBlt(mdc, 0, 0, w, h, hdc, 0, 0, 0x00CC0020)
    bi = ctypes.create_string_buffer(40)
    ctypes.memmove(bi, ctypes.byref(ctypes.c_int32(w)), 4)
    ctypes.memmove(ctypes.byref(bi, 4), ctypes.byref(ctypes.c_int32(h)), 4)
    ctypes.memmove(ctypes.byref(bi, 12), ctypes.byref(ctypes.c_int16(1)), 2)
    ctypes.memmove(ctypes.byref(bi, 14), ctypes.byref(ctypes.c_int16(32)), 2)
    buf = ctypes.create_string_buffer(w * h * 4)
    g32.GetDIBits(mdc, bmp, 0, h, buf, bi, 0)
    img = Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1).convert("RGB")
    img.save(path)
    g32.DeleteObject(bmp)
    g32.DeleteDC(mdc)
    u32.ReleaseDC(0, hdc)
    print("saved", path, img.size)


p = subprocess.Popen([EXE], cwd=GAME)
pid = p.pid
clicked = False
for t in range(30):
    time.sleep(0.5)
    if not clicked:
        def cb(hwnd, lp):
            global clicked
            w = wt.DWORD()
            u32.GetWindowThreadProcessId(hwnd, ctypes.byref(w))
            if w.value != pid:
                return True
            c = ctypes.create_unicode_buffer(64)
            u32.GetClassNameW(hwnd, c, 64)
            if c.value == "#32770" and u32.IsWindowVisible(hwnd):
                u32.SendMessageW(hwnd, 0x0111, 6, 0)
                print("dismissed dialog")
                clicked = True
            return True

        u32.EnumWindows(EnumWindowsProc(cb), 0)
        continue
    if t in (6, 10, 14, 18, 24):
        grab(os.path.join(OUT, "s%02d.png" % t))
p.terminate()
try:
    p.kill()
except Exception:
    pass
print("done")
