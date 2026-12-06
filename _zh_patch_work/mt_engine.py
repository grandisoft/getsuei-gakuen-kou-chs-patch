# -*- coding: utf-8 -*-
"""多路并发机翻引擎：google / bing / youdao，带缓存、限速、失败转移。

用法（作为库）：
    from mt_engine import Engine
    eng = Engine()
    eng.run(list_of_japanese, progress=print)   # -> dict[jp] = zh
"""
import base64
import hashlib
import json
import os
import queue
import random
import re
import threading
import time
import urllib.parse
import urllib.request

UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
HERE = os.path.dirname(os.path.abspath(__file__))

_px = os.environ.get('MT_PROXY', '').strip()
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler(
    {'http': _px, 'https': _px})) if _px else urllib.request.build_opener()


def _req(url, data=None, hdr=None, timeout=20):
    h = {'User-Agent': UA}
    if hdr:
        h.update(hdr)
    body = None
    if data is not None:
        if isinstance(data, (dict, list)):
            body = json.dumps(data, ensure_ascii=False).encode('utf-8')
            h.setdefault('Content-Type', 'application/json;charset=UTF-8')
        elif isinstance(data, str):
            body = data.encode('utf-8')
        else:
            body = data
    with OPENER.open(urllib.request.Request(url, data=body, headers=h),
                     timeout=timeout) as r:
        return r.read()


# ---------------------------------------------------------------- google
def google_batch(texts):
    """translate_a/single 支持多 q，返回等长列表。"""
    parts = '&'.join('q=' + urllib.parse.quote(t) for t in texts)
    url = ('https://translate.googleapis.com/translate_a/single'
           '?client=gtx&sl=ja&tl=zh-CN&dt=t&' + parts)
    raw = _req(url)
    d = json.loads(raw.decode('utf-8', 'replace'))
    if len(texts) == 1:
        return [''.join(x[0] for x in d[0] if x[0])]
    out = []
    for blk in d:
        out.append(''.join(x[0] for x in blk if x[0])
                   if isinstance(blk, list) else '')
    return out


# ---------------------------------------------------------------- bing
class Bing(object):
    def __init__(self):
        self.key = self.token = self.ig = None
        self.lock = threading.Lock()
        self.ts = 0

    def _refresh(self):
        html = _req('https://www.bing.com/translator').decode('utf-8', 'replace')
        m = re.search(r'params_AbusePreventionHelper\s*=\s*\[(\d+),"([^"]+)"', html)
        if not m:
            raise RuntimeError('bing token not found')
        ig = re.search(r'IG:"([^"]+)"', html)
        self.key, self.token = m.group(1), m.group(2)
        self.ig = ig.group(1) if ig else ''
        self.ts = time.time()

    def batch(self, texts):
        with self.lock:
            if not self.token or time.time() - self.ts > 600:
                self._refresh()
            key, token, ig = self.key, self.token, self.ig
        url = ('https://www.bing.com/ttranslatev3?isVertical=1&&IG=%s'
               '&IID=translator.5028.1' % ig)
        pairs = [('fromLang', 'ja'), ('to', 'zh-Hans'),
                 ('token', token), ('key', key)]
        for t in texts:
            pairs.append(('text', t))
        body = urllib.parse.urlencode(pairs)
        raw = _req(url, body, {'Referer': 'https://www.bing.com/translator',
                               'Content-Type': 'application/x-www-form-urlencoded'})
        d = json.loads(raw.decode('utf-8', 'replace'))
        return [x['translations'][0]['text'] for x in d]


# ---------------------------------------------------------------- youdao
_YD_KEY = hashlib.md5(
    b'ydsecret://query/key/B*RGygVywfNBwpmBaZg*WT7SIOUP2T0C9WHMZN39j^DAda'
    b'ZhAnxvGcCY6VYFwnHl').digest()
_YD_IV = hashlib.md5(
    b'ydsecret://query/iv/C@lZe2YzHtZ2CYgaXKSVfsb7Y4QWHjITPPQofnVp7wbFh5'
    b'gd8vZhnYhW2hpBjWzJ').digest()


def youdao_one(text):
    from Crypto.Cipher import AES
    ts = str(int(time.time() * 1000))
    sign = hashlib.md5(('client=fanyideskweb&mysticTime=%s&product=webfanyi'
                        '&key=fsdsogkndfokasodnaso' % ts).encode()).hexdigest()
    body = urllib.parse.urlencode({
        'i': text, 'from': 'ja', 'to': 'zh-CHS', 'domain': '0',
        'dictResult': 'true', 'keyid': 'webfanyi', 'sign': sign,
        'client': 'fanyideskweb', 'product': 'webfanyi', 'appVersion': '1.0.0',
        'vendor': 'web', 'pointParam': 'client,mysticTime,product',
        'mysticTime': ts, 'keyfrom': 'fanyi.web',
    })
    raw = _req('https://fanyi.youdao.com/translate', body,
               {'Referer': 'https://fanyi.youdao.com/',
                'Content-Type': 'application/x-www-form-urlencoded'})
    txt = raw.decode('utf-8', 'replace').strip()
    if not txt or txt[0] == '<':
        raise RuntimeError('youdao rejected (html)')
    c = AES.new(_YD_KEY, AES.MODE_CBC, _YD_IV)
    plain = c.decrypt(base64.b64decode(txt)).decode('utf-8', 'replace')
    plain = plain[:-_pad(plain)].rstrip('\x00')
    d = json.loads(plain)
    if d.get('code') != 0:
        raise RuntimeError('youdao code=%s' % d.get('code'))
    return ''.join(seg.get('tgt', '') for seg in d['translateResult'][0])


