# -*- coding: utf-8 -*-
import sys

p = 'app/src/main/assets/index.html'
try:
    src_path = sys.argv[1] if len(sys.argv) > 1 else p
    out_path = sys.argv[2] if len(sys.argv) > 2 else src_path
    s = open(src_path, encoding='utf-8').read()
except IndexError:
    raise SystemExit('usage: patch_v24.py [in] [out]')
if 'v24Micro' in s:
    print('already patched')
    sys.exit(0)
if 'v23Nav' not in s:
    raise SystemExit('patch_v23.py must run before patch_v24.py')


def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        raise SystemExit('marker count %d (expected %d): %r' % (c, n, old[:90]))
    s = s.replace(old, new, n)


# --- 1) CSS: floating round theme toggle, hold-to-confirm ring, ripple, skeleton, item bounce, toast check
rep('    position:relative; z-index:2; padding:calc(env(safe-area-inset-top) + 22px) var(--s-4) var(--s-3);',
    '    position:relative; z-index:2; padding:calc(env(safe-area-inset-top) + 56px) var(--s-4) var(--s-3);')

rep('''  .toast{position:fixed; inset-inline:0; bottom:calc(104px + env(safe-area-inset-bottom)); display:flex; justify-content:center; pointer-events:none; z-index:30; opacity:0; transform:translateY(8px); transition:opacity var(--t-mid), transform var(--t-mid)}
  .toast.show{opacity:1; transform:none}
  .toast span{background:#17191f; color:#f4f4f0; padding:12px 18px; border-radius:999px; font-size:13.5px; font-weight:600; box-shadow:var(--shadow-2); max-width:88%}
  html[data-theme="dark"] .toast span{background:#eceae2; color:#14161b}''',
'''  .toast{position:fixed; inset-inline:0; bottom:calc(104px + env(safe-area-inset-bottom)); display:flex; justify-content:center; pointer-events:none; z-index:30; opacity:0; transform:translateY(16px) scale(.96); transition:opacity .2s ease, transform .3s cubic-bezier(.2,1.25,.32,1)}
  .toast.show{opacity:1; transform:none}
  .toast .tst-in{display:inline-flex; align-items:center; gap:8px; background:#17191f; color:#f4f4f0; padding:12px 18px; border-radius:999px; font-size:13.5px; font-weight:600; box-shadow:var(--shadow-2); max-width:88%}
  html[data-theme="dark"] .toast .tst-in{background:#eceae2; color:#14161b}
  .toast .tick{display:none; width:16px; height:16px; stroke-width:2.8; color:#6fd3a5; flex:0 0 auto}
  .toast.ok .tick{display:block; animation:tickPop .34s cubic-bezier(.3,1.5,.5,1)}
  html[data-theme="dark"] .toast .tick{color:#0f6b4f}
  @keyframes tickPop{0%{transform:scale(.35); opacity:0} 60%{transform:scale(1.18); opacity:1} 100%{transform:scale(1)}}''')

