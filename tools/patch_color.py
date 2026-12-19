# -*- coding: utf-8 -*-
import sys
p = 'app/src/main/assets/index.html'
s = open(p, encoding='utf-8').read()
if 'mAmtColored' in s:
    print('already patched'); sys.exit(0)

reps = [
  ("  b.setAttribute('aria-pressed',t=='in'?'true':'false');\n}",
   "  b.setAttribute('aria-pressed',t=='in'?'true':'false');\n"
   "  var am=document.getElementById('mAmt');\n"
   "  if(am) am.style.color=(t=='in'?'var(--brand)':'var(--danger)');\n"
   "  var ds=document.getElementById('mDesc');\n"
   "  if(ds) ds.placeholder=(t=='in'?'الوصف: من وين جاك؟':'الوصف: صرفت على إيش؟');\n"
   "}\n"
   "/* mAmtColored */"),
  ("  document.getElementById('mBal').textContent=mFmt(inn-out);",
   "  document.getElementById('mBal').textContent=mFmt(inn-out);\n"
   "  document.getElementById('mOutT').style.color='var(--danger)';\n"
   "  document.getElementById('mInT').style.color='var(--brand)';\n"
   "  document.getElementById('mBal').style.color=((inn-out)>=0?'var(--brand)':'var(--danger)');"),
]
for a, b in reps:
    if a not in s:
        raise SystemExit('marker not found: ' + a[:70])
    s = s.replace(a, b, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched color ok')
