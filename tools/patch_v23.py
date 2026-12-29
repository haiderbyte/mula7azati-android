# -*- coding: utf-8 -*-
import re, sys

p = 'app/src/main/assets/index.html'
s = open(p, encoding='utf-8').read()
if 'v23Nav' in s:
    print('already patched')
    sys.exit(0)
if 'v22Icons' not in s:
    raise SystemExit('patch_v22.py must run before patch_v23.py')


def rep(old, new, n=1):
    global s
    if s.count(old) != n:
        raise SystemExit('marker count %d (expected %d): %r' % (s.count(old), n, old[:90]))
    s = s.replace(old, new, n)


# 1) CSS: roomier bottom nav, sliding active pill, filled icon crossfade, softer action buttons
CSS = r'''  /* v23Nav */
  nav{
    inset-inline:10px; padding:7px; gap:2px; border-radius:30px;
    box-shadow:0 10px 30px rgba(20,22,30,.16);
  }
  nav .nav-pill{
    position:absolute; top:7px; bottom:7px; left:0; width:0;
    border-radius:999px; background:var(--btn-bg);
    opacity:0; pointer-events:none; z-index:0; will-change:transform,width;
    transition:transform .34s cubic-bezier(.22,1.2,.36,1), width .34s cubic-bezier(.22,1.2,.36,1), opacity .2s ease;
  }
  nav button{
    position:relative; z-index:1; min-height:58px; min-width:0; gap:3px;
    padding:6px 2px 5px; background:transparent; border-radius:999px;
    font-size:9.5px; line-height:1.15; font-weight:600; letter-spacing:0;
    transition:color var(--t-fast);
  }
  nav button:active{background:transparent}
  nav button[aria-current="page"]{background:transparent; color:var(--btn-fg); font-weight:700}
  nav .nv-lb{
    display:block; max-width:100%; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;
  }
  nav .nv-ic{position:relative; width:22px; height:22px; flex:0 0 auto}
  nav .nv-ic svg{
    position:absolute; top:0; left:0; width:22px; height:22px; margin:0;
    transition:opacity .18s ease, transform .3s cubic-bezier(.3,1.5,.5,1);
  }
  nav .nv-ic svg.o{opacity:1; transform:scale(1)}
  nav .nv-ic svg.f{opacity:0; transform:scale(.72); fill:currentColor; stroke-width:1.5}
  nav .nv-ic svg.f .cut{fill:none; stroke:var(--btn-bg); stroke-width:2; stroke-linecap:round}
  nav .nv-ic svg.f .cutf{fill:var(--btn-bg); stroke:none}
  nav button[aria-current="page"] .nv-ic svg.o{opacity:0; transform:scale(.72)}
  nav button[aria-current="page"] .nv-ic svg.f{opacity:1; transform:scale(1)}
  nav button:not([aria-current="page"]):active .nv-ic svg.o{transform:scale(.9)}
  nav button.nav-bump .nv-ic{animation:navBump .42s cubic-bezier(.3,1.5,.5,1)}
  @keyframes navBump{0%{transform:scale(.82)} 55%{transform:scale(1.16)} 100%{transform:scale(1)}}
  .ico{border-radius:15px; width:46px; height:46px; border:1px solid var(--line); box-shadow:0 2px 8px rgba(20,22,30,.06)}
  .ico:active{transform:scale(.92)}
  .srow .ico{width:44px; height:44px; border-radius:14px; box-shadow:none; border:0}
  .lock .ico{border-radius:50%; border:0; box-shadow:none}
  .tools{gap:6px; margin-top:12px; margin-inline:0}
  .tools .btn.sm{min-height:42px; padding:0 12px; gap:6px; border-radius:14px; font-size:12.5px}
  .tools .btn.sm svg{width:18px; height:18px}
  @media (prefers-reduced-motion: reduce){
    nav .nav-pill, nav .nv-ic svg, nav button.nav-bump .nv-ic{transition:none !important; animation:none !important}
  }
'''
rep('</style>', CSS + '</style>')

