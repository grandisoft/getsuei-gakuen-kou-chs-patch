# -*- coding: utf-8 -*-
"""导出「不在 _state.json 里」的包的对照，并补出 polish 队列。

有些包（如 text_10_3-10、text_20_*）的译文只存在于 batches/ 或 tm.json，
ui_zh/_state.json 中没有它们，proof.py / polish_queue.py 会得到 0 条。

    python proof_pair.py --pack text_10_3-10      # review/<pack>.txt + polish/queue_<pack>.json
    python proof_pair.py --pack text_10_3-10 --len  # 额外列出每行日文长度
"""
import argparse
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def load_all():
    idx = json.load(open(os.path.join(HERE, 'script', 'index.json'), encoding='utf-8'))
    p2 = os.path.join(HERE, 'script', 'index2.json')
    if os.path.exists(p2):
        idx = idx + json.load(open(p2, encoding='utf-8'))
    tr = json.load(open(os.path.join(HERE, 'tm.json'), encoding='utf-8'))
    bdir = os.path.join(HERE, 'batches')
    for fn in sorted(os.listdir(bdir)):
        if fn.endswith('.json'):
            try:
                d = json.load(open(os.path.join(bdir, fn), encoding='utf-8'))
            except Exception:
                continue
            for k, v in d.items():
                if v and not tr.get(k):
                    tr[k] = v
    return idx, tr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pack', required=True)
    ap.add_argument('--len', action='store_true')
    args = ap.parse_args()

    idx, tr = load_all()
    rows, seen = [], set()
    for r in idx:
        if os.path.splitext(os.path.basename(r['pac']))[0] != args.pack:
            continue
        if r['jp'] in seen:
            continue
        seen.add(r['jp'])
        rows.append(r['jp'])

    out = ['# %s  %d 条（来源：index 顺序 + batches/tm 译文）\n' % (args.pack, len(rows))]
    for i, jp in enumerate(rows, 1):
        zh = tr.get(jp, '')
        out.append('[%03d] %s' % (i, jp.replace('\r\n', ' \u23ce ')))
        out.append('      %s\n' % (zh.replace('\r\n', ' \u23ce ') if zh else '（无译文）'))
    os.makedirs(os.path.join(HERE, 'review'), exist_ok=True)
    path = os.path.join(HERE, 'review', args.pack + '.txt')
    open(path, 'w', encoding='utf-8').write('\n'.join(out))
    print(path, len(rows), '条')

    os.makedirs(os.path.join(HERE, 'polish'), exist_ok=True)
    qp = os.path.join(HERE, 'polish', 'queue_pack_%s.json' % args.pack)
    json.dump(rows, open(qp, 'w', encoding='utf-8'), ensure_ascii=False)
    print(qp)

    if args.len:
        for i, jp in enumerate(rows, 1):
            print('%3d | %s' % (i, ' || '.join(
                '%s(%d)' % (r, len(r)) for r in jp.replace('\r\n', '\n').split('\n'))))


if __name__ == '__main__':
    main()
