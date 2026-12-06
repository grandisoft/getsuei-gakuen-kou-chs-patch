# -*- coding: utf-8 -*-
"""全局术语统一 A_global_terms3（第 15 章收尾后的跨章统一）。

规则（均以日文键为触发条件，中文侧做最小改动）：
1. 司令塔（敌方总指挥的代称）：中文「指挥塔」→「总指挥」
2. 「の意思」表"意志"义：中文「意思」→「意志」（"什么意思"疑问义不动）
3. ロングメイス（執行家武器·圣槌本体）：统一「长柄钉锤」（ruby 基底鈍器条目也统一，
   避免同一武器两名）
4. 麻生姉 →「麻生姐姐」；麻生妹 →「麻生妹妹」（含"麻生家的妹妹""麻生妹"散称）
5. さつきさん →「皐月」裸名（修正"皐月先生/老师/小姐/同学/君"混用，83/113 先例）
6. さつきくん/さつき君 →「皐月君」（保留原文くん后缀，14/24 先例）
7. 御月さん →「御月同学」（生徒会长之妹、同级生，9/31 先例）
8. 執行さん →「执行」裸名（8/11 先例）
另修 3 处漏译：さつき君はどうした／わたしさつき／麻生さつき(私服立绘说明行)。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = 'A_global_terms3'
QF = os.path.join(HERE, 'polish', 'queue_%s.json' % NAME)
SF = os.path.join(HERE, 'ui_zh', '_state.json')
OUT = os.path.join(HERE, 'polish', 'fix_%s.json' % NAME)

state = json.load(open(SF, encoding='utf-8'))

# 键：日文键的判别子串；值：完整替换后的中文
FULL_OVERRIDE = {
    # さつき君はどうした？——漏译名字
    'さつき君はどうした？': '皐月君，怎么了？',
    # わたしさつき！——漏译名字
    'わたしさつき！\u3000あなたのうしろにいるの！': '我是皐月！\u3000我就在你的后面！',
    # 立绘说明行：补回角色名
    '麻生さつき\r\n面眼鏡手掛け、私服': '麻生皐月\r\n戴眼镜，穿便服',
    # 御月さん、まだ立てる？——机械加后缀会超长，改写
    '御月さん、まだ立てる？': '御月同学，还能站吗？',
    # 御月さんは援護……——机械加后缀会超长，整条改写
    '御月さんは援護': '御月同学掩护。\r\n挡住一头，我进去后就解除。',
    # 遠山君……御月さんをお願い——机械加后缀会超长，整条改写（行末无句号随日文）
    '遠山君……御月さんをお願い': '远山……御月同学拜托了\r\n让她在安全的地方休息。',
    # 麻生妹、遠山を……——加"妹"字超长，丢"他"保后缀统一
    '麻生妹、遠山を……': '麻生妹妹，远山……',
    # 御月さん！　遠山先輩と一緒に——整条改写，顺带补全角空格
    '御月さん！\u3000遠山先輩と一緒に': '御月同学！\u3000和远山前辈一起\r\n全力保护我！',
    # 兄さんの意思——顺带修掉句首游离的「？」
    'ほ、本当なの……？\r\n兄さんの意思じゃないの……？': '真、真的吗……\r\n不是哥哥的意志吗……？',
}

# 键：日文键的判别子串；值：[(旧片段, 新片段), ...] 显式成对替换（必须命中）
PAIRS = {
    # ――御月、麻生妹：加"妹"字会超长，保留原样（其余麻生妹条目全部统一）
    '――御月、麻生妹': [],
    # 姉妹作为整体词的条目不做麻生妹替换
    '麻生姉妹も似てないと思ったけど': [],
}

# 超长回退名单（规则替换后放不下的条目，保持原样并报告）
SKIP_ON_OVERFLOW = set()
report = []
queue = []
fix = {}
rule_stat = {}
rule_names = ['司令塔', '意思→意志', 'ロングメイス', '麻生姉', '麻生妹',
              'さつきさん', 'さつきくん', '御月さん', '執行さん']


def tagged(name):
    rule_stat[name] = rule_stat.get(name, 0) + 1


for jp, v in state.items():
    nv = v

    if any(k in jp for k in FULL_OVERRIDE):
        for key, val in FULL_OVERRIDE.items():
            if key in jp:
                nv = val
                tagged('FULL_OVERRIDE')
                break

    if '司令塔' in jp and '指挥塔' in nv:
        nv = nv.replace('指挥塔', '总指挥')
        tagged('司令塔')

    if ('の意思' in jp and '意思' in nv and not jp.startswith('自らの意思')
            and not jp.startswith('阿式の意思')):
        nv = nv.replace('意思', '意志')
        tagged('意思→意志')

    # 阿式の意思——仅第一行的「阿式の意思」是意志义，第二行「是这个意思吗？」是疑问义
    if jp.startswith('阿式の意思') and '不是阿式的意思，' in nv:
        nv = nv.replace('不是阿式的意思，', '不是阿式的意志，', 1)
        tagged('意思→意志')

    if 'ロングメイス' in jp:
        # 同一武器全库唯一名：长链枷/长柄锤/钝器（ruby 基底）一律归一长柄钉锤
        nv = nv.replace('长链枷', '长柄钉锤').replace('长柄锤', '长柄钉锤')
        nv = nv.replace('钝器', '长柄钉锤')
        tagged('ロングメイス')

    if '麻生姉' in jp and '麻生姉妹' not in jp:
        # 先归一历史误替换（姐姐姐/姐姐姐姐），正则排除"姐"保证幂等
        nv = re.sub(r'麻生姐姐+', '麻生姐姐', nv)
        nv = re.sub(r'麻生姐(?!妹|姐)', '麻生姐姐', nv)
        tagged('麻生姉')

    if '麻生妹' in jp and '麻生姉妹' not in jp:
        nv = nv.replace('麻生家的妹妹', '麻生妹妹')
        nv = nv.replace('<DQ>麻生妹<DQ>', '<DQ>麻生妹妹<DQ>')
        nv = nv.replace('这不是御月的麻生妹妹吗！', '这不是御月和麻生妹妹吗！')
        nv = nv.replace('够了！妹妹！', '够了！麻生妹妹！')
        nv = nv.replace('…我看到了妹妹', '…我看到了麻生妹妹')
        nv = re.sub(r'麻生妹(?!妹)', '麻生妹妹', nv)
        tagged('麻生妹')

    if 'さつきさん' in jp:
        nv = re.sub(r'皐月(先生|老师|小姐|同学|君)', '皐月', nv)
        tagged('さつきさん')

    if 'さつきくん' in jp or 'さつき君' in jp:
        nv = re.sub(r'(?<!小)皐月(?!君)', '皐月君', nv)
        tagged('さつきくん')

    if '御月さん' in jp:
        # 先归一既有后缀，再补裸名，避免「御月先生」变成「御月同学先生」
        nv = nv.replace('御月先生', '御月同学').replace('御月小姐', '御月同学')
        nv = re.sub(r'御月(?!同学|英理|大河|雄喜)', '御月同学', nv)
        tagged('御月さん')

    if '執行さん' in jp:
        nv = nv.replace('执行同学', '执行').replace('执行小姐', '执行')
        nv = nv.replace('执行先生', '执行')
        tagged('執行さん')

    if nv == v:
        continue

    # 自检：行数 / 超长 / 空译文；失败则整条回退
    a = re.split(r'\r?\n', jp)
    b = re.split(r'\r?\n', nv)
    ok = len(a) == len(b) and nv.strip()
    if ok:
        for x, y in zip(a, b):
            if len(y) > len(x):
                ok = False
                break
    if not ok:
        reason = '行数' if len(a) != len(b) else '超长'
        report.append((reason, jp[:40], v[:40], nv[:40]))
        if '御月さん' in jp or 'さつきくん' in jp or 'さつき君' in jp or '麻生妹' in jp:
            SKIP_ON_OVERFLOW.add(jp[:30])
        continue
    queue.append(jp)
    fix[str(len(queue))] = nv

bad = []
for k, zh in fix.items():
    jp = queue[int(k) - 1]
    a = re.split(r'\r?\n', jp)
    b = re.split(r'\r?\n', zh)
    if len(a) != len(b):
        bad.append((k, '行数 %d!=%d' % (len(b), len(a))))
        continue
    over = [(x, y) for x, y in zip(a, b) if len(y) > len(x)]
    if over:
        bad.append((k, '超长 %d>%d' % (len(over[0][1]), len(over[0][0]))))
        continue
    if not zh.strip():
        bad.append((k, '空译文'))

if bad:
    print('自检失败:', bad[:20])
    raise SystemExit(1)

print('=== 规则命中统计 ===')
for name in rule_names + ['FULL_OVERRIDE']:
    print('  %-12s %d 条' % (name, rule_stat.get(name, 0)))
print('=== 回退条目 ===')
for r, jp, v, nv in report:
    print(' ', r, '|', jp, '|', v, '=>', nv)

json.dump(queue, open(QF, 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(fix, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('已生成 queue/fix_%s.json %d 条' % (NAME, len(fix)))
