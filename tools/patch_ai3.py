# -*- coding: utf-8 -*-
import sys

p = 'app/src/main/assets/index.html'
s = open(p, encoding='utf-8').read()
if 'aiModels' in s:
    print('already patched')
    sys.exit(0)
if 'aiGroq' not in s:
    raise SystemExit('patch_ai2.py must run before patch_ai3.py')

# 1) CSS for the model-detection status line
OLD_CSS = '  .ai-priv{font-size:11.5px; color:var(--muted); margin:8px 4px 2px; font-weight:600; line-height:1.6}'
NEW_CSS = ('  .ai-st{font-size:12px; color:var(--muted); margin:6px 2px 0; font-weight:700; line-height:1.6}\n'
           '  .ai-st.bad{color:var(--danger)}\n'
           + OLD_CSS)
if OLD_CSS not in s:
    raise SystemExit('ai-priv css not found')
s = s.replace(OLD_CSS, NEW_CSS, 1)

# 2) status line under each provider's model select
OLD_GEM = '''      <label class="hint" for="aiModel">موديل Gemini</label>
      <select id="aiModel" aria-label="موديل Gemini">
        <option value="gemini-2.5-flash-lite">أسرع وأوفر توكن</option>
        <option value="gemini-2.5-flash">أدق</option>
      </select>
    </div>'''
NEW_GEM = '''      <label class="hint" for="aiModel">موديل Gemini</label>
      <select id="aiModel" aria-label="موديل Gemini">
        <option value="gemini-2.5-flash-lite">Flash Lite (أسرع وأوفر)</option>
        <option value="gemini-2.5-flash">Flash (أدق)</option>
      </select>
      <p class="ai-st" id="aiStGem" role="status" aria-live="polite"></p>
    </div>'''
if OLD_GEM not in s:
    raise SystemExit('gemini model block not found')
s = s.replace(OLD_GEM, NEW_GEM, 1)

OLD_GROQ = '''      <label class="hint" for="aiGroqModel">موديل Groq</label>
      <select id="aiGroqModel" aria-label="موديل Groq">
        <option value="openai/gpt-oss-120b">GPT-OSS 120B — أدق</option>
        <option value="openai/gpt-oss-20b">GPT-OSS 20B — أسرع وأوفر</option>
      </select>
    </div>'''
NEW_GROQ = '''      <label class="hint" for="aiGroqModel">موديل Groq</label>
      <select id="aiGroqModel" aria-label="موديل Groq">
        <option value="openai/gpt-oss-120b">GPT-OSS 120B (أدق)</option>
        <option value="openai/gpt-oss-20b">GPT-OSS 20B (أسرع وأوفر)</option>
      </select>
      <p class="ai-st" id="aiStGroq" role="status" aria-live="polite"></p>
    </div>'''
if OLD_GROQ not in s:
    raise SystemExit('groq model block not found')
s = s.replace(OLD_GROQ, NEW_GROQ, 1)

