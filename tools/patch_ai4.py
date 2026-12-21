# -*- coding: utf-8 -*-
import sys

p = 'app/src/main/assets/index.html'
s = open(p, encoding='utf-8').read()
if 'aiActions' in s:
    print('already patched')
    sys.exit(0)
if 'strokeCheck' not in s or 'aiGroq' not in s or 'aiModels' not in s:
    raise SystemExit('patch_stroke.py, patch_ai2.py and patch_ai3.py must run before patch_ai4.py')

# 1) CSS for the confirmation card
CSS = '''  /* aiActions */
  .ai-act{border:1.5px solid var(--line-strong)}
  .ai-act-line{font-size:14.5px; line-height:1.65; padding:4px 0; word-break:break-word}
  .ai-act-bad{color:var(--danger); font-weight:700}
  .ai-act .row{gap:8px}
'''
ANCHOR = '  .ai-due{display:block; font-size:12px; color:var(--muted); margin-top:2px}\n'
if s.count(ANCHOR) != 1:
    raise SystemExit('ai-due css anchor not found once')
s = s.replace(ANCHOR, ANCHOR + CSS, 1)

# 2) Ask prompt: data schema + structured action protocol + confirmation rule
OLD_PROMPT = "var AI_SYS_ASK='أنت مساعد داخل تطبيق ملاحظات عربي اسمه «ملاحظاتي». جاوب على سؤال صاحب التطبيق بالعربية وبإيجاز، واعتمد فقط على بياناته المرفقة. لو الجواب مو موجود في البيانات قل «ما عندي شي عن هذا في ملاحظاتك». لا تخترع أرقامًا ولا مواعيد. لما تحسب مصاريف اذكر الناتج مع تفصيل قصير.';"
NEW_PROMPT = r"""var AI_SYS_ASK=[
'أنت مساعد داخل تطبيق ملاحظات عربي اسمه «ملاحظاتي». جاوب على سؤال صاحب التطبيق بالعربية وبإيجاز، واعتمد فقط على بياناته المرفقة. لو الجواب مو موجود في البيانات قل «ما عندي شي عن هذا في ملاحظاتك». لا تخترع أرقامًا ولا مواعيد. لما تحسب مصاريف اذكر الناتج مع تفصيل قصير.',
'',
'مخطط بيانات التطبيق (محفوظة محليًا):',
'- money (المصاريف والدخل): كل عنصر {id, amount: رقم موجب, type: "out"|"in", desc: الوصف, date: "YYYY-MM-DD", created}. «عليه» = مصروف = type "out"، و«له» = دخل = type "in".',
'- tasks (المهام): {id, body: نص المهمة, done: true|false, due: "YYYY-MM-DD" أو "", created}.',
'- notes (الملاحظات): {id, body: النص, tag: "عام"|"عمل"|"شخصي"|"أفكار", created, updated}.',
'- ideas (الأفكار والروابط): {id, title: العنوان, url: الرابط, created}.',
'- shop (المشتريات): {id, body, done, created}.',
'',
'إذا طلب المستخدم إضافة أو تعديل أو حذف عنصر، أنت ما تنفّذ بنفسك؛ جهّز JSON في آخر ردك داخل بلوك ```json ...``` بهذه الصيغ بالضبط:',
'- إضافة مصروف: {"action":"add_expense","amount":4000,"type":"عليه" أو "له","note":"الوصف","date":"YYYY-MM-DD"}',
'- إضافة مهمة: {"action":"add_task","body":"نص المهمة","due":"YYYY-MM-DD" أو ""}',
'- إضافة ملاحظة: {"action":"add_note","body":"النص","tag":"عام" أو "عمل" أو "شخصي" أو "أفكار"}',
'- إضافة فكرة: {"action":"add_idea","title":"العنوان","url":"الرابط"}',
'- تعديل مصروف: {"action":"update_expense","match":{"note":"جزء من الوصف","amount":4000,"type":"عليه" أو "له","date":"YYYY-MM-DD"},"new":{"amount":5000,"type":"له","note":"وصف جديد","date":"YYYY-MM-DD"}} — أو بدل match استخدم "index" (رقم الترتيب في قائمة المصاريف المرفقة من الأحدث، يبدأ من 1). حقول new كلها اختيارية.',
'- حذف مصروف: {"action":"delete_expense","match":{...}} أو {"action":"delete_expense","index":2}',
'- تعديل مهمة: {"action":"update_task","match":{"text":"جزء من نص المهمة","due":"YYYY-MM-DD"},"new":{"body":"نص جديد","due":"YYYY-MM-DD","done":true}} — أو "index" (الترتيب: المهام المفتوحة ثم المنجزة). حقول new اختيارية.',
'- حذف مهمة: {"action":"delete_task","match":{"text":"..."}} أو {"action":"delete_task","index":1}',
'- ملاحظة أو فكرة: add_note / update_note / delete_note / add_idea / update_idea / delete_idea بنفس النمط مع match أو index و new.',
'',
'قواعد إلزامية:',
'- المبالغ أرقام موجبة فقط بدون عملات ولا فواصل. «عليه» دائماً مصروف (out) و«له» دائماً دخل (in). التواريخ YYYY-MM-DD، وإذا ما ذُكر تاريخ استخدم تاريخ اليوم الموجود في رسالة المستخدم.',
'- للتعديل والحذف استخدم match إن أمكن بدل index. لو ما فيه عنصر مطابق لا تخترع عنصرًا ولا تكتب JSON، وقل إنك ما لقيته.',
'- إياك تكتب أنك أضفت أو عدّلت أو حذفت، ولا كلمة «تم» ولا «تمت الإضافة» ولا أي صيغة تقول إن العملية صارت؛ التطبيق يعرض بطاقة تأكيد والمستخدم هو اللي يضغط الزر. اكتب جواباً قصيراً يشرح وش بتسوي، ثم بلوك JSON.',
'- لو الطلب مجرد سؤال أو تلخيص أو حساب بدون تغيير بيانات، لا تكتب أي JSON.'
].join('\n');"""
if s.count(OLD_PROMPT) != 1:
    raise SystemExit('AI_SYS_ASK prompt not found once')
