import os
import re

ROOT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"
DATA = os.path.join(ROOT, "data")

JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff\u3000-\u303f\uff01-\uff60]")
RUN = re.compile(r"(?:[\u3040-\u30ff\u4e00-\u9fff\u3000-\u303f\uff01-\uff60]\u0000){4,}")

def utf16_runs(data):
    # Interpret as UTF-16LE and look for runs of Japanese BMP chars.
    try:
        s = data.decode("utf-16le", errors="ignore")
    except Exception:
        return []
    out = []
    for m in re.finditer(r"[\u3040-\u30ff\u4e00-\u9fff\u3000-\u303f\uff01-\uff60]{4,}", s):
        t = m.group()
        if len(JP.findall(t)) >= 4:
            out.append(t)
    return out

print("### jpn_idlist.txt Japanese lines")
p = os.path.join(DATA, r"text\jpn\jpn_idlist.txt")
s = open(p, "rb").read().decode("utf-16le", errors="replace")
lines = [ln for ln in s.splitlines() if JP.search(ln)]
print("total lines:", len(s.splitlines()), "japanese lines:", len(lines))
for ln in lines[:40]:
    print("   ", ln[:200])

print("### scanning files for UTF-16LE Japanese runs")
hits = []
for dirpath, dirnames, filenames in os.walk(DATA):
    for fn in filenames:
        p = os.path.join(dirpath, fn)
        try:
            sz = os.path.getsize(p)
            if sz > 80 * 1024 * 1024:
                continue
            with open(p, "rb") as f:
                data = f.read()
        except Exception:
            continue
        runs = utf16_runs(data)
        if runs:
            hits.append((os.path.relpath(p, ROOT), len(runs), runs[:6]))

for rel, n, samples in hits[:120]:
    print("=" * 70)
    print(rel, "runs=", n)
    for t in samples:
        print("   ", t[:160].replace("\x00", ""))

print("total files with UTF-16LE Japanese:", len(hits))

print("### scanning executable")
p = os.path.join(ROOT, "Getsuei.exe")
data = open(p, "rb").read()
runs = utf16_runs(data)
print("exe runs:", len(runs))
for t in runs[:40]:
    print("   ", t[:160])
