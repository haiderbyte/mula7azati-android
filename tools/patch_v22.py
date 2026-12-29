# -*- coding: utf-8 -*-
import sys

p = 'app/src/main/assets/index.html'
s = open(p, encoding='utf-8').read()
if 'v22Icons' in s:
    print('already patched')
    sys.exit(0)
if 'v21RunBal' not in s or 'v20Features' not in s:
    raise SystemExit('patch_v20.py and patch_v21.py must run before patch_v22.py')


def rep(old, new, n=1):
    global s
    if s.count(old) != n:
        raise SystemExit('marker count %d (expected %d): %r' % (s.count(old), n, old[:90]))
    s = s.replace(old, new, n)


# 1) license note in the page head (Lucide is ISC; Feather-derived icons are MIT)
rep('<head>\n', '<head>\n<!-- Icons: Lucide (https://lucide.dev) — ISC License, some icons derived from Feather (MIT). Full license: https://github.com/lucide-icons/lucide/blob/main/LICENSE -->\n')

# 2) CSS: unified Lucide look (24x24 grid, 1.75 stroke, currentColor), search field icon, repeat tag icon
CSS = '''  /* v22Icons */
  svg{stroke-width:1.75}
  .ico svg{display:block}
  nav button svg{width:22px; height:22px; display:block}
  .search-wrap{position:relative; margin-bottom:10px}
  .search-wrap>svg{position:absolute; inset-inline-start:14px; top:50%; transform:translateY(-50%); width:19px; height:19px; color:var(--muted); pointer-events:none}
  .search-wrap input{padding-inline-start:44px}
  .hint-ico{display:flex; align-items:center; gap:5px}
  .hint-ico svg{width:14px; height:14px; stroke-width:2; color:var(--muted)}
  .rep-tag{gap:4px}
  .rep-tag svg{width:12px; height:12px; stroke-width:2.2}
  .chk svg{stroke-width:2.4}
'''
rep('</style>', CSS + '</style>')

# 3) bottom nav icons (Lucide: notebook-pen, list-todo, shopping-cart, lightbulb, calculator, wallet, sparkles)
NAV = [
    ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3h10a2 2 0 0 1 2 2v16l-7-3-7 3V5a2 2 0 0 1 2-2z"/><path d="M9 8h6M9 12h6"/></svg>',
     '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.4 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-7.4"/><path d="M2 6h4"/><path d="M2 10h4"/><path d="M2 14h4"/><path d="M2 18h4"/><path d="M21.378 5.626a1 1 0 1 0-3.004-3.004l-5.01 5.012a2 2 0 0 0-.506.854l-.837 2.87a.5.5 0 0 0 .62.62l2.87-.837a2 2 0 0 0 .854-.506z"/></svg>'),
    ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h10M4 12h10M4 18h6"/><path d="M15 15l3 3 4-5"/></svg>',
     '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13 5h8"/><path d="M13 12h8"/><path d="M13 19h8"/><path d="m3 17 2 2 4-4"/><path d="M4 4h4a1 1 0 0 1 1 1v4a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1z"/></svg>'),
    ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6h15l-1.5 9h-12z"/><circle cx="9" cy="20" r="1.4"/><circle cx="18" cy="20" r="1.4"/><path d="M6 6L5 3H2"/></svg>',
     '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m2.05 2.05 1.099-.028a1 1 0 0 1 1.008.815l2.69 14.347A1 1 0 0 0 7.83 18H18"/><path d="M4.563 5h16.435a1 1 0 0 1 .981 1.204l-1.026 6.226A2 2 0 0 1 18.962 14H6.25"/><path d="M16 20a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"/><path d="M6 20a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"/></svg>'),
    ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 1 3.5 10.9V16h-7v-2.1A6 6 0 0 1 12 3z"/></svg>',
     '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/></svg>'),
    ('<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="4" y="3" width="16" height="18" rx="3"/><path d="M8 7h8M8 12h2M12 12h2M16 12h.01M8 16h2M12 16h2M16 16h.01"/></svg>',
     '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 2h12a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2z"/><path d="M8 6h8"/><path d="M16 14v4"/><path d="M16 10h.01"/><path d="M12 10h.01"/><path d="M8 10h.01"/><path d="M12 14h.01"/><path d="M8 14h.01"/><path d="M12 18h.01"/><path d="M8 18h.01"/></svg>'),
    ('<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="6" width="18" height="13" rx="3"/><path d="M3 10h18"/><path d="M16 15h2"/></svg>',
     '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/></svg>'),
    ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/><path d="M8.5 12h.01M12 12h.01M15.5 12h.01"/></svg>',
     '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M11.017 2.814a1 1 0 0 1 1.966 0l1.051 5.558a2 2 0 0 0 1.594 1.594l5.558 1.051a1 1 0 0 1 0 1.966l-5.558 1.051a2 2 0 0 0-1.594 1.594l-1.051 5.558a1 1 0 0 1-1.966 0l-1.051-5.558a2 2 0 0 0-1.594-1.594l-5.558-1.051a1 1 0 0 1 0-1.966l5.558-1.051a2 2 0 0 0 1.594-1.594z"/><path d="M20 2v4"/><path d="M22 4h-4"/><path d="M2 20a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"/></svg>'),
]
for old, new in NAV:
    rep(old, new, 1)