s = s.replace(OLD_PROMPT, NEW_PROMPT, 1)

# 3) JS: markdown cleanup + action parsing + confirmation card + apply
JS = r"""/* aiActions */
var AI_ACT_NAMES=['add_expense','update_expense','delete_expense','add_task','update_task','delete_task','add_note','update_note','delete_note','add_idea','update_idea','delete_idea'];
function aiCleanMd(s){
  s=String(s==null?'':s).replace(/\r\n?/g,'\n');
  s=s.replace(/```[a-zA-Z0-9_+\-]*[ \t]*\n?/g,'');
  s=s.replace(/```/g,'');
  s=s.replace(/`([^`\n]*)`/g,'$1').replace(/`/g,'');
  s=s.replace(/\*\*([\s\S]*?)\*\*/g,'$1').replace(/__([\s\S]*?)__/g,'$1');
  s=s.replace(/(^|[^\w*])\*([^*\n]+)\*(?=$|[^\w*])/g,'$1$2');
  s=s.replace(/^[ \t]{0,3}#{1,6}[ \t]+/gm,'');
  s=s.replace(/^[ \t]*[-*•][ \t]+/gm,'• ');
  s=s.replace(/\*\*/g,'').replace(/\*/g,'');
  s=s.replace(/[ \t]+\n/g,'\n').replace(/\n{3,}/g,'\n\n');
  return s.trim();
}
function aiTryJson(x){
  x=String(x==null?'':x).trim();
  if(!x)return null;
  try{return JSON.parse(x)}catch(e){}
  var a=x.indexOf('{'),b=x.lastIndexOf('}');
  if(a>=0&&b>a){try{return JSON.parse(x.slice(a,b+1))}catch(e){}}
  var a2=x.indexOf('['),b2=x.lastIndexOf(']');
  if(a2>=0&&b2>a2){try{return JSON.parse(x.slice(a2,b2+1))}catch(e){}}
  return null;
}
function aiIsAct(o){return o&&typeof o=='object'&&!Array.isArray(o)&&o.action&&AI_ACT_NAMES.indexOf(String(o.action))>=0}
function aiCollectActs(j,acts){
  if(!j)return false;
  var arr=Array.isArray(j)?j:(Array.isArray(j.actions)?j.actions:[j]);
  var has=false;
  arr.forEach(function(o){
    if(o&&typeof o=='object'&&o.action){
      has=true;
      if(AI_ACT_NAMES.indexOf(String(o.action))>=0)acts.push(o);
    }
  });
  return has;
}
function aiExtractActions(txt){
  var t=String(txt==null?'':txt),acts=[];
  t=t.replace(/```[ \t]*(?:json|JSON)?[ \t]*\n?([\s\S]*?)```/g,function(all,inner){
    var j=aiTryJson(inner);
    if(aiCollectActs(j,acts))return ' ';
    return all;
  });
  var out='',i=0;
  while(i<t.length){
    var p=t.indexOf('{',i);
    if(p<0){out+=t.slice(i);break}
    var d=0,ins=false,q='',esc=false,end=-1;
    for(var k=p;k<t.length;k++){
      var ch=t[k];
      if(ins){ if(esc)esc=false; else if(ch=='\\')esc=true; else if(ch==q)ins=false; continue; }
      if(ch=='"'||ch=="'"){ins=true;q=ch;continue}
      if(ch=='{')d++;
      else if(ch=='}'){d--; if(d==0){end=k;break}}
    }
    if(end<0){out+=t.slice(i);break}
    var seg=t.slice(p,end+1),j=null;
    try{j=JSON.parse(seg)}catch(e){}
    if(j&&aiIsAct(j)){
      aiCollectActs(j,acts);
      out+=t.slice(i,p)+' ';
      i=end+1;
    }else{
      out+=t.slice(i,p+1);
      i=p+1;
    }
  }
  t=out;
  return {text:t,actions:acts};
}
function aiStripDoneClaims(t){
  t=String(t==null?'':t);
  t=t.replace(/(?:تمت|تمّ|تم)\s+(?:بنجاح\s+)?(?:ال)?(?:إضافة|اضافة|حفظ|تعديل|حذف|تسجيل|تحديث)[^\n]*/g,' ');
  t=t.replace(/^[ \t]*(?:✅\s*)?(?:تم|تمّ|تمت)[ \t]*[.!✅]*[ \t]*$/gm,' ');
  return t.replace(/\n{3,}/g,'\n\n').trim();
}
function aiNormTxt(x){return nm(String(x==null?'':x)).replace(/\s+/g,' ').trim()}
function aiAmt(x){var n=parseFloat(String(x==null?'':x).replace(/[^\d.\-]/g,''));return isFinite(n)?Math.abs(Math.round(n*100)/100):NaN}
function aiTyp(x){
  var v=String(x==null?'':x).trim().toLowerCase();
  if(v=='in'||v=='income'||v=='له'||v=='دخل'||v=='وارد')return 'in';
  if(v=='out'||v=='expense'||v=='عليه'||v=='علي'||v=='مصروف'||v=='صرف')return 'out';
  return '';
}
function aiTypLabel(t){return t=='in'?'له':'عليه'}
function aiToday(){return now().slice(0,10)}
function aiValidDate(x){var v=String(x==null?'':x).trim().replace(/\//g,'-');return /^\d{4}-\d{2}-\d{2}$/.test(v)?v:''}
function aiMoneyTxt(x){return 'مصروف '+String(Math.round((Number(x.amount)||0)*100)/100)+' — '+aiTypLabel(x.type)+' — '+String(x.desc||'(بدون وصف)')}
function aiTaskTxt(x){return 'مهمة — '+String(x.body||'')+(x.due?' — الاستحقاق: '+x.due:'')+(x.done?' — منجزة':'')}
function aiNoteTxt(x){return 'ملاحظة — ['+String(x.tag||'عام')+'] '+String(x.body||'')}
function aiIdeaTxt(x){return 'فكرة — '+String(x.title||'')+(x.url?' ('+x.url+')':'')}
function aiMoneyList(){return (D.money||[]).slice().sort(function(a,b){return String(b.created||b.date||'').localeCompare(String(a.created||a.date||''))})}
function aiTaskList(){return D.tasks.filter(function(t){return !t.done}).concat(D.tasks.filter(function(t){return t.done}))}
function aiNoteList(){return D.notes.slice().sort(function(a,b){return String(b.updated||b.created||'').localeCompare(String(a.updated||a.created||''))})}
function aiMatchExpense(o){
  var list=aiMoneyList();
  if(o&&o.index!=null&&o.index!==''){var ix=parseInt(o.index,10);return (ix>=1&&ix<=list.length)?list[ix-1]:null}
  var m=(o&&o.match)||o||{};
  var note=m.note!=null?m.note:(m.desc!=null?m.desc:m.text);
  var amt=m.amount!=null&&m.amount!==''?aiAmt(m.amount):NaN;
  var typ=aiTyp(m.type),dt=aiValidDate(m.date);
  if(note==null&&isNaN(amt)&&!typ&&!dt)return null;
  var cand=list.filter(function(x){
    if(!isNaN(amt)&&Math.abs((Number(x.amount)||0)-amt)>0.005)return false;
    if(typ&&x.type!=typ)return false;
    if(note!=null&&String(note).trim()&&aiNormTxt(x.desc).indexOf(aiNormTxt(note))<0)return false;
    if(dt&&String(x.date||'').slice(0,10)!=dt)return false;
    return true;
  });
  return cand.length?cand[0]:null;
}
function aiMatchTask(o){
  var list=aiTaskList();
  if(o&&o.index!=null&&o.index!==''){var ix=parseInt(o.index,10);return (ix>=1&&ix<=list.length)?list[ix-1]:null}
  var m=(o&&o.match)||o||{};
  var txt=m.text!=null?m.text:(m.body!=null?m.body:m.note);
  var due=aiValidDate(m.due);
  if(txt==null&&!due&&m.done==null)return null;
  var cand=list.filter(function(x){
    if(txt!=null&&String(txt).trim()&&aiNormTxt(x.body).indexOf(aiNormTxt(txt))<0)return false;
    if(due&&String(x.due||'')!=due)return false;
    if(m.done!=null&&!!x.done!=!!m.done)return false;
    return true;
  });
  return cand.length?cand[0]:null;
}
function aiMatchNote(o){
  var list=aiNoteList();
  if(o&&o.index!=null&&o.index!==''){var ix=parseInt(o.index,10);return (ix>=1&&ix<=list.length)?list[ix-1]:null}
  var m=(o&&o.match)||o||{};
  var txt=m.text!=null?m.text:(m.body!=null?m.body:m.note);
  var tag=m.tag!=null?String(m.tag):'';
  if(txt==null&&!tag)return null;
  var cand=list.filter(function(x){
    if(txt!=null&&String(txt).trim()&&aiNormTxt(x.body).indexOf(aiNormTxt(txt))<0)return false;
    if(tag&&String(x.tag||'عام')!=tag)return false;
    return true;
  });
  return cand.length?cand[0]:null;
}
function aiMatchIdea(o){
  var list=D.ideas||[];
  if(o&&o.index!=null&&o.index!==''){var ix=parseInt(o.index,10);return (ix>=1&&ix<=list.length)?list[ix-1]:null}
  var m=(o&&o.match)||o||{};
  var title=m.title!=null?m.title:(m.text!=null?m.text:m.body);
  if(title==null)return null;
  var cand=list.filter(function(x){return aiNormTxt(x.title).indexOf(aiNormTxt(title))>=0});
  return cand.length?cand[0]:null;
}
function aiPlanActions(acts){
  var plan=[],errs=[];
  acts.forEach(function(o){
    var act=String(o.action||''),it,n,amt,typ,body,desc,date,due,tag,title,url,nb,nt,nd,ndue,ndone;
    if(act=='add_expense'){
      amt=aiAmt(o.amount);typ=aiTyp(o.type)||'out';
      desc=String(o.note!=null?o.note:(o.desc!=null?o.desc:'')).trim();
      date=aiValidDate(o.date)||aiToday();
      if(!(amt>0)){errs.push('مبلغ المصروف غير صحيح');return}
      it={id:uid(),amount:amt,type:typ,desc:desc,date:date,created:now()};
      plan.push({kind:'add',target:'money',label:'سيُضاف: '+aiMoneyTxt(it),doneMsg:'أُضيف المصروف',item:it});
    } else if(act=='update_expense'){
      it=aiMatchExpense(o);
      if(!it){errs.push('ما لقيت المصروف المطلوب');return}
      n=o['new']||o.newValues||{};
      var u={amount:n.amount!=null&&n.amount!==''?aiAmt(n.amount):it.amount,type:n.type!=null&&aiTyp(n.type)?aiTyp(n.type):it.type,desc:n.note!=null?String(n.note).trim():(n.desc!=null?String(n.desc).trim():it.desc),date:n.date!=null?(aiValidDate(n.date)||it.date):it.date};
      if(!(u.amount>0)){errs.push('مبلغ المصروف الجديد غير صحيح');return}
      plan.push({kind:'update',target:'money',id:it.id,label:'سيُعدّل: '+aiMoneyTxt(it)+' ← '+aiMoneyTxt(u),doneMsg:'انعدل المصروف',patch:u});
    } else if(act=='delete_expense'){
      it=aiMatchExpense(o);
      if(!it){errs.push('ما لقيت المصروف المطلوب');return}
      plan.push({kind:'delete',target:'money',id:it.id,label:'سيُنحذف: '+aiMoneyTxt(it),doneMsg:'انحذف المصروف'});
    } else if(act=='add_task'){
      body=String(o.body!=null?o.body:(o.text!=null?o.text:(o.note!=null?o.note:''))).trim();
      if(!body){errs.push('نص المهمة فاضي');return}
      due=aiValidDate(o.due);
      it={id:uid(),body:body,done:false,due:due,created:now()};
      plan.push({kind:'add',target:'tasks',label:'سيُضاف: '+aiTaskTxt(it),doneMsg:'أُضيفت المهمة',item:it});
    } else if(act=='update_task'){
      it=aiMatchTask(o);
      if(!it){errs.push('ما لقيت المهمة المطلوبة');return}
      n=o['new']||o.newValues||{};
      nb=n.body!=null?String(n.body).trim():(n.text!=null?String(n.text).trim():it.body);
      ndue=n.due!=null?(aiValidDate(n.due)||''):it.due;
      ndone=n.done!=null?!!n.done:!!it.done;
      if(!nb){errs.push('نص المهمة الجديد فاضي');return}
      var tu={body:nb,due:ndue,done:ndone};
      plan.push({kind:'update',target:'tasks',id:it.id,label:'سيُعدّل: '+aiTaskTxt(it)+' ← '+aiTaskTxt(tu),doneMsg:'انعدلت المهمة',patch:tu});
    } else if(act=='delete_task'){
      it=aiMatchTask(o);
      if(!it){errs.push('ما لقيت المهمة المطلوبة');return}
      plan.push({kind:'delete',target:'tasks',id:it.id,label:'سيُنحذف: '+aiTaskTxt(it),doneMsg:'انحذفت المهمة'});
    } else if(act=='add_note'){
      body=String(o.body!=null?o.body:(o.text!=null?o.text:'')).trim();
      if(!body){errs.push('نص الملاحظة فاضي');return}
      tag=String(o.tag||'عام').trim()||'عام';
      it={id:uid(),body:body,created:now(),updated:now(),tag:tag};
      plan.push({kind:'add',target:'notes',label:'سيُضاف: '+aiNoteTxt(it),doneMsg:'أُضيفت الملاحظة',item:it});
    } else if(act=='update_note'){
      it=aiMatchNote(o);
      if(!it){errs.push('ما لقيت الملاحظة المطلوبة');return}
      n=o['new']||o.newValues||{};
      nb=n.body!=null?String(n.body).trim():(n.text!=null?String(n.text).trim():it.body);
      nt=n.tag!=null?String(n.tag).trim():it.tag;
      if(!nb){errs.push('نص الملاحظة الجديد فاضي');return}
      var nu={body:nb,tag:nt};
      plan.push({kind:'update',target:'notes',id:it.id,label:'سيُعدّل: '+aiNoteTxt(it)+' ← '+aiNoteTxt(nu),doneMsg:'انعدلت الملاحظة',patch:nu});
    } else if(act=='delete_note'){
      it=aiMatchNote(o);
      if(!it){errs.push('ما لقيت الملاحظة المطلوبة');return}
      plan.push({kind:'delete',target:'notes',id:it.id,label:'سيُنحذف: '+aiNoteTxt(it),doneMsg:'انحذفت الملاحظة'});
    } else if(act=='add_idea'){
      title=String(o.title!=null?o.title:(o.text!=null?o.text:(o.body||''))).trim();
      url=String(o.url||'').trim();
      if(!title&&!url){errs.push('الفكرة فاضية');return}
      it={id:uid(),title:title||url,url:url,created:now()};
      plan.push({kind:'add',target:'ideas',label:'سيُضاف: '+aiIdeaTxt(it),doneMsg:'انحفظت الفكرة',item:it});
    } else if(act=='update_idea'){
      it=aiMatchIdea(o);
      if(!it){errs.push('ما لقيت الفكرة المطلوبة');return}
      n=o['new']||o.newValues||{};
      nt=n.title!=null?String(n.title).trim():it.title;
      var nurl=n.url!=null?String(n.url).trim():it.url;
      var iu={title:nt,url:nurl};
      plan.push({kind:'update',target:'ideas',id:it.id,label:'سيُعدّل: '+aiIdeaTxt(it)+' ← '+aiIdeaTxt(iu),doneMsg:'انعدلت الفكرة',patch:iu});
    } else if(act=='delete_idea'){
      it=aiMatchIdea(o);
      if(!it){errs.push('ما لقيت الفكرة المطلوبة');return}
      plan.push({kind:'delete',target:'ideas',id:it.id,label:'سيُنحذف: '+aiIdeaTxt(it),doneMsg:'انحذفت الفكرة'});
    }
  });
  return {plan:plan,errs:errs};
}
function aiFindById(arr,id){for(var i=0;i<arr.length;i++)if(String(arr[i].id)==String(id))return arr[i];return null}
function aiApplyPlans(plan){
  var n=0,errs=[];
  plan.forEach(function(p){
    var arr=p.target=='money'?(D.money=D.money||[]):(p.target=='tasks'?D.tasks:(p.target=='notes'?D.notes:(D.ideas=D.ideas||[])));
    if(p.kind=='add'){arr.push(p.item);n++;return}
    var it=aiFindById(arr,p.id);
    if(!it){errs.push('عنصر ما عاد موجود');return}
    if(p.kind=='delete'){arr.splice(arr.indexOf(it),1);n++;return}
    if(p.kind=='update'){
      Object.keys(p.patch||{}).forEach(function(k){it[k]=p.patch[k]});
      if(p.target=='notes')it.updated=now();
      n++;
    }
  });
  if(n){
    save();
    try{rn()}catch(e){}
    try{rt()}catch(e){}
    try{ri()}catch(e){}
    try{rm()}catch(e){}
    try{aiFillNotes()}catch(e){}
  }
  return {n:n,errs:errs};
}
function aiShowActions(box,acts){
  var res=aiPlanActions(acts);
  var c=el('div','card ai-act');
  if(!res.plan.length){
    c.appendChild(el('div','ai-h','ما قدرت أجهز العملية — لسّا ما تغيّر شي'));
    (res.errs.length?res.errs:['ما لقيت العنصر المطلوب']).forEach(function(e){c.appendChild(el('div','ai-act-line ai-act-bad',e))});
    var x=el('button','btn gh wide');x.style.marginTop='10px';x.textContent='إلغاء';
    x.onclick=function(){c.innerHTML='';c.appendChild(el('div','ai-wait','انتلغت العملية'))};
    c.appendChild(x);box.appendChild(c);return;
  }
  c.appendChild(el('div','ai-h','تأكيد العملية — لسّا ما انحفظ شي'));
  res.plan.forEach(function(p){c.appendChild(el('div','ai-act-line',p.label))});
  res.errs.forEach(function(e){c.appendChild(el('div','ai-act-line ai-act-bad',e))});
  var row=el('div','row');row.style.marginTop='10px';
  var kinds={};res.plan.forEach(function(p){kinds[p.kind]=1});
  var only=Object.keys(kinds);
  var okLabel=only.length==1?(only[0]=='add'?'أضف':(only[0]=='update'?'عدّل':'احذف')):'نفّذ';
  var ok=el('button','btn pri');ok.style.flex='1';ok.textContent=okLabel;
  var no=el('button','btn gh');no.style.flex='1';no.textContent='إلغاء';
  row.appendChild(ok);row.appendChild(no);c.appendChild(row);
  no.onclick=function(){c.innerHTML='';c.appendChild(el('div','ai-wait','انتلغت العملية'))};
  ok.onclick=function(){
    var r=aiApplyPlans(res.plan);
    c.innerHTML='';
    var line=el('div','ai-act-line');
    if(r.n){
      line.textContent='تم — '+(res.plan.length==1?res.plan[0].doneMsg:(r.n+(r.n==1?' عملية':' عمليات')));
      toast(res.plan.length==1?res.plan[0].doneMsg:'تمت العمليات');
    } else {
      line.textContent='ما انحفظ شي'+(r.errs.length?' — '+r.errs.join('، '):'');
    }
    c.appendChild(line);
    if(r.errs.length&&r.n)r.errs.forEach(function(e){c.appendChild(el('div','ai-act-line ai-act-bad',e))});
  };
  box.appendChild(c);
}
function aiAnswer(out,txt){
  var ex=aiExtractActions(txt);
  var body=ex.actions.length?aiStripDoneClaims(ex.text):ex.text;
  var clean=aiCleanMd(body);
  out.innerHTML='';
  if(clean){var c=el('div','card'),p=el('p');p.textContent=clean;c.appendChild(p);out.appendChild(c)}
  if(ex.actions.length){
    if(!clean){var c0=el('div','card');c0.appendChild(el('p',null,'جاهز — أكّد العملية من البطاقة تحت.'));out.appendChild(c0)}
    aiShowActions(out,ex.actions);
  } else if(!clean){
    out.appendChild(el('div','card ai-wait','ما وصل رد'));
  }
}
"""
ANCHOR2 = "function aiWait(box,msg){box.innerHTML='';var c=el('div','card ai-wait',msg);box.appendChild(c)}"
if s.count(ANCHOR2) != 1:
    raise SystemExit('aiWait anchor not found once')
