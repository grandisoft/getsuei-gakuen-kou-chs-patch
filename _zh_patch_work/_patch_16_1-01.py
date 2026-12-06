# -*- coding: utf-8 -*-
import io
p = 'mk_fix_16_1-01_rt.py'
s = io.open(p, encoding='utf-8', newline='').read()
bs = chr(92); nl = bs + 'r' + bs + 'n'
pairs = [
 ('是因为那个吗，御月每天早上监督我的任务，', '是因为那个吗，御月每天监督我的任务，'),
 ('呜、呜——……', '呜、呜——'),
 ('委员长搞的，不是晨练而是早晨魔界之门搜寻。', '委员长搞的，不是晨练，是晨间魔界门搜寻。'),
 ('说到魔界之门，他可是会跳进河里住院的委员长吧？',
  '说到魔界之门，' + nl + '他可是会跳河住院的委员长吧？'),
]
for a, b in pairs:
    assert a in s, a
    s = s.replace(a, b, 1)
io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('patched')
