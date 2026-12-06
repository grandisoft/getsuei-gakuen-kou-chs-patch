# -*- coding: utf-8 -*-
"""A 线建队列工具：从 batches 的 mt_<pack>.json 建队列并导出日中对照。

用法: python mk_queue_A.py text_16_2-01_rt
"""
import io
import json
import sys

pack = sys.argv[1]
s = json.load(io.open('ui_zh/_state.json', encoding='utf-8'))
b = json.load(io.open('batches/mt_%s.json' % pack, encoding='utf-8'))
q = list(b.keys())
missing = [jp for jp in q if jp not in s]
assert not missing, (len(missing), missing[:2])
json.dump(q, io.open('polish/queue_A_pack_%s.json' % pack, 'w', encoding='utf-8'),
          ensure_ascii=False, indent=0)
out = io.open('review/A_%s.txt' % pack, 'w', encoding='utf-8')
for i, jp in enumerate(q):
    out.write('[%03d] JP: %s\n' % (i + 1, jp.replace('\r\n', ' ⏎ ')))
    out.write('     ZH: %s\n' % s[jp].replace('\r\n', ' ⏎ '))
    out.write('\n')
out.close()
print('%s queue %d 条, review 已导出' % (pack, len(q)))