def _pad(s):
    for i in range(1, 17):
        if s[-i] == '\x10':
            continue
        return ord(s[-1]) if 0 < ord(s[-1]) <= 16 else 0
    return 0


# ---------------------------------------------------------------- engine
class Engine(object):
    def __init__(self, cache='mt_cache.jsonl', workers=12):
        self.cache_path = os.path.join(HERE, cache)
        self.cache = {}
        if os.path.exists(self.cache_path):
            for line in open(self.cache_path, encoding='utf-8'):
                line = line.strip()
                if not line:
                    continue
                try:
                    r = json.loads(line)
                    self.cache[r['jp']] = r['zh']
                except Exception:
                    pass
        self.workers = workers
        self.lock = threading.Lock()
        self.fh = open(self.cache_path, 'a', encoding='utf-8')
        self.bing = Bing()
        self.stat = {'google': 0, 'bing': 0, 'youdao': 0, 'fail': 0}

    def _record(self, jp, zh):
        self.cache[jp] = zh
        with self.lock:
            self.fh.write(json.dumps({'jp': jp, 'zh': zh}, ensure_ascii=False) + '\n')
            self.fh.flush()

    def translate_one(self, jp, tries=4):
        if jp in self.cache:
            return self.cache[jp]
        order = ['google', 'bing', 'youdao']
        random.shuffle(order)
        for i in range(tries):
            ch = order[i % 3]
            try:
                if ch == 'google':
                    zh = google_batch([jp])[0]
                elif ch == 'bing':
                    zh = self.bing.batch([jp])[0]
                else:
                    zh = youdao_one(jp)
                zh = (zh or '').strip()
                if not zh:
                    raise RuntimeError('empty')
                with self.lock:
                    self.stat[ch] += 1
                self._record(jp, zh)
                return zh
            except Exception:
                time.sleep(0.6 + random.random())
        with self.lock:
            self.stat['fail'] += 1
        return None

    def run(self, texts, batch=8, progress=None, log_every=200):
        todo = [t for t in texts if t not in self.cache]
        total = len(todo)
        done = [0]
        q = queue.Queue()
        for i in range(0, total, batch):
            q.put(todo[i:i + batch])

        def worker(ch):
            while True:
                try:
                    chunk = q.get_nowait()
                except queue.Empty:
                    return
                if ch == 'google':
                    try:
                        outs = google_batch(chunk)
                        for jp, zh in zip(chunk, outs):
                            zh = (zh or '').strip()
                            if zh:
                                self._record(jp, zh)
                                with self.lock:
                                    self.stat['google'] += 1
                            else:
                                self.translate_one(jp)
                    except Exception:
                        for jp in chunk:
                            self.translate_one(jp)
                elif ch == 'bing':
                    try:
                        outs = self.bing.batch(chunk)
                        for jp, zh in zip(chunk, outs):
                            zh = (zh or '').strip()
                            if zh:
                                self._record(jp, zh)
                                with self.lock:
                                    self.stat['bing'] += 1
                            else:
                                self.translate_one(jp)
                    except Exception:
                        for jp in chunk:
                            self.translate_one(jp)
                else:
                    for jp in chunk:
                        self.translate_one(jp)
                with self.lock:
                    done[0] += len(chunk)
                    if progress and done[0] % log_every < batch:
                        progress(done[0], total, dict(self.stat))

        n_g, n_b = max(2, self.workers // 3), max(2, self.workers // 3)
        n_y = max(1, self.workers - n_g - n_b)
        ths = ([threading.Thread(target=worker, args=('google',)) for _ in range(n_g)] +
               [threading.Thread(target=worker, args=('bing',)) for _ in range(n_b)] +
               [threading.Thread(target=worker, args=('youdao',)) for _ in range(n_y)])
        for t in ths:
            t.start()
        for t in ths:
            t.join()
        return {t: self.cache.get(t) for t in texts}


if __name__ == '__main__':
    eng = Engine()
    sample = ['今日はいい天気ですね。', '彼女は学校へ行かなかった。',
              'お前、何をしているんだ？', 'ハザードが町を襲った。']
    r = eng.run(sample, progress=lambda d, t, s: print(d, t, s))
    for k, v in r.items():
        print(k, '->', v)
    print(eng.stat)