# 2) rebuild the bottom nav: outline + solid icon twins, small label under the icon, sliding pill
TABS = [
    ('n', 'ملاحظات',
     '<path d="M13.4 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-7.4"/><path d="M2 6h4"/><path d="M2 10h4"/><path d="M2 14h4"/><path d="M2 18h4"/><path d="M21.378 5.626a1 1 0 1 0-3.004-3.004l-5.01 5.012a2 2 0 0 0-.506.854l-.837 2.87a.5.5 0 0 0 .62.62l2.87-.837a2 2 0 0 0 .854-.506z"/>',
     '<path d="M6 2h12a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2z"/><path class="cut" d="M8.5 7.5h7"/><path class="cut" d="M8.5 11.5h7"/><path class="cut" d="M8.5 15.5h4"/>'),
    ('t', 'مهام',
     '<path d="M13 5h8"/><path d="M13 12h8"/><path d="M13 19h8"/><path d="m3 17 2 2 4-4"/><path d="M4 4h4a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1z"/>',
     '<path d="M6 2h4a2 2 0 0 1 2 2v4a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2z"/><path class="cut" d="m5.6 5.2 1.5 1.5 2.5-2.7"/><path d="M13 4.5h7"/><path d="M13 11.5h7"/><path d="M13 18.5h4"/><path d="m3.2 17.4 2 2 4-4.2"/>'),
    ('s', 'مشتريات',
     '<path d="m2.05 2.05 1.099-.028a1 1 0 0 1 1.008.815l2.69 14.347A1 1 0 0 0 7.83 18H18"/><path d="M4.563 5h16.435a1 1 0 0 1 .981 1.204l-1.026 6.226A2 2 0 0 1 18.962 14H6.25"/><path d="M16 20a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"/><path d="M6 20a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"/>',
     '<path d="M3 3h2a1 1 0 0 1 .98.8L7 6.8h13.5a1 1 0 0 1 .97 1.24l-1.45 5.7a2 2 0 0 1-1.94 1.5H8.4a2 2 0 0 1-1.95-1.55L4.4 4.9A.6.6 0 0 0 3.8 4.4H3z"/><path d="M8 20a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"/><path d="M16 20a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"/>'),
    ('i', 'أفكار',
     '<path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/>',
     '<path d="M12 2a7 7 0 0 0-4.2 12.6c.5.4.8 1 .9 1.6l.1.8h6.4l.1-.8c.1-.6.4-1.2.9-1.6A7 7 0 0 0 12 2z"/><path d="M9.6 19h4.8"/><path d="M10.6 21.8h2.8"/>'),
    ('c', 'حسابة',
     '<path d="M6 2h12a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2z"/><path d="M8 6h8"/><path d="M16 14v4"/><path d="M16 10h.01"/><path d="M12 10h.01"/><path d="M8 10h.01"/><path d="M12 14h.01"/><path d="M8 14h.01"/><path d="M12 18h.01"/><path d="M8 18h.01"/>',
     '<path d="M6 2h12a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2z"/><path class="cutf" d="M7.5 5.5h9v3h-9z"/><path class="cut" d="M8.5 12.5h.01"/><path class="cut" d="M12 12.5h.01"/><path class="cut" d="M15.5 12.5h.01"/><path class="cut" d="M8.5 16.5h.01"/><path class="cut" d="M12 16.5h.01"/><path class="cut" d="M15.5 16.5h.01"/>'),
    ('m', 'مصاريف',
     '<path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/>',
     '<path d="M4 6h14a2 2 0 0 1 2 2v1.2h-2.4a2.8 2.8 0 0 0 0 5.6H20V16a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2z"/>'),
    ('a', 'مساعد',
     '<path d="M11.017 2.814a1 1 0 0 1 1.966 0l1.051 5.558a2 2 0 0 0 1.594 1.594l5.558 1.051a1 1 0 0 1 0 1.966l-5.558 1.051a2 2 0 0 0-1.594 1.594l-1.051 5.558a1 1 0 0 1-1.966 0l-1.051-5.558a2 2 0 0 0-1.594-1.594l-5.558-1.051a1 1 0 0 1 0-1.966l5.558-1.051a2 2 0 0 0 1.594-1.594z"/><path d="M20 2v4"/><path d="M22 4h-4"/><path d="M2 20a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"/>',
     '<path d="M11.017 2.814a1 1 0 0 1 1.966 0l1.051 5.558a2 2 0 0 0 1.594 1.594l5.558 1.051a1 1 0 0 1 0 1.966l-5.558 1.051a2 2 0 0 0-1.594 1.594l-1.051 5.558a1 1 0 0 1-1.966 0l-1.051-5.558a2 2 0 0 0-1.594-1.594l-5.558-1.051a1 1 0 0 1 0-1.966l5.558-1.051a2 2 0 0 0 1.594-1.594z"/><path d="M20 2v4"/><path d="M22 4h-4"/><path d="M2 20a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"/>'),
]
parts = ['<nav aria-label="الأقسام">', '  <span class="nav-pill" aria-hidden="true"></span>']
for i, (k, label, outline, filled) in enumerate(TABS):
    cur = ' aria-current="page"' if i == 0 else ''
    parts.append(
        '  <button data-t="%s"%s><span class="nv-ic">'
        '<svg class="o" viewBox="0 0 24 24" aria-hidden="true">%s</svg>'
        '<svg class="f" viewBox="0 0 24 24" aria-hidden="true">%s</svg>'
        '</span><span class="nv-lb">%s</span></button>' % (k, cur, outline, filled, label)
    )
