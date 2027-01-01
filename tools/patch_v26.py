# -*- coding: utf-8 -*-
# v26.0 — neutral press feedback + remove spending progress bar:
#  1) removes the "صرفت X% من إجمالي الدخل" progress bar and label from the money screen (CSS, HTML, JS)
#  2) replaces green press feedback (ripple, :active tints, reveal glows, focus ring, button ok-flash,
#     copy check) with a neutral translucent white/gray that fits the dark background
#  3) calculator display, digits and operators use the primary text colour instead of green
#  4) removes hold-to-delete (v24): delete buttons go back to a single tap with the confirm dialog
import sys

p = 'app/src/main/assets/index.html'
src_path = sys.argv[1] if len(sys.argv) > 1 else p
out_path = sys.argv[2] if len(sys.argv) > 2 else src_path
s = open(src_path, encoding='utf-8').read()
if 'v26Neutral' in s:
    print('already patched')
    sys.exit(0)
if 'v25Motion' not in s:
    raise SystemExit('patch_v25.py must run before patch_v26.py')


def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        raise SystemExit('marker count %d (expected %d): %r' % (c, n, old[:100]))
    s = s.replace(old, new, n)


# ---------- remove the spending progress bar ----------
rep("  .msum{flex-wrap:wrap}\n", "")
rep("""  .mprog{flex:1 0 100%; width:100%; margin-top:4px}
  .mprog-track{height:4px; border-radius:999px; background:var(--bg-2); overflow:hidden}
  .mprog-fill{height:100%; width:0; border-radius:999px; background:var(--brand); transition:width .6s cubic-bezier(.2,.8,.2,1), background .3s ease}
  .mprog-fill.over{background:var(--danger)}
  .mprog-lbl{display:block; font-size:11.5px; color:var(--muted); font-weight:700; margin-top:6px; text-align:start}
""", "")
rep("    .sw i,.mprog-fill,#tl .it{transition:none !important}",
    "    .sw i,#tl .it{transition:none !important}")
rep('      <div class="mprog" id="mProg"><div class="mprog-track"><div class="mprog-fill" id="mProgFill"></div></div><span class="mprog-lbl" id="mProgLbl"></span></div>\n', "")
rep("  mProgUpdate(out,inn,mf);\n", "")
rep("""function mProgUpdate(out,inn,mode){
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
""", "")

# ---------- neutral press / active / glow colours ----------
rep("    --brand:#0f6b4f; --brand-2:rgba(15,107,79,.09); --on-brand:#ffffff;\n",
    "    --brand:#0f6b4f; --brand-2:rgba(15,107,79,.09); --on-brand:#ffffff;\n"
    "    --press:rgba(20,20,60,.10); --press-2:rgba(20,20,60,.07); --glow:rgba(20,20,60,.12);\n")
rep("    --brand:#6fd3a5; --brand-2:rgba(111,211,165,.13); --on-brand:#06251a;\n",
    "    --brand:#6fd3a5; --brand-2:rgba(111,211,165,.13); --on-brand:#06251a;\n"
    "    --press:rgba(255,255,255,.18); --press-2:rgba(255,255,255,.11); --glow:rgba(255,255,255,.13);\n")

rep("    border-color:var(--brand); box-shadow:0 0 0 4px var(--brand-2); outline:none;",
    "    border-color:var(--line-strong); box-shadow:0 0 0 4px var(--press-2); outline:none;")
rep("  button:focus-visible{outline:none; box-shadow:0 0 0 4px var(--brand-2); border-color:var(--brand)}",
    "  button:focus-visible{outline:none; box-shadow:0 0 0 4px var(--press-2); border-color:var(--line-strong)}")

rep("  nav button:active{background:var(--brand-2)}",
    "  nav button:active{background:var(--press-2)}")
rep("  .cg button:active{transform:scale(.96); background:var(--brand-2)}",
    "  .cg button:active{transform:scale(.96); background:var(--press-2)}")
rep("  .cpbtn.copied{background:var(--brand-2); color:var(--brand)}",
    "  .cpbtn.copied{background:var(--press-2); color:var(--ink)}")
rep("  .btn.okflash{background:var(--brand); color:var(--on-brand); border-color:transparent}",
    "  .btn.okflash{background:var(--press); color:var(--ink); border-color:transparent}")
rep("background:linear-gradient(to top, var(--brand-2), transparent 72%)",
    "background:linear-gradient(to top, var(--glow), transparent 72%)")
rep("  .ripple{position:absolute; border-radius:50%; pointer-events:none; background:currentColor; opacity:.16; transform:scale(0); animation:rippleOut .5s ease-out forwards}",
    "  .ripple{position:absolute; border-radius:50%; pointer-events:none; background:var(--press); opacity:1; transform:scale(0); animation:rippleOut .5s ease-out forwards}")

# ---------- calculator: primary text colour instead of green ----------
rep("box-shadow:var(--shadow-1); color:var(--num)}",
    "box-shadow:var(--shadow-1); color:var(--ink)}")
rep("background:var(--card); color:var(--num); border:1px solid var(--line)",
    "background:var(--card); color:var(--ink); border:1px solid var(--line)")
rep("  .cg button.op{color:var(--brand)}", "  .cg button.op{color:var(--ink)}")
rep("  .histrow .hres{font-weight:800; font-size:14px; color:var(--num)}",
    "  .histrow .hres{font-weight:800; font-size:14px; color:var(--ink)}")

