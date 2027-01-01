# -*- coding: utf-8 -*-
# v25.0 — motion pack:
#  1) number roll (money totals, balance, calculator result)
#  2) copy button check micro-animation + thin spending progress bar
#  3) drag-and-drop task reorder (touch hold, lift/scale, saved order)
#  4) FLIP list reorder animation in every list
#  5) word-by-word reveal + soft rising glow on empty states and section title
#  6) springy dark-mode switch + stateful (check) buttons
import sys

p = 'app/src/main/assets/index.html'
try:
    src_path = sys.argv[1] if len(sys.argv) > 1 else p
    out_path = sys.argv[2] if len(sys.argv) > 2 else src_path
    s = open(src_path, encoding='utf-8').read()
except IndexError:
    raise SystemExit('usage: patch_v25.py [in] [out]')
if 'v25Motion' in s:
    print('already patched')
    sys.exit(0)
if 'v24Micro' not in s:
    raise SystemExit('patch_v24.py must run before patch_v25.py')


def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        raise SystemExit('marker count %d (expected %d): %r' % (c, n, old[:100]))
    s = s.replace(old, new, n)


# ---------- CSS ----------
CSS = r'''  /* v25Motion */
  .msum{flex-wrap:wrap}
  .mprog{flex:1 0 100%; width:100%; margin-top:4px}
  .mprog-track{height:4px; border-radius:999px; background:var(--bg-2); overflow:hidden}
  .mprog-fill{height:100%; width:0; border-radius:999px; background:var(--brand); transition:width .6s cubic-bezier(.2,.8,.2,1), background .3s ease}
  .mprog-fill.over{background:var(--danger)}
  .mprog-lbl{display:block; font-size:11.5px; color:var(--muted); font-weight:700; margin-top:6px; text-align:start}
  .cpbtn .cp-ok{display:none}
  .cpbtn.copied{background:var(--brand-2); color:var(--brand)}
  .cpbtn.copied .cp-ic{display:none}
  .cpbtn.copied .cp-ok{display:block; animation:cpPop .34s cubic-bezier(.3,1.6,.5,1)}
  @keyframes cpPop{0%{transform:scale(.4); opacity:0} 60%{transform:scale(1.16); opacity:1} 100%{transform:scale(1)}}
  #tl .it{position:relative; transition:transform .22s cubic-bezier(.2,.8,.2,1), box-shadow .2s ease, opacity .2s ease}
  #tl .it.dragging{z-index:6; box-shadow:var(--shadow-2); opacity:.98; transition:none; will-change:transform}
  #tl .it.dragging .chk{transform:scale(.86)}
  .sw{position:relative; width:50px; height:30px; border-radius:999px; background:var(--bg-2); border:1px solid var(--line-strong); cursor:pointer; padding:0; flex:0 0 auto; transition:background .28s ease, border-color .28s ease}
  .sw i{position:absolute; top:3px; inset-inline-start:3px; width:22px; height:22px; border-radius:50%; background:var(--card); box-shadow:0 2px 6px rgba(20,22,30,.25); transition:transform .36s cubic-bezier(.34,1.56,.64,1)}
  html[data-theme="dark"] .sw i{background:#f2f2ec}
  .sw[aria-checked="true"]{background:var(--brand); border-color:transparent}
  .sw[aria-checked="true"] i{transform:translateX(-20px)}
  .btn .ok-check{display:none; width:18px; height:18px; stroke-width:2.7; margin:0 auto}
  .btn.okflash{background:var(--brand); color:var(--on-brand); border-color:transparent}
  .btn.okflash>*:not(.ok-check){display:none}
  .btn.okflash .ok-check{display:block; animation:cpPop .34s cubic-bezier(.3,1.6,.5,1)}
  .th-fab.spring{animation:fabSpring .44s cubic-bezier(.34,1.56,.64,1)}
  @keyframes fabSpring{0%{transform:scale(1) rotate(0)} 38%{transform:scale(.84) rotate(-16deg)} 68%{transform:scale(1.1) rotate(7deg)} 100%{transform:scale(1) rotate(0)}}
  .rv-txt{position:relative}
  .rv-word{display:inline-block; opacity:0; transform:translateY(9px); animation:rvUp .5s cubic-bezier(.2,.7,.2,1) forwards}
  @keyframes rvUp{to{opacity:1; transform:translateY(0)}}
  .rv-glow{position:absolute; inset-inline:10%; top:10%; bottom:10%; border-radius:26px; pointer-events:none; z-index:0; background:linear-gradient(to top, var(--brand-2), transparent 72%); opacity:0; transform:translateY(34%) scale(.9); animation:rvGlow 1.15s cubic-bezier(.2,.7,.2,1) forwards}
  @keyframes rvGlow{0%{opacity:0; transform:translateY(34%) scale(.9)} 32%{opacity:1} 100%{opacity:0; transform:translateY(-10%) scale(1.05)}}
  .empty{position:relative; overflow:hidden}
  .empty>*:not(.rv-glow){position:relative; z-index:1}
  .ttl{position:relative}
  .ttl .rv-glow{inset-inline:-6px; top:-6px; bottom:-6px; border-radius:16px; animation:none; opacity:0}
  .ttl .rv-glow.go{animation:rvGlow 1.15s cubic-bezier(.2,.7,.2,1)}
  @media (prefers-reduced-motion: reduce){
    .rv-word{animation:none !important; opacity:1 !important; transform:none !important}
    .rv-glow{animation:none !important; opacity:0 !important}
    .cpbtn.copied .cp-ok,.btn.okflash .ok-check,.th-fab.spring{animation:none !important}
    .sw i,.mprog-fill,#tl .it{transition:none !important}
  }
'''
rep('</style>', CSS + '</style>')