parts.append('</nav>')
NEWNAV = '\n'.join(parts)

m = re.search(r'<nav aria-label="الأقسام">.*?</nav>', s, re.S)
if not m:
    raise SystemExit('nav block not found')
s = s[:m.start()] + NEWNAV + s[m.end():]

# 3) JS: slide the pill behind the active tab and bounce its icon
rep("""function tab(k){
  Object.keys(P).forEach(function(x){document.getElementById(P[x]).classList.toggle('on',x==k)});
  [].forEach.call(document.querySelectorAll('nav button'),function(b){
    if(b.dataset.t==k){b.setAttribute('aria-current','page')}else{b.removeAttribute('aria-current')}
  });
  document.getElementById('ttl').textContent=TT[k];
  window.scrollTo(0,0);
}
[].forEach.call(document.querySelectorAll('nav button'),function(b){b.onclick=function(){tab(b.dataset.t)}});""",
"""function navPill(){
  var nav=document.querySelector('nav'),pill=nav&&nav.querySelector('.nav-pill');
  var b=nav&&nav.querySelector('button[aria-current="page"]');
  if(!pill||!b||!nav.getBoundingClientRect)return;
  var nr=nav.getBoundingClientRect(),br=b.getBoundingClientRect();
  if(!nr.width||!br.width)return;
  pill.style.width=br.width+'px';
  pill.style.transform='translateX('+(br.left-nr.left-nav.clientLeft)+'px)';
  pill.style.opacity='1';
}
function tab(k){
  Object.keys(P).forEach(function(x){document.getElementById(P[x]).classList.toggle('on',x==k)});
  [].forEach.call(document.querySelectorAll('nav button'),function(b){
    if(b.dataset.t==k){b.setAttribute('aria-current','page')}else{b.removeAttribute('aria-current')}
  });
  var sel=document.querySelector('nav button[aria-current="page"]');
  if(sel&&sel.classList){sel.classList.remove('nav-bump');void sel.offsetWidth;sel.classList.add('nav-bump')}
  navPill();
  document.getElementById('ttl').textContent=TT[k];
  window.scrollTo(0,0);
}
[].forEach.call(document.querySelectorAll('nav button'),function(b){b.onclick=function(){tab(b.dataset.t)}});
requestAnimationFrame(navPill);setTimeout(navPill,60);setTimeout(navPill,320);
window.addEventListener('resize',navPill);""")

open(p, 'w', encoding='utf-8').write(s)
print('patched v23 ok')