s = s.replace(ANCHOR2, JS + ANCHOR2, 1)

# 4) clean markdown in every assistant text bubble
OLD_TEXT = "function aiText(box,txt){box.innerHTML='';var c=el('div','card'),p=el('p');p.textContent=txt;c.appendChild(p);box.appendChild(c)}"
NEW_TEXT = "function aiText(box,txt){box.innerHTML='';var c=el('div','card'),p=el('p');p.textContent=aiCleanMd(txt);c.appendChild(p);box.appendChild(c)}"
if s.count(OLD_TEXT) != 1:
    raise SystemExit('aiText not found once')
s = s.replace(OLD_TEXT, NEW_TEXT, 1)

# 5) ask tab uses aiAnswer so actions turn into confirmation cards
OLD_ASK = "  aiCall(AI_SYS_ASK,'سؤال المستخدم: '+q+'\\n\\nبيانات المستخدم:\\n'+aiCtx())\n    .then(function(t){aiText(out,t)})"
NEW_ASK = "  aiCall(AI_SYS_ASK,'سؤال المستخدم: '+q+'\\n\\nبيانات المستخدم:\\n'+aiCtx())\n    .then(function(t){aiAnswer(out,t)})"
if s.count(OLD_ASK) != 1:
    raise SystemExit('ask handler not found once')
