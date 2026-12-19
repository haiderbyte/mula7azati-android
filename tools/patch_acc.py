# -*- coding: utf-8 -*-
import sys
p = 'app/src/main/assets/index.html'
s = open(p, encoding='utf-8').read()
if 'mtag' in s:
    print('already patched'); sys.exit(0)

reps = [
  ("    c.appendChild(el('b','mamt '+(x.type=='in'?'in':'out'),(x.type=='in'?'+ ':'- ')+mFmt(Number(x.amount)||0)));",
   "    var tg=el('span','pill mtag',''); tg.textContent=(x.type=='in'?'له':'عليه');\n"
   "    tg.style.background=(x.type=='in'?'var(--brand-2)':'rgba(185,58,50,.12)');\n"
   "    tg.style.color=(x.type=='in'?'var(--brand)':'var(--danger)');\n"
   "    c.appendChild(tg);\n"
   "    c.appendChild(el('b','mamt '+(x.type=='in'?'in':'out'),mFmt(Number(x.amount)||0)));"),
  ("      <div><span class=\"mlbl\">الباقي</span><b id=\"mBal\">0</b></div>",
   "      <div><span class=\"mlbl\">الصافي</span><b id=\"mBal\">0</b></div>"),
  ("        <button class=\"btn seg\" id=\"mOut\" aria-pressed=\"true\">عليّ (مصروف)</button>\n        <button class=\"btn seg\" id=\"mIn\" aria-pressed=\"false\">لي (دخل)</button>",
   "        <button class=\"btn seg\" id=\"mOut\" aria-pressed=\"true\">عليه</button>\n        <button class=\"btn seg\" id=\"mIn\" aria-pressed=\"false\">له</button>"),
  ("    bd.appendChild(el('div','s',fdt(x.created)));",
   "    bd.appendChild(el('div','s',fdt(x.created)+(x.type=='in'?' · دخل':' · مصروف')));"),
  ("      <div><span class=\"mlbl\">عليّ</span><b id=\"mOutT\">0</b></div>",
   "      <div><span class=\"mlbl\">عليه</span><b id=\"mOutT\">0</b></div>"),
  ("      <div><span class=\"mlbl\">لي</span><b id=\"mInT\">0</b></div>",
   "      <div><span class=\"mlbl\">له</span><b id=\"mInT\">0</b></div>"),
]
for a, b in reps:
    if a not in s:
        raise SystemExit('marker not found: ' + a[:70])
    s = s.replace(a, b, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched acc ok')
