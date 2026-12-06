# -*- coding: utf-8 -*-
"""批量机翻流水线：ruby/术语占位 -> 多路并发 -> 还原 -> 长度适配 -> 状态表。

用法:
    python mt_fill.py --limit 500
    python mt_fill.py --pacs text_00_0-02 text_00_03
    python mt_fill.py --all
"""
import argparse
import json
import os
import re
import sys
import threading
import time
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mt_engine import Bing, _req  # noqa: E402

HOSTS = ['translate.googleapis.com', 'translate.google.com', 'clients5.google.com']
RUBY_RE = re.compile(r'<ruby>.*?<(.+?)/ruby>')
TAG = '⟨%d⟩'
PATS = []


def load_base():
    tm = json.load(open(os.path.join(HERE, 'tm.json'), encoding='utf-8'))
    bdir = os.path.join(HERE, 'batches')
    for fn in sorted(os.listdir(bdir)):
        if fn.endswith('.json'):
            try:
                tm.update(json.load(open(os.path.join(bdir, fn), encoding='utf-8')))
            except Exception as e:
                print('skip', fn, e)
    return tm


def load_gloss():
    g = json.load(open(os.path.join(HERE, 'gloss.json'), encoding='utf-8'))
    nl = json.load(open(os.path.join(HERE, 'names_line.json'), encoding='utf-8'))
    table = {}
    table.update(g.get('terms', {}))
    table.update(g.get('names', {}))
    pats = [(re.compile(a), b) for a, b in g.get('patterns', [])]
    return table, nl, pats


class Translator(object):
    def __init__(self, workers=28):
        self.bing = Bing()
        self.bing._refresh()
        self.workers = workers
        self.lock = threading.Lock()
        self.i = 0
        self.stat = {'bing': 0, 'google': 0, 'err': 0}
        self.cache = {}
        cp = os.path.join(HERE, 'mt_lines.jsonl')
        if os.path.exists(cp):
            for line in open(cp, encoding='utf-8'):
                line = line.strip()
                if line:
                    try:
                        r = json.loads(line)
                        self.cache[r['jp']] = r['zh']
                    except Exception:
                        pass
        self.fh = open(cp, 'a', encoding='utf-8')

    def _save(self, jp, zh):
        self.cache[jp] = zh
        with self.lock:
            self.fh.write(json.dumps({'jp': jp, 'zh': zh}, ensure_ascii=False) + '\n')
            self.fh.flush()

    def _bing(self, t):
        url = ('https://www.bing.com/ttranslatev3?isVertical=1&&IG=%s'
               '&IID=translator.5028.1' % self.bing.ig)
        body = urllib.parse.urlencode([
            ('fromLang', 'ja'), ('to', 'zh-Hans'),
            ('token', self.bing.token), ('key', self.bing.key), ('text', t)])
        d = json.loads(_req(url, body, {
            'Referer': 'https://www.bing.com/translator',
            'Content-Type': 'application/x-www-form-urlencoded'
        }).decode('utf-8', 'replace'))
        return d[0]['translations'][0]['text']

    def _google(self, t, idx):
        host = HOSTS[idx % len(HOSTS)]
        url = ('https://%s/translate_a/single?client=gtx&sl=ja&tl=zh-CN&dt=t&q=%s'
               % (host, urllib.parse.quote(t)))
        d = json.loads(_req(url).decode('utf-8', 'replace'))
        return ''.join(x[0] for x in d[0] if x[0])

    def one(self, jp, prefer='bing'):
        if jp in self.cache:
            return self.cache[jp]
        with self.lock:
            self.i += 1
            n = self.i
        order = ['bing', 'google'] if prefer == 'bing' else ['google', 'bing']
        last = None
        for attempt in range(4):
            ch = order[attempt % 2]
            try:
                zh = self._bing(jp) if ch == 'bing' else self._google(jp, n)
                zh = (zh or '').strip()
                if not zh:
                    raise RuntimeError('empty')
                with self.lock:
                    self.stat[ch] += 1
                self._save(jp, zh)
                return zh
            except Exception as e:
                last = e
                if ch == 'bing':
                    try:
                        self.bing._refresh()
                    except Exception:
                        pass
                time.sleep(0.4 + 0.4 * attempt)
        with self.lock:
            self.stat['err'] += 1
        return None


# ---------------------------------------------------------------- 文本处理
MT_NOISE = [
    re.compile(r'[（(]视具体语境而定[）)]'),
    re.compile(r'[（(]根据语境[^）)]*[）)]'),
    re.compile(r'[（(]译注[^）)]*[）)]'),
    re.compile(r'她/他/他们'),
    re.compile(r'他/她'),
]
HALF2FULL = {'?': '？', '!': '！', ',': '，', ':': '：', ';': '；'}


