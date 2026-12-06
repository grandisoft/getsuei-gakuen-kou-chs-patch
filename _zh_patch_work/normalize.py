# -*- coding: utf-8 -*-
"""通用规范：标点、专名、残留标记。幂等，只改 ui_zh/_state.json。

    python normalize.py --dry      # 只报统计
    python normalize.py            # 写入
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.path.join(HERE, 'ui_zh', '_state.json')

CJK = r'\u4e00-\u9fff\u3000-\u303f\uff00-\uffef…—'


def build_rules():
    r = []
    # 省略号：统一成两枚
    r.append(('省略号归一', re.compile(r'…{3,}'), '……'))
    r.append(('省略号归一', re.compile(r'。{2,}'), '……'))
    r.append(('省略号后去句号', re.compile(r'……+。'), '……'))
    r.append(('省略号后去句号', re.compile(r'…。'), '……'))
    # 破折号
    r.append(('破折号', re.compile(r'[―─―]{2,}'), '——'))
    r.append(('破折号', re.compile(r'--+'), '——'))
    # 专名
    r.append(('专名 樱之原', re.compile(r'[樱桜][ヶケ]原'), '樱之原'))
    r.append(('专名 灾兽', re.compile(r'ハザード'), '灾兽'))
    # 日文汉字姓名 -> 简体
    for a, b in [('栄斗', '荣斗'), ('瀬川', '濑川'), ('後堂', '后堂'),
                 ('執行', '执行'), ('久遠院', '久远院'), ('朝倉', '朝仓'),
                 ('遠山', '远山'), ('薬師', '药师')]:
        r.append(('姓名 ' + b, re.compile(a), b))
    # 敬称：中文不保留 さん/桑/酱
    r.append(('敬称', re.compile(r'さん'), ''))
    r.append(('敬称', re.compile(r'(?<=[\u4e00-\u9fff])桑'), ''))
    r.append(('敬称', re.compile(r'(?<=[\u4e00-\u9fff])酱'), ''))
    r.append(('敬称', re.compile(r'英理先生'), '英理同学'))
    # 标点
    r.append(('中文标点', re.compile(r'(?<=[%s])\?' % CJK), '？'))
    r.append(('中文标点', re.compile(r'(?<=[%s])!' % CJK), '！'))
    r.append(('中文标点', re.compile(r'(?<=[%s]),(?=[%s])' % (CJK, CJK)), '，'))
    r.append(('中文标点', re.compile(r'，(?=[。！？…」』])'), ''))
    r.append(('中文标点', re.compile(r'、(?=[。！？])'), ''))
    # 中日混排空格
    r.append(('去混排空格', re.compile(r'(?<=[\u4e00-\u9fff…。！？，、」』）～])[ \u3000]+(?=[\u4e00-\u9fff…。！？，、「『（～])'), ''))
    r.append(('去行内多余空格', re.compile(r'(?<=[\u4e00-\u9fff])[ \u3000]{2,}(?=[\u4e00-\u9fff])'), ''))
    # 行首尾空白
    r.append(('去首尾空白', re.compile(r'^[ \u3000]+|[ \u3000]+$', re.M), ''))
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry', action='store_true')
    args = ap.parse_args()
    state = json.load(open(SP, encoding='utf-8'))
    rules = build_rules()
    stat = {}
    changed = {}
    for jp, zh in state.items():
        new = zh
        for name, rx, rep in rules:
            n2 = rx.sub(rep, new)
            if n2 != new:
                stat[name] = stat.get(name, 0) + 1
                new = n2
        if new != zh:
            changed[jp] = new
    for k, v in sorted(stat.items(), key=lambda x: -x[1]):
        print('%-14s %d' % (k, v))
    print('共修改 %d 条 / %d' % (len(changed), len(state)))
    if args.dry:
        for jp in list(changed)[:6]:
            print('JP:', jp.replace('\r\n', ' ⏎ ')[:60])
            print(' -:', state[jp].replace('\r\n', ' ⏎ ')[:60])
            print(' +:', changed[jp].replace('\r\n', ' ⏎ ')[:60])
        return
    state.update(changed)
    json.dump(state, open(SP, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('已写入')


if __name__ == '__main__':
    main()