# ---------- HTML ----------
rep('<div class="ttl"><span id="today"></span><h1 id="ttl">ملاحظاتي</h1></div>',
    '<div class="ttl"><span class="rv-glow" id="ttlGlow" aria-hidden="true"></span><span id="today"></span><h1 id="ttl">ملاحظاتي</h1></div>')

rep('<div class="box msum">\n      <div><span class="mlbl">عليه</span><b id="mOutT">0</b></div>\n      <div><span class="mlbl">له</span><b id="mInT">0</b></div>\n      <div><span class="mlbl">الصافي</span><b id="mBal">0</b><span class="mprev" id="mPrev" style="display:none"></span></div>\n    </div>',
    '<div class="box msum">\n      <div><span class="mlbl">عليه</span><b id="mOutT">0</b></div>\n      <div><span class="mlbl">له</span><b id="mInT">0</b></div>\n      <div><span class="mlbl">الصافي</span><b id="mBal">0</b><span class="mprev" id="mPrev" style="display:none"></span></div>\n      <div class="mprog" id="mProg"><div class="mprog-track"><div class="mprog-fill" id="mProgFill"></div></div><span class="mprog-lbl" id="mProgLbl"></span></div>\n    </div>')

rep('    <div class="srow"><span>قفل التطبيق</span>',
    '    <div class="srow"><span>الوضع الليلي</span><button class="sw" id="thSw" role="switch" aria-checked="false" aria-label="الوضع الليلي"><i></i></button></div>\n    <div class="srow"><span>قفل التطبيق</span>')

# ---------- JS: theme toggle springs + syncs the switch ----------
rep("""  thBtn.setAttribute('aria-pressed',t=='dark'?'true':'false');
  if(metaTheme)metaTheme.setAttribute('content',t=='dark'?'#0e1020':'#f5f5fd');
}""",
    """  thBtn.setAttribute('aria-pressed',t=='dark'?'true':'false');
  if(metaTheme)metaTheme.setAttribute('content',t=='dark'?'#0e1020':'#f5f5fd');
  thBtn.classList.remove('spring');if(!reduced()){void thBtn.offsetWidth;thBtn.classList.add('spring')}
  syncThSw();
}""")

