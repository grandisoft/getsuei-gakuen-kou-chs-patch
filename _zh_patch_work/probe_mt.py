# -*- coding: utf-8 -*-
"""多路机翻通道探测（代理从环境变量 MT_PROXY 读取）"""
import json, os, re, sys, time, urllib.parse, urllib.request

UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
SRC = '今日はいい天気ですね。彼女は学校へ行かなかった。'

_px = os.environ.get('MT_PROXY', '').strip()
if _px:
    _handler = urllib.request.ProxyHandler({'http': _px, 'https': _px})
    OPENER = urllib.request.build_opener(_handler)
else:
    OPENER = urllib.request.build_opener()


def req(url, data=None, hdr=None, timeout=15):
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
    r = urllib.request.Request(url, data=body, headers=h)
    with OPENER.open(r, timeout=timeout) as resp:
        return resp.read().decode('utf-8', 'replace')


def t_google():
    q = urllib.parse.quote(SRC)
    r = req('https://translate.googleapis.com/translate_a/single'
            '?client=gtx&sl=ja&tl=zh-CN&dt=t&q=' + q)
    d = json.loads(r)
    return ''.join(x[0] for x in d[0] if x[0])


def t_transmart():
    b = {
        'header': {'fn': 'auto_translation',
                   'client_key': 'browser-chrome-120.0.0-Windows 10',
                   'user': 'probe'},
        'type': 'plain', 'model_category': 'normal',
        'source': {'lang': 'jp', 'text_list': [SRC]},
        'target': {'lang': 'zh'},
    }
    r = req('https://transmart.qq.com/api/imt', b,
            {'Referer': 'https://transmart.qq.com/zh-CN/index',
             'Origin': 'https://transmart.qq.com'})
    return json.loads(r).get('auto_translation')


def t_bing():
    html = req('https://www.bing.com/translator')
    m = re.search(r'params_AbusePreventionHelper\s*=\s*\[(\d+),"([^"]+)"', html)
    ig = re.search(r'IG:"([^"]+)"', html)
    if not m:
        return 'NO_TOKEN(%d bytes)' % len(html)
    url = ('https://www.bing.com/ttranslatev3?isVertical=1&&IG=%s'
           '&IID=translator.5028.1' % (ig.group(1) if ig else ''))
    d = urllib.parse.urlencode({'fromLang': 'ja', 'to': 'zh-Hans',
                                'text': SRC, 'token': m.group(2),
                                'key': m.group(1)})
    r = req(url, d, {'Referer': 'https://www.bing.com/translator',
                     'Content-Type': 'application/x-www-form-urlencoded'})
    return json.loads(r)[0]['translations'][0]['text']


def t_youdao():
    import hashlib
    if not hasattr(t_youdao, '_aes'):
        return 'need AES decrypt (skip)'
    return ''


def t_sogou():
    url = ('https://fanyi.sogou.com/api/transpc/text/result')
    b = {'from': 'ja', 'to': 'zh-CHS', 'text': SRC,
         'uuid': '5e0c9e2b8f0a4c1e9a3c', 'client': 'pc',
         'fr': 'browser_pc', 'needQc': 1, 's': 'probe'}
    r = req(url, b, {'Referer': 'https://fanyi.sogou.com/'})
    d = json.loads(r)
    return d.get('data', {}).get('translate', {}).get('dit', '') or str(d)[:120]


CASES = [('google', t_google), ('transmart', t_transmart),
         ('bing', t_bing), ('sogou', t_sogou)]

if __name__ == '__main__':
    for name, fn in CASES:
        t = time.time()
        try:
            out = fn()
            print('[OK ] %-10s %5.2fs %s' % (name, time.time() - t, str(out)[:120]))
        except Exception as e:
            print('[ERR] %-10s %5.2fs %s: %s' % (name, time.time() - t,
                                                type(e).__name__, str(e)[:90]))
