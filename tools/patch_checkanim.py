# -*- coding: utf-8 -*-
import sys
p = 'app/src/main/assets/index.html'
s = open(p, encoding='utf-8').read()
if 'checkDraw' in s:
    print('already patched'); sys.exit(0)

CSS = '''  /* checkDraw */
  @keyframes drawTick{from{stroke-dashoffset:22} to{stroke-dashoffset:0}}
  @keyframes fillPop{0%{transform:scale(.6)}55%{transform:scale(1.18)}100%{transform:scale(1)}}
  .chk svg path{stroke-dasharray:22; stroke-dashoffset:0}
  .it.done .chk{animation:fillPop .38s cubic-bezier(.3,1.5,.5,1)}
  .it.done .chk svg path{animation:drawTick .32s ease-out}
'''

reps = [
 ("  @media (prefers-reduced-motion: reduce){", CSS + "  @media (prefers-reduced-motion: reduce){"),
]
for a, b in reps:
    if a not in s:
        raise SystemExit('marker not found: ' + a[:70])
    s = s.replace(a, b, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched checkanim ok')