# 3) model detection JS (lists models, filters, picks, stores)
MODELS = r'''/* aiModels */
var aiDetSeq={};
function aiModelLabel(prov,id){
  var s=String(id||'');
  if(prov=='groq'){
    if(/gpt-oss-120b/i.test(s))return 'GPT-OSS 120B (أدق)';
    if(/gpt-oss-20b/i.test(s))return 'GPT-OSS 20B (أسرع وأوفر)';
    if(/llama-3\.3-70b/i.test(s))return 'Llama 3.3 70B';
    if(/llama-3\.1-8b/i.test(s))return 'Llama 3.1 8B (أسرع)';
    return s;
  }
  var pv=/preview|exp/i.test(s)?' (تجريبي)':'';
  if(/flash-lite/i.test(s))return 'Flash Lite (أسرع وأوفر)'+pv;
  if(/flash/i.test(s))return 'Flash (أدق)'+pv;
  if(/pro/i.test(s))return 'Pro (أقوى)'+pv;
  return s.replace(/^models\//,'')+pv;
}
function aiGemVer(n){var m=String(n||'').match(/gemini-(\d+(?:\.\d+)?)/);return m?parseFloat(m[1]):0}
function aiGemCands(j){
  var arr=(j&&j.models)||[],out=[];
  arr.forEach(function(m){
    var n=String((m&&m.name)||'').replace(/^models\//,'');
    if(!n)return;
    var ms=(m&&m.supportedGenerationMethods)||[];
    if(ms.indexOf('generateContent')<0)return;
    if(/tts|embedding|embed|thinking-image/i.test(n))return;
    if(out.indexOf(n)<0)out.push(n);
  });
  return out;
}
function aiGroqCands(j){
  var arr=(j&&j.data)||[],out=[];
  arr.forEach(function(m){
    var n=String((m&&m.id)||'');
    if(!n)return;
    if(/whisper|tts|guard|embed/i.test(n))return;
    if(out.indexOf(n)<0)out.push(n);
  });
  return out;
}
function aiNewest(c){
  c=c.slice();
  c.sort(function(a,b){
    var d=aiGemVer(b)-aiGemVer(a);
    if(d)return d;
    var la=/lite/i.test(a)?1:0,lb=/lite/i.test(b)?1:0;
    if(la!=lb)return la-lb;
    return String(a).localeCompare(String(b));
  });
  return c[0]||'';
}
function aiPickGemini(list){
  var tiers=[
    function(n){return /flash/i.test(n)&&!/lite/i.test(n)&&!/preview|exp/i.test(n)},
    function(n){return /flash/i.test(n)&&!/preview|exp/i.test(n)},
    function(n){return /flash/i.test(n)&&!/lite/i.test(n)},
    function(n){return /flash/i.test(n)}
  ];
  for(var i=0;i<tiers.length;i++){var c=list.filter(tiers[i]);if(c.length)return aiNewest(c)}
  return list[0]||'';
}
function aiPickGroq(list){
  var pick=function(rx){var c=list.filter(function(n){return rx.test(n)});return c.length?c[0]:''};
  return pick(/gpt-oss-120b/i)||pick(/llama-3\.3-70b/i)||pick(/llama-3\.1-8b/i)||pick(/llama/i)||list[0]||'';
}
function aiListModels(prov,k){
  var url=prov=='groq'?'https://api.groq.com/openai/v1/models':'https://generativelanguage.googleapis.com/v1beta/models?pageSize=200';
  var hdr=prov=='groq'?{'Authorization':'Bearer '+k}:{'x-goog-api-key':k};
  return fetch(url,{method:'GET',headers:hdr}).then(function(r){
    if(r.ok)return r.json();
    return r.text().then(function(t){
      var m='';try{m=String(((JSON.parse(t).error||{}).message)||'')}catch(e){}
      if(r.status==401||r.status==403)throw {code:'key'};
      if(r.status==400)throw {code:(/key|مفتاح|api key|invalid/i.test(m)?'key':'other')};
      if(r.status==429||r.status==503||r.status>=500)throw {code:'busy'};
      throw {code:'other'};
    });
  }).then(function(j){
    var list=prov=='groq'?aiGroqCands(j):aiGemCands(j);
    if(!list.length)throw {code:'empty'};
    return list;
  }).catch(function(e){
    if(e&&e.code)throw e;
    throw {code:(e&&e.name=='TypeError'?'net':'other')};
  });
}
function aiFillModelSel(prov,list,pref){
  var sel=prov=='groq'?aiGroqModelEl:aiModelEl;
  var cur=String(pref||sel.value||'');
  sel.innerHTML='';
  list.forEach(function(id){
    var o=document.createElement('option');
    o.value=id;
    o.textContent=aiModelLabel(prov,id);
    sel.appendChild(o);
  });
  var keep=list.indexOf(cur)>=0;
  var chosen=keep?cur:(prov=='groq'?aiPickGroq(list):aiPickGemini(list));
  sel.value=chosen;
  return {id:chosen,switched:!keep};
}
function aiDetect(prov,k){
  var st=document.getElementById(prov=='groq'?'aiStGroq':'aiStGem');
  if(!st||!k)return Promise.resolve();
  aiDetSeq[prov]=(aiDetSeq[prov]||0)+1;
  var token=aiDetSeq[prov];
  st.className='ai-st';
  st.textContent='يتعرّف على النماذج…';
  var savedK=aiKeyFor(prov);
  return aiListModels(prov,k).then(function(list){
    if(aiDetSeq[prov]!=token)return;
    var pref=prov=='groq'?aiGroqModel():aiModel();
    var r=aiFillModelSel(prov,list,pref);
    if(savedK&&savedK==k){
      try{localStorage.setItem(prov=='groq'?'mula7azati.groqmodel':'mula7azati.aimodel',r.id)}catch(e){}
    }
    st.className='ai-st';
    st.textContent='وجدت '+list.length+' نموذج'+(r.switched?'، والموديل المحفوظ ما عاد متاح فاخترنا لك '+aiModelLabel(prov,r.id):'');
  }).catch(function(e){
    if(aiDetSeq[prov]!=token)return;
    st.className='ai-st bad';
    var c=e&&e.code;
    st.textContent=c=='key'?'مفتاح غير صحيح':c=='net'?'لا يوجد اتصال':c=='busy'?'الخدمة مشغولة':c=='empty'?'ما لقينا نماذج متاحة لهذا المفتاح':'صار خطأ، جرّب مرة ثانية';
  });
}
'''
anchor = 'function aiCtx(){'
if s.count(anchor) != 1:
    raise SystemExit('aiCtx anchor not found once')
