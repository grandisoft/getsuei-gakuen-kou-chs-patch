# -*- coding: utf-8 -*-
"""A 校润线 · 第二轮全局术语清理。

    python polish_A_terms2.py --dry
    python polish_A_terms2.py

规则（按日文原文判定，避免误伤）：
  委員長       → 译文中 主席/委员会主席/主任 → 委员长
  会長         → 译文中 董事长 → 会长
  シャドミラ/闇の蜃気楼 → 译文中 Shadow Mira/暗之海市蜃楼/幻影之影 → 暗之蜃景
  メインフレーム → 译文中 梅斯弗雷姆 → 主机
  メイス        → 译文中 梅斯 → 钉锤
"""
import argparse
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.path.join(HERE, 'ui_zh', '_state.json')


def check(jp, zh):
    a = re.split(r'\r?\n', jp)
    b = re.split(r'\r?\n', zh)
    if len(a) != len(b):
        return '行数 %d!=%d' % (len(b), len(a))
    for x, y in zip(a, b):
        if len(y) > len(x):
            return '超长 %d>%d' % (len(y), len(x))
    if not zh.strip():
        return '空'
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry', action='store_true')
    args = ap.parse_args()

    state = json.load(open(SP, encoding='utf-8'))
    changes = {}
    for jp, zh in state.items():
        new = zh
        if '委員長' in jp:
            new = new.replace('委员会主席', '委员长').replace('主席', '委员长').replace('主任', '委员长')
        if '会長' in jp:
            new = new.replace('董事长', '会长')
        if 'シャドミラ' in jp or '闇の蜃気楼' in jp or '蜃気楼' in jp:
            new = new.replace('Shadow Mira', '暗之蜃景').replace('Shadow Mirage', '暗之蜃景')
            new = new.replace('暗之海市蜃楼', '暗之蜃景').replace('幻影之影', '暗之蜃景')
        if 'メインフレーム' in jp:
            new = new.replace('梅斯弗雷姆', '主机')
        if 'メイス' in jp:
            new = new.replace('梅斯', '钉锤')
        if new != zh:
            changes[jp] = new

    # 「主席」→「委员长」多一字导致超长的条目，人工压缩措辞
    OVERRIDE = {
        "……委員長、まさかとは思うが\r\n生徒会の呼び出し、忘れてないよな？":
            "……委员长，虽觉不太可能，\r\n你没忘记学生会的召集吧？",
        "なんとか委員長の背中を見失わないよう全力で走り\r\nようやく俺は桜ヶ原に到着した。":
            "我拼命跑着，总算没跟丢委员长的背影，\r\n终于到了樱原。",
        "と、委員長の様子が……？":
            "接着，委员长的样子……？",
        "叫びと共に委員長の周囲に、\r\n何人もの委員長の映し身が現れる。":
            "随着尖叫，\r\n委员长周围出现了好几个分身。",
        "その向こう側で、ゴルフのようにスイングを終えた\r\n格好の委員長が、したり顔になっていた。":
            "对面，像挥完高尔夫球杆一样的\r\n委员长，正一脸得意。",
    }
    for jp, zh in OVERRIDE.items():
        if jp in state:
            changes[jp] = zh

    bad = []
    for jp, new in changes.items():
        err = check(jp, new)
        if err:
            bad.append((err, jp, new))
    print('变更 %d 条；校验失败 %d 条' % (len(changes), len(bad)))
    for err, jp, new in bad:
        print('  [失败] %s' % err)
        print('    JP:', jp.replace('\r\n', ' ⏎ '))
        print('    ZH:', new.replace('\r\n', ' ⏎ '))
    if args.dry or bad:
        print('（未写入）')
        return

    for jp, new in changes.items():
        state[jp] = new
    json.dump(state, open(SP, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    out = os.path.join(HERE, 'polish', 'fix_A_terms2.json')
    json.dump(changes, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('已写入 state，并存档 %s' % out)


if __name__ == '__main__':
    main()
