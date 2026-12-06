# 多 agent 协作约定（校润阶段）

两个 agent 并行校润同一份译文库，共享写入点是 `ui_zh/_state.json` 和 `batches/`。
**开工前先读这一页，按分工表认领剧本包，不要碰别人负责的包。**

## 零、当前总盘（2026-12-04）

### ★ 里程碑：全库日文残留清零

`scan_jp_residual.py` 直接读 `out/zh_all_v8/*.pac` 的池内字符串（玩家真正看到的内容），
当前 **237 包 / 0 条含假名残留**。此前为 231 条。

本轮（B）清账路径分三类，值得记住：

| 残留性质 | 条数 | 处理方式 |
|---|---|---|
| 译文已在 state、只是没落地 | **106** | 补 `force_keys` + 重建包，无需翻译 |
| 合并包的前段从未进 index | **97** | `fill_40_01.py` 新译（`text_40_01_1`/`_5` 的池内 0~155） |
| 包内开头的旁白/台词漏抓 | **28** | `fill_pack_head.py` 新译（9 包，含 4 处共用 `…………ん`） |

**`text_40_01_1` / `text_40_01_5` 是合并包**：index 只覆盖了池内 156 之后的段落，
0~155 段从未进表 → 游戏里前半日文、后半中文。这类包用 `dump_pack.py` 导出原文，
按「池内索引」补译，不能靠 `proof_pair.py`（它依赖 index，会返回 0 条）。

### ⚠ 已修复的三类系统性问题（后续勿再踩）

1. **`is_clean_japanese` 白名单会静默吞掉正文**
   判据要求「≥2 个日文字符」且字符集在白名单内。`…………ん？`、`――――ッ！？`、
   `ぶ…………`、`１＋２＋３だ。` 这类短句不满足 → `patch_atf_bytes` / `patch_atf_pool`
   直接跳过，译文写了也不生效（state 里有、游戏里仍是日文）。
   现已加 `script/force_keys.json` 显式放行表（当前 308 键），两处替换函数与
   `build_v8` 的字符集收集都认这张表。**遇到"这条明明译了却没变"先查这里。**

2. **`mt_apply` 的 pac 名必须带 `.pac`**
   `by_pac` 以 pac 字符串为键，`text_X` 与 `text_X.pac` 会拆成两个包、写同一个
   `mt_text_X.json`，后者覆盖前者 → 整包译文丢失。现已在 `mt_apply` 内规范化。

3. **产物是旧构建时，state 已修好的译文不会自动生效**
   `text_40_01_1` 产物里 `メインフレーム` 还写着「梅框架」，而 state 早已是「主机」。
   残留扫描必须在**重建之后**再跑一次，否则会把已修好的当成未译。

### 翻译/补译链路

```
scan_jp_residual.py        ← 扫产物 pac，列出池内仍含假名的条目（--json 可存）
  ├ fill_force_batch.py    ← 只补 force + zz 补丁，处理「已译未落地」
  ├ fill_pack_head.py      ← 按包+池内索引补包内开头段落
  ├ fill_40_01.py          ← text_40_01_1/_5 合并包前段 0~155
  └ dump_pack.py <pack>    ← 导出池内全部原文（带索引）到 review/raw_<pack>.txt
```
`fill_*.py --write` 会写 state、追加 `script/index3.json`、追加 `force_keys.json`，
并写入 `batches/zz_force_fix.json`（文件名排最后，`build_all_final` 按序 update 时
必然覆盖旧值，不触碰任何 `mt_*.json`）。之后 `build_all_final.py <包>` 即可。

### 排版说明（非缺陷，勿批量"修"）

`scan_bigram_cut.py` 会报约 1700 处「跨行腰斩」，其中绝大多数是**中文正常折行**
（中文可在任意汉字间换行），拟声词 `啊啊`/`哦哦` 更是原文就在同一位置断行。
**不需要批量重排**；只有 `致命漏洞` 这类固定术语被拆得刺眼时才单点改。

### 余额

无待译包。第 20/30/40 章共 **37 包现已有手改稿**（A 完成 32 包，
2026-12-04 晚 B 补完第 20 章 `20_01`～`05` 的定点润色 **101 条**：
`20_01` 10 条 + `20_02` 21 + `20_03` 23 + `20_04` 23 + `20_05` 24）。

润色用的工具：`mk_polish_20_01.py` / `apply_polish_20.py`（内置行数+行宽校验，
生成 `polish/fix_pack_<pack>.json`）→ `polish_apply.py --name pack_<pack>`
→ `mt_apply.py --all` → `build_all_final.py <包>`。

`check_v8.py` 全量仅 `text_14_05_rr` 报一条已知误报
（832 号字形 `『` 为 5px 细笔画，渲染正常），`check_missing_glyphs.py` 全库
`TOTAL MISSING 0`，产物与游戏目录 237 个 pac 逐字节一致。

剩下的只是「更细的逐句打磨」：上述 37 包的译文已通顺可读，但仍有提升空间；
属可选项，不影响可玩性。

### 已知误报

`check_v8` 对 `text_14_05_rr` 报 `1 added glyphs are mostly black (832, 0.019)`：
832 号是 `『`（细笔画），实际渲染正常（白字黑边）。该包 `「`/`」` 映射到 glyph 0
（空白），所以不能把 `『』` 改成 `「」`。**判定为可通过。**

### ⚠ 历史：重复精修警告

