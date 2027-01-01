# -*- coding: utf-8 -*-
# v26.1 — remove the white/grey bar and its flashes:
#  1) removes the loading skeleton cards/bars (.skel/.skrow/.skcol/.sk/shimmer) and renders the lists
#     immediately instead of after a 600ms placeholder
#  2) removes the reveal glow band behind the section title and the empty states (.rv-glow)
#  3) removes the white/grey press flashes: the ripple circle, the ok-flash background on add/save
#     buttons, the copied-button tint and the calculator key press tint
import sys

p = 'app/src/main/assets/index.html'
src_path = sys.argv[1] if len(sys.argv) > 1 else p
out_path = sys.argv[2] if len(sys.argv) > 2 else src_path
s = open(src_path, encoding='utf-8').read()
if 'v27Clean' in s:
    print('already patched')
    sys.exit(0)
if 'v26Neutral' not in s:
    raise SystemExit('patch_v26.py must run before patch_v27.py')


def rep(old, new, n=1):
    global s
    c = s.count(old)
    if c != n:
        raise SystemExit('marker count %d (expected %d): %r' % (c, n, old[:100]))
    s = s.replace(old, new, n)


# ---------- 1) skeleton loading bars ----------
rep("""  .skel{background:var(--card); border-radius:var(--r-lg); padding:14px; margin-bottom:10px; box-shadow:var(--shadow-1)}
  .skrow{display:flex; gap:12px; align-items:center}
  .skcol{flex:1; min-width:0; display:flex; flex-direction:column; gap:9px}
  .sk{display:block; height:14px; border-radius:8px; background:linear-gradient(90deg,var(--bg-2) 20%,var(--line-strong) 40%,var(--bg-2) 60%); background-size:300% 100%; animation:shimmer 1.15s linear infinite}
  .sk.sk2{height:10px; opacity:.75}
  .sk.skico{width:34px; height:34px; border-radius:50%; flex:0 0 auto}
  @keyframes shimmer{0%{background-position:100% 0} 100%{background-position:-100% 0}}
  @media (prefers-reduced-motion: reduce){
    .ripple,.sk,.it.tick-bounce,.toast.ok .tick{animation:none !important}
  }
""", """  @media (prefers-reduced-motion: reduce){
    .it.tick-bounce,.toast.ok .tick{animation:none !important}
  }
""")
_i = s.index('function skeletonList(host,n){')
_j = s.index('function bootRender(){', _i)
s = s[:_i] + s[_j:]
rep("skeletonList(nl,3);skeletonList(tl2,4);skeletonList(sl,3);skeletonList(il,2);try{skeletonList(document.getElementById('ml'),3)}catch(e){}\n", "")
rep("setTimeout(bootRender,600);", "bootRender();")

# ---------- 2) reveal glow band (title + empty states) ----------
rep("  .rv-glow{position:absolute; inset-inline:10%; top:10%; bottom:10%; border-radius:26px; pointer-events:none; z-index:0; background:linear-gradient(to top, var(--glow), transparent 72%); opacity:0; transform:translateY(34%) scale(.9); animation:rvGlow 1.15s cubic-bezier(.2,.7,.2,1) forwards}\n", "")
rep("  @keyframes rvGlow{0%{opacity:0; transform:translateY(34%) scale(.9)} 32%{opacity:1} 100%{opacity:0; transform:translateY(-10%) scale(1.05)}}\n", "")
rep("  .empty>*:not(.rv-glow){position:relative; z-index:1}", "  .empty>*{position:relative; z-index:1}")
rep("  .ttl .rv-glow{inset-inline:-6px; top:-6px; bottom:-6px; border-radius:16px; animation:none; opacity:0}\n", "")
rep("  .ttl .rv-glow.go{animation:rvGlow 1.15s cubic-bezier(.2,.7,.2,1)}\n", "")
rep("    .rv-glow{animation:none !important; opacity:0 !important}\n", "")
rep('<div class="ttl"><span class="rv-glow" id="ttlGlow" aria-hidden="true"></span><span id="today"></span>',
    '<div class="ttl"><span id="today"></span>')
rep("""  var _tg=document.getElementById('ttlGlow');
  if(_tg&&!reduced()){_tg.classList.remove('go');void _tg.offsetWidth;_tg.classList.add('go')}
""", "")
rep("  var gl=el('span','rv-glow');gl.setAttribute('aria-hidden','true');w.appendChild(gl);\n", "")

# ---------- 3) white/grey press flashes ----------
rep("""  .ripple{position:absolute; border-radius:50%; pointer-events:none; background:var(--press); opacity:1; transform:scale(0); animation:rippleOut .5s ease-out forwards}
  @keyframes rippleOut{to{transform:scale(1); opacity:0}}
""", "")
_i = s.index("document.addEventListener('pointerdown',function(e){")
_j = s.index("},true);\n", _i) + len("},true);\n")
s = s[:_i] + s[_j:]
rep("  .cg button:active{transform:scale(.96); background:var(--press-2)}",
    "  .cg button:active{transform:scale(.96)}")
rep("  .cpbtn.copied{background:var(--press-2); color:var(--ink)}",
    "  .cpbtn.copied{color:var(--ink)}")
rep("  .btn.okflash{background:var(--press); color:var(--ink); border-color:transparent}\n", "")
if 'ripple' in s:
    raise SystemExit('ripple still referenced')
if 'skel' in s:
    raise SystemExit('skeleton still referenced')
if 'rv-glow' in s:
    raise SystemExit('rv-glow still referenced')

# marker
rep("  /* v26Neutral */", "  /* v27Clean */\n  /* v26Neutral */")

open(out_path, 'w', encoding='utf-8').write(s)
print('patched -> %s (%d chars)' % (out_path, len(s)))
