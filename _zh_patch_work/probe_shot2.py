"""临时：以窗口模式启动（点“否”），用 PrintWindow(PW_RENDERFULLCONTENT) 抓主窗口画面。"""
import ctypes, ctypes.wintypes as wt, subprocess, time, os
from PIL import Image

GAME = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"
EXE = os.path.join(GAME, "Getsuei.exe")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_shots")
os.makedirs(OUT, exist_ok=True)

u32 = ctypes.WinDLL("user32", use_last_error=True)
g32 = ctypes.WinDLL("gdi32", use_last_error=True)
EnumWindowsProc = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)


def find_main(pid):
    res = []

    def cb(hwnd, lp):
        w = wt.DWORD()
        u32.GetWindowThreadProcessId(hwnd, ctypes.byref(w))
        if w.value != pid:
            return True
        c = ctypes.create_unicode_buffer(64)
        u32.GetClassNameW(hwnd, c, 64)
        if c.value.startswith('月英') and u32.IsWindowVisible(hwnd):
            res.append(hwnd)
        return True

    u32.EnumWindows(EnumWindowsProc(cb), 0)
    return res[0] if res else None


def printwindow(hwnd, path):
    r = wt.RECT()
    u32.GetClientRect(hwnd, ctypes.byref(r))
    w, h = r.right - r.left, r.bottom - r.top
    if w <= 0 or h <= 0:
        print("bad size", w, h)
        return
    hdc = u32.GetDC(hwnd)
    mdc = g32.CreateCompatibleDC(hdc)
    bmp = g32.CreateCompatibleBitmap(hdc, w, h)
    g32.SelectObject(mdc, bmp)
    ok = u32.PrintWindow(hwnd, mdc, 2)
    bi = ctypes.create_string_buffer(40)
    ctypes.memmove(bi, ctypes.byref(ctypes.c_int32(w)), 4)
    ctypes.memmove(ctypes.byref(bi, 4), ctypes.byref(ctypes.c_int32(h)), 4)
    ctypes.memmove(ctypes.byref(bi, 12), ctypes.byref(ctypes.c_int16(1)), 2)
    ctypes.memmove(ctypes.byref(bi, 14), ctypes.byref(ctypes.c_int16(32)), 2)
    buf = ctypes.create_string_buffer(w * h * 4)
    g32.GetDIBits(mdc, bmp, 0, h, buf, bi, 0)
    img = Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1).convert("RGB")
    img.save(path)
    ext = img.convert("L").getextrema()
    print("saved %s %s printwindow=%s luma=%s" % (os.path.basename(path), img.size, ok, ext))
    g32.DeleteObject(bmp)
    g32.DeleteDC(mdc)
    u32.ReleaseDC(hwnd, hdc)


p = subprocess.Popen([EXE], cwd=GAME)
pid = p.pid
clicked = False
hwnd = None
for t in range(40):
    time.sleep(0.5)
    if not clicked:
        def cb2(w_, lp):
            global clicked
            w = wt.DWORD()
            u32.GetWindowThreadProcessId(w_, ctypes.byref(w))
            if w.value != pid:
                return True
            c = ctypes.create_unicode_buffer(64)
            u32.GetClassNameW(w_, c, 64)
            if c.value == "#32770" and u32.IsWindowVisible(w_):
                u32.SendMessageW(w_, 0x0111, 7, 0)  # IDNO = 否 (窗口模式)
                print("chose NO (windowed)")
                clicked = True
            return True

        u32.EnumWindows(EnumWindowsProc(cb2), 0)
        continue
    if hwnd is None:
        hwnd = find_main(pid)
        if hwnd:
            print("main hwnd", hwnd)
    if hwnd:
        if t in (3, 6, 9, 12, 15, 20, 26, 32):
            printwindow(hwnd, os.path.join(OUT, "w%02d.png" % t))
p.terminate()
try:
    p.kill()
except Exception:
    pass
print("done")