# ---------- JS: tab title reveal + glow ----------
rep("  document.getElementById('ttl').textContent=TT[k];",
    """  revealInto(document.getElementById('ttl'),'ttl',TT[k]);
  var _tg=document.getElementById('ttlGlow');
  if(_tg&&!reduced()){_tg.classList.remove('go');void _tg.offsetWidth;_tg.classList.add('go')}""")

# ---------- JS: empty state reveal ----------
rep("""function emptyState(txt){
  var w=el('div','empty');
  w.appendChild(ic(['M17 3a2 2 0 0 1 2 2v15a1 1 0 0 1-1.496.868l-4.512-2.578a2 2 0 0 0-1.984 0l-4.512 2.578A1 1 0 0 1 5 20V5a2 2 0 0 1 2-2z']));
  w.appendChild(el('div',null,txt));
  return w;
}""",
    """function emptyState(txt){
  var w=el('div','empty');
  var gl=el('span','rv-glow');gl.setAttribute('aria-hidden','true');w.appendChild(gl);
  w.appendChild(ic(['M17 3a2 2 0 0 1 2 2v15a1 1 0 0 1-1.496.868l-4.512-2.578a2 2 0 0 0-1.984 0l-4.512 2.578A1 1 0 0 1 5 20V5a2 2 0 0 1 2-2z']));
  var d=el('div','rv-txt');w.appendChild(d);
  revealInto(d,'empty:'+txt,txt);
  return w;
}""")

# ---------- JS: notes list (FLIP + data-id + copy check + stateful save) ----------
rep("function rn(){\n  var q=nm(ns.value.trim());",
    "function rn(){\n  var _fl=flipSnap(nl);\n  var q=nm(ns.value.trim());")

rep("""    var c=el('div','card');c.setAttribute('role','listitem');
    var m=el('div','meta');m.appendChild(document.createTextNode(fmt(n.updated||n.created)));""",
    """    var c=el('div','card');c.setAttribute('role','listitem');c.setAttribute('data-id',n.id);
    var m=el('div','meta');m.appendChild(document.createTextNode(fmt(n.updated||n.created)));""")

rep("""    var cp=el('button','btn gh sm');cp.appendChild(ic(CPY));cp.setAttribute('aria-label','نسخ الملاحظة');
    cp.onclick=function(){
      if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(n.body).then(function(){toast('انسخت الملاحظة')},function(){toast('ما قدرنا ننسخ')})}
      else{toast('ما قدرنا ننسخ')}
    };""",
    """    var cp=cpArm(el('button','btn gh sm cpbtn'));cp.setAttribute('aria-label','نسخ الملاحظة');
    cp.onclick=function(){
      if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(n.body).then(function(){cpDone(cp);toast('انسخت الملاحظة')},function(){toast('ما قدرنا ننسخ')})}
      else{toast('ما قدرنا ننسخ')}
    };""")

rep("s.onclick=function(){var v=ta.value.trim();if(!v)return;n.body=v;n.tag=sel.value;n.updated=now();save();rn();toast('انحفظت الملاحظة')};",
    "s.onclick=function(){var v=ta.value.trim();if(!v)return;n.body=v;n.tag=sel.value;n.updated=now();save();rn();toast('انحفظت الملاحظة');okFlash(s)};")

rep("""    c.appendChild(tl);
    nl.appendChild(c);
  });
}""",
    """    c.appendChild(tl);
    nl.appendChild(c);
  });
  flipPlay(nl,_fl);
}""")

rep("nt.value='';save();rn();toast('أُضيفت الملاحظة');\n};",
    "nt.value='';save();rn();toast('أُضيفت الملاحظة');okFlash(document.getElementById('na'));\n};")