CSS = r'''  /* v24Micro */
  .th-fab{
    position:fixed; top:calc(env(safe-area-inset-top) + 8px); inset-inline-end:14px; z-index:20;
    width:40px; height:40px; border-radius:50%; padding:0;
    display:grid; place-items:center; cursor:pointer;
    background:var(--card); color:var(--ink);
    border:1px solid var(--line); box-shadow:0 4px 14px rgba(20,22,30,.16);
    transition:background var(--t-mid), color var(--t-mid), transform var(--t-fast), box-shadow var(--t-mid);
  }
  .th-fab svg{width:20px; height:20px; stroke-width:1.9}
  html[data-theme="dark"] .th-fab{box-shadow:0 4px 14px rgba(0,0,0,.45)}
  button:not(.th-fab){position:relative; overflow:hidden}
  .btn:active,.ico:active,.chk:active,.chips button:active,.tabs button:active,.cg button:active,.histrow:active,.btn.seg:active,nav button:active{transform:scale(.97); animation:none !important}
  .ripple{position:absolute; border-radius:50%; pointer-events:none; background:currentColor; opacity:.16; transform:scale(0); animation:rippleOut .5s ease-out forwards}
  @keyframes rippleOut{to{transform:scale(1); opacity:0}}
  .holdbtn{touch-action:none; -webkit-user-select:none; user-select:none; -webkit-touch-callout:none}
  .holdbtn .holdfill{position:absolute; inset:0; border-radius:inherit; background:var(--danger); opacity:.18; transform:scaleX(0); transform-origin:right center; pointer-events:none}
  .holdbtn.holding .holdfill{animation:holdFill .7s linear forwards}
  .holdbtn>svg:not(.holdring),.holdbtn>span:not(.holdfill):not(.holdring){position:relative; z-index:1}
  .holdbtn .holdfill{z-index:0}
  .holdbtn .holdring{position:absolute; inset:1px; pointer-events:none; opacity:0; z-index:2}
  .holdbtn .holdring circle{fill:none; stroke:var(--danger); stroke-width:2.6; stroke-linecap:round; stroke-dasharray:100; stroke-dashoffset:100}
  .holdbtn.holding .holdring{opacity:1}
  .holdbtn.holding .holdring circle{animation:holdRing .7s linear forwards}
  @keyframes holdFill{to{transform:scaleX(1)}}
  @keyframes holdRing{to{stroke-dashoffset:0}}
  @keyframes itemBounce{0%{transform:scale(1)} 35%{transform:scale(.985)} 65%{transform:scale(1.012)} 100%{transform:scale(1)}}
  .it.tick-bounce{animation:itemBounce .32s cubic-bezier(.3,1.4,.5,1)}
  .skel{background:var(--card); border-radius:var(--r-lg); padding:14px; margin-bottom:10px; box-shadow:var(--shadow-1)}
  .skrow{display:flex; gap:12px; align-items:center}
  .skcol{flex:1; min-width:0; display:flex; flex-direction:column; gap:9px}
  .sk{display:block; height:14px; border-radius:8px; background:linear-gradient(90deg,var(--bg-2) 20%,var(--line-strong) 40%,var(--bg-2) 60%); background-size:300% 100%; animation:shimmer 1.15s linear infinite}
  .sk.sk2{height:10px; opacity:.75}
  .sk.skico{width:34px; height:34px; border-radius:50%; flex:0 0 auto}
  @keyframes shimmer{0%{background-position:100% 0} 100%{background-position:-100% 0}}
  @media (prefers-reduced-motion: reduce){
    .ripple,.sk,.holdbtn.holding .holdfill,.holdbtn.holding .holdring circle,.it.tick-bounce,.toast.ok .tick{animation:none !important}
  }
'''
rep('</style>', CSS + '</style>')

# --- 2) HTML: floating round theme button at top corner, remove duplicate row from settings sheet
rep('</header>',
    '</header>\n<button class="th-fab" id="th" aria-label="تبديل الوضع الليلي" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.985 12.486a9 9 0 1 1-9.473-9.472c.405-.022.617.46.402.803a6 6 0 0 0 8.268 8.268c.344-.215.825-.004.803.401"/></svg></button>')

rep('    <div class="srow"><span>الوضع الليلي</span><button class="ico" id="th" aria-label="تبديل الوضع الليلي" aria-pressed="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.985 12.486a9 9 0 1 1-9.473-9.472c.405-.022.617.46.402.803a6 6 0 0 0 8.268 8.268c.344-.215.825-.004.803.401"/></svg></button></div>\n', '')

rep('<div class="toast" id="tst" role="status" aria-live="polite"><span id="tstm"></span></div>',
    '<div class="toast" id="tst" role="status" aria-live="polite"><span class="tst-in"><svg class="tick" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 6 9 17l-5-5"/></svg><span id="tstm"></span></span></div>')

# --- 3) JS: toast check, hold-to-confirm, ripple, skeletons
rep("function toast(m){tstm.textContent=m;tst.classList.add('show');clearTimeout(tstT);tstT=setTimeout(function(){tst.classList.remove('show')},2400)}",
"""function toast(m){
  var s=String(m==null?'':m);
  tstm.textContent=s;
  tst.classList.toggle('ok',!/^(ما |لم |لا |مو |غير |الرقم|اكتب|اختر|حدد|اضغط|البصمة|نص )/.test(s)&&/(أُضيف|أضيف|انحفظ|انعدل|انحذف|رجع|تم |تمت|انسخت|تحوّلت|نزّلنا|رجّعنا|انمحى|انزال)/.test(s));
  tst.classList.add('show');
  clearTimeout(tstT);
  tstT=setTimeout(function(){tst.classList.remove('show')},2400);
}""")

