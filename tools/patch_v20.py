# -*- coding: utf-8 -*-
import sys

p = 'app/src/main/assets/index.html'
s = open(p, encoding='utf-8').read()
if 'v20Features' in s:
    print('already patched')
    sys.exit(0)
if 'aiActions' not in s or 'confirmDone' not in s or '/* money */' not in s:
    raise SystemExit('patch_ai4.py, patch_confirm.py and patch_money.py must run before patch_v20.py')


def rep(old, new, n=1):
    global s
    if s.count(old) != n:
        raise SystemExit('marker count %d (expected %d): %r' % (s.count(old), n, old[:90]))
    s = s.replace(old, new, n)


# 1) data: trash list in D (localStorage under the same key)
rep("var KEY='mula7azati.v2',D={notes:[],tasks:[],shop:[],ideas:[],calc:[],money:[]};",
    "var KEY='mula7azati.v2',D={notes:[],tasks:[],shop:[],ideas:[],calc:[],money:[],trash:[]};")
rep("D.calc=r.calc||[];D.money=r.money||[]}else{",
    "D.calc=r.calc||[];D.money=r.money||[];D.trash=r.trash||[]}else{")
rep("function save(){try{localStorage.setItem(KEY,JSON.stringify(D))}catch(e){}try{syncWidget();syncReminders()}catch(e){}}",
    "function save(){try{localStorage.setItem(KEY,JSON.stringify(D))}catch(e){}try{syncWidget();syncReminders();trashCount()}catch(e){}}")

# 2) CSS: repeat marker + trash dialog
CSS = '''  /* v20Styles */
  .rep-tag{display:inline-flex; align-items:center; margin-top:5px; font-size:11.5px; font-weight:700; color:var(--brand); background:var(--brand-2); border-radius:999px; padding:2px 9px}
  .dlg-box.trashbox{max-width:440px; max-height:82vh; overflow:auto}
  .dlg-box .trash-h{margin:0 0 4px; font-size:17px; font-weight:800}
  .dlg-box .trash-sub{margin:0 0 10px; font-size:12.5px; color:var(--muted); line-height:1.5}
  .trash-item{border-bottom:1px solid var(--line); padding:10px 0}
  .trash-item:last-child{border-bottom:0}
  .trash-top{display:flex; align-items:center; gap:6px; margin-bottom:4px; font-size:11.5px; color:var(--muted)}
  .dlg-box .trash-body{margin:0 0 6px; font-size:14.5px; line-height:1.55; white-space:pre-wrap; word-break:break-word}
  .trash-acts{display:flex; gap:6px; flex-wrap:wrap}
  .trash-empty{color:var(--muted); text-align:center; font-size:13.5px; padding:18px 4px}
'''
rep('</style>', CSS + '</style>')

# 3) HTML: repeat select in the task box
rep('''        <button class="btn pri" id="ta" style="flex:0 0 auto"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14"/><path d="M5 12h14"/></svg>إضافة</button>
      </div>
    </div>''',
'''        <button class="btn pri" id="ta" style="flex:0 0 auto"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14"/><path d="M5 12h14"/></svg>إضافة</button>
      </div>
      <label class="hint" for="trep">التكرار</label>
      <select id="trep" aria-label="تكرار المهمة">
        <option value="">بدون</option>
        <option value="daily">يومي</option>
        <option value="weekly">أسبوعي</option>
        <option value="monthly">شهري</option>
      </select>
    </div>''')

# 4) HTML: settings row for trash
rep('    <div class="srow"><span>مساعد الذكاء</span>',
'''    <div class="srow"><span>سلة المهملات<span id="trashCnt" class="pill" style="display:none;margin-inline-start:6px"></span></span><button class="ico" id="trashBtn" aria-label="فتح سلة المهملات"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16"/><path d="M9 7V4h6v3"/><path d="M6 7l1 13h10l1-13"/><path d="M10 11v6"/><path d="M14 11v6"/></svg></button></div>
    <div class="srow"><span>مساعد الذكاء</span>''')

# 5) HTML: trash dialog
rep('<div class="toast" id="tst" role="status" aria-live="polite">',
'''<div class="dlg" id="dlgTrash" role="dialog" aria-modal="true" aria-label="سلة المهملات">
  <div class="dlg-box trashbox">
    <p class="trash-h">سلة المهملات</p>
    <p class="trash-sub">العناصر المحذوفة تبقى 30 يومًا، بعدها تنحذف تلقائيًا.</p>
    <div id="trashList"></div>
    <button class="btn gh wide" id="trashClose" style="margin-top:10px">إغلاق</button>
  </div>
</div>
<div class="toast" id="tst" role="status" aria-live="polite">''')

