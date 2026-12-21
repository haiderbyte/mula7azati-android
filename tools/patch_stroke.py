# -*- coding: utf-8 -*-
import sys

p = 'app/src/main/assets/index.html'
s = open(p, encoding='utf-8').read()
if 'strokeCheck' in s:
    print('already patched')
    sys.exit(0)
if 'checkDraw' not in s:
    raise SystemExit('patch_checkanim.py must run before patch_stroke.py')

# 1) CSS: animated checkmark + RTL strike-through on the tasks list
CSS = '''  /* strokeCheck */
  #tl .it .t{position:relative; display:inline-block; max-width:100%}
  #tl .it.done .t{text-decoration:none}
  #tl .it .t .strike{background-image:linear-gradient(currentColor,currentColor); background-repeat:no-repeat; background-position:right 55%; background-size:0% 2px}
  #tl .it.done .t .strike{background-size:100% 2px}
  #tl .it.stroke-just .t .strike{animation:strikeDraw .34s ease-out both}
  @keyframes strikeDraw{from{background-size:0% 2px} to{background-size:100% 2px}}
  #tl .it.done .chk{animation:none}
  #tl .it.done .chk svg path{animation:none}
  #tl .it.stroke-just.done .chk{animation:fillPop .38s cubic-bezier(.3,1.5,.5,1)}
  #tl .it.stroke-just.done .chk svg path{animation:drawTick .32s ease-out}
  @media (prefers-reduced-motion: reduce){
    #tl .it.stroke-just .t .strike{animation:none}
    #tl .it.stroke-just.done .chk,#tl .it.stroke-just.done .chk svg path{animation:none}
  }
'''
anchor = '  /* aiAssist */'
if s.count(anchor) != 1:
    raise SystemExit('aiAssist anchor not found once')
s = s.replace(anchor, CSS + anchor, 1)

# 2) render the task text inside a strike span so the line can draw from right to left
OLD_TEXT = "    var b=el('div','bd');b.appendChild(el('div','t',t.body));"
NEW_TEXT = "    var b=el('div','bd');var tt=el('div','t');tt.appendChild(el('span','strike',t.body));b.appendChild(tt);"
if s.count(OLD_TEXT) != 1:
    raise SystemExit('task text block not found once')
s = s.replace(OLD_TEXT, NEW_TEXT, 1)

# 3) tick handler: play the animation in place, then re-render the list (so the
#    animation is visible even in the "open" filter before the task leaves it)
OLD_CLICK = "    c.onclick=function(){t.done=!t.done;save();rt()};"
NEW_CLICK = ("    c.onclick=function(){t.done=!t.done;save();"
             "if(t.done){it.classList.add('done','stroke-just');c.setAttribute('aria-checked','true');"
             "setTimeout(function(){rt()},460)}"
             "else{it.classList.remove('done','stroke-just');c.setAttribute('aria-checked','false');rt()}};")
if s.count(OLD_CLICK) != 1:
    raise SystemExit('task tick handler not found once')
s = s.replace(OLD_CLICK, NEW_CLICK, 1)

open(p, 'w', encoding='utf-8').write(s)
print('patched stroke ok')