`fix_pack_*` 与 `fix_A_pack_*` **有 75 包重名**（第 10 章 5/6/7 段 28 包、第 11 章 17 包、
第 12 章 3 包、第 13 章 3 包、第 14 章 12 包、第 15 章 12 包），逐包比对有 2,075 条差异，
**属于双方各做一遍**。这些包的 pac 目前是 B 构建的版本（A 的手改稿未落地）。
后续请注意：**A 请勿再做第 11～17 章**，这些已收；A 的方向改为第 20 / 30 / 40 章。

两版差异主要在标点取向：B 用中文排版（`《》`、`「」`、无全角空格），
A 用日文原格式（`『』`、称呼后加全角空格 `　`）。
**统一以中文排版为准**：书名/作品名用 `《》`，引语用 `「」`，句中不用全角空格分隔。

## 一、分工（按包划分，互不重叠）

| 负责方 | 范围 | 状态 |
|---|---|---|
| **B（主，本文档维护者）** | 第 0～18 章、序章、各 `text_ending_*`、`text_SP`、`text_10_2-08`；2026-12-04 接手第 20/30/40 章的**残留清账** | 全部完成，全库日文残留 0 |
| **A（另一 agent）** | 第 10 章 4～7 段、第 11～15 章、第 20/30/40 章的**质量精修** | 无阻塞项；第 20/30/40 章可继续逐条打磨语气 |
| **下一段归属（待认领）** | 无 | 无待译包，剩余均为可选的译文润色 |

- 一个包**只能有一个 owner**。接手新段前先在这里登记（改表格 + 写日期），避免撞车。
- 已完成的包见下方「已精修清单」，不要重复做。

## 二、文件命名（避免同名覆盖）

| 用途 | B 的写法 | A 的写法 |
|---|---|---|
| 中日对照 | `review/<pack>.txt` | `review/A_<pack>.txt` |
| 校对队列 | `polish/queue_pack_<pack>.json` | `polish/queue_A_pack_<pack>.json` |
| 手改稿 | `polish/fix_pack_<pack>.json` | `polish/fix_A_pack_<pack>.json` |
| 状态写入 | `polish_apply.py --name pack_<pack>` | `polish_apply.py --name A_pack_<pack>` |

`polish_apply.py` 用 `glob(fix_<name>*.json)` 合并同级分片，所以 `fix_pack_X_a.json`
这类续写分片也能被自动吃进去，不必改名。

## 三、并发安全（重要）

`ui_zh/_state.json` 与 `batches/` 是整文件读改写，两个进程同时跑会互相覆盖。
已加互斥锁 `pipelock.py`，**并已接入三个落盘脚本**：

- `polish_apply.py`（写 state）
- `mt_apply.py`（读 state → 重写全部 batches）
- `build_all_final.py`（读 batches/state → 写 pac）

也就是说按标准流程跑就自动串行；等待时会打印 `[lock] 另一进程正在写入，等待中…`。
**不要**自己拿 Python 直接 dump 这两个文件，否则锁形同虚设。

锁文件：`_zh_patch_work/.pipeline.lock`（存在即占用，内含 pid；超过 30 分钟自动判定残留）。

## 四、每包标准流程

```bash
P="C:/Users/wknet/.workbuddy/binaries/python/envs/default/Scripts/python.exe"
$P proof.py --pack <pac>            # 若返回 0 条，改用 proof_pair.py --pack <pac> --len
$P polish_queue.py --pack <pac>     # 队列（proof_pair 会一并生成）
# 写 polish/fix_pack_<pac>.json，键=序号，值=整条译文（行间用 \r\n）
$P polish_apply.py --name pack_<pac> --dry     # 逐条校验行数 + 每行长度
$P polish_apply.py --name pack_<pac>
$P mt_apply.py --all
$P build_all_final.py <pac>
cp out/zh_all_v8/<pac>.pac ../data/story/text/jpn/
$P check_v8.py <pac>
```

硬约束：**每行汉字数 ≤ 对应日文行字符数**（`…………` 算 4 个字符）。报「超长」时
提示的两个数字指的是**某一行**，不是第一行。

## 五、共同遵守的文本规范

- 术语表以 `.workbuddy/memory/MEMORY.md` 为准，新定名先加进术语表再用。
- 称谓：`さん` 不进译文；`旦那様`=老爷；`学園長`=学园长（不是校长）。
- `後堂恭一郎` 是**男性**，自称「本大爷」，风纪委员长、御月英理的哥哥 —— 严禁写成「学姐／她」。
- 支线要认：入会／拒绝、买拉面／推下谷等分支各自成句，不能按单线顺译。
- 机翻残留的日文假名、`<ruby>` 标记一律清掉。

## 六、已精修清单（截至 2026-12-03 14:55）

B：`fix_pack_*` 共 **129 包 / 21,210 槽位**，其中第 15 章 13 包 / 3,816 条、
第 16 章 15 包 / 2,331 条已全部完成。
A：`fix_A_pack_*` 共 **63 包 / 8,892 槽位**（第 10 章 4～7 段、第 11 章 1-1 段等）。
合计 192 包 / 30,102 槽位。

## 七、待办（按章节顺序）

1. 第 17 章 `text_17_*_ky`（14 包）—— B
2. 第 12～14 章 —— 待认领（A 完成后登记）
3. 第 18 章（7 包）→ 第 20 章（9 包）→ 各 `text_ending_*`（11 包）
4. 序章 `text_00_0-02/03/04`（464）—— 译文只在 `batches/`，必须用 `proof_pair.py`
5. 合并包处理：见 `align_15_03.py` / `align_15_04.py`，用 `difflib.SequenceMatcher`
   对日文行做序列对齐，从子包继承译文，差异条目写进 `EXTRA`。
