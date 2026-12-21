# -*- coding: utf-8 -*-
import sys
p = 'app/src/main/assets/index.html'
s = open(p, encoding='utf-8').read()
if 'aiAssist' in s:
    print('already patched'); sys.exit(0)

CSS = '''  /* aiAssist */
  .ai-priv{font-size:11.5px; color:var(--muted); margin:8px 4px 2px; font-weight:600; line-height:1.6}
  .aip{display:none}
  .aip.on{display:block}
  .ai-wait{color:var(--muted); font-size:14px}
  .ai-err{color:var(--danger); font-size:14.5px; font-weight:700}
  .ai-h{font-size:12.5px; color:var(--muted); font-weight:700; margin-bottom:6px}
  .ai-task{display:flex; gap:10px; align-items:flex-start; padding:10px 2px; border-bottom:1px solid var(--line); cursor:pointer}
  .ai-task input[type=checkbox]{width:22px; height:22px; min-height:0; padding:0; margin:2px 0 0; flex:0 0 auto; accent-color:var(--brand)}
  .ai-tx{flex:1; min-width:0; font-size:15px; line-height:1.55; word-break:break-word}
  .ai-due{display:block; font-size:12px; color:var(--muted); margin-top:2px}
  #aiTabs button{padding:0 6px; font-size:12.5px}
  nav button{font-size:9px}
  nav button svg{width:20px; height:20px}
'''

SECTION = '''  <section class="panel" id="pa" aria-label="المساعد">
    <div class="tabs" id="aiTabs" role="group" aria-label="أدوات المساعد">
      <button data-ai="ask" aria-pressed="true">اسأل</button>
      <button data-ai="sum" aria-pressed="false">تلخيص</button>
      <button data-ai="wri" aria-pressed="false">اكتب</button>
      <button data-ai="sug" aria-pressed="false">اقتراحات</button>
    </div>
    <p class="ai-priv">مفتاحك محفوظ على جهازك فقط، والطلبات تروح من جوالك مباشرة إلى Google.</p>

    <div class="aip on" id="aiP-ask">
      <div class="box">
        <textarea id="aiQ" placeholder="اسأل عن ملاحظاتك ومصاريفك…" aria-label="سؤالك"></textarea>
        <button class="btn pri wide" id="aiAskBtn" style="margin-top:8px">اسأل</button>
        <div class="chips" id="aiChips" style="margin-top:10px; margin-bottom:0">
          <button type="button">كم صرفت هذا الشهر؟</button>
          <button type="button">وش مهامي المفتوحة؟</button>
          <button type="button">لخّص لي ملاحظاتي</button>
        </div>
      </div>
      <div id="aiAskOut"></div>
    </div>

    <div class="aip" id="aiP-sum">
      <div class="box">
        <label class="hint" for="aiNoteSel" style="margin-top:0">اختر ملاحظة</label>
        <select id="aiNoteSel" aria-label="اختر ملاحظة"></select>
        <div class="row" style="margin-top:8px">
          <button class="btn pri" id="aiSumBtn" style="flex:1">ملخص</button>
          <button class="btn" id="aiTaskBtn" style="flex:1">استخراج مهام</button>
        </div>
      </div>
      <div id="aiSumOut"></div>
    </div>

    <div class="aip" id="aiP-wri">
      <div class="box">
        <textarea id="aiW" placeholder="اكتب لي… مثل: ملاحظة عن اجتماع بكرة الصباح" aria-label="طلب الكتابة"></textarea>
        <label class="hint" for="aiWTag">التصنيف</label>
        <select id="aiWTag" aria-label="تصنيف الملاحظة">
          <option value="عام">عام</option><option value="عمل">عمل</option><option value="شخصي">شخصي</option><option value="أفكار">أفكار</option>
        </select>
        <button class="btn pri wide" id="aiWBtn" style="margin-top:8px">اكتب</button>
      </div>
      <div id="aiWOut"></div>
    </div>

    <div class="aip" id="aiP-sug">
      <div class="box">
        <label class="hint" for="aiSugSel" style="margin-top:0">من ملاحظة</label>
        <select id="aiSugSel" aria-label="اختر ملاحظة للاقتراحات"></select>
        <label class="hint" for="aiSugTxt">أو الصق نصًا فيه مواعيد</label>
        <textarea id="aiSugTxt" placeholder="مثال: أدفع الفاتورة يوم 25، وأكلم الأخ يوم الخميس…" style="min-height:70px" aria-label="نص الاقتراحات"></textarea>
        <button class="btn pri wide" id="aiSugBtn" style="margin-top:8px">اقترح مهام وتذكيرات</button>
      </div>
      <div id="aiSugOut"></div>
    </div>
  </section>
'''

