# -*- coding: utf-8 -*-
"""机翻结果质量扫描：找出漏译、残留假名、异常短句、重复标点等。"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KANA = re.compile(r'[\u3040-\u309f\u30a0-\u30ff]+')
CJK = re.compile(r'[\u4e00-\u9fff]')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--show', type=int, default=20)
    ap.add_argument('--pac', default=None)
    args = ap.parse_args()

    state = json.load(open(os.path.join(HERE, 'ui_zh', '_state.json'), encoding='utf-8'))
    idx = json.load(open(os.path.join(HERE, 'script', 'index.json'), encoding='utf-8'))
    pac_of = {}
    for r in idx:
        # 索引里 pac 名有的带 .pac、有的不带，统一去掉后缀再比较
        pac_of.setdefault(r['jp'], r['pac'].replace('.pac', ''))

    for extra_name in ('index2.json', 'index3.json'):
        extra = os.path.join(HERE, 'script', extra_name)
        if os.path.exists(extra):
            for r in json.load(open(extra, encoding='utf-8')):
                pac_of.setdefault(r['jp'], r['pac'].replace('.pac', ''))

    buckets = {'kana': [], 'same': [], 'short': [], 'punct': [], 'empty': [],
               'latin': [], 'pct': []}
    for jp, zh in state.items():
        if args.pac and pac_of.get(jp) != args.pac:
            continue
        if not zh.strip():
            buckets['empty'].append((jp, zh))
            continue
        if zh.strip() == jp.strip():
            buckets['same'].append((jp, zh))
        # 残留假名（允许 ruby 注音、术语表里的人名）
        body = re.sub(r'<ruby>.*?<(.+?)/ruby>', '', zh)
        body = re.sub(r'【[^】]*】', '', body)
        if KANA.search(body):
            buckets['kana'].append((jp, zh))
        if len(zh) < len(jp) * 0.35 and len(jp) > 8:
            buckets['short'].append((jp, zh))
        if re.search(r'[，。、]{2,}|的的|了了|，，', zh):
            buckets['punct'].append((jp, zh))
        if re.search(r'[A-Za-z]{3,}', body):
            buckets['latin'].append((jp, zh))
        if '%' in zh:
            buckets['pct'].append((jp, zh))

    print('总条目 %d' % len(state))
    for k, v in buckets.items():
        print('\n[%s] %d' % (k, len(v)))
        for jp, zh in v[:args.show]:
            print('  JP:', jp[:60].replace('\r', '\\r').replace('\n', '\\n'))
            print('  ZH:', zh[:60].replace('\r', '\\r').replace('\n', '\\n'))


if __name__ == '__main__':
    main()