# ---------- JS: tasks (sort order + drag handle + FLIP + stateful add) ----------
rep("""function rt(){
  var o=D.tasks.slice().sort(function(a,b){if(a.done!=b.done)return a.done?1:-1;return(a.due||'9999').localeCompare(b.due||'9999')});""",
    """function rt(){
  var _fl=flipSnap(tl2);
  var o=taskSorted();""")

rep("""    var it=el('div','it'+(t.done?' done':''));it.setAttribute('role','listitem');
    if(bounceTask&&String(bounceTask)==String(t.id))""",
    """    var it=el('div','it'+(t.done?' done':''));it.setAttribute('role','listitem');it.setAttribute('data-id',t.id);
    if(bounceTask&&String(bounceTask)==String(t.id))""")

rep("    eb.onclick=function(){\n      it.innerHTML='';",
    "    eb.onclick=function(){\n      it.__editing=1;\n      it.innerHTML='';")

rep("""    it.appendChild(d);
    tl2.appendChild(it);
  });
}""",
    """    it.appendChild(d);
    dragArm(it,t.id);
    tl2.appendChild(it);
  });
  flipPlay(tl2,_fl);
}""")

rep("""  D.tasks.push(nt);
  document.getElementById('tk').value='';document.getElementById('td').value='';if(rpEl)rpEl.value='';
  save();rt();toast('أُضيفت المهمة');""",
    """  var _mo=minOrd(D.tasks);if(_mo!=null)nt.ord=_mo-1;
  D.tasks.push(nt);
  document.getElementById('tk').value='';document.getElementById('td').value='';if(rpEl)rpEl.value='';
  save();rt();toast('أُضيفت المهمة');okFlash(document.getElementById('ta'));""")

# ---------- JS: shopping list ----------
rep("function rs(){\n  var l=D.shop.filter(function(s){return !s.done}).length;",
    "function rs(){\n  var _fl=flipSnap(sl);\n  var l=D.shop.filter(function(s){return !s.done}).length;")

rep("    var it=el('div','it'+(s.done?' done':''));it.setAttribute('role','listitem');\n    if(bounceShop&&String(bounceShop)==String(s.id))",
    "    var it=el('div','it'+(s.done?' done':''));it.setAttribute('role','listitem');it.setAttribute('data-id',s.id);\n    if(bounceShop&&String(bounceShop)==String(s.id))")

rep("""    sl.appendChild(it);
  });
}""",
    """    sl.appendChild(it);
  });
  flipPlay(sl,_fl);
}""")

rep("i.value='';i.focus();save();rs();toast('أُضيف للقائمة');",
    "i.value='';i.focus();save();rs();toast('أُضيف للقائمة');okFlash(document.getElementById('sa'));")

# ---------- JS: ideas ----------
rep("function ri(){\n  il.innerHTML='';",
    "function ri(){\n  var _fl=flipSnap(il);\n  il.innerHTML='';")

rep("""    var c=el('div','card');c.setAttribute('role','listitem');
    c.appendChild(el('div','meta',fmt(x.created)));""",
    """    var c=el('div','card');c.setAttribute('role','listitem');c.setAttribute('data-id',x.id);
    c.appendChild(el('div','meta',fmt(x.created)));""")

rep("c.appendChild(tl3);il.appendChild(c);\n  });\n}",
    "c.appendChild(tl3);il.appendChild(c);\n  });\n  flipPlay(il,_fl);\n}")

rep("document.getElementById('it').value='';document.getElementById('iu').value='';save();ri();toast('انحفظت الفكرة');",
    "document.getElementById('it').value='';document.getElementById('iu').value='';save();ri();toast('انحفظت الفكرة');okFlash(document.getElementById('ia'));")

