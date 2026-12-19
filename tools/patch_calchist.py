# -*- coding: utf-8 -*-
import sys
p = 'app/src/main/assets/index.html'
s = open(p, encoding='utf-8').read()
if 'id="histBtn"' in s:
    print('already patched'); sys.exit(0)

CSS = '''  .calc-hist{display:none}
  .calc-hist.show{display:block}
  .histrow{display:flex; justify-content:space-between; align-items:center; gap:8px; width:100%; background:var(--bg-2); border:0; border-radius:14px; padding:10px 14px; margin-bottom:6px; font:inherit; cursor:pointer; direction:ltr; text-align:left}
  .histrow .hex{color:var(--muted); font-size:13.5px}
  .histrow .hres{font-weight:800; font-size:14px; color:var(--num)}
  .panel#pc .calc-hist{max-height:170px; margin-top:0}
  .hrow{display:flex; gap:6px; justify-content:flex-end; margin-bottom:8px}
'''

HDR = ('    <div class="hrow">'
       '<button class="btn gh sm" id="histBtn" aria-label="سجل الحسابة">'
       '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>سجل</button>'
       '<button class="btn gh sm" id="histClear" style="display:none" aria-label="محو السجل">محو</button></div>\n')

JS = r'''document.getElementById('histBtn').onclick=function(){
  var h=document.getElementById('chist');
  h.classList.toggle('show');
  if(h.classList.contains('show'))showHist();
};
document.getElementById('histClear').onclick=function(){
  ask('محو سجل الحسابة كله؟').then(function(ok){
    if(!ok)return;
    D.calc=[];save();showHist();toast('انمحى السجل');
  });
};
function showHist(){
  var h=document.getElementById('chist');if(!h)return;
  h.innerHTML='';
  var list=D.calc||[];
  var cl=document.getElementById('histClear');
  if(cl)cl.style.display=list.length?'inline-flex':'none';
  if(!list.length){h.textContent='ما فيه عمليات محفوظة بعد';return}
  list.forEach(function(it){
    var parts=String(it).split(' = ');
    var ex0=parts[0]||String(it);
    var res=parts[1]||'';
    var b=el('button','histrow');b.type='button';
    b.appendChild(el('span','hex',ex0));
    b.appendChild(el('span','hres',res?'= '+res:''));
    b.onclick=function(){ex=ex0;dsp.textContent=ex;toast('رجّعنا العملية، كمّل عليها')};
    h.appendChild(b);
  });
}
'''

reps = [
 ("  @media (prefers-reduced-motion: reduce){", CSS + "  @media (prefers-reduced-motion: reduce){"),
 ('  <section class="panel" id="pc" aria-label="الحسابة">\n', '  <section class="panel" id="pc" aria-label="الحسابة">\n' + HDR),
 ("function showHist(){var h=document.getElementById('chist');if(h)h.textContent=(D.calc||[]).join('\\n')}", JS),
]
for a, b in reps:
    if a not in s:
        raise SystemExit('marker not found: ' + a[:70])
    s = s.replace(a, b, 1)
open(p, 'w', encoding='utf-8').write(s)
print('patched calchist ok')
