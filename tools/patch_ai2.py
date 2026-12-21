# -*- coding: utf-8 -*-
import sys

p = 'app/src/main/assets/index.html'
s = open(p, encoding='utf-8').read()
if 'aiGroq' in s:
    print('already patched')
    sys.exit(0)
if 'aiAssist' not in s:
    raise SystemExit('patch_ai.py must run before patch_ai2.py')

# 1) privacy line in the section: mention both providers
OLD_PRIV = '<p class="ai-priv">مفتاحك محفوظ على جهازك فقط، والطلبات تروح من جوالك مباشرة إلى Google.</p>'
NEW_PRIV = '<p class="ai-priv">مفتاحك محفوظ على جهازك فقط، والطلبات تروح من جوالك مباشرة إلى Gemini أو Groq.</p>'
if OLD_PRIV not in s:
    raise SystemExit('privacy line not found')
s = s.replace(OLD_PRIV, NEW_PRIV, 1)

# 2) settings dialog: provider switch + key and model per provider
DIALOG = '''<div class="dlg" id="dlgAI" role="dialog" aria-modal="true" aria-label="إعداد مساعد الذكاء">
  <div class="dlg-box">
    <p style="font-weight:700;margin-bottom:6px">مساعد الذكاء</p>
    <div class="tabs" id="aiProvTabs" role="group" aria-label="اختر المزوّد">
      <button type="button" data-prov="gemini" aria-pressed="true">Gemini</button>
      <button type="button" data-prov="groq" aria-pressed="false">Groq</button>
    </div>
    <div class="aip on" id="aiProvGem">
      <p style="font-weight:700;margin-bottom:6px">مفتاح Gemini</p>
      <input id="aiKey" type="password" placeholder="الصق مفتاح Gemini" aria-label="مفتاح Gemini" autocomplete="off" style="direction:ltr; text-align:left">
      <label class="hint" for="aiModel">موديل Gemini</label>
      <select id="aiModel" aria-label="موديل Gemini">
        <option value="gemini-2.5-flash-lite">أسرع وأوفر توكن</option>
        <option value="gemini-2.5-flash">أدق</option>
      </select>
    </div>
    <div class="aip" id="aiProvGroq">
      <p style="font-weight:700;margin-bottom:6px">مفتاح Groq</p>
      <input id="aiGroqKey" type="password" placeholder="الصق مفتاح Groq" aria-label="مفتاح Groq" autocomplete="off" style="direction:ltr; text-align:left">
      <label class="hint" for="aiGroqModel">موديل Groq</label>
      <select id="aiGroqModel" aria-label="موديل Groq">
        <option value="openai/gpt-oss-120b">GPT-OSS 120B — أدق</option>
        <option value="openai/gpt-oss-20b">GPT-OSS 20B — أسرع وأوفر</option>
      </select>
    </div>
    <p class="ai-priv" style="margin:8px 2px 0">مفتاحك محفوظ على جهازك فقط</p>
    <div class="row" style="margin-top:12px"><button class="btn pri" id="aiKeySave" style="flex:1">حفظ</button><button class="btn gh" id="aiKeyDel" style="flex:1">إزالة</button></div>
    <button class="btn gh wide" id="aiKeyClose">إغلاق</button>
  </div>
</div>
'''
d0 = s.find('<div class="dlg" id="dlgAI"')
if d0 < 0:
    raise SystemExit('dlgAI not found')
dend = 'id="aiKeyClose">إغلاق</button>\n  </div>\n</div>\n'
d1 = s.find(dend, d0)
if d1 < 0:
    raise SystemExit('dlgAI end not found')
d1 += len(dend)
s = s[:d0] + DIALOG + s[d1:]

# 3) core AI JS: provider choice and calls (Gemini + Groq)
CORE = r'''/* aiGroq */
function aiKey(){try{return (localStorage.getItem('mula7azati.aikey')||'').trim()}catch(e){return ''}}
function aiModel(){try{return localStorage.getItem('mula7azati.aimodel')||'gemini-2.5-flash-lite'}catch(e){return 'gemini-2.5-flash-lite'}}
function aiGroqKey(){try{return (localStorage.getItem('mula7azati.groqkey')||'').trim()}catch(e){return ''}}
function aiGroqModel(){try{return localStorage.getItem('mula7azati.groqmodel')||'openai/gpt-oss-120b'}catch(e){return 'openai/gpt-oss-120b'}}
function aiProvider(){
  var p='';
  try{p=localStorage.getItem('mula7azati.aiprovider')||''}catch(e){}
  if(p=='gemini'||p=='groq')return p;
  var g=aiKey(),q=aiGroqKey();
  if(q&&!g)return 'groq';
  return 'gemini';
}
function aiKeyFor(p){return p=='groq'?aiGroqKey():aiKey()}
function aiCallGemini(k,sys,text){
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
function aiCallGroq(k,sys,text){
  var msgs=[];
  if(sys)msgs.push({role:'system',content:sys});
  msgs.push({role:'user',content:text});
  return fetch('https://api.groq.com/openai/v1/chat/completions',{
    method:'POST',
    headers:{'Content-Type':'application/json','Authorization':'Bearer '+k},
    body:JSON.stringify({model:aiGroqModel(),messages:msgs,temperature:0.3,max_tokens:1200,reasoning_effort:'low'})
  }).then(function(r){
    if(r.ok)return r.json();
    return r.text().then(function(t){
      var m='';try{m=String(((JSON.parse(t).error||{}).message)||'')}catch(e){}
      if(r.status==401||r.status==403)throw {code:'key'};
      if(r.status==400)throw {code:(/key|مفتاح|api key|invalid/i.test(m)?'key':'other')};
      if(r.status==429||r.status==503||r.status>=500)throw {code:'busy'};
      throw {code:'other'};
    });
  }).then(function(j){
    var t='';
    try{t=String(((((j||{}).choices||[])[0]||{}).message||{}).content||'')}catch(e){}
    if(!t)throw {code:'other'};
    return t.trim();
  }).catch(function(e){
    if(e&&e.code)throw e;
    throw {code:(e&&e.name=='TypeError'?'net':'other')};
  });
}
function aiCall(sys,text){
  var p=aiProvider(),k=aiKeyFor(p);
  if(!k)return Promise.reject({code:'nokey',prov:p});
  return p=='groq'?aiCallGroq(k,sys,text):aiCallGemini(k,sys,text);
}
function aiErr(e){
  var c=e&&e.code,p=e&&e.prov;
  if(c=='nokey')return p=='groq'?'أضف مفتاح Groq من الإعدادات':'أضف مفتاح Gemini من الإعدادات';
  if(c=='key')return 'المفتاح غير صحيح';
  if(c=='net')return 'لا يوجد اتصال';
  if(c=='busy')return 'الخدمة مشغولة، جرّب بعد شوي';
  if(c=='blocked')return 'ما قدرنا نكمّل هذا الطلب، جرّب صيغة ثانية';
  return 'صار خطأ، جرّب مرة ثانية';
}
function aiNeedKey(){
  var p=aiProvider();
  if(aiKeyFor(p))return false;
  aiOpenSet(p);
  toast(p=='groq'?'أضف مفتاح Groq من الإعدادات':'أضف مفتاح Gemini من الإعدادات');
  return true;
}
'''
c0 = s.find('function aiKey(){')
c1 = s.find('function aiCtx(){')
if c0 < 0 or c1 < 0 or c1 < c0:
    raise SystemExit('ai core block not found')