rep("function ask(msg){return new Promise(function(res){dlgm.textContent=msg;dlg.classList.add('show');dlgy.onclick=function(){dlg.classList.remove('show');res(true)};dlgn.onclick=function(){dlg.classList.remove('show');res(false)}})}",
"""function ask(msg){return new Promise(function(res){dlgm.textContent=msg;dlg.classList.add('show');dlgy.onclick=function(){dlg.classList.remove('show');res(true)};dlgn.onclick=function(){dlg.classList.remove('show');res(false)}})}
/* v24Micro */
var bounceTask=null,bounceShop=null;
function holdConfirm(btn,fn){
  if(!btn||btn.dataset.holdReady)return;
  btn.dataset.holdReady='1';
  btn.classList.add('holdbtn');
  btn.setAttribute('title','اضغط مطولًا للتأكيد');
  var ring=document.createElementNS(SVGNS,'svg');
  ring.setAttribute('class','holdring');ring.setAttribute('viewBox','0 0 44 44');ring.setAttribute('aria-hidden','true');
  var cr=document.createElementNS(SVGNS,'circle');
  cr.setAttribute('cx','22');cr.setAttribute('cy','22');cr.setAttribute('r','20');cr.setAttribute('pathLength','100');
  ring.appendChild(cr);btn.appendChild(ring);
  var fill=el('span','holdfill');fill.setAttribute('aria-hidden','true');btn.appendChild(fill);
  var tm=null,down=false,sx=0,sy=0,started=0,done=false;
  function cancel(){down=false;if(tm){clearTimeout(tm);tm=null}btn.classList.remove('holding')}
  function begin(e){
    if(done||down)return;
    if(e&&e.type=='pointerdown'){if(e.button&&e.button!==0)return;sx=e.clientX||0;sy=e.clientY||0}
    down=true;started=Date.now();btn.classList.add('holding');
    tm=setTimeout(function(){
      if(!down)return;
      done=true;down=false;tm=null;btn.classList.remove('holding');
      try{if(navigator.vibrate)navigator.vibrate(12)}catch(err){}
      fn();
    },700);
  }
  function end(e){
    if(!down)return;
    var held=Date.now()-started;
    cancel();
    if(held<700&&e&&e.type&&e.type.indexOf('pointer')==0){toast('اضغط مطولًا للتأكيد')}
  }
  btn.addEventListener('pointerdown',function(e){begin(e);try{e.preventDefault()}catch(err){}});
  btn.addEventListener('pointerup',end);
  btn.addEventListener('pointercancel',cancel);
  btn.addEventListener('pointermove',function(e){if(down&&(Math.abs((e.clientX||0)-sx)>14||Math.abs((e.clientY||0)-sy)>14))cancel()});
  btn.addEventListener('contextmenu',function(e){e.preventDefault()});
  btn.addEventListener('keydown',function(e){if(e.key=='Enter'||e.key==' '){e.preventDefault();begin(e)}});
  btn.addEventListener('keyup',function(e){if(e.key=='Enter'||e.key==' '){e.preventDefault();end(e)}});
  btn.addEventListener('click',function(e){e.preventDefault();e.stopPropagation()});
}
document.addEventListener('pointerdown',function(e){
  try{
    if(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches)return;
    var b=e.target&&e.target.closest?e.target.closest('button'):null;
    if(!b||b.disabled||b.classList.contains('th-fab'))return;
    var r=b.getBoundingClientRect();
    if(!r.width||!r.height)return;
    var size=Math.max(r.width,r.height)*2.1;
    var sp=document.createElement('span');sp.className='ripple';
    sp.style.width=size+'px';sp.style.height=size+'px';
    sp.style.left=(e.clientX-r.left-size/2)+'px';
    sp.style.top=(e.clientY-r.top-size/2)+'px';
    b.appendChild(sp);
    setTimeout(function(){try{sp.parentNode&&sp.parentNode.removeChild(sp)}catch(err){}},520);
  }catch(err){}
},true);
function skeletonList(host,n){
  if(!host)return;
  host.innerHTML='';
  var withIco=(host.id=='tl'||host.id=='sl'||host.id=='ml');
  for(var i=0;i<n;i++){
    var c=el('div','skel');
    var row=el('div','skrow');
    var col=el('div','skcol');
    if(withIco){var ico=el('span','sk skico');row.appendChild(ico)}
    var a=el('span','sk');a.style.width=(52+((i*17)%32))+'%';col.appendChild(a);
    var b=el('span','sk sk2');b.style.width=(30+((i*11)%26))+'%';col.appendChild(b);
    if(!withIco){var d=el('span','sk sk2');d.style.width=(58+((i*13)%30))+'%';col.appendChild(d)}
    row.appendChild(col);c.appendChild(row);host.appendChild(c);
  }
}
function bootRender(){
  try{rn()}catch(e){}
  try{rt()}catch(e){}
  try{rs()}catch(e){}
  try{ri()}catch(e){}
  try{rm()}catch(e){}
  try{showHist()}catch(e){}
  try{aiFillNotes()}catch(e){}
}""")