# 6) recurring tasks JS helpers + edit UI + next occurrence
rep("var tl2=document.getElementById('tl'),tf='open';\nfunction rt(){",
"""var tl2=document.getElementById('tl'),tf='open';
/* v20Recurring */
var REP_LABEL={daily:'يومي',weekly:'أسبوعي',monthly:'شهري'};
function repLabel(r){return REP_LABEL[r]||''}
function pad2(n){return n<10?'0'+n:''+n}
function addRepDate(due,repv){
  var base;
  if(due){var p=String(due).split('-');base=new Date(Number(p[0]),(Number(p[1])||1)-1,Number(p[2])||1)}
  else{var t0=new Date();base=new Date(t0.getFullYear(),t0.getMonth(),t0.getDate())}
  if(isNaN(base.getTime()))return '';
  if(repv=='daily')base.setDate(base.getDate()+1);
  else if(repv=='weekly')base.setDate(base.getDate()+7);
  else if(repv=='monthly'){var dd=base.getDate();base.setDate(1);base.setMonth(base.getMonth()+1);var last=new Date(base.getFullYear(),base.getMonth()+1,0).getDate();base.setDate(Math.min(dd,last))}
  else return '';
  return base.getFullYear()+'-'+pad2(base.getMonth()+1)+'-'+pad2(base.getDate());
}
function spawnNext(t){
  if(!t||!t.rep)return;
  if(D.tasks.some(function(x){return x.fromId==t.id}))return;
  var nd=addRepDate(t.due,t.rep);
  if(!nd)return;
  var nt={id:uid(),body:t.body,done:false,due:nd,created:now(),rep:t.rep,fromId:t.id};
  t.nextId=nt.id;
  D.tasks.push(nt);
}
function rt(){""")

rep("    c.onclick=function(){t.done=!t.done;save();if(t.done){it.classList.add('done','stroke-just');c.setAttribute('aria-checked','true');setTimeout(function(){rt()},460)}else{it.classList.remove('done','stroke-just');c.setAttribute('aria-checked','false');rt()}};",
    "    c.onclick=function(){var was=t.done;t.done=!t.done;if(t.done&&!was)spawnNext(t);save();if(t.done){it.classList.add('done','stroke-just');c.setAttribute('aria-checked','true');setTimeout(function(){rt()},460)}else{it.classList.remove('done','stroke-just');c.setAttribute('aria-checked','false');rt()}};")

rep('''    if(t.due){var late=!t.done&&t.due<today;b.appendChild(el('div','s'+(late?' late':''),(late?'متأخرة · ':'الاستحقاق: ')+fdt(t.due)))}
    it.appendChild(b);
    var d=el('button','ico');d.appendChild(ic(MIN));d.setAttribute('aria-label','حذف المهمة');
    d.onclick=function(){ask('حذف هذه المهمة؟').then(function(ok){if(!ok)return;D.tasks=D.tasks.filter(function(y){return y.id!=t.id});save();rt();toast('انحذفت المهمة')})};''',
'''    if(t.due){var late=!t.done&&t.due<today;b.appendChild(el('div','s'+(late?' late':''),(late?'متأخرة · ':'الاستحقاق: ')+fdt(t.due)))}
    if(t.rep){b.appendChild(el('span','rep-tag','يتكرر '+repLabel(t.rep)))}
    it.appendChild(b);
    var eb=el('button','ico');eb.appendChild(ic(EDT));eb.setAttribute('aria-label','تعديل المهمة');
    eb.onclick=function(){
      it.innerHTML='';
      var w=el('div','bd');
      var tx=el('input');tx.type='text';tx.value=t.body||'';tx.setAttribute('aria-label','نص المهمة');w.appendChild(tx);
      var di=el('input');di.type='date';di.value=t.due||'';di.style.marginTop='8px';di.setAttribute('aria-label','تاريخ الاستحقاق');w.appendChild(di);
      var rs=el('select');rs.setAttribute('aria-label','تكرار المهمة');rs.style.marginTop='8px';
      [['','بدون'],['daily','يومي'],['weekly','أسبوعي'],['monthly','شهري']].forEach(function(opx){var op=el('option',null,opx[1]);op.value=opx[0];rs.appendChild(op)});
      rs.value=t.rep||'';w.appendChild(rs);
      var r2=el('div','tools'),s2=el('button','btn pri sm');s2.textContent='حفظ';
      var x2=el('button','btn gh sm');x2.textContent='إلغاء';
      r2.appendChild(s2);r2.appendChild(x2);w.appendChild(r2);
      it.appendChild(w);
      s2.onclick=function(){var v=tx.value.trim();if(!v){toast('نص المهمة فاضي');return}t.body=v;t.due=di.value||'';t.rep=rs.value||'';save();rt();toast('انعدلت المهمة')};
      x2.onclick=rt;
    };
    it.appendChild(eb);
    var d=el('button','ico');d.appendChild(ic(MIN));d.setAttribute('aria-label','حذف المهمة');
    d.onclick=function(){ask('حذف هذه المهمة؟').then(function(ok){if(!ok)return;trashPush('task',t);D.tasks=D.tasks.filter(function(y){return y.id!=t.id});save();rt();toast('انحذفت المهمة')})};''')