s = s[:c0] + CORE + s[c1:]

# 4) settings dialog wiring
HANDLERS = r'''/* aiGroq */
var aiKeyEl=document.getElementById('aiKey'),aiModelEl=document.getElementById('aiModel');
var aiGroqKeyEl=document.getElementById('aiGroqKey'),aiGroqModelEl=document.getElementById('aiGroqModel');
var aiProv='gemini';
function aiProvUI(p){
  aiProv=(p=='groq')?'groq':'gemini';
  [].forEach.call(document.querySelectorAll('#aiProvTabs button'),function(b){b.setAttribute('aria-pressed',b.dataset.prov==aiProv?'true':'false')});
  var g=document.getElementById('aiProvGem'),q=document.getElementById('aiProvGroq');
  if(g)g.classList.toggle('on',aiProv=='gemini');
  if(q)q.classList.toggle('on',aiProv=='groq');
}
[].forEach.call(document.querySelectorAll('#aiProvTabs button'),function(b){
  b.onclick=function(){aiProvUI(b.dataset.prov)};
});
function aiOpenSet(p){
  aiProvUI(p||aiProvider());
  aiKeyEl.value=aiKey();
  aiModelEl.value=aiModel();
  aiGroqKeyEl.value=aiGroqKey();
  aiGroqModelEl.value=aiGroqModel();
  document.getElementById('dlgAI').classList.add('show');
  setTimeout(function(){try{(aiProv=='groq'?aiGroqKeyEl:aiKeyEl).focus()}catch(e){}},150);
}
document.getElementById('aiSet').onclick=function(){closeSheet();aiOpenSet()};
document.getElementById('aiKeyClose').onclick=function(){document.getElementById('dlgAI').classList.remove('show')};
document.getElementById('aiKeySave').onclick=function(){
  var g=aiKeyEl.value.trim(),q=aiGroqKeyEl.value.trim();
  if(!(aiProv=='groq'?q:g)){toast(aiProv=='groq'?'الصق مفتاح Groq أول':'الصق مفتاح Gemini أول');return}
  if(g)localStorage.setItem('mula7azati.aikey',g);else localStorage.removeItem('mula7azati.aikey');
  if(q)localStorage.setItem('mula7azati.groqkey',q);else localStorage.removeItem('mula7azati.groqkey');
  localStorage.setItem('mula7azati.aimodel',aiModelEl.value);
  localStorage.setItem('mula7azati.groqmodel',aiGroqModelEl.value);
  localStorage.setItem('mula7azati.aiprovider',aiProv);
  document.getElementById('dlgAI').classList.remove('show');
  toast('انحفظ المفتاح على جهازك فقط');
};
document.getElementById('aiKeyDel').onclick=function(){
  if(aiProv=='groq'){localStorage.removeItem('mula7azati.groqkey');aiGroqKeyEl.value=''}
  else{localStorage.removeItem('mula7azati.aikey');aiKeyEl.value=''}
  document.getElementById('dlgAI').classList.remove('show');
  toast(aiProv=='groq'?'انحذف مفتاح Groq من جهازك':'انحذف مفتاح Gemini من جهازك');
};
aiModelEl.onchange=function(){if(aiKey())localStorage.setItem('mula7azati.aimodel',aiModelEl.value)};
aiGroqModelEl.onchange=function(){if(aiGroqKey())localStorage.setItem('mula7azati.groqmodel',aiGroqModelEl.value)};
aiProvUI(aiProvider());
'''
h0 = s.find("var aiKeyEl=document.getElementById('aiKey')")
hend = "aiModelEl.onchange=function(){if(aiKey())localStorage.setItem('mula7azati.aimodel',aiModelEl.value)};"
if h0 < 0:
    raise SystemExit('handlers start not found')
h1 = s.find(hend, h0)
if h1 < 0:
    raise SystemExit('handlers end not found')
h1 += len(hend)
s = s[:h0] + HANDLERS.rstrip('\n') + s[h1:]

open(p, 'w', encoding='utf-8').write(s)
print('patched ai2 ok')