s = s.replace(anchor, MODELS + anchor, 1)

# 4) run detection when the settings dialog opens with a saved key
OLD_OPEN = "  aiGroqModelEl.value=aiGroqModel();\n  document.getElementById('dlgAI').classList.add('show');"
NEW_OPEN = ("  aiGroqModelEl.value=aiGroqModel();\n"
            "  document.getElementById('dlgAI').classList.add('show');\n"
            "  if(aiKeyFor(aiProv))aiDetect(aiProv,aiKeyFor(aiProv));")
if OLD_OPEN not in s:
    raise SystemExit('aiOpenSet block not found')
s = s.replace(OLD_OPEN, NEW_OPEN, 1)

# 5) save: keep the dialog open, save, then detect models with the saved key
OLD_SAVE = ("  localStorage.setItem('mula7azati.aimodel',aiModelEl.value);\n"
            "  localStorage.setItem('mula7azati.groqmodel',aiGroqModelEl.value);\n"
            "  localStorage.setItem('mula7azati.aiprovider',aiProv);\n"
            "  document.getElementById('dlgAI').classList.remove('show');\n"
            "  toast('انحفظ المفتاح على جهازك فقط');\n};")
NEW_SAVE = ("  if(aiModelEl.value)localStorage.setItem('mula7azati.aimodel',aiModelEl.value);\n"
            "  if(aiGroqModelEl.value)localStorage.setItem('mula7azati.groqmodel',aiGroqModelEl.value);\n"
            "  localStorage.setItem('mula7azati.aiprovider',aiProv);\n"
            "  toast('انحفظ المفتاح على جهازك فقط');\n"
            "  aiDetect(aiProv,aiKeyFor(aiProv));\n};")
if OLD_SAVE not in s:
    raise SystemExit('aiKeySave handler not found')
s = s.replace(OLD_SAVE, NEW_SAVE, 1)

# 6) detect on key field commit (blur)
OLD_INIT = "aiProvUI(aiProvider());\n[].forEach.call(document.querySelectorAll('#aiChips button')"
NEW_INIT = ("aiKeyEl.onchange=function(){var v=aiKeyEl.value.trim();if(v)aiDetect('gemini',v)};\n"
            "aiGroqKeyEl.onchange=function(){var v=aiGroqKeyEl.value.trim();if(v)aiDetect('groq',v)};\n"
            "aiProvUI(aiProvider());\n[].forEach.call(document.querySelectorAll('#aiChips button')")
if OLD_INIT not in s:
    raise SystemExit('aiProvUI init anchor not found')
s = s.replace(OLD_INIT, NEW_INIT, 1)

open(p, 'w', encoding='utf-8').write(s)
print('patched ai3 ok')
