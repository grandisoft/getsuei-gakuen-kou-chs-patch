# -*- coding: utf-8 -*-
"""dry-run：检测哪些包的产物已经落后于当前译文表（只算 atf，不建字体）。

用法:
    python dry_stale.py [--fix-list stale.txt]
"""
import argparse
import glob
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'patch_project'))
from patch_tools import parse_fpac, patch_atf_bytes, patch_atf_pool  # noqa: E402

GAME = os.path.dirname(HERE)
BK = os.path.join(GAME, '_zh_patch_backup', 'data/story/text/jpn')
OUT = os.path.join(HERE, 'out', 'zh_all_v8')


def load_tr():
    tr = json.load(open(os.path.join(HERE, 'tm.json'), encoding='utf-8'))
    bdir = os.path.join(HERE, 'batches')
    for fn in sorted(os.listdir(bdir)):
        if fn.endswith('.json'):
            try:
                tr.update(json.load(open(os.path.join(bdir, fn), encoding='utf-8')))
            except Exception:
                pass
    return tr


def only_blanked(new, cur):
    """build_v8 会把码点表覆盖不到的字符改成空格（防乱码）。
    这类差异不算「落后」——只要 cur 与 new 不同的字节在 cur 侧都是空格/NUL 即可。
    """
    if len(new) != len(cur):
        return False
    for i in range(len(new)):
        if new[i] != cur[i] and cur[i] not in (0x20, 0x00):
            return False
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fix-list', default=None)
    args = ap.parse_args()

    tr = load_tr()
    print('译文表 %d 条' % len(tr))

    stale, same, miss = [], 0, []
    for bp in sorted(glob.glob(os.path.join(BK, '*.pac'))):
        name = os.path.splitext(os.path.basename(bp))[0]
        op = os.path.join(OUT, name + '.pac')
        if not os.path.exists(op):
            miss.append(name)
            continue
        raw = open(bp, 'rb').read()
        info = parse_fpac(raw)
        old_atf = [e for e in info['entries'] if e['name'].lower() == 'string.atf'][0]
        old_blob = raw[old_atf['offset']:old_atf['offset'] + old_atf['size']]
        st = {'changed': 0, 'truncated': 0}
        new_blob = patch_atf_bytes(old_blob, tr, st)
        if not st['changed']:
            st2 = {'changed': 0, 'truncated': 0}
            alt = patch_atf_pool(old_blob, tr, st2)
            if alt is not None and st2['changed']:
                new_blob = alt
        if new_blob == old_blob:
            same += 1
            continue
        # 与现有产物里的 atf 比较
        cur = open(op, 'rb').read()
        ci = parse_fpac(cur)
        ce = [e for e in ci['entries'] if e['name'].lower() == 'string.atf'][0]
        cur_blob = cur[ce['offset']:ce['offset'] + ce['size']]
        # 现产物是「已替换成中文」的，与期望值直接比对
        if (cur_blob.replace(b'\x00', b'') == new_blob.replace(b'\x00', b'')
                or only_blanked(new_blob, cur_blob)):
            same += 1
        else:
            stale.append(name)

    print('已最新 %d 包 / 落后 %d 包 / 缺产物 %d 包' % (same, len(stale), len(miss)))
    if stale:
        print('落后的包：')
        print('  ' + ' '.join(stale))
    if args.fix_list:
        with io.open(args.fix_list, 'w', encoding='utf-8', newline='\n') as fp:
            fp.write('\n'.join(stale) + '\n')
        print('已写 %s' % args.fix_list)


if __name__ == '__main__':
    main()