# --- 4) Delete buttons become hold-to-confirm
rep("    d.onclick=function(){ask('حذف هذه الملاحظة؟').then(function(ok){if(!ok)return;trashPush('note',n);D.notes=D.notes.filter(function(y){return y.id!=n.id});save();rn();toast('انحذفت الملاحظة')})};",
    "    holdConfirm(d,function(){trashPush('note',n);D.notes=D.notes.filter(function(y){return y.id!=n.id});save();rn();toast('انحذفت الملاحظة')});")

rep("    d.onclick=function(){ask('حذف هذه المهمة؟').then(function(ok){if(!ok)return;trashPush('task',t);D.tasks=D.tasks.filter(function(y){return y.id!=t.id});save();rt();toast('انحذفت المهمة')})};",
    "    holdConfirm(d,function(){trashPush('task',t);D.tasks=D.tasks.filter(function(y){return y.id!=t.id});save();rt();toast('انحذفت المهمة')});")

rep("    d.onclick=function(){ask('حذف هذا العنصر من القائمة؟').then(function(ok){if(!ok)return;trashPush('shop',s);D.shop=D.shop.filter(function(y){return y.id!=s.id});save();rs();toast('انحذف العنصر')})};",
    "    holdConfirm(d,function(){trashPush('shop',s);D.shop=D.shop.filter(function(y){return y.id!=s.id});save();rs();toast('انحذف العنصر')});")

rep("    d.onclick=function(){ask('حذف هذه الفكرة؟').then(function(ok){if(!ok)return;trashPush('idea',x);D.ideas=D.ideas.filter(function(y){return y.id!=x.id});save();ri();toast('انحذفت الفكرة')})};",
    "    holdConfirm(d,function(){trashPush('idea',x);D.ideas=D.ideas.filter(function(y){return y.id!=x.id});save();ri();toast('انحذفت الفكرة')});")

rep("    d.onclick=function(){ask('حذف هذه العملية؟').then(function(ok){if(!ok)return;trashPush('money',x);D.money=D.money.filter(function(y){return y.id!=x.id});save();rm();toast('انحذفت العملية')})};",
    "    holdConfirm(d,function(){trashPush('money',x);D.money=D.money.filter(function(y){return y.id!=x.id});save();rm();toast('انحذفت العملية')});")

rep("document.getElementById('histClear').onclick=function(){\n  ask('محو سجل الحسابة كله؟').then(function(ok){\n    if(!ok)return;\n    D.calc=[];save();showHist();toast('انمحى السجل');\n  });\n};",
    "holdConfirm(document.getElementById('histClear'),function(){\n  D.calc=[];save();showHist();toast('انمحى السجل');\n});")

rep("document.getElementById('tclear').onclick=function(){ask('حذف كل المهام المنجزة؟').then(function(ok){if(!ok)return;D.tasks.forEach(function(t){if(t.done)trashPush('task',t)});D.tasks=D.tasks.filter(function(t){return !t.done});save();rt();toast('انحذفت المنجزة')})};",
    "holdConfirm(document.getElementById('tclear'),function(){D.tasks.forEach(function(t){if(t.done)trashPush('task',t)});D.tasks=D.tasks.filter(function(t){return !t.done});save();rt();toast('انحذفت المنجزة')});")

rep("document.getElementById('sclear').onclick=function(){ask('حذف كل المشترى من القائمة؟').then(function(ok){if(!ok)return;D.shop.forEach(function(x){if(x.done)trashPush('shop',x)});D.shop=D.shop.filter(function(x){return !x.done});save();rs();toast('انحذف المشترى')})};",
    "holdConfirm(document.getElementById('sclear'),function(){D.shop.forEach(function(x){if(x.done)trashPush('shop',x)});D.shop=D.shop.filter(function(x){return !x.done});save();rs();toast('انحذف المشترى')});")

rep("    pb.onclick=function(){ask('حذف نهائي؟ ما يقدر يترجع بعدها').then(function(ok){\n      if(!ok)return;\n      D.trash=(D.trash||[]).filter(function(y){return y.tid!=x.tid});\n      save();trashRender();toast('انحذف نهائيًا');\n    })};",
    "    holdConfirm(pb,function(){\n      D.trash=(D.trash||[]).filter(function(y){return y.tid!=x.tid});\n      save();trashRender();toast('انحذف نهائيًا');\n    });")

# AI delete confirmation card: hold the confirm button too
rep("  ok.onclick=function(){\n    var r=aiApplyPlans(res.plan);",
    "  function aiActGo(){\n    var r=aiApplyPlans(res.plan);")