s = s.replace(OLD_ASK, NEW_ASK, 1)

# 6) biometrics: label the lock button «افتح ببصمة» and support window.AndroidBio
OLD_BTN = '<button class="btn gh" id="lockBio" style="display:none">البصمة</button>'
NEW_BTN = '<button class="btn" id="lockBio" style="display:none">افتح ببصمة</button>'
if s.count(OLD_BTN) != 1:
    raise SystemExit('lockBio button not found once')
s = s.replace(OLD_BTN, NEW_BTN, 1)

OLD_BIO = "var bioOK=false;try{bioOK=!!(window.PallyLock&&window.PallyLock.bioAvailable&&window.PallyLock.bioAvailable())}catch(e){}\nif(bioOK)document.getElementById('lockBio').style.display='inline-flex';"
NEW_BIO = r"""var bioOK=false,bioApi='';
try{
  if(window.AndroidBio&&(window.AndroidBio.isAvailable||window.AndroidBio.available)){
    bioOK=!!((window.AndroidBio.isAvailable&&window.AndroidBio.isAvailable())||(window.AndroidBio.available&&window.AndroidBio.available()));
    if(bioOK)bioApi='bio';
  }
  if(!bioOK&&window.PallyLock&&window.PallyLock.bioAvailable&&window.PallyLock.bioAvailable()){bioOK=true;bioApi='lock'}
}catch(e){}
var lockBioBtn=document.getElementById('lockBio');
if(bioOK&&lockBioBtn){lockBioBtn.style.display='inline-flex';lockBioBtn.textContent='افتح ببصمة'}
function lockBioGo(){
  try{
    if(bioApi=='bio'&&window.AndroidBio){
      if(window.AndroidBio.authenticate)return window.AndroidBio.authenticate();
      if(window.AndroidBio.request)return window.AndroidBio.request();
    }
    if(window.PallyLock&&window.PallyLock.authenticate)return window.PallyLock.authenticate();
  }catch(e){}
  toast('البصمة غير متاحة');
}"""
if s.count(OLD_BIO) != 1:
    raise SystemExit('bio detection block not found once')
