"""Stage a clean publish tree: scripts, translation data, docs and final packs."""
import glob
import os
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, "_zh_patch_work")
DEST = os.path.join(ROOT, "_publish_repo")

if os.path.isdir(DEST):
    raise SystemExit("publish tree already exists: " + DEST)
os.makedirs(DEST)


def cp(src, rel):
    dst = os.path.join(DEST, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)


def tree(sub):
    src = os.path.join(WORK, sub)
    if not os.path.isdir(src):
        return
    for base, _dirs, files in os.walk(src):
        for f in files:
            p = os.path.join(base, f)
            cp(p, os.path.join("_zh_patch_work", os.path.relpath(p, WORK)))


# Root-level helpers
for name in ("restore_zh.bat",):
    cp(os.path.join(ROOT, name), name)

# Workbench scripts and notes (exclude bulky archives / logs / lock files)
for pat in ("*.py", "*.md", "*.txt"):
    for p in glob.glob(os.path.join(WORK, pat)):
        if os.path.basename(p).startswith("_tmp") or p.endswith(".log"):
            continue
        cp(p, os.path.join("_zh_patch_work", os.path.basename(p)))

for sub in ("patch_project", "script", "batches", "ui_zh", "polish",
            "review", "corpus", "extracted", "sysfont_backup"):
    tree(sub)

# Patched executable and system-font data
for name in ("Getsuei.exe",):
    cp(os.path.join(WORK, "zh_bin", name), os.path.join("_zh_patch_work", "zh_bin", name))
for name in ("jpn_glyph.abc", "jpn_glyph.hip", "jpn_idlist.txt"):
    cp(os.path.join(WORK, "zh_bin", "sysfont", name),
       os.path.join("_zh_patch_work", "zh_bin", "sysfont", name))

# Final Chinese packs (verified build)
for p in glob.glob(os.path.join(WORK, "out", "zh_all_v8_s42b", "*.pac")):
    cp(p, os.path.join("_zh_patch_work", "out", "zh_all_v8", os.path.basename(p)))

readme = """# Getsuei Gakuen -kou- 简体中文补丁

《月英学园 -浩-》全剧本简体中文补丁：237 个剧本包全部汉化，约 62 万汉字，
日文残留 0 条。字体重新烘焙，字号与原版一致（42 号）。

## 直接安装

1. 需要正版游戏（Steam AppID 411390），并先启动过一次。
2. 把本仓库克隆/下载到游戏根目录（与 `Getsuei.exe` 同级）。
3. 双击 `restore_zh.bat`，等待复制完成。
4. 启动游戏即可。弹窗、窗口标题、版权画面、菜单、BGM 标题和制作人员表也已中文化。

`restore_zh.bat` 安装的文件：

- `data/story/text/jpn/*.pac` —— 237 个中文化剧本包
- `data/text/jpn/jpn_idlist.txt` —— 系统字体字符串表（缺字替换）
- `Getsuei.exe` —— 已本地化弹窗与窗口标题

## 还原日文

在 Steam 中右键游戏 → 属性 → 已安装文件 → 验证游戏文件的完整性。

## 从源码重建

需要 Python 3.13 与 `numpy` / `Pillow` / `fontTools`。工作目录为 `_zh_patch_work`。

```
python build_all_size42.py
python verify_size42.py
CHECK_ALL=1 python check_rendered_glyphs.py
```

`build_all_size42.py` 只用当前已部署的 `string.atf` 作文本源，只重建字体，
不会改动任何译文文字。最终产物在 `_zh_patch_work/out/zh_all_v8_s42b`。

## 目录说明

- `_zh_patch_work/*.py` —— 抽取、翻译、校润、烘焙、校验与安装脚本
- `_zh_patch_work/script/` —— 原文索引与语料
- `_zh_patch_work/ui_zh/`、`batches/`、`polish/` —— 译文表与人工校润记录
- `_zh_patch_work/patch_project/` —— 早期补丁工程与术语表
- `_zh_patch_work/out/zh_all_v8/` —— 最终 237 个汉化 pac
- `_zh_patch_work/zh_bin/` —— 已本地化的 exe 与系统字体数据

## 已知限制

三个包受 1024×2048 图集容量限制，字号略小于 42：`text_14_02_rr`（40）、
`text_15_04_st`（38）、`text_15_03_st`（36）。其余 234 包均为原版 42 号。
"""
with open(os.path.join(DEST, "README.md"), "w", encoding="utf-8") as f:
    f.write(readme)

with open(os.path.join(DEST, ".gitignore"), "w", encoding="utf-8") as f:
    f.write("__pycache__/\n*.pyc\n.pipeline.lock\n_thumb.png\n")

print("staged:", DEST)
print("files:", sum(len(fs) for _b, _d, fs in os.walk(DEST)))