# ---------- remove hold-to-delete, back to single tap + confirm dialog ----------
rep("""  .holdbtn{touch-action:none; -webkit-user-select:none; user-select:none; -webkit-touch-callout:none}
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
""", "")
rep("    .ripple,.sk,.holdbtn.holding .holdfill,.holdbtn.holding .holdring circle,.it.tick-bounce,.toast.ok .tick{animation:none !important}",
    "    .ripple,.sk,.it.tick-bounce,.toast.ok .tick{animation:none !important}")

# drop the holdConfirm() helper
_i = s.index("function holdConfirm(btn,fn){")
_j = s.index("\n}\ndocument.addEventListener('pointerdown'", _i) + len("\n}\n")
s = s[:_i] + s[_j:]

rep("    holdConfirm(d,function(){trashPush('note',n);D.notes=D.notes.filter(function(y){return y.id!=n.id});save();rn();toast('انحذفت الملاحظة')});",
    "    d.onclick=function(){ask('حذف هذه الملاحظة؟').then(function(ok){if(!ok)return;trashPush('note',n);D.notes=D.notes.filter(function(y){return y.id!=n.id});save();rn();toast('انحذفت الملاحظة')})};")
rep("    holdConfirm(d,function(){trashPush('task',t);D.tasks=D.tasks.filter(function(y){return y.id!=t.id});save();rt();toast('انحذفت المهمة')});",
    "    d.onclick=function(){ask('حذف هذه المهمة؟').then(function(ok){if(!ok)return;trashPush('task',t);D.tasks=D.tasks.filter(function(y){return y.id!=t.id});save();rt();toast('انحذفت المهمة')})};")
rep("    holdConfirm(d,function(){trashPush('shop',s);D.shop=D.shop.filter(function(y){return y.id!=s.id});save();rs();toast('انحذف العنصر')});",
    "    d.onclick=function(){ask('حذف هذا العنصر من القائمة؟').then(function(ok){if(!ok)return;trashPush('shop',s);D.shop=D.shop.filter(function(y){return y.id!=s.id});save();rs();toast('انحذف العنصر')})};")
rep("    holdConfirm(d,function(){trashPush('idea',x);D.ideas=D.ideas.filter(function(y){return y.id!=x.id});save();ri();toast('انحذفت الفكرة')});tl3.appendChild(d);",
    "    d.onclick=function(){ask('حذف هذه الفكرة؟').then(function(ok){if(!ok)return;trashPush('idea',x);D.ideas=D.ideas.filter(function(y){return y.id!=x.id});save();ri();toast('انحذفت الفكرة')})};tl3.appendChild(d);")
rep("    holdConfirm(d,function(){trashPush('money',x);D.money=D.money.filter(function(y){return y.id!=x.id});save();rm();toast('انحذفت العملية')});",
    "    d.onclick=function(){ask('حذف هذه العملية؟').then(function(ok){if(!ok)return;trashPush('money',x);D.money=D.money.filter(function(y){return y.id!=x.id});save();rm();toast('انحذفت العملية')})};")
rep("""holdConfirm(document.getElementById('histClear'),function(){
  D.calc=[];save();showHist();toast('انمحى السجل');
});""",
"""document.getElementById('histClear').onclick=function(){
  ask('محو سجل الحسابة كله؟').then(function(ok){
    if(!ok)return;
    D.calc=[];save();showHist();toast('انمحى السجل');
  });
};""")
rep("holdConfirm(document.getElementById('tclear'),function(){D.tasks.forEach(function(t){if(t.done)trashPush('task',t)});D.tasks=D.tasks.filter(function(t){return !t.done});save();rt();toast('انحذفت المنجزة')});",
    "document.getElementById('tclear').onclick=function(){ask('حذف كل المهام المنجزة؟').then(function(ok){if(!ok)return;D.tasks.forEach(function(t){if(t.done)trashPush('task',t)});D.tasks=D.tasks.filter(function(t){return !t.done});save();rt();toast('انحذفت المنجزة')})};")
rep("holdConfirm(document.getElementById('sclear'),function(){D.shop.forEach(function(x){if(x.done)trashPush('shop',x)});D.shop=D.shop.filter(function(x){return !x.done});save();rs();toast('انحذف المشترى')});",
    "document.getElementById('sclear').onclick=function(){ask('حذف كل المشترى من القائمة؟').then(function(ok){if(!ok)return;D.shop.forEach(function(x){if(x.done)trashPush('shop',x)});D.shop=D.shop.filter(function(x){return !x.done});save();rs();toast('انحذف المشترى')})};")
rep("""    holdConfirm(pb,function(){
      D.trash=(D.trash||[]).filter(function(y){return y.tid!=x.tid});
      save();trashRender();toast('انحذف نهائيًا');
    });""",
"""    pb.onclick=function(){ask('حذف نهائي؟ ما يقدر يترجع بعدها').then(function(ok){
      if(!ok)return;
      D.trash=(D.trash||[]).filter(function(y){return y.tid!=x.tid});
      save();trashRender();toast('انحذف نهائيًا');
    })};""")
rep("  function aiActGo(){", "  ok.onclick=function(){")
rep("""  }
  if(okLabel=='احذف'){holdConfirm(ok,aiActGo);}else{ok.onclick=aiActGo;}
  box.appendChild(c);""",
"""  };
  box.appendChild(c);""")
if 'holdConfirm' in s:
    raise SystemExit('holdConfirm still referenced')


# marker
rep("  /* v25Motion */", "  /* v26Neutral */\n  /* v25Motion */")

open(out_path, 'w', encoding='utf-8').write(s)
print('patched -> %s (%d chars)' % (out_path, len(s)))