# 4) action icons (plus, settings, history/clock, moon, lock, download, upload, trash, key)
ACT = [
    ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14"/><path d="M5 12h14"/></svg>',
     '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14"/><path d="M12 5v14"/></svg>', 4),
    ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2.2"/><circle cx="9" cy="17" r="2.2"/></svg>',
     '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9.671 4.136a2.34 2.34 0 0 1 4.659 0 2.34 2.34 0 0 0 3.319 1.915 2.34 2.34 0 0 1 2.33 4.033 2.34 2.34 0 0 0 0 3.831 2.34 2.34 0 0 1-2.33 4.033 2.34 2.34 0 0 0-3.319 1.915 2.34 2.34 0 0 1-4.659 0 2.34 2.34 0 0 0-3.32-1.915 2.34 2.34 0 0 1-2.33-4.033 2.34 2.34 0 0 0 0-3.831A2.34 2.34 0 0 1 6.35 6.051a2.34 2.34 0 0 0 3.319-1.915"/><path d="M9 12a3 3 0 1 0 6 0a3 3 0 1 0 -6 0"/></svg>', 1),
    ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></svg>',
     '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 12a10 10 0 1 0 20 0a10 10 0 1 0 -20 0"/><path d="M12 6v6l4 2"/></svg>', 1),
    ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 13.2A8.5 8.5 0 1 1 10.8 3a6.8 6.8 0 0 0 10.2 10.2z"/></svg>',
     '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20.985 12.486a9 9 0 1 1-9.473-9.472c.405-.022.617.46.402.803a6 6 0 0 0 8.268 8.268c.344-.215.825-.004.803.401"/></svg>', 1),
    ('<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="11" width="14" height="9" rx="2.5"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/></svg>',
     '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 11h14a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2z"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>', 1),
    ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12"/><path d="M7 10l5 5 5-5"/><path d="M5 21h14"/></svg>',
     '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V3"/><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/></svg>', 1),
    ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21V9"/><path d="M7 14l5-5 5 5"/><path d="M5 3h14"/></svg>',
     '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v12"/><path d="m17 8-5-5-5 5"/><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/></svg>', 1),
    ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16"/><path d="M9 7V4h6v3"/><path d="M6 7l1 13h10l1-13"/><path d="M10 11v6"/><path d="M14 11v6"/></svg>',
     '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M10 11v6"/><path d="M14 11v6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/><path d="M3 6h18"/><path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>', 1),
    ('<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="8" cy="12" r="3.5"/><path d="M11.5 12H21"/><path d="M17 12v3"/></svg>',
     '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2.586 17.414A2 2 0 0 0 2 18.828V21a1 1 0 0 0 1 1h3a1 1 0 0 0 1-1v-1a1 1 0 0 1 1-1h1a1 1 0 0 0 1-1v-1a1 1 0 0 1 1-1h.172a2 2 0 0 0 1.414-.586l.814-.814a6.5 6.5 0 1 0-4-4z"/><path d="M16 7.5a.5.5 0 1 0 1 0a.5.5 0 1 0 -1 0"/></svg>', 1),
]
for old, new, n in ACT:
    rep(old, new, n)

# 5) search icon inside the notes search field
rep('    <input id="ns" type="search" placeholder="ابحث في ملاحظاتك…" aria-label="بحث في الملاحظات">',
    '    <div class="search-wrap"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m21 21-4.34-4.34"/><path d="M3 11a8 8 0 1 0 16 0a8 8 0 1 0 -16 0"/></svg><input id="ns" type="search" placeholder="ابحث في ملاحظاتك…" aria-label="بحث في الملاحظات"></div>')

# 6) repeat icon next to the «التكرار» label
rep('      <label class="hint" for="trep">التكرار</label>',
    '      <label class="hint hint-ico" for="trep"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m17 2 4 4-4 4"/><path d="M3 11v-1a4 4 0 0 1 4-4h14"/><path d="m7 22-4-4 4-4"/><path d="M21 13v1a4 4 0 0 1-4 4H3"/></svg>التكرار</label>')