def common_fix(z):
    for p in MT_NOISE:
        z = p.sub('', z)
    z = z.replace('味增', '味噌').replace('成程', '原来如此')
    z = z.replace('\u00a0', ' ')
    z = re.sub(r'[ \t]{2,}', ' ', z)
    return z.strip()


def protect(text, table):
    """ruby 与术语/人名 -> 占位符。"""
    mapping = {}
    items = []

    def add(orig, val):
        tag = TAG % len(items)
        items.append((tag, orig, val))
        mapping[tag] = val
        return tag

    # 逐字强调型 ruby（注音为「・」）去掉标记，让文字参与翻译
    text = re.sub(r'<ruby>(.+?)<・/ruby>', r'\1', text)

    # ruby 整体保护（原文照搬）
    def rb(m):
        return add(m.group(0), m.group(0))
    text = RUBY_RE.sub(rb, text)

    for rx, rep in PATS:
        text = rx.sub(rep, text)

    # 术语/人名，长的优先
    for k in sorted((k for k in table if k in text), key=len, reverse=True):
        tag = add(k, table[k])
        text = text.replace(k, tag)
    return text, mapping


def restore(text, mapping):
    text = re.sub(r'⟨\s*(\d+)\s*⟩', lambda m: mapping.get(
        TAG % int(m.group(1)), m.group(0)), text)
    text = re.sub(r'〈\s*(\d+)\s*〉', lambda m: mapping.get(
        TAG % int(m.group(1)), m.group(0)), text)
    text = re.sub(r'<\s*(\d+)\s*>', lambda m: mapping.get(
        TAG % int(m.group(1)), m.group(0)), text)
    for tag, val in mapping.items():
        text = text.replace(tag, val)
    return text


def leftovers(text):
    return re.findall(r'[⟨〈][^⟩〉]{0,6}[⟩〉]', text)


def fit(zh, maxlen):
    """把译文压到 maxlen 个 UTF-16 单元以内。"""
    if len(zh) <= maxlen:
        return zh, False
    z = zh
    for pat in ['\u3000', ' ']:
        z = z.replace(pat, '')
        if len(z) <= maxlen:
            return z, True
    for pat in ['。', '，', '、', '…', '～', '！', '？']:
        if len(z) > maxlen and z.endswith(pat):
            z = z[:-1]
    if len(z) <= maxlen:
        return z, True
    for w in ['真是', '真的', '非常', '实在', '已经', '这个', '那个']:
        while len(z) > maxlen and w in z:
            z = z.replace(w, '', 1)
        if len(z) <= maxlen:
            return z, True
    return z[:maxlen], True


def split_lines(s):
    if '\r\n' in s:
        return s.split('\r\n'), '\r\n'
    return s.split('\n'), '\n'


BREAK_AFTER = '。，、！？…～」』）'


