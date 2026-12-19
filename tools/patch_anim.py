# -*- coding: utf-8 -*-
import sys
p = 'app/src/main/assets/index.html'
s = open(p, encoding='utf-8').read()
if 'popAnim' in s:
    print('already patched'); sys.exit(0)

CSS = '''  /* popAnim */
  @keyframes popTap{0%{transform:scale(1)}35%{transform:scale(.88)}70%{transform:scale(1.09)}100%{transform:scale(1)}}
  @keyframes popTapBig{0%{transform:scale(1)}35%{transform:scale(.93)}70%{transform:scale(1.04)}100%{transform:scale(1)}}
  .ico:active,nav button:active,.chk:active{animation:popTap .34s cubic-bezier(.3,1.4,.5,1)}
  .btn:active,.chips button:active,.tabs button:active,.cg button:active{animation:popTapBig .3s cubic-bezier(.3,1.4,.5,1)}
  .card:active,.it:active{transform:scale(.99); transition:transform .12s}
'''

reps = [
 ("  @media (prefers-reduced-motion: reduce){", CSS + "  @media (prefers-reduced-motion: reduce){"),
]
for a, b in reps:
    if a not in s:
        raise SystemExit('marker not found: ' + a[:70])
    s = s.replace(a, b, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched anim ok')
