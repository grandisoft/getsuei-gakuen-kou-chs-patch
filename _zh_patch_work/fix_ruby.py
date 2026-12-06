# -*- coding: utf-8 -*-
"""去掉译文里的 ruby 注音标记：<ruby>汉字<假名/ruby> -> 汉字。

中文不需要给汉字标日文假名，保留标记只会让屏幕上出现括号注音。
只处理译文，原文不动；处理后长度只会变短，不会触发 atf 截断。
"""
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
RUBY = re.compile(r"<ruby>(.+?)<[^<]*?/ruby>")


def strip_ruby(text):
    prev = None
    while prev != text:
        prev = text
        text = RUBY.sub(r"\1", text)
    if "ruby" not in text:
        return text
    # 长度压缩时标记会被截断，这里把残缺片段一并清掉
    text = re.sub(r"<ruby>([^<]*)<[^<]*$", r"\1", text)
    text = re.sub(r"<\s*ruby\s*>", "", text)
    text = re.sub(r"<[^<]{0,24}?/ruby>", "", text)
    text = re.sub(r"/?ruby>", "", text)
    return text


def main():
    # 1) 机翻状态表
    sp = os.path.join(HERE, "ui_zh", "_state.json")
    state = json.load(open(sp, encoding="utf-8"))
    n1 = 0
    for jp, zh in list(state.items()):
        new = strip_ruby(zh)
        if new != zh:
            state[jp] = new
            n1 += 1
    json.dump(state, open(sp, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("机翻表修正 %d 条" % n1)

    # 2) 人工批次
    n2 = 0
    for fn in sorted(glob.glob(os.path.join(HERE, "batches", "*.json"))):
        if os.path.basename(fn).startswith("mt_"):
            continue
        d = json.load(open(fn, encoding="utf-8"))
        hit = 0
        for jp, zh in list(d.items()):
            new = strip_ruby(zh)
            if new != zh:
                d[jp] = new
                hit += 1
        if hit:
            json.dump(d, open(fn, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
            print("  %-28s %d 条" % (os.path.basename(fn), hit))
            n2 += hit
    print("人工批次修正 %d 条" % n2)


if __name__ == "__main__":
    main()
