# -*- coding: utf-8 -*-
"""对已生成译文应用通用修正规则（不需要重新翻译）。"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def apply_rules(text, rules):
    for a, b in rules:
        text = text.replace(a, b)
    return text


def main():
    rules = json.load(open(os.path.join(HERE, 'fix_rules.json'), encoding='utf-8'))['rules']
    sp = os.path.join(HERE, 'ui_zh', '_state.json')
    state = json.load(open(sp, encoding='utf-8'))
    hit = 0
    for jp, zh in list(state.items()):
        new = apply_rules(zh, rules)
        if new != zh:
            state[jp] = new
            hit += 1
    json.dump(state, open(sp, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('修正 %d 条 / %d' % (hit, len(state)))


if __name__ == '__main__':
    main()