NAVBTN = '''  <button data-t="a"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/><path d="M8.5 12h.01M12 12h.01M15.5 12h.01"/></svg>مساعد</button>
'''

SHEETROW = '''    <div class="srow"><span>مساعد الذكاء</span><button class="ico" id="aiSet" aria-label="إعداد مفتاح مساعد الذكاء"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="8" cy="12" r="3.5"/><path d="M11.5 12H21"/><path d="M17 12v3"/></svg></button></div>
'''

DIALOG = '''<div class="dlg" id="dlgAI" role="dialog" aria-modal="true" aria-label="إعداد مساعد الذكاء">
  <div class="dlg-box">
    <p style="font-weight:700;margin-bottom:6px">مفتاح Gemini</p>
    <input id="aiKey" type="password" placeholder="الصق مفتاحك هنا" aria-label="مفتاح Gemini" autocomplete="off" style="direction:ltr; text-align:left">
    <p class="ai-priv" style="margin:8px 2px 0">مفتاحك محفوظ على جهازك فقط</p>
    <label class="hint" for="aiModel">الموديل</label>
    <select id="aiModel" aria-label="موديل الذكاء">
      <option value="gemini-2.5-flash-lite">أسرع وأوفر توكن</option>
      <option value="gemini-2.5-flash">أدق</option>
    </select>
    <div class="row" style="margin-top:12px"><button class="btn pri" id="aiKeySave" style="flex:1">حفظ</button><button class="btn gh" id="aiKeyDel" style="flex:1">إزالة</button></div>
    <button class="btn gh wide" id="aiKeyClose">إغلاق</button>
  </div>
</div>
'''