rep("    if(r.errs.length&&r.n)r.errs.forEach(function(e){c.appendChild(el('div','ai-act-line ai-act-bad',e))});\n  };\n  box.appendChild(c);",
    "    if(r.errs.length&&r.n)r.errs.forEach(function(e){c.appendChild(el('div','ai-act-line ai-act-bad',e))});\n  }\n  if(okLabel=='احذف'){holdConfirm(ok,aiActGo);}else{ok.onclick=aiActGo;}\n  box.appendChild(c);")

# --- 5) Checkbox item bounce on toggle (tick/strike stay as they are)
rep("    var it=el('div','it'+(t.done?' done':''));it.setAttribute('role','listitem');\n    var c=el('button','chk');c.appendChild(ic(CHK));\n    c.setAttribute('role','checkbox');\n    c.setAttribute('aria-checked',t.done?'true':'false');\n    c.setAttribute('aria-label',t.body);\n    c.onclick=function(){var was=t.done;t.done=!t.done;if(t.done&&!was)spawnNext(t);save();if(t.done){it.classList.add('done','stroke-just');c.setAttribute('aria-checked','true');setTimeout(function(){rt()},460)}else{it.classList.remove('done','stroke-just');c.setAttribute('aria-checked','false');rt()}};",
    "    var it=el('div','it'+(t.done?' done':''));it.setAttribute('role','listitem');\n    if(bounceTask&&String(bounceTask)==String(t.id)){it.classList.add('tick-bounce');bounceTask=null}\n    var c=el('button','chk');c.appendChild(ic(CHK));\n    c.setAttribute('role','checkbox');\n    c.setAttribute('aria-checked',t.done?'true':'false');\n    c.setAttribute('aria-label',t.body);\n    c.onclick=function(){var was=t.done;t.done=!t.done;if(t.done&&!was)spawnNext(t);save();if(t.done){it.classList.add('done','stroke-just','tick-bounce');c.setAttribute('aria-checked','true');setTimeout(function(){rt()},460)}else{bounceTask=t.id;it.classList.remove('done','stroke-just');c.setAttribute('aria-checked','false');rt()}};")

rep("  D.shop.forEach(function(s){\n    var it=el('div','it'+(s.done?' done':''));it.setAttribute('role','listitem');\n    var c=el('button','chk');c.appendChild(ic(CHK));\n    c.setAttribute('role','checkbox');\n    c.setAttribute('aria-checked',s.done?'true':'false');\n    c.setAttribute('aria-label',s.body);\n    c.onclick=function(){s.done=!s.done;save();rs()};",
    "  D.shop.forEach(function(s){\n    var it=el('div','it'+(s.done?' done':''));it.setAttribute('role','listitem');\n    if(bounceShop&&String(bounceShop)==String(s.id)){it.classList.add('tick-bounce');bounceShop=null}\n    var c=el('button','chk');c.appendChild(ic(CHK));\n    c.setAttribute('role','checkbox');\n    c.setAttribute('aria-checked',s.done?'true':'false');\n    c.setAttribute('aria-label',s.body);\n    c.onclick=function(){s.done=!s.done;bounceShop=s.id;save();rs()};")

# --- 6) Missing success toasts (shop add, note edit save)
rep("  i.value='';i.focus();save();rs();\n}",
    "  i.value='';i.focus();save();rs();toast('أُضيف للقائمة');\n}")
rep("      s.onclick=function(){var v=ta.value.trim();if(!v)return;n.body=v;n.tag=sel.value;n.updated=now();save();rn()};",
    "      s.onclick=function(){var v=ta.value.trim();if(!v)return;n.body=v;n.tag=sel.value;n.updated=now();save();rn();toast('انحفظت الملاحظة')};")

# --- 7) Skeleton placeholders on first load instead of blank lists
rep("rn();rt();rs();ri();showHist();syncWidget();syncReminders();",
    "skeletonList(nl,3);skeletonList(tl2,4);skeletonList(sl,3);skeletonList(il,2);try{skeletonList(document.getElementById('ml'),3)}catch(e){}\ntry{syncWidget();syncReminders()}catch(e){}\nsetTimeout(bootRender,600);")

rep("document.getElementById('mDesc').addEventListener('keydown',function(e){if(e.key=='Enter')document.getElementById('mAdd').click()});\nrm();",
    "document.getElementById('mDesc').addEventListener('keydown',function(e){if(e.key=='Enter')document.getElementById('mAdd').click()});")

open(out_path, 'w', encoding='utf-8').write(s)
print('patched v24 ok')
