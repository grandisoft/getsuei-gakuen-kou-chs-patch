# -*- coding: utf-8 -*-
"""多端点单句并发吞吐测试。用法: mt_speed.py [N] [workers]"""
import json
import os
import sys
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mt_engine import _req, Bing  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
idx = json.load(open(os.path.join(HERE, 'script', 'index.json'), encoding='utf-8'))
seen, texts = set(), []
for r in idx:
    s = r['jp']
    if s in seen or not s.strip():
        continue
    seen.add(s)
    texts.append(s)

N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
W = int(sys.argv[2]) if len(sys.argv) > 2 else 32
sample = texts[:N]

b = Bing()
b._refresh()

HOSTS = ['translate.googleapis.com', 'translate.google.com',
         'clients5.google.com']


def g_one(pair):
    i, t = pair
    host = HOSTS[i % len(HOSTS)]
    url = ('https://%s/translate_a/single?client=gtx&sl=ja&tl=zh-CN&dt=t&q=%s'
           % (host, urllib.parse.quote(t)))
    d = json.loads(_req(url, timeout=25).decode('utf-8', 'replace'))
    return ''.join(x[0] for x in d[0] if x[0])


def b_one(t):
    url = ('https://www.bing.com/ttranslatev3?isVertical=1&&IG=%s'
           '&IID=translator.5028.1' % b.ig)
    body = urllib.parse.urlencode([('fromLang', 'ja'), ('to', 'zh-Hans'),
                                   ('token', b.token), ('key', b.key),
                                   ('text', t)])
    d = json.loads(_req(url, body, {
        'Referer': 'https://www.bing.com/translator',
        'Content-Type': 'application/x-www-form-urlencoded'
    }).decode('utf-8', 'replace'))
    return d[0]['translations'][0]['text']


def run(name, fn, items=None):
    items = sample if items is None else items
    t0 = time.time()
    errs = [0]

    def wrap(x):
        try:
            return fn(x)
        except Exception:
            errs[0] += 1
            return ''
    with ThreadPoolExecutor(W) as ex:
        out = list(ex.map(wrap, items))
    dt = time.time() - t0
    print('%-8s W=%-3d %5.1fs  %5.1f 句/秒  ok=%d err=%d'
          % (name, W, dt, len(sample) / dt, sum(1 for x in out if x), errs[0]))
    print('   ', out[:3])


if __name__ == '__main__':
    run('google', g_one, list(enumerate(sample)))
    time.sleep(1)
    run('bing', b_one)
