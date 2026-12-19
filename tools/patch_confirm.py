# -*- coding: utf-8 -*-
import sys
p = 'app/src/main/assets/index.html'
s = open(p, encoding='utf-8').read()
if 'confirmDone' in s:
    print('already patched'); sys.exit(0)

reps = [
 ("    d.onclick=function(){D.tasks=D.tasks.filter(function(y){return y.id!=t.id});save();rt()};",
  "    d.onclick=function(){ask('حذف هذه المهمة؟').then(function(ok){if(!ok)return;D.tasks=D.tasks.filter(function(y){return y.id!=t.id});save();rt();toast('انحذفت المهمة')})};"),
 ("    d.onclick=function(){D.shop=D.shop.filter(function(y){return y.id!=s.id});save();rs()};",
  "    d.onclick=function(){ask('حذف هذا العنصر من القائمة؟').then(function(ok){if(!ok)return;D.shop=D.shop.filter(function(y){return y.id!=s.id});save();rs();toast('انحذف العنصر')})};"),
 ("    d.onclick=function(){D.ideas=D.ideas.filter(function(y){return y.id!=x.id});save();ri()};tl3.appendChild(d);",
  "    d.onclick=function(){ask('حذف هذه الفكرة؟').then(function(ok){if(!ok)return;D.ideas=D.ideas.filter(function(y){return y.id!=x.id});save();ri();toast('انحذفت الفكرة')})};tl3.appendChild(d);"),
 ("    d.onclick=function(){D.money=D.money.filter(function(y){return y.id!=x.id});save();rm()};",
  "    d.onclick=function(){ask('حذف هذه العملية؟').then(function(ok){if(!ok)return;D.money=D.money.filter(function(y){return y.id!=x.id});save();rm();toast('انحذفت العملية')})};"),
 ("document.getElementById('tclear').onclick=function(){D.tasks=D.tasks.filter(function(t){return !t.done});save();rt()};",
  "document.getElementById('tclear').onclick=function(){ask('حذف كل المهام المنجزة؟').then(function(ok){if(!ok)return;D.tasks=D.tasks.filter(function(t){return !t.done});save();rt();toast('انحذفت المنجزة')})};\n/* confirmDone */"),
 ("document.getElementById('sclear').onclick=function(){D.shop=D.shop.filter(function(x){return !x.done});save();rs()};",
  "document.getElementById('sclear').onclick=function(){ask('حذف كل المشترى من القائمة؟').then(function(ok){if(!ok)return;D.shop=D.shop.filter(function(x){return !x.done});save();rs();toast('انحذف المشترى')})};"),
]
for a, b in reps:
    if a not in s:
        raise SystemExit('marker not found: ' + a[:70])
    s = s.replace(a, b, 1)
s = s.replace('<button class="btn pri" id="dlgy" style="flex:1">حذف</button>', '<button class="btn pri" id="dlgy" style="flex:1">تأكيد</button>', 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched confirm ok')
