# -*- coding: utf-8 -*-
import sys

p = 'app/src/main/assets/index.html'
s = open(p, encoding='utf-8').read()
if 'v21RunBal' in s:
    print('already patched')
    sys.exit(0)
if 'v20Features' not in s or 'mtag' not in s or 'function rm(){' not in s:
    raise SystemExit('patch_v20.py must run before patch_v21.py')


def rep(old, new, n=1):
    global s
    if s.count(old) != n:
        raise SystemExit('marker count %d (expected %d): %r' % (s.count(old), n, old[:90]))
    s = s.replace(old, new, n)


# 1) CSS: amount column with a small running balance, and the small previous balance under الصافي
CSS = '''  /* v21Styles */
  .mamt-col{display:flex; flex-direction:column; align-items:center; gap:2px; flex:0 0 auto}
  .mrun{font-size:10.5px; font-weight:600; color:var(--muted); white-space:nowrap; font-variant-numeric:tabular-nums; line-height:1.25}
  .mrun span{unicode-bidi:isolate}
  .mprev{display:block; margin-top:3px; font-size:10px; font-weight:600; color:var(--muted); line-height:1.3; font-variant-numeric:tabular-nums}
  .mprev span{unicode-bidi:isolate}
'''
rep('</style>', CSS + '</style>')

# 2) HTML: small «الرصيد السابق» under the الصافي number in the summary box
rep('      <div><span class="mlbl">الصافي</span><b id="mBal">0</b></div>',
    '      <div><span class="mlbl">الصافي</span><b id="mBal">0</b><span class="mprev" id="mPrev" style="display:none"></span></div>')

# 3) JS: running balance after every operation + balance before the current month
JS = '''/* v21RunBal */
function mRunMap(){
  var all=(D.money||[]).filter(function(x){return x&&x.id!=null&&x.id!==''}).slice();
  all.sort(function(a,b){
    var ka=String(a.created||a.date||''),kb=String(b.created||b.date||'');
    if(ka!=kb)return ka<kb?-1:1;
    var da=String(a.date||''),db=String(b.date||'');
    if(da!=db)return da<db?-1:1;
    return 0;
  });
  var run=0,map={};
  all.forEach(function(x){
    var a=Number(x.amount)||0;
    run+=(x.type=='in'?a:-a);
    map[String(x.id)]=run;
  });
  return map;
}
function mPrevBalance(ym){
  var pv=0;
  (D.money||[]).forEach(function(x){
    var d=String(x.date||x.created||'');
    if(d.slice(0,7)<ym)pv+=(x.type=='in'?(Number(x.amount)||0):-(Number(x.amount)||0));
  });
  return pv;
}
function mBalText(host,label,val){
  host.textContent='';
  if(label)host.appendChild(document.createTextNode(label+' '));
  var n=el('span',null,mFmt(val));n.dir='ltr';host.appendChild(n);
}
'''
rep('function rm(){', JS + 'function rm(){')

# 4) rm(): fill the previous balance for the month filter and compute running balances
rep("  document.getElementById('mBal').style.color=((inn-out)>=0?'var(--brand)':'var(--danger)');",
    "  document.getElementById('mBal').style.color=((inn-out)>=0?'var(--brand)':'var(--danger)');\n"
    "  var pvEl=document.getElementById('mPrev');\n"
    "  if(pvEl){\n"
    "    if(mf=='month'){pvEl.style.display='block'; mBalText(pvEl,'الرصيد السابق',mPrevBalance(ym));}\n"
    "    else{pvEl.style.display='none';}\n"
    "  }\n"
    "  var runMap=mRunMap();")

# 5) rm(): each operation row shows a small balance after that operation next to the amount
rep("    c.appendChild(el('b','mamt '+(x.type=='in'?'in':'out'),mFmt(Number(x.amount)||0)));",
    "    var ac=el('div','mamt-col');\n"
    "    ac.appendChild(el('b','mamt '+(x.type=='in'?'in':'out'),mFmt(Number(x.amount)||0)));\n"
    "    var rbv=runMap[String(x.id)];\n"
    "    if(rbv!=null){\n"
    "      var rb=el('span','mrun');\n"
    "      rb.appendChild(document.createTextNode('الرصيد '));\n"
    "      var rn2=el('span',null,mFmt(rbv));rn2.dir='ltr';rb.appendChild(rn2);\n"
    "      ac.appendChild(rb);\n"
    "    }\n"
    "    c.appendChild(ac);")

open(p, 'w', encoding='utf-8').write(s)
print('patched v21 ok')