JS = r'''/* aiAssist */
var AI_SYS_ASK='أنت مساعد داخل تطبيق ملاحظات عربي اسمه «ملاحظاتي». جاوب على سؤال صاحب التطبيق بالعربية وبإيجاز، واعتمد فقط على بياناته المرفقة. لو الجواب مو موجود في البيانات قل «ما عندي شي عن هذا في ملاحظاتك». لا تخترع أرقامًا ولا مواعيد. لما تحسب مصاريف اذكر الناتج مع تفصيل قصير.';
var AI_SYS_SUM='لخّص الملاحظة التالية بالعربية في سطرين إلى أربعة أسطر أو نقاط قصيرة، بنفس معنى كاتبها وبدون معلومات من عندك.';
var AI_SYS_TASKS='استخرج من النص المهام والتذكيرات اللي يفهم منها. اكتب كل مهمة في سطر لحاله بالصيغة: نص المهمة | YYYY-MM-DD. حط التاريخ إذا ذُكر في النص أو فهمته من تاريخ اليوم، وإذا ما فيه تاريخ اترك الجزء بعد | فاضي. بدون ترقيم وبدون شرح وبدون مقدمات. إذا ما فيه شي اكتب: لا يوجد';
var AI_SYS_WRITE='اكتب ملاحظة قصيرة بالعربية بأسلوب واضح ومرتب حسب طلب المستخدم، جاهزة تنحفظ في تطبيق ملاحظات. اكتب نص الملاحظة فقط بدون مقدمات ولا شرح.';
function aiKey(){try{return (localStorage.getItem('mula7azati.aikey')||'').trim()}catch(e){return ''}}
function aiModel(){try{return localStorage.getItem('mula7azati.aimodel')||'gemini-2.5-flash-lite'}catch(e){return 'gemini-2.5-flash-lite'}}
function aiCall(sys,text){
  var k=aiKey();
  if(!k)return Promise.reject({code:'nokey'});
  var url='https://generativelanguage.googleapis.com/v1beta/models/'+aiModel()+':generateContent';
  var body={contents:[{role:'user',parts:[{text:text}]}],generationConfig:{temperature:0.3,maxOutputTokens:1200}};
  if(sys)body.systemInstruction={parts:[{text:sys}]};
  return fetch(url,{method:'POST',headers:{'Content-Type':'application/json','x-goog-api-key':k},body:JSON.stringify(body)}).then(function(r){
    if(r.ok)return r.json();
    return r.text().then(function(t){
      var m='';try{m=String((JSON.parse(t).error||{}).message||'')}catch(e){}
      if(r.status==401||r.status==403)throw {code:'key'};
      if(r.status==400)throw {code:(/key|مفتاح/i.test(m)?'key':'other')};
      if(r.status==429)throw {code:'busy'};
      if(r.status>=500)throw {code:'busy'};
      throw {code:'other'};
    });
  }).then(function(j){
    if(j&&j.promptFeedback&&j.promptFeedback.blockReason)throw {code:'blocked'};
    var c=j&&j.candidates&&j.candidates[0],t='';
    try{(c.content.parts||[]).forEach(function(pt){if(pt.text)t+=pt.text})}catch(e){}
    if(!t)throw {code:'other'};
    return t.trim();
  }).catch(function(e){
    if(e&&e.code)throw e;
    throw {code:(e&&e.name=='TypeError'?'net':'other')};
  });
}
function aiErr(e){
  var c=e&&e.code;
  if(c=='nokey')return 'أضف مفتاح Gemini من الإعدادات';
  if(c=='key')return 'المفتاح غير صحيح';
  if(c=='net')return 'لا يوجد اتصال';
  if(c=='busy')return 'الخدمة مشغولة، جرّب بعد شوي';
  if(c=='blocked')return 'ما قدرنا نكمّل هذا الطلب، جرّب صيغة ثانية';
  return 'صار خطأ، جرّب مرة ثانية';
}
function aiNeedKey(){
  if(aiKey())return false;
  aiOpenSet();
  toast('أضف مفتاح Gemini من الإعدادات');
  return true;
}
function aiCtx(){
  var L=[],today=now().slice(0,10);
  L.push('تاريخ اليوم: '+today);
  var ns=D.notes.slice().sort(function(a,b){return String(b.updated||b.created||'').localeCompare(String(a.updated||a.created||''))});
  L.push('# ملاحظات ('+ns.length+')');
  ns.slice(0,45).forEach(function(n){
    L.push('- ['+(n.tag||'عام')+'] '+String(n.updated||n.created||'').slice(0,10)+': '+String(n.body||'').replace(/\s+/g,' ').slice(0,400));
  });
  var op=D.tasks.filter(function(t){return !t.done});
  L.push('# مهام مفتوحة ('+op.length+')');
  op.slice(0,60).forEach(function(t){L.push('- '+String(t.body||'').replace(/\s+/g,' ').slice(0,200)+(t.due?' | الاستحقاق: '+t.due:''))});
  var dn=D.tasks.filter(function(t){return t.done}).slice(0,12);
  if(dn.length){L.push('# مهام منجزة (آخر '+dn.length+')'); dn.forEach(function(t){L.push('- '+String(t.body||'').replace(/\s+/g,' ').slice(0,160))})}
  var mn=(D.money||[]).slice().sort(function(a,b){return String(b.created||'').localeCompare(String(a.created||''))});
  L.push('# المصاريف والدخل ('+mn.length+') — «عليه» مصروف و«له» دخل');
  mn.slice(0,80).forEach(function(x){
    L.push('- '+String(x.date||x.created||'').slice(0,10)+' | '+(x.type=='in'?'له':'عليه')+' | '+(Number(x.amount)||0)+' | '+String(x.desc||'').replace(/\s+/g,' ').slice(0,120));
  });
  var sh=D.shop||[];
  if(sh.length){L.push('# المشتريات ('+sh.length+')'); sh.slice(-40).forEach(function(x){L.push('- '+String(x.body||'').replace(/\s+/g,' ').slice(0,120)+(x.done?' (مشترى)':' (باقي)')+' '+String(x.created||'').slice(0,10))})}
  var id=(D.ideas||[]).slice(-15);
  if(id.length){L.push('# أفكار وروابط'); id.forEach(function(x){L.push('- '+String(x.title||'').replace(/\s+/g,' ').slice(0,140))})}
  var s=L.join('\n');
  if(s.length>12000)s=s.slice(0,12000);
  return s;
}
function aiWait(box,msg){box.innerHTML='';var c=el('div','card ai-wait',msg);box.appendChild(c)}
function aiText(box,txt){box.innerHTML='';var c=el('div','card'),p=el('p');p.textContent=txt;c.appendChild(p);box.appendChild(c)}
function aiErrBox(box,msg){box.innerHTML='';var c=el('div','card ai-err',msg);box.appendChild(c)}
function aiBsy(b,on,label){
  if(on){if(!b.dataset.t0)b.dataset.t0=b.textContent;b.textContent=label||'جاري…';b.disabled=true;b.style.opacity='.55'}
  else{b.textContent=b.dataset.t0||b.textContent;b.disabled=false;b.style.opacity=''}
}
function aiParseTasks(txt){
  var out=[];
  String(txt||'').split(/\n+/).forEach(function(ln){
    ln=ln.trim();
    if(!ln)return;
    ln=ln.replace(/^[-*•]\s*/,'').replace(/^\d+[.)\-]\s*/,'').replace(/^\s+|\s+$/g,'');
    if(/^(لا يوجد|لا توجد|ما فيه|ما في)/.test(ln)&&ln.length<24)return;
    var parts=ln.split('|');
    var body=(parts[0]||'').trim();
    var due=(parts[1]||'').trim().replace(/\//g,'-');
    if(!/^\d{4}-\d{2}-\d{2}$/.test(due))due='';
    if(body.length<2)return;
    out.push({body:body,due:due});
  });
  return out;
}
function aiShowTasks(box,list){
  box.innerHTML='';
  if(!list.length){box.appendChild(el('div','card ai-wait','ما لقينا مهام أو تذكيرات واضحة في النص'));return}
  var c=el('div','card');
  c.appendChild(el('div','ai-h','مهام مقترحة — شيل صح عن اللي ما تبيه'));
  var rows=[];
  list.forEach(function(it){
    var lab=el('label','ai-task');
    var cb=document.createElement('input');cb.type='checkbox';cb.checked=true;
    var sp=el('span','ai-tx');
    sp.appendChild(el('span',null,it.body));
    if(it.due)sp.appendChild(el('small','ai-due','تذكير: '+fdt(it.due)));
    lab.appendChild(cb);lab.appendChild(sp);c.appendChild(lab);
    rows.push({cb:cb,it:it});
  });
  var add=el('button','btn pri wide');add.style.marginTop='10px';add.textContent='أضف المهام المحددة';
  add.onclick=function(){
    var n=0;
    rows.forEach(function(r){
      if(!r.cb.checked)return;
      D.tasks.push({id:uid(),body:r.it.body,done:false,due:r.it.due||'',created:now()});n++;
    });
    if(!n){toast('حدد مهمة أول');return}
    save();rt();
    toast(n==1?'أُضيفت مهمة':'أُضيفت '+n+' مهام');
    c.innerHTML='';c.appendChild(el('div','ai-wait','أُضيفت المهام لقائمتك'));
  };
  c.appendChild(add);
  box.appendChild(c);
}
function aiShowWrite(box,txt){
  box.innerHTML='';
  var c=el('div','card');
  c.appendChild(el('div','ai-h','الملاحظة المقترحة — عدّلها قبل الحفظ'));
  var ta=el('textarea');ta.value=txt;ta.setAttribute('aria-label','الملاحظة المقترحة');ta.style.minHeight='120px';
  c.appendChild(ta);
  var s=el('button','btn pri wide');s.textContent='حفظ كملاحظة';s.style.marginTop='10px';
  s.onclick=function(){
    var v=ta.value.trim();
    if(!v){toast('الملاحظة فاضية');return}
    D.notes.push({id:uid(),body:v,created:now(),updated:now(),tag:document.getElementById('aiWTag').value});
    save();rn();tab('n');toast('أُضيفت الملاحظة');
  };
  c.appendChild(s);
  box.appendChild(c);
}
function aiFillNotes(){
  ['aiNoteSel','aiSugSel'].forEach(function(id){
    var sel=document.getElementById(id);
    if(!sel)return;
    var cur=sel.value;
    sel.innerHTML='';
    var list=D.notes.slice().sort(function(a,b){return String(b.updated||b.created||'').localeCompare(String(a.updated||a.created||''))});
    if(!list.length){var o=el('option',null,'ما فيه ملاحظات بعد');o.value='';sel.appendChild(o);return}
    list.forEach(function(n){
      var o=el('option');o.value=n.id;
      var t=String(n.body||'').replace(/\s+/g,' ').trim();
      o.textContent=(t.length>42?t.slice(0,42)+'…':t)+' · '+fdt(n.updated||n.created);
      sel.appendChild(o);
    });
    if(cur&&list.some(function(n){return String(n.id)==String(cur)}))sel.value=cur;
  });
}
function aiPickNote(id){
  var sel=document.getElementById(id);
  if(!sel)return null;
  var n=null;
  D.notes.forEach(function(x){if(String(x.id)==String(sel.value))n=x});
  return n;
}
function aiTab(k){
  ['ask','sum','wri','sug'].forEach(function(x){var e=document.getElementById('aiP-'+x);if(e)e.classList.toggle('on',x==k)});
  [].forEach.call(document.querySelectorAll('#aiTabs button'),function(b){b.setAttribute('aria-pressed',b.dataset.ai==k?'true':'false')});
  if(k=='sum'||k=='sug')aiFillNotes();
}
[].forEach.call(document.querySelectorAll('#aiTabs button'),function(b){b.onclick=function(){aiTab(b.dataset.ai)}});
[].forEach.call(document.querySelectorAll('nav button'),function(b){if(b.dataset.t=='a')b.addEventListener('click',function(){aiFillNotes()})});
var aiKeyEl=document.getElementById('aiKey'),aiModelEl=document.getElementById('aiModel');
function aiOpenSet(){
  aiKeyEl.value=aiKey();
  aiModelEl.value=aiModel();
  document.getElementById('dlgAI').classList.add('show');
  setTimeout(function(){try{aiKeyEl.focus()}catch(e){}},150);
}
document.getElementById('aiSet').onclick=function(){closeSheet();aiOpenSet()};
document.getElementById('aiKeyClose').onclick=function(){document.getElementById('dlgAI').classList.remove('show')};
document.getElementById('aiKeySave').onclick=function(){
  var v=aiKeyEl.value.trim();
  if(!v){toast('الصق مفتاح Gemini أول');return}
  localStorage.setItem('mula7azati.aikey',v);
  localStorage.setItem('mula7azati.aimodel',aiModelEl.value);
  document.getElementById('dlgAI').classList.remove('show');
  toast('انحفظ المفتاح على جهازك فقط');
};
document.getElementById('aiKeyDel').onclick=function(){
  localStorage.removeItem('mula7azati.aikey');
  aiKeyEl.value='';
  document.getElementById('dlgAI').classList.remove('show');
  toast('انحذف المفتاح من جهازك');
};
aiModelEl.onchange=function(){if(aiKey())localStorage.setItem('mula7azati.aimodel',aiModelEl.value)};
[].forEach.call(document.querySelectorAll('#aiChips button'),function(b){
  b.onclick=function(){document.getElementById('aiQ').value=b.textContent;document.getElementById('aiAskBtn').click()};
});
document.getElementById('aiAskBtn').onclick=function(){
  var b=this,out=document.getElementById('aiAskOut'),q=document.getElementById('aiQ').value.trim();
  if(!q){toast('اكتب سؤالك');return}
  if(aiNeedKey())return;
  aiWait(out,'نقرأ ملاحظاتك ومصاريفك ونجاوب…');
  aiBsy(b,true,'جاري…');
  aiCall(AI_SYS_ASK,'سؤال المستخدم: '+q+'\n\nبيانات المستخدم:\n'+aiCtx())
    .then(function(t){aiText(out,t)})
    .catch(function(e){aiErrBox(out,aiErr(e))})
    .then(function(){aiBsy(b,false)});
};
document.getElementById('aiSumBtn').onclick=function(){
  var b=this,out=document.getElementById('aiSumOut'),n=aiPickNote('aiNoteSel');
  if(!n){toast('ما فيه ملاحظات بعد');return}
  if(aiNeedKey())return;
  aiWait(out,'نجهّز الملخص…');
  aiBsy(b,true,'جاري…');
  aiCall(AI_SYS_SUM,'الملاحظة:\n'+String(n.body||''))
    .then(function(t){aiText(out,t)})
    .catch(function(e){aiErrBox(out,aiErr(e))})
    .then(function(){aiBsy(b,false)});
};
document.getElementById('aiTaskBtn').onclick=function(){
  var b=this,out=document.getElementById('aiSumOut'),n=aiPickNote('aiNoteSel');
  if(!n){toast('ما فيه ملاحظات بعد');return}
  if(aiNeedKey())return;
  aiWait(out,'نستخرج المهام…');
  aiBsy(b,true,'جاري…');
  aiCall(AI_SYS_TASKS,'تاريخ اليوم: '+now().slice(0,10)+'\nالنص:\n'+String(n.body||'').slice(0,4000))
    .then(function(t){aiShowTasks(out,aiParseTasks(t))})
    .catch(function(e){aiErrBox(out,aiErr(e))})
    .then(function(){aiBsy(b,false)});
};
document.getElementById('aiWBtn').onclick=function(){
  var b=this,out=document.getElementById('aiWOut'),p=document.getElementById('aiW').value.trim();
  if(!p){toast('اكتب المطلوب');return}
  if(aiNeedKey())return;
  aiWait(out,'نكتب…');
  aiBsy(b,true,'جاري…');
  aiCall(AI_SYS_WRITE,'تاريخ اليوم: '+now().slice(0,10)+'\nالطلب: '+p)
    .then(function(t){aiShowWrite(out,t)})
    .catch(function(e){aiErrBox(out,aiErr(e))})
    .then(function(){aiBsy(b,false)});
};
document.getElementById('aiSugBtn').onclick=function(){
  var b=this,out=document.getElementById('aiSugOut'),txt=document.getElementById('aiSugTxt').value.trim();
  if(!txt){var n=aiPickNote('aiSugSel');if(n)txt=String(n.body||'')}
  if(!txt){toast('اختر ملاحظة أو الصق نصًا');return}
  if(aiNeedKey())return;
  aiWait(out,'نقترح مهام وتذكيرات…');
  aiBsy(b,true,'جاري…');
  aiCall(AI_SYS_TASKS,'تاريخ اليوم: '+now().slice(0,10)+'\nالنص:\n'+txt.slice(0,4000))
    .then(function(t){aiShowTasks(out,aiParseTasks(t))})
    .catch(function(e){aiErrBox(out,aiErr(e))})
    .then(function(){aiBsy(b,false)});
};
aiModelEl.value=aiModel();
aiFillNotes();

'''

