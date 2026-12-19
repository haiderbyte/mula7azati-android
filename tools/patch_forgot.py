# -*- coding: utf-8 -*-
import sys
p = 'app/src/main/assets/index.html'
s = open(p, encoding='utf-8').read()
if 'lockForgot' in s:
    print('already patched')
    sys.exit(0)

reps = []

reps.append((
    '    <button class="btn gh" id="lockBio" style="display:none">البصمة</button>\n  </div>',
    '    <button class="btn gh" id="lockBio" style="display:none">البصمة</button>\n  </div>\n  <button class="btn gh sm" id="lockForgot">نسيت الرقم؟</button>'
))

reps.append((
    '    <input id="newPin" type="password" inputmode="numeric" maxlength="8" placeholder="الرقم السري" style="text-align:center;letter-spacing:4px" aria-label="الرقم السري الجديد" autocomplete="off">',
    '    <input id="newPin" type="password" inputmode="numeric" maxlength="8" placeholder="الرقم السري" style="text-align:center;letter-spacing:4px" aria-label="الرقم السري الجديد" autocomplete="off">\n'
    '    <p style="margin:14px 0 8px;font-size:14px;font-weight:700">سؤال الاستعادة</p>\n'
    '    <select id="pinQ" aria-label="سؤال الاستعادة">\n'
    '      <option value="ما اسم أول مدرسة لك؟">ما اسم أول مدرسة لك؟</option>\n'
    '      <option value="ما اسم أول حي سكنت فيه؟">ما اسم أول حي سكنت فيه؟</option>\n'
    '      <option value="ما هي أكلتك المفضلة؟">ما هي أكلتك المفضلة؟</option>\n'
    '      <option value="ما اسم أول صديق لك؟">ما اسم أول صديق لك؟</option>\n'
    '      <option value="ما اسم مدينتك المفضلة؟">ما اسم مدينتك المفضلة؟</option>\n'
    '    </select>\n'
    '    <input id="pinA" placeholder="الجواب" style="margin-top:8px" aria-label="جواب سؤال الاستعادة" autocomplete="off">'
))

reps.append((
    '<div class="toast" id="tst"',
    '<div class="dlg" id="dlgForgot" role="dialog" aria-modal="true" aria-label="استعادة القفل">\n'
    '  <div class="dlg-box">\n'
    '    <p id="fq" style="font-weight:700"></p>\n'
    '    <input id="fa" placeholder="اكتب الجواب" aria-label="جواب سؤال الاستعادة" autocomplete="off">\n'
    '    <p class="msg" id="fErr" style="color:var(--danger);display:none;font-size:13px;margin:8px 0 0">الجواب غلط</p>\n'
    '    <div class="row" style="margin-top:12px"><button class="btn pri" id="fOk" style="flex:1">تحقق</button><button class="btn gh" id="fNo" style="flex:1">إلغاء</button></div>\n'
    '  </div>\n'
    '</div>\n'
    '<div class="toast" id="tst"'
))

reps.append((
    "  L={pin:v};localStorage.setItem('mula7azati.lock',JSON.stringify(L));",
    "  var q=document.getElementById('pinQ').value,a=document.getElementById('pinA').value.trim();\n"
    "  if(!a){toast('اكتب جواب سؤال الاستعادة');return}\n"
    "  L={pin:v,q:q,a:a};localStorage.setItem('mula7azati.lock',JSON.stringify(L));"
))

reps.append((
    'if(L&&L.pin)showLock();',
    'if(L&&L.pin){showLock();abTry()}\n'
    'function abTry(){try{if(bioOK&&window.PallyLock&&window.PallyLock.authenticate)setTimeout(function(){window.PallyLock.authenticate()},350)}catch(e){}}\n'
    "var fgt=document.getElementById('dlgForgot');\n"
    "document.getElementById('lockForgot').onclick=function(){\n"
    "  if(!L||!L.q){toast('ما فيه سؤال استعادة لهذا القفل');return}\n"
    "  document.getElementById('fq').textContent=L.q;\n"
    "  document.getElementById('fa').value='';\n"
    "  document.getElementById('fErr').style.display='none';\n"
    "  fgt.classList.add('show');\n"
    "  setTimeout(function(){try{document.getElementById('fa').focus()}catch(e){}},150);\n"
    "};\n"
    "document.getElementById('fNo').onclick=function(){fgt.classList.remove('show')};\n"
    "document.getElementById('fOk').onclick=function(){\n"
    "  if(L&&nm(document.getElementById('fa').value.trim())===nm(L.a)){fgt.classList.remove('show');hideLock();toast('تم الفتح — غيّر رقمك من الإعدادات')}\n"
    "  else{document.getElementById('fErr').style.display='block'}\n"
    "};\n"
    "document.getElementById('fa').addEventListener('keydown',function(e){if(e.key=='Enter')document.getElementById('fOk').click()});"
))

for a, b in reps:
    if a not in s:
        raise SystemExit('marker not found: ' + a[:60])
    s = s.replace(a, b, 1)

open(p, 'w', encoding='utf-8').write(s)
print('patched ok')