def resplit(zh, lens):
    """按原各行的长度比例把整段译文切成 len(lens) 段，尽量落在标点后。"""
    n = len(lens)
    if n <= 1:
        return [zh]
    total = sum(lens) or n
    cuts, acc = [], 0
    for i in range(n - 1):
        acc += lens[i]
        cuts.append(int(round(len(zh) * acc / total)))
    out, prev = [], 0
    for k, c in enumerate(cuts):
        remaining = n - 1 - k           # 后面还要切几刀
        hi = len(zh) - remaining - 1
        best = None
        for d in range(0, 9):
            for cand in (c + d, c - d):
                if prev + 1 <= cand <= hi and zh[cand - 1] in BREAK_AFTER:
                    best = cand
                    break
            if best is not None:
                break
        if best is None:
            best = min(max(c, prev + 1), hi)
        out.append(zh[prev:best])
        prev = best
    out.append(zh[prev:])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pacs', nargs='*')
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--workers', type=int, default=28)
    ap.add_argument('--dry', action='store_true')
    args = ap.parse_args()

    idx = json.load(open(os.path.join(HERE, 'script', 'index.json'), encoding='utf-8'))
    extra = os.path.join(HERE, 'script', 'index2.json')
    if os.path.exists(extra):
        add = json.load(open(extra, encoding='utf-8'))
        idx = idx + add
        print('  补充语料 %d 条（共 %d）' % (len(add), len(idx)))
    tm = load_base()
    table, nl, pats = load_gloss()
    global PATS
    PATS = pats

    outdir = os.path.join(HERE, 'ui_zh')
    os.makedirs(outdir, exist_ok=True)
    state_path = os.path.join(outdir, '_state.json')
    state = json.load(open(state_path, encoding='utf-8')) if os.path.exists(state_path) else {}

    todo = []
    seen = set()
    for r in idx:
        s = r['jp']
        if s in tm or s in state or s in seen:
            continue
        if args.pacs and r['pac'] not in args.pacs:
            continue
        if not s.strip():
            continue
        seen.add(s)
        todo.append(s)
    if args.limit:
        todo = todo[:args.limit]
    print('待译 %d 条（已译 %d）' % (len(todo), len(tm)))
    if args.dry or not todo:
        return

    direct = {}
    core = []
    for s in todo:
        m = re.fullmatch(r'(\s*)【([^】]*)】(\s*)', s)
        if m and m.group(2) in nl:
            direct[s] = m.group(1) + '【' + nl[m.group(2)] + '】' + m.group(3)
        else:
            core.append(s)
    print('  人名行直译 %d 条，需机翻 %d 条' % (len(direct), len(core)))

    tr = Translator(args.workers)
    result = {}
    cut_n = 0
    miss = 0
    BATCH = int(os.environ.get('MT_BATCH', '400'))
    BAD = re.compile(r'^(\s*)【([^】]*)】(\s*)$')

    def tl(keys, label):
        need = [k for k in keys if k not in tr.cache]
        if not need:
            print('  %s：全部命中缓存' % label, flush=True)
            return
        t0 = time.time()
        with ThreadPoolExecutor(args.workers) as ex:
            list(ex.map(tr.one, need))
        with tr.lock:
            print('  %s：%d 条 %.0fs %s' % (label, len(need), time.time() - t0,
                                            dict(tr.stat)), flush=True)

    def line_zh(ln):
        prot, mp = protect(ln, table)
        zh = tr.cache.get(prot)
        if not zh:
            return None
        return common_fix(restore(zh, mp)).replace('\r', '')

    for bi in range(0, len(core), BATCH):
        chunk = core[bi:bi + BATCH]
        whole = {s: protect(s, table) for s in chunk}
        tl([whole[s][0] for s in chunk], '整条 %d-%d' % (bi, bi + len(chunk)))
        second, seen2 = [], set()
        for s in chunk:
            lines_s, sep = split_lines(s)
            prot, mp = whole[s]
            zh = tr.cache.get(prot)
            if not zh:
                for ln in lines_s:
                    if ln.strip() and not BAD.match(ln):
                        p2 = protect(ln, table)[0]
                        if p2 not in seen2:
                            seen2.add(p2)
                            second.append(p2)
                continue
            zh = common_fix(restore(zh, mp))
            parts = re.split(r'\s*\r?\n\s*', zh)
            if len(parts) != len(lines_s):
                parts = resplit(zh.replace('\n', '').replace('\r', ''),
                                [len(x) for x in lines_s])
            out = []
            for ln, pt in zip(lines_s, parts):
                if not ln.strip():
                    out.append('')
                    continue
                if BAD.match(ln):
                    nm = ln.strip()[1:-1]
                    out.append('【' + nl[nm] + '】' if nm in nl else ln)
                    continue
                if leftovers(pt):
                    miss += 1
                z, cut = fit(pt.strip(), len(ln))
                cut_n += 1 if cut else 0
                out.append(z)
            result[s] = sep.join(out)

        tl(second, '  兜底')
        for s in chunk:
            if s in result:
                continue
            lines_s, sep = split_lines(s)
            out, ok = [], True
            for ln in lines_s:
                if not ln.strip():
                    out.append('')
                    continue
                if BAD.match(ln):
                    nm = ln.strip()[1:-1]
                    out.append('【' + nl[nm] + '】' if nm in nl else ln)
                    continue
                txt = line_zh(ln)
                if txt is None:
                    ok = False
                    break
                txt = txt.strip()
                if leftovers(txt):
                    miss += 1
                z, cut = fit(txt, len(ln))
                cut_n += 1 if cut else 0
                out.append(z)
            if ok:
                result[s] = sep.join(out)

        state.update(result)
        json.dump(state, open(state_path, 'w', encoding='utf-8'),
                  ensure_ascii=False, indent=0)
        print('  >> 进度 %d/%d 条（压缩 %d，占位残留 %d）'
              % (min(bi + BATCH, len(core)), len(core), cut_n, miss), flush=True)

    state.update(direct)
    json.dump(state, open(state_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('完成 %d 条（长度压缩 %d，占位残留 %d），累计 %d'
          % (len(result), cut_n, miss, len(state)))
    print('stat', tr.stat)


if __name__ == '__main__':
    main()