s = s.replace(OLD_BIO, NEW_BIO, 1)

OLD_BIO2 = "window.__bio=function(ok){if(ok)hideLock();else toast('ما تمت البصمة')};\ndocument.getElementById('lockBio').onclick=function(){try{window.PallyLock.authenticate()}catch(e){toast('البصمة غير متاحة')}};\nif(L&&L.pin){showLock();abTry()}\nfunction abTry(){try{if(bioOK&&window.PallyLock&&window.PallyLock.authenticate)setTimeout(function(){window.PallyLock.authenticate()},350)}catch(e){}}"
NEW_BIO2 = r"""window.__bio=function(ok){if(ok)hideLock();else if(lockEl&&lockEl.classList.contains('show'))toast('ما تمت البصمة — استخدم الرقم السري')};
if(lockBioBtn)lockBioBtn.onclick=lockBioGo;
if(L&&L.pin){showLock();abTry()}
function abTry(){try{if(bioOK)setTimeout(function(){if(lockEl&&lockEl.classList.contains('show'))lockBioGo()},350)}catch(e){}}"""
if s.count(OLD_BIO2) != 1:
    raise SystemExit('bio handlers block not found once')
s = s.replace(OLD_BIO2, NEW_BIO2, 1)

open(p, 'w', encoding='utf-8').write(s)
print('patched ai4 ok')
