# -*- coding: utf-8 -*-
import sys
p = 'app/src/main/assets/index.html'
s = open(p, encoding='utf-8').read()
if 'unslopApplied' in s:
    print('already patched'); sys.exit(0)

CSS = '''  button:focus-visible{outline:none; box-shadow:0 0 0 4px var(--brand-2); border-color:var(--brand)}
  .btn.sm{min-height:44px}
  .chips button{min-height:44px}
  .tabs button{min-height:44px}
  .cg button{min-height:56px}
'''

reps = [
  ("  @media (prefers-reduced-motion: reduce){", CSS + "  @media (prefers-reduced-motion: reduce){"),
  ("if(due.length){txt='\\uD83D\\uDCCC '+(due[0].body||'مهمة')+(due.length>1?' +'+(due.length-1):'')+' — مستحقة اليوم'}",
   "if(due.length){txt='مستحقة اليوم: '+(due[0].body||'مهمة')+(due.length>1?' و'+(due.length-1)+' غيرها':'')}"),
  ("else if(open.length){txt='\\u2705 '+open.length+' مهمة مفتوحة \\u00b7 '+D.notes.length+' ملاحظة'}",
   "else if(open.length){txt=open.length+' مهمة مفتوحة، '+D.notes.length+' ملاحظة'}"),
  ("else {txt='\\uD83D\\uDCDD '+D.notes.length+' ملاحظة \\u00b7 لا مهام مفتوحة'}",
   "else {txt=D.notes.length+' ملاحظة، ولا مهام مفتوحة'}"),
  ("toast('النسخة غير صالحة')", "toast('النسخة ما انقرأت، تأكد إنك لصقت محتوى ملف النسخة كامل')"),
  ("var imD=document.getElementById('dlgImp');", "/* unslopApplied */\nvar imD=document.getElementById('dlgImp');"),
]
for a, b in reps:
    if a not in s:
        raise SystemExit('marker not found: ' + a[:70])
    s = s.replace(a, b, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched unslop ok')