rep('''document.getElementById('ta').onclick=function(){
  var v=document.getElementById('tk').value.trim();if(!v)return;
  D.tasks.push({id:uid(),body:v,done:false,due:document.getElementById('td').value||'',created:now()});
  document.getElementById('tk').value='';document.getElementById('td').value='';save();rt();toast('أُضيفت المهمة');
};''',
'''document.getElementById('ta').onclick=function(){
  var v=document.getElementById('tk').value.trim();if(!v)return;
  var rpEl=document.getElementById('trep');
  var rp=rpEl?rpEl.value:'';
  var nt={id:uid(),body:v,done:false,due:document.getElementById('td').value||'',created:now()};
  if(rp)nt.rep=rp;
  D.tasks.push(nt);
  document.getElementById('tk').value='';document.getElementById('td').value='';if(rpEl)rpEl.value='';
  save();rt();toast('أُضيفت المهمة');
};''')

# 7) trash instead of losing deleted items (existing confirm dialogs stay)
rep("if(!ok)return;D.notes=D.notes.filter(function(y){return y.id!=n.id})",
    "if(!ok)return;trashPush('note',n);D.notes=D.notes.filter(function(y){return y.id!=n.id})")
rep("if(!ok)return;D.shop=D.shop.filter(function(y){return y.id!=s.id})",
    "if(!ok)return;trashPush('shop',s);D.shop=D.shop.filter(function(y){return y.id!=s.id})")
rep("if(!ok)return;D.ideas=D.ideas.filter(function(y){return y.id!=x.id})",
    "if(!ok)return;trashPush('idea',x);D.ideas=D.ideas.filter(function(y){return y.id!=x.id})")
rep("if(!ok)return;D.money=D.money.filter(function(y){return y.id!=x.id})",
    "if(!ok)return;trashPush('money',x);D.money=D.money.filter(function(y){return y.id!=x.id})")

rep("document.getElementById('tclear').onclick=function(){ask('حذف كل المهام المنجزة؟').then(function(ok){if(!ok)return;D.tasks=D.tasks.filter(function(t){return !t.done});save();rt();toast('انحذفت المنجزة')})};",
    "document.getElementById('tclear').onclick=function(){ask('حذف كل المهام المنجزة؟').then(function(ok){if(!ok)return;D.tasks.forEach(function(t){if(t.done)trashPush('task',t)});D.tasks=D.tasks.filter(function(t){return !t.done});save();rt();toast('انحذفت المنجزة')})};")
rep("document.getElementById('sclear').onclick=function(){ask('حذف كل المشترى من القائمة؟').then(function(ok){if(!ok)return;D.shop=D.shop.filter(function(x){return !x.done});save();rs();toast('انحذف المشترى')})};",
    "document.getElementById('sclear').onclick=function(){ask('حذف كل المشترى من القائمة؟').then(function(ok){if(!ok)return;D.shop.forEach(function(x){if(x.done)trashPush('shop',x)});D.shop=D.shop.filter(function(x){return !x.done});save();rs();toast('انحذف المشترى')})};")

# AI-confirmed deletes go to trash too
rep("if(p.kind=='delete'){arr.splice(arr.indexOf(it),1);n++;return}",
    "if(p.kind=='delete'){trashPush(p.target=='money'?'money':(p.target=='tasks'?'task':(p.target=='notes'?'note':'idea')),it);arr.splice(arr.indexOf(it),1);n++;return}")

