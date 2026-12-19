# -*- coding: utf-8 -*-
import sys
p = 'app/src/main/assets/index.html'
s = open(p, encoding='utf-8').read()
if 'id="pm"' in s:
    print('already patched'); sys.exit(0)

CSS = '''  .mamt{font-size:15px; font-weight:800; font-variant-numeric:tabular-nums; white-space:nowrap; padding:0 6px}
  .mamt.out{color:var(--danger)} .mamt.in{color:var(--brand)}
  .msum{display:flex; gap:8px; justify-content:space-between; text-align:center}
  .msum>div{flex:1}
  .mlbl{display:block; font-size:11.5px; color:var(--muted); font-weight:700; margin-bottom:2px}
  .msum b{font-size:16px; font-variant-numeric:tabular-nums}
  .btn.seg{flex:1; min-height:40px; font-size:13px; padding:0 10px}
  .btn.seg[aria-pressed="true"]{background:var(--btn-bg); color:var(--btn-fg); border-color:transparent}
  nav button{font-size:9.5px} nav button svg{width:21px; height:21px}
'''

SECTION = '''  <section class="panel" id="pm" aria-label="المصاريف">
    <div class="box">
      <div class="row" style="gap:8px; margin-bottom:8px">
        <button class="btn seg" id="mOut" aria-pressed="true">عليّ (مصروف)</button>
        <button class="btn seg" id="mIn" aria-pressed="false">لي (دخل)</button>
      </div>
      <input id="mAmt" type="number" inputmode="decimal" step="0.01" placeholder="المبلغ">
      <input id="mDesc" placeholder="الوصف: صرفت على إيش؟" style="margin-top:8px">
      <button class="btn pri wide" id="mAdd" style="margin-top:8px">إضافة</button>
    </div>
    <div class="box msum">
      <div><span class="mlbl">عليّ</span><b id="mOutT">0</b></div>
      <div><span class="mlbl">لي</span><b id="mInT">0</b></div>
      <div><span class="mlbl">الباقي</span><b id="mBal">0</b></div>
    </div>
    <div class="tabs" id="mf" role="group" aria-label="تصفية المصاريف">
      <button data-f="month" aria-pressed="true">هذا الشهر</button>
      <button data-f="all" aria-pressed="false">الكل</button>
    </div>
    <div id="ml" role="list"></div>
  </section>
'''

NAVBTN = '''  <button data-t="m"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="6" width="18" height="13" rx="3"/><path d="M3 10h18"/><path d="M16 15h2"/></svg>مصاريف</button>
'''

JS = r'''/* money */
var MTYPE='out';
function setMT(t){
  MTYPE=t;
  var a=document.getElementById('mOut'),b=document.getElementById('mIn');
  a.setAttribute('aria-pressed',t=='out'?'true':'false');
  b.setAttribute('aria-pressed',t=='in'?'true':'false');
}
document.getElementById('mOut').onclick=function(){setMT('out')};
document.getElementById('mIn').onclick=function(){setMT('in')};
var mf='month';
[].forEach.call(document.querySelectorAll('#mf button'),function(b){
  b.onclick=function(){
    mf=b.dataset.f;
    [].forEach.call(document.querySelectorAll('#mf button'),function(x){x.setAttribute('aria-pressed',x==b?'true':'false')});
    rm();
  };
});
function mFmt(v){return (Math.round(v*100)/100).toLocaleString('en-US',{maximumFractionDigits:2})}
function rm(){
  D.money=D.money||[];
  var ym=now().slice(0,7);
  var list=D.money.filter(function(x){return mf=='all'?true:((x.date||x.created||'')+'').slice(0,7)==ym});
  var out=0,inn=0;
  list.forEach(function(x){if(x.type=='in')inn+=Number(x.amount)||0;else out+=Number(x.amount)||0});
  document.getElementById('mOutT').textContent=mFmt(out);
  document.getElementById('mInT').textContent=mFmt(inn);
  document.getElementById('mBal').textContent=mFmt(inn-out);
  var w=document.getElementById('ml');w.innerHTML='';
  if(!list.length){w.appendChild(emptyState('ما فيه عمليات مسجّلة بعد'));return}
  list.slice().sort(function(a,b){return (b.created||'').localeCompare(a.created||'')}).forEach(function(x){
    var c=el('div','it');c.setAttribute('role','listitem');
    var bd=el('div','bd');
    bd.appendChild(el('div','t',x.desc||'(بدون وصف)'));
    bd.appendChild(el('div','s',fdt(x.created)));
    c.appendChild(bd);
    c.appendChild(el('b','mamt '+(x.type=='in'?'in':'out'),(x.type=='in'?'+ ':'- ')+mFmt(Number(x.amount)||0)));
    var d=el('button','ico');d.appendChild(ic(MIN));d.setAttribute('aria-label','حذف العملية');
    d.onclick=function(){D.money=D.money.filter(function(y){return y.id!=x.id});save();rm()};
    c.appendChild(d);
    w.appendChild(c);
  });
}
document.getElementById('mAdd').onclick=function(){
  var a=parseFloat(document.getElementById('mAmt').value);
  var d=document.getElementById('mDesc').value.trim();
  if(!(a>0)){toast('اكتب المبلغ');return}
  D.money=D.money||[];
  D.money.push({id:uid(),amount:a,type:MTYPE,desc:d,date:now().slice(0,10),created:now()});
  document.getElementById('mAmt').value='';document.getElementById('mDesc').value='';
  save();rm();toast(MTYPE=='in'?'أُضيف الدخل':'أُضيف المصروف');
};
document.getElementById('mDesc').addEventListener('keydown',function(e){if(e.key=='Enter')document.getElementById('mAdd').click()});
rm();
'''

reps = [
  ("  @media (prefers-reduced-motion: reduce){", CSS + "  @media (prefers-reduced-motion: reduce){"),
  ("</main>", SECTION + "</main>"),
  ("</nav>", NAVBTN + "</nav>"),
  ("D={notes:[],tasks:[],shop:[],ideas:[],calc:[]}", "D={notes:[],tasks:[],shop:[],ideas:[],calc:[],money:[]}"),
  ("D.calc=r.calc||[]}", "D.calc=r.calc||[];D.money=r.money||[]}"),
  ("TT={n:'ملاحظاتي',t:'مهامي',s:'المشتريات',i:'أفكار وروابط',c:'حسابة'},P={n:'pn',t:'pt',s:'ps',i:'pi',c:'pc'}",
   "TT={n:'ملاحظاتي',t:'مهامي',s:'المشتريات',i:'أفكار وروابط',c:'حسابة',m:'المصاريف'},P={n:'pn',t:'pt',s:'ps',i:'pi',c:'pc',m:'pm'}"),
  ("    if(Array.isArray(j.calc))D.calc=j.calc;", "    if(Array.isArray(j.calc))D.calc=j.calc;\n    if(Array.isArray(j.money))D.money=j.money;"),
  ("var imD=document.getElementById('dlgImp');", JS + "\nvar imD=document.getElementById('dlgImp');"),
]

for a, b in reps:
    if a not in s:
        raise SystemExit('marker not found: ' + a[:60])
    s = s.replace(a, b, 1)

open(p, 'w', encoding='utf-8').write(s)
print('patched money ok')