# ---------- JS: calculator result rolls ----------
rep("""  var k=b.dataset.k;
  if(k=='C'){ex='';dsp.textContent='0';return}
  if(k=='B'){ex=ex.slice(0,-1);dsp.textContent=ex||'0';return}
  if(k=='='){
    var v=ev(ex);
    if(v!==null){D.calc=D.calc||[];D.calc.unshift(ex+' = '+v);D.calc=D.calc.slice(0,8);save();showHist()}
    dsp.textContent=(v===null)?'خطأ':String(v);
    ex=(v===null)?'':String(v);
    return;
  }""",
    """  var k=b.dataset.k;
  nfCancel(dsp);
  if(k=='C'){ex='';dsp.textContent='0';nfStore(dsp,0);return}
  if(k=='B'){ex=ex.slice(0,-1);dsp.textContent=ex||'0';return}
  if(k=='='){
    var v=ev(ex);
    if(v!==null){D.calc=D.calc||[];D.calc.unshift(ex+' = '+v);D.calc=D.calc.slice(0,8);save();showHist()}
    if(v===null){dsp.textContent='خطأ'}else{nfSet(dsp,v,calcFmt)}
    ex=(v===null)?'':String(v);
    return;
  }""")

# ---------- JS: money totals roll + progress bar + FLIP ----------
rep("function rm(){\n  D.money=D.money||[];",
    "function rm(){\n  var _fl=flipSnap(document.getElementById('ml'));\n  D.money=D.money||[];")

rep("""  document.getElementById('mOutT').textContent=mFmt(out);
  document.getElementById('mInT').textContent=mFmt(inn);
  document.getElementById('mBal').textContent=mFmt(inn-out);""",
    """  nfSet(document.getElementById('mOutT'),out,mFmt);
  nfSet(document.getElementById('mInT'),inn,mFmt);
  nfSet(document.getElementById('mBal'),inn-out,mFmt);
  mProgUpdate(out,inn,mf);""")

rep("""  var n=el('span',null,mFmt(val));n.dir='ltr';host.appendChild(n);
}""",
    """  var n=el('span',null,'');n.dir='ltr';host.appendChild(n);
  nfSet(n,val,mFmt);
}""")

rep("    var c=el('div','it');c.setAttribute('role','listitem');\n    var bd=el('div','bd');",
    "    var c=el('div','it');c.setAttribute('role','listitem');c.setAttribute('data-id',x.id);\n    var bd=el('div','bd');")

rep("""    w.appendChild(c);
  });
}""",
    """    w.appendChild(c);
  });
  flipPlay(w,_fl);
}""")

rep("save();rm();toast(MTYPE=='in'?'أُضيف الدخل':'أُضيف المصروف');",
    "save();rm();toast(MTYPE=='in'?'أُضيف الدخل':'أُضيف المصروف');okFlash(document.getElementById('mAdd'));")

