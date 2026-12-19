# -*- coding: utf-8 -*-
import sys
p = 'app/src/main/assets/index.html'
s = open(p, encoding='utf-8').read()
if 'id="ltime"' in s:
    print('already patched'); sys.exit(0)

ROW = ('    <div class="srow"><span>قفل تلقائي</span>'
       '<select id="ltime" aria-label="مهلة القفل التلقائي" style="width:auto; padding:8px 12px; font-size:13.5px">'
       '<option value="0">فورًا</option><option value="60000">دقيقة</option>'
       '<option value="300000">5 دقائق</option><option value="600000">10 دقائق</option></select></div>\n')

JS = r'''/* autoLock */
var LT=parseInt(localStorage.getItem('mula7azati.locktimeout')||'0',10);
if(isNaN(LT))LT=0;
var ltSel=document.getElementById('ltime');
if(ltSel){
  ltSel.value=String(LT);
  ltSel.onchange=function(){
    LT=parseInt(ltSel.value,10)||0;
    localStorage.setItem('mula7azati.locktimeout',String(LT));
    toast(LT==0?'يقفل فورًا أول ما تخرج من التطبيق':'يقفل بعد '+(LT/60000)+' دقيقة من الخروج');
  };
}
var hidAt=0;
document.addEventListener('visibilitychange',function(){
  if(!L||!L.pin)return;
  if(document.hidden){
    hidAt=Date.now();
    if(LT==0)showLock();
  } else if(hidAt){
    if(LT>0 && (Date.now()-hidAt)>=LT){showLock();abTry()}
    hidAt=0;
  }
});
'''

reps = [
 ('    <button class="btn gh wide" id="sheetClose">إغلاق</button>', ROW + '    <button class="btn gh wide" id="sheetClose">إغلاق</button>'),
 ("var fgt=document.getElementById('dlgForgot');", JS + "var fgt=document.getElementById('dlgForgot');"),
]
for a, b in reps:
    if a not in s:
        raise SystemExit('marker not found: ' + a[:70])
    s = s.replace(a, b, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched locktime ok')