reps = [
  ("  @media (prefers-reduced-motion: reduce){", CSS + "  @media (prefers-reduced-motion: reduce){"),
  ("</main>", SECTION + "</main>"),
  ("</nav>", NAVBTN + "</nav>"),
  ('    <button class="btn gh wide" id="sheetClose">إغلاق</button>', SHEETROW + '    <button class="btn gh wide" id="sheetClose">إغلاق</button>'),
  ('<div class="toast" id="tst"', DIALOG + '<div class="toast" id="tst"'),
  ("var TT={n:'ملاحظاتي',t:'مهامي',s:'المشتريات',i:'أفكار وروابط',c:'حسابة',m:'المصاريف'},P={n:'pn',t:'pt',s:'ps',i:'pi',c:'pc',m:'pm'};",
   "var TT={n:'ملاحظاتي',t:'مهامي',s:'المشتريات',i:'أفكار وروابط',c:'حسابة',m:'المصاريف',a:'المساعد'},P={n:'pn',t:'pt',s:'ps',i:'pi',c:'pc',m:'pm',a:'pa'};"),
  ("var imD=document.getElementById('dlgImp');", JS + "var imD=document.getElementById('dlgImp');"),
]
for a, b in reps:
    if a not in s:
        raise SystemExit('marker not found: ' + a[:70])
    s = s.replace(a, b, 1)

open(p, 'w', encoding='utf-8').write(s)
print('patched ai ok')