# 8) trash UI + logic, inserted right before the startup calls
TRASH_JS = '''/* v20Features */
var TRASH_KINDS={note:'ملاحظة',task:'مهمة',shop:'مشتريات',idea:'فكرة',money:'عملية'};
function trashLabel(kind,item){
  item=item||{};
  if(kind=='note'||kind=='task'||kind=='shop')return String(item.body||'');
  if(kind=='idea')return String(item.title||'')+(item.url?' — '+item.url:'');
  if(kind=='money')return (item.type=='in'?'له':'عليه')+' '+String(item.amount||'')+(item.desc?' — '+item.desc:'');
  return '';
}
function trashPush(kind,item){
  if(!item)return;
  D.trash=D.trash||[];
  D.trash.unshift({tid:uid(),kind:kind,item:item,label:trashLabel(kind,item),deletedAt:now()});
}
function trashPurge(){
  D.trash=D.trash||[];
  var cut=Date.now()-30*24*60*60*1000;
  var before=D.trash.length;
  D.trash=D.trash.filter(function(x){
    var t=Date.parse((x&&x.deletedAt)||'');
    return isNaN(t)?true:(t>=cut);
  });
  return D.trash.length!=before;
}
function trashCount(){
  var c=document.getElementById('trashCnt');if(!c)return;
  var n=(D.trash||[]).length;
  c.textContent=n?String(n):'';
  c.style.display=n?'inline-block':'none';
}
function trashRefreshAll(){
  try{rn()}catch(e){}
  try{rt()}catch(e){}
  try{rs()}catch(e){}
  try{ri()}catch(e){}
  try{rm()}catch(e){}
  try{aiFillNotes()}catch(e){}
  try{trashCount()}catch(e){}
}
function trashRender(){
  trashPurge();
  trashCount();
  var w=document.getElementById('trashList');if(!w)return;
  w.innerHTML='';
  var list=(D.trash||[]).slice().sort(function(a,b){return String(b.deletedAt||'').localeCompare(String(a.deletedAt||''))});
  if(!list.length){w.appendChild(el('div','trash-empty','سلة المهملات فاضية'));return}
  list.forEach(function(x){
    var row=el('div','trash-item');
    var top=el('div','trash-top');
    top.appendChild(el('span','pill',TRASH_KINDS[x.kind]||'عنصر'));
    top.appendChild(el('span',null,'حُذف '+fmt(x.deletedAt)));
    row.appendChild(top);
    row.appendChild(el('p','trash-body',x.label||trashLabel(x.kind,x.item)||'(بدون نص)'));
    var acts=el('div','trash-acts');
    var rb=el('button','btn pri sm');rb.textContent='استرجاع';
    rb.onclick=function(){
      var arr=x.kind=='note'?D.notes:(x.kind=='task'?D.tasks:(x.kind=='shop'?D.shop:(x.kind=='idea'?D.ideas:(x.kind=='money'?(D.money=D.money||[]):null))));
      if(arr&&x.item)arr.push(x.item);
      D.trash=(D.trash||[]).filter(function(y){return y.tid!=x.tid});
      save();trashRender();trashRefreshAll();toast('رجع العنصر');
    };
    var pb=el('button','btn dgr sm');pb.textContent='حذف نهائي';
    pb.onclick=function(){ask('حذف نهائي؟ ما يقدر يترجع بعدها').then(function(ok){
      if(!ok)return;
      D.trash=(D.trash||[]).filter(function(y){return y.tid!=x.tid});
      save();trashRender();toast('انحذف نهائيًا');
    })};
    acts.appendChild(rb);acts.appendChild(pb);
    row.appendChild(acts);
    w.appendChild(row);
  });
}
(function(){
  var tb=document.getElementById('trashBtn');
  if(tb)tb.onclick=function(){try{closeSheet()}catch(e){}trashRender();var td=document.getElementById('dlgTrash');if(td)td.classList.add('show')};
  var tc=document.getElementById('trashClose');
  if(tc)tc.onclick=function(){var td=document.getElementById('dlgTrash');if(td)td.classList.remove('show')};
  var td=document.getElementById('dlgTrash');
  if(td)td.addEventListener('click',function(e){if(e.target==td)td.classList.remove('show')});
})();
'''
rep('rn();rt();rs();ri();showHist();syncWidget();syncReminders();',
'''if(trashPurge()){try{localStorage.setItem(KEY,JSON.stringify(D))}catch(e){}}
trashCount();
''' + TRASH_JS + 'rn();rt();rs();ri();showHist();syncWidget();syncReminders();')

# 9) import also loads trash and purges old entries
rep('''    if(Array.isArray(j.money))D.money=j.money;
    save();rn();rt();rs();ri();showHist();''',
'''    if(Array.isArray(j.money))D.money=j.money;
    D.trash=Array.isArray(j.trash)?j.trash:[];
    trashPurge();trashCount();
    save();rn();rt();rs();ri();showHist();''')

open(p, 'w', encoding='utf-8').write(s)
print('patched v20 ok')
