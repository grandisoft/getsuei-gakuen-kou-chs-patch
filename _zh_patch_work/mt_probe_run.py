# -*- coding: utf-8 -*-
"""多路机翻吞吐/质量实测：抽 200 句真实语料跑一遍。"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mt_engine import Engine  # noqa: E402

idx = json.load(open(os.path.join(HERE, 'script', 'index.json'), encoding='utf-8'))
seen, texts = set(), []
for r in idx:
    s = r['jp']
    if s in seen or not s.strip():
        continue
    seen.add(s)
    texts.append(s)

n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
sample = texts[:n]
t0 = time.time()
eng = Engine(cache='mt_cache_probe.jsonl', workers=12)
eng.run(sample, progress=lambda d, t, s: print('  %d/%d %s %.0fs' % (
    d, t, s, time.time() - t0), flush=True))
dt = time.time() - t0
ok = sum(1 for x in sample if eng.cache.get(x))
print('\ndone %d/%d in %.1fs  (%.1f 句/秒)  stat=%s'
      % (ok, len(sample), dt, len(sample) / dt, eng.stat))
for x in sample[:15]:
    print('JP:', x)
    print('ZH:', eng.cache.get(x))