# ---------- JS helpers appended at the end of the script ----------
HELPERS = r'''
/* v25Motion helpers */
var RMQ=null;try{RMQ=(window&&window.matchMedia)?window.matchMedia('(prefers-reduced-motion: reduce)'):null}catch(e){}
function reduced(){return !!(RMQ&&RMQ.matches)}
var _nfMap=(typeof WeakMap!='undefined')?new WeakMap():null;
function nfPrev(elx){try{if(_nfMap)return _nfMap.get(elx)}catch(e){}return (elx&&elx.__nf!=null)?elx.__nf:null}
function nfStore(elx,v){try{if(_nfMap)_nfMap.set(elx,v)}catch(e){}if(elx)elx.__nf=v}
function nfCancel(elx){
  if(!elx)return;
  elx.__nfRun=false;
  if(elx.__nfRaf){try{cancelAnimationFrame(elx.__nfRaf)}catch(e){}elx.__nfRaf=0}
}
function nfFmtDefault(v){return String(Math.round(v*100)/100)}
function calcFmt(v){return String(Math.round(v*1e10)/1e10)}
function nfSet(host,val,fn){
  if(!host)return;
  fn=fn||nfFmtDefault;
  var num=Number(val);
  if(!isFinite(num)){nfCancel(host);host.textContent=String(val);return}
  var prev=nfPrev(host);
  nfCancel(host);
  var from=(prev==null||reduced())?num:Number(prev);
  nfStore(host,num);
  if(from===num||reduced()||!(window&&window.requestAnimationFrame)){host.textContent=fn(num);return}
  var t0=null,dur=420;
  function step(ts){
    if(!host.__nfRun)return;
    var tn=(typeof ts==='number')?ts:Date.now();
    if(t0==null)t0=tn;
    var p=Math.min(1,(tn-t0)/dur);
    var e=1-Math.pow(1-p,3);
    host.textContent=fn(from+(num-from)*e);
    if(p<1){host.__nfRaf=requestAnimationFrame(step)}else{host.textContent=fn(num);host.__nfRaf=0;host.__nfRun=false}
  }
  host.__nfRun=true;
  host.__nfRaf=requestAnimationFrame(step);
}
function mProgUpdate(out,inn,mode){
  var pg=document.getElementById('mProgFill'),pl=document.getElementById('mProgLbl'),wrap=document.getElementById('mProg');
  if(!pg||!pl)return;
  if(!out&&!inn){if(wrap)wrap.style.visibility='hidden';pg.style.width='0%';pl.textContent='';return}
  if(wrap)wrap.style.visibility='';
  var over=false,pct=0;
  if(inn>0){pct=out/inn*100;over=pct>100;pg.style.width=Math.max(0,Math.min(100,pct)).toFixed(1)+'%'}
  else{pct=100;over=true;pg.style.width='100%'}
  pg.classList.toggle('over',over);
  if(inn<=0)pl.textContent='ما فيه دخل مسجّل'+(mode=='month'?' هالشهر':'');
  else if(over)pl.textContent='الصرف أعلى من الدخل بـ '+Math.round(pct-100)+'٪';
  else pl.textContent='صرفت '+Math.round(pct)+'٪ من '+(mode=='month'?'دخل هالشهر':'إجمالي الدخل');
}
function cpArm(btn){
  var a=ic(CPY);a.classList.add('cp-ic');btn.appendChild(a);
  var b=ic(CHK);b.classList.add('cp-ok');b.setAttribute('aria-hidden','true');btn.appendChild(b);
  return btn;
}
function cpDone(btn){
  if(!btn)return;
  btn.classList.add('copied');
  try{clearTimeout(btn.__cpT)}catch(e){}
  btn.__cpT=setTimeout(function(){btn.classList.remove('copied')},1500);
}
var _rvSeen={};
function revealInto(host,key,text){
  text=String(text==null?'':text);
  if(!host)return;
  if(reduced()||_rvSeen[key]===text){host.textContent=text;return}
  _rvSeen[key]=text;
  host.textContent='';
  var words=text.split(/\s+/).filter(function(w){return !!w});
  for(var i=0;i<words.length;i++){
    var w=el('span','rv-word',words[i]);
    w.style.animationDelay=Math.min(480,i*55)+'ms';
    host.appendChild(w);
    if(i<words.length-1)host.appendChild(document.createTextNode(' '));
  }
}
function flipSnap(host){
  var m={};
  if(!host||reduced()||!host.children||!host.getBoundingClientRect)return null;
  for(var i=0;i<host.children.length;i++){
    var c=host.children[i];
    var id=c&&c.getAttribute?c.getAttribute('data-id'):null;
    if(!id||!c.getBoundingClientRect)continue;
    var r=c.getBoundingClientRect();
    if(!r||!r.height)continue;
    m[id]=r.top||0;
  }
  return m;
}
function flipPlay(host,snap){
  if(!snap||!host||reduced()||!host.children)return;
  for(var i=0;i<host.children.length;i++){
    var c=host.children[i];
    var id=c&&c.getAttribute?c.getAttribute('data-id'):null;
    if(!id)continue;
    var y0=snap[id];
    if(typeof y0!='number')continue;
    if(!c.getBoundingClientRect||!c.animate)continue;
    var r=c.getBoundingClientRect();
    if(!r||!r.height)continue;
    var dy=y0-(r.top||0);
    if(Math.abs(dy)<1)continue;
    try{c.animate([{transform:'translateY('+dy+'px)'},{transform:'translateY(0)'}],{duration:280,easing:'cubic-bezier(.2,.8,.2,1)'})}catch(e){}
  }
}
function taskCmp(a,b){
  var ao=(typeof a.ord=='number')?a.ord:null,bo=(typeof b.ord=='number')?b.ord:null;
  if(ao!=null&&bo!=null&&ao!==bo)return ao-bo;
  if(ao!=null&&bo==null)return -1;
  if(ao==null&&bo!=null)return 1;
  return String(a.due||'9999').localeCompare(String(b.due||'9999'));
}
function taskSorted(){
  return D.tasks.slice().sort(function(a,b){
    var ad=a.done?1:0,bd=b.done?1:0;
    if(ad!==bd)return ad-bd;
    return taskCmp(a,b);
  });
}
function minOrd(arr){
  var m=null;
  (arr||[]).forEach(function(t){if(t&&typeof t.ord=='number'&&(m==null||t.ord<m))m=t.ord});
  return m;
}
function applyTaskOrder(ids){
  if(!ids||ids.length<2)return;
  var all=taskSorted(),byId={};
  all.forEach(function(t){byId[String(t.id)]=t});
  var vis=all.filter(function(t){return ids.indexOf(String(t.id))>-1});
  var seq=ids.map(function(id){return byId[String(id)]}).filter(function(t){return !!t});
  if(seq.length<2||seq.length!==vis.length)return;
  var slots=[];
  all.forEach(function(t,i){if(ids.indexOf(String(t.id))>-1)slots.push(i)});
  seq.forEach(function(t,k){all[slots[k]]=t});
  all.forEach(function(t,i){t.ord=i});
}
var dg=null;
function dragArm(it,id){
  var st=null;
  function cleanup(){
    if(st){
      if(st.timer){try{clearTimeout(st.timer)}catch(e){}}
      try{document.removeEventListener('pointermove',st.move)}catch(e){}
      try{document.removeEventListener('pointerup',st.up)}catch(e){}
      try{document.removeEventListener('pointercancel',st.up)}catch(e){}
      st=null;
    }
  }
  it.addEventListener('pointerdown',function(e){
    if(e&&e.button!=null&&e.button!==0)return;
    if(dg)return;
    if(it.__editing)return;
    var tg=e&&e.target;
    if(tg&&tg.closest&&tg.closest('button,input,select,textarea,a'))return;
    cleanup();
    var s={sx:(e&&e.clientX)||0,sy:(e&&e.clientY)||0,live:false};
    s.move=function(ev){
      var cy=(ev&&ev.clientY)||0,cx=(ev&&ev.clientX)||0;
      if(!s.live){
        if(Math.abs(cx-s.sx)>8||Math.abs(cy-s.sy)>8){cleanup();return}
        return;
      }
      if(ev&&ev.preventDefault)ev.preventDefault();
      dragMove(id,cy);
    };
    s.up=function(){if(s.live)dragEnd(id);cleanup()};
    s.timer=setTimeout(function(){if(st!==s)return;s.live=true;dragStart(id,it,s.sy)},230);
    document.addEventListener('pointermove',s.move,{passive:false});
    document.addEventListener('pointerup',s.up);
    document.addEventListener('pointercancel',s.up);
    st=s;
  });
  it.addEventListener('touchmove',function(e){if(dg&&dg.id===id&&e&&e.preventDefault)e.preventDefault()},{passive:false});
  it.addEventListener('contextmenu',function(e){if(dg&&e&&e.preventDefault)e.preventDefault()});
}
function dragStart(id,it,startY){
  var host=it.parentNode;
  if(!host||!it.getBoundingClientRect)return;
  var rows=[];
  for(var i=0;i<host.children.length;i++){
    var c=host.children[i];
    if(c&&c.classList&&c.classList.contains('it')&&c.getAttribute&&c.getAttribute('data-id'))rows.push(c);
  }
  var idx=rows.indexOf(it);
  if(idx<0||!rows.length)return;
  var tops=[],steps=[];
  for(var j=0;j<rows.length;j++){
    var r=rows[j].getBoundingClientRect();
    tops.push((r&&r.top)||0);
    var h=(j<rows.length-1)?((rows[j+1].getBoundingClientRect().top||0)-((r&&r.top)||0)):(((r&&r.height)||70)+8);
    steps.push(h||70);
  }
  dg={id:id,it:it,host:host,rows:rows,tops:tops,steps:steps,from:idx,to:idx,startY:startY||0,dy:0};
  it.classList.add('dragging');
  try{if(navigator&&navigator.vibrate)navigator.vibrate(8)}catch(e){}
}
function dragMove(id,y){
  if(!dg||dg.id!==id)return;
  var it=dg.it;
  dg.dy=(y||0)-dg.startY;
  try{it.style.transform='translateY('+dg.dy+'px) scale(1.03)'}catch(e){}
  var c0=dg.tops[dg.from]+dg.steps[dg.from]/2;
  var tc=c0+dg.dy,best=dg.from,bd=Infinity;
  for(var i=0;i<dg.rows.length;i++){
    var cc=dg.tops[i]+dg.steps[i]/2;
    var dd=Math.abs(cc-tc);
    if(dd<bd){bd=dd;best=i}
  }
  dg.to=best;
  var hs=dg.steps[dg.from]||70;
  for(var k=0;k<dg.rows.length;k++){
    var row=dg.rows[k];
    if(row===it)continue;
    var off=0;
    if(dg.to>dg.from&&k>dg.from&&k<=dg.to)off=-hs;
    else if(dg.to<dg.from&&k>=dg.to&&k<dg.from)off=hs;
    try{row.style.transform=off?('translateY('+off+'px)'):''}catch(e){}
  }
}
function dragEnd(id){
  if(!dg||dg.id!==id)return;
  var cur=dg;dg=null;
  try{cur.it.classList.remove('dragging')}catch(e){}
  for(var i=0;i<cur.rows.length;i++){try{cur.rows[i].style.transform=''}catch(e){}}
  if(cur.to===cur.from)return;
  var ids=cur.rows.map(function(r){return r.getAttribute('data-id')});
  var mv=ids.splice(cur.from,1)[0];
  ids.splice(cur.to,0,mv);
  applyTaskOrder(ids);
  try{save()}catch(e){}
  try{rt()}catch(e){}
  try{toast('انحفظ الترتيب')}catch(e){}
}
var thSw=document.getElementById('thSw');
function syncThSw(){if(thSw)thSw.setAttribute('aria-checked',root.getAttribute('data-theme')=='dark'?'true':'false')}
if(thSw){
  thSw.onclick=function(){setTheme(root.getAttribute('data-theme')=='dark'?'light':'dark')};
  syncThSw();
}
function okFlash(btn){
  if(!btn)return;
  try{
    if(!btn.__okc){var s=ic(CHK);s.classList.add('ok-check');s.setAttribute('aria-hidden','true');btn.appendChild(s);btn.__okc=s}
    btn.classList.add('okflash');
    try{clearTimeout(btn.__okT)}catch(e){}
    btn.__okT=setTimeout(function(){btn.classList.remove('okflash')},900);
  }catch(e){}
}
'''
rep('</script>', HELPERS + '</script>')

open(out_path, 'w', encoding='utf-8').write(s)
print('patched ->', out_path, len(s), 'chars')
