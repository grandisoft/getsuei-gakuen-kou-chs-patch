# Getsuei Gakuen -kou- 简体中文补丁

《月英学园 -浩-》全剧本简体中文补丁：237 个剧本包全部汉化，约 62 万汉字，
日文残留 0 条。字体重新烘焙，字号与原版一致（42 号），图集尺寸与原版逐包一致。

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
V8_KEEP_ORIG=1 python build_all_size42.py
V8_KEEP_ORIG=1 python fix_size42_rest.py
python verify_keeporig.py
CHECK_ALL=1 python check_rendered_glyphs.py
```

- `build_all_size42.py` 只用当前已部署的 `string.atf` 作文本源，只重建字体，
  不会改动任何译文文字；产物在 `out/zh_keeporig`。
- `V8_KEEP_ORIG=1` 强制每个包的图集尺寸与**原版完全一致**（只允许缩字号，不允许放大）。
  这条是硬约束：引擎按包缓存首次加载的图集尺寸，图集一旦比原版高，新字形就会落到
  它不认的区域，表现为「整格高、宽度与灰阶各异的竖向条码」。宁可回退字号也不能改尺寸。
- `fix_size42_rest.py` 处理原版图集装不下中文全字表、42 号在物理上做不到的 10 个包。
- `verify_keeporig.py` 校验三项：图集尺寸与原版一致、`string.atf` 与已部署版逐字节相同、
  abc 头部常量区未变。
- `check_rendered_glyphs.py` 按字形索引回查图集像素，确保没有一个用字是空白。

## 目录说明

- `_zh_patch_work/*.py` —— 抽取、翻译、校润、烘焙、校验与安装脚本
- `_zh_patch_work/script/` —— 原文索引与语料
- `_zh_patch_work/ui_zh/`、`batches/`、`polish/` —— 译文表与人工校润记录
- `_zh_patch_work/patch_project/` —— 早期补丁工程与术语表
- `_zh_patch_work/out/zh_all_v8/` —— 最终 237 个汉化 pac
- `_zh_patch_work/zh_bin/` —— 已本地化的 exe 与系统字体数据

## 已知限制

10 个包的原版图集容量装不下中文全字表，在保持图集尺寸不变的前提下字号略小于 42：

| 包 | 字号 | 包 | 字号 |
|---|---|---|---|
| `text_14_02_rr` | 40 | `text_10_4-04` | 41 |
| `text_15_04_st` | 38 | `text_10_7-02` | 41 |
| `text_15_03_st` | 36 | `text_11_1-05_er` | 40 |
| `text_10_1-05` | 38 | `text_30_05` | 40 |
| `text_10_4-06` | 38 | `text_30_03` | 38 |

其余 227 包均为原版 42 号。