# 7) JS icon path sets -> Lucide paths (trash, pencil, check, external-link, pin, copy, share-2, repeat)
rep("var MIN=['M4 7h16','M9 7V4h6v3','M6 7l1 13h10l1-13'],EDT=['M4 20h4l10-10-4-4L4 16v4z'],CHK=['M4 12l5 5L20 6'],OPN=['M14 4h6v6','M20 4l-9 9','M19 14v5a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5'],PIN=['M12 3l2.6 5.6 6 .8-4.4 4.2 1.1 6L12 17.4 6.7 19.6l1.1-6L3.4 9.4l6-.8z'],CPY=['M9 9h10v10H9z','M5 15V5h10'],SHR=['M12 16V4','M8 8l4-4 4 4','M5 14v4a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-4'];",
    "var MIN=['M10 11v6','M14 11v6','M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6','M3 6h18','M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2'],EDT=['M21.174 6.812a1 1 0 0 0-3.986-3.987L3.842 16.174a2 2 0 0 0-.5.83l-1.321 4.352a.5.5 0 0 0 .623.622l4.353-1.32a2 2 0 0 0 .83-.497z','m15 5 4 4'],CHK=['M20 6 9 17l-5-5'],OPN=['M15 3h6v6','M10 14 21 3','M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6'],PIN=['M12 17v5','M9 10.76a2 2 0 0 1-1.11 1.79l-1.78.9A2 2 0 0 0 5 15.24V16a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-.76a2 2 0 0 0-1.11-1.79l-1.78-.9A2 2 0 0 1 15 10.76V7a1 1 0 0 1 1-1 2 2 0 0 0 0-4H8a2 2 0 0 0 0 4 1 1 0 0 1 1 1z'],CPY=['M10 8h10a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H10a2 2 0 0 1-2-2V10a2 2 0 0 1 2-2z','M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2'],SHR=['M15 5a3 3 0 1 0 6 0a3 3 0 1 0 -6 0','M3 12a3 3 0 1 0 6 0a3 3 0 1 0 -6 0','M15 19a3 3 0 1 0 6 0a3 3 0 1 0 -6 0','M8.59 13.51l6.83 3.98','M15.41 6.51l-6.82 3.98'],REP=['m17 2 4 4-4 4','M3 11v-1a4 4 0 0 1 4-4h14','m7 22-4-4 4-4','M21 13v1a4 4 0 0 1-4 4H3'];")

# 8) dark/light toggle icons -> Lucide moon & sun
rep("var moonD=['M21 13.2A8.5 8.5 0 1 1 10.8 3a6.8 6.8 0 0 0 10.2 10.2z'];",
    "var moonD=['M20.985 12.486a9 9 0 1 1-9.473-9.472c.405-.022.617.46.402.803a6 6 0 0 0 8.268 8.268c.344-.215.825-.004.803.401'];")
rep("var sunD=['M12 8.5a3.5 3.5 0 1 1 0 7 3.5 3.5 0 0 1 0-7z','M12 4v2M12 18v2M4 12h2M18 12h2M6.3 6.3l1.4 1.4M16.3 16.3l1.4 1.4M17.7 6.3l-1.4 1.4M7.7 16.3l-1.4 1.4'];",
    "var sunD=['M8 12a4 4 0 1 0 8 0a4 4 0 1 0 -8 0','M12 2v2','M12 20v2','m4.93 4.93 1.41 1.41','m17.66 17.66 1.41 1.41','M2 12h2','M20 12h2','m6.34 17.66-1.41 1.41','m19.07 4.93-1.41 1.41'];")

# 9) empty-state icon -> Lucide bookmark
rep("  w.appendChild(ic(['M8 4h8a2 2 0 0 1 2 2v14l-6-2.5L6 20V6a2 2 0 0 1 2-2z']));",
    "  w.appendChild(ic(['M17 3a2 2 0 0 1 2 2v15a1 1 0 0 1-1.496.868l-4.512-2.578a2 2 0 0 0-1.984 0l-4.512 2.578A1 1 0 0 1 5 20V5a2 2 0 0 1 2-2z']));")

# 10) repeat tag carries the repeat icon
rep("    if(t.rep){b.appendChild(el('span','rep-tag','يتكرر '+repLabel(t.rep)))}",
    "    if(t.rep){var rtg=el('span','rep-tag');rtg.appendChild(ic(REP));rtg.appendChild(document.createTextNode('يتكرر '+repLabel(t.rep)));b.appendChild(rtg)}")

open(p, 'w', encoding='utf-8').write(s)
print('patched v22 ok')
