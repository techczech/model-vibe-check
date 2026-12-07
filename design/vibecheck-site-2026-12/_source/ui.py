"""Shared HTML helpers, icons, CSS base and the one shared script."""
from html import escape as E

# Lucide-style icons (24x24, 2px stroke).
ICON = {
    "grid": '<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>',
    "image": '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.1-3.1a2 2 0 0 0-2.8 0L6 21"/>',
    "cpu": '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M15 2v2M15 20v2M2 15h2M2 9h2M20 15h2M20 9h2M9 2v2M9 20v2"/>',
    "cloud": '<path d="M17.5 19H9a7 7 0 1 1 6.71-9h1.79a4.5 4.5 0 1 1 0 9Z"/>',
    "server": '<rect x="2" y="2" width="20" height="8" rx="2"/><rect x="2" y="14" width="20" height="8" rx="2"/><path d="M6 6h.01M6 18h.01"/>',
    "laptop": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M2 20h20"/>',
    "terminal": '<path d="m4 17 6-6-6-6M12 19h8"/>',
    "route": '<circle cx="6" cy="19" r="3"/><path d="M9 19h8.5a3.5 3.5 0 0 0 0-7h-11a3.5 3.5 0 0 1 0-7H15"/><circle cx="18" cy="5" r="3"/>',
    "search": '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    "layers": '<path d="m12 2 10 5-10 5L2 7l10-5Z"/><path d="m2 17 10 5 10-5M2 12l10 5 10-5"/>',
    "compare": '<circle cx="18" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><path d="M13 6h3a2 2 0 0 1 2 2v7M11 18H8a2 2 0 0 1-2-2V9"/>',
    "theme": '<circle cx="12" cy="12" r="9"/><path d="M12 3a9 9 0 0 0 0 18Z" fill="currentColor"/>',
    "check": '<path d="M20 6 9 17l-5-5"/>',
    "x": '<path d="M18 6 6 18M6 6l12 12"/>',
    "minus": '<path d="M5 12h14"/>',
    "mic": '<rect x="9" y="2" width="6" height="12" rx="3"/><path d="M5 10v1a7 7 0 0 0 14 0v-1M12 18v4"/>',
    "video": '<path d="m16 13 5.2 3.5a.5.5 0 0 0 .8-.4V7.9a.5.5 0 0 0-.8-.4L16 11"/><rect x="2" y="6" width="14" height="12" rx="2"/>',
    "message": '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
    "bot": '<rect x="3" y="11" width="18" height="10" rx="2"/><circle cx="12" cy="5" r="2"/><path d="M12 7v4M8 16h.01M16 16h.01"/>',
    "ext": '<path d="M15 3h6v6M10 14 21 3M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
    "book": '<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V2H6.5A2.5 2.5 0 0 0 4 4.5v15Z"/>',
    "zap": '<path d="M13 2 3 14h9l-1 8 10-12h-9l1-8Z"/>',
    "keyboard": '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="M6 8h.01M10 8h.01M14 8h.01M18 8h.01M8 12h.01M12 12h.01M16 12h.01M7 16h10"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    "star": '<path d="m12 2 3.1 6.3 6.9 1-5 4.9 1.2 6.8-6.2-3.3-6.2 3.3L8 14.2 3 9.3l6.9-1L12 2Z"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "filter": '<path d="M22 3H2l8 9.46V19l4 2v-8.54L22 3Z"/>',
}

def ic(name, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[name]}</svg>'

WHERE_ICON = {"api": "cloud", "router": "route", "cli": "terminal", "spark": "server", "mac": "laptop"}
KIND_ICON = {"Drawing": "image", "Speech": "mic", "Video": "video", "Language": "message", "Agents": "bot"}

def where_chip(where, label=None):
    from data import WHERE_LABEL
    return f'<span class="chip w-{where}">{ic(WHERE_ICON[where])}{E(label or WHERE_LABEL[where])}</span>'

THEME_PREPAINT = """<script>(function(){try{var t=localStorage.getItem('vc-theme');if(t==='light'||t==='dark')document.documentElement.setAttribute('data-theme',t)}catch(e){}})()</script>"""

BASE_CSS = r"""
*{box-sizing:border-box}
html{font-size:112.5%;-webkit-text-size-adjust:100%;color-scheme:light dark;scroll-behavior:auto}
html[data-theme=light]{color-scheme:light}
html[data-theme=dark]{color-scheme:dark}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--sans);line-height:1.5;font-size:1rem}
img,svg{max-width:100%}
a{color:var(--link);text-underline-offset:.18em}
a:hover{color:var(--link-h)}
:focus-visible{outline:3px solid var(--focus);outline-offset:2px;border-radius:3px}
.skip{position:absolute;left:-999px;top:0;background:var(--ink);color:var(--bg);padding:.5rem 1rem;z-index:99}
.skip:focus{left:0}
h1,h2,h3{text-wrap:balance;line-height:1.2;margin:0}
p{text-wrap:pretty;margin:0 0 .75rem}
.ic{width:1.1rem;height:1.1rem;flex:none;vertical-align:-.2em}
.mono{font-family:var(--mono)}
button{font:inherit;color:inherit}
.btn{display:inline-flex;align-items:center;gap:.4rem;border:1px solid var(--line);background:var(--surface);border-radius:.5rem;padding:.35rem .7rem;cursor:pointer;text-decoration:none;color:var(--ink)}
.btn:hover{border-color:var(--accent)}
.visually-hidden{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
/* mockup ribbon: identity badge top-left so directions can be named out of order */
.ribbon{display:flex;align-items:center;gap:.75rem;padding:.4rem 1rem;background:var(--ribbon-bg);color:var(--ribbon-ink);font-size:1rem}
.ribbon b.badge{display:inline-grid;place-items:center;width:2.4rem;height:2.4rem;border-radius:.6rem;background:var(--ribbon-ink);color:var(--ribbon-bg);font-size:1.5rem;line-height:1}
.ribbon a{color:inherit}
.ribbon .spacer{flex:1}
/* header */
.hdr{display:flex;align-items:center;gap:1rem;flex-wrap:wrap;padding:.6rem 1rem;border-bottom:1px solid var(--line);background:var(--surface)}
.brand{display:flex;align-items:center;gap:.5rem;font-weight:700;font-size:1.2rem;text-decoration:none;color:var(--ink)}
.brand .logo{display:grid;place-items:center;width:2rem;height:2rem;border-radius:.5rem;background:var(--accent);color:var(--on-accent)}
.nav{display:flex;gap:.25rem;flex-wrap:wrap;flex:1}
.nav a{display:inline-flex;align-items:center;gap:.35rem;padding:.35rem .7rem;border-radius:.5rem;text-decoration:none;color:var(--ink)}
.nav a[aria-current=page]{background:var(--accent-soft);color:var(--ink);font-weight:700}
.nav a:hover{background:var(--accent-soft)}
.tools{display:flex;gap:.4rem}
/* chips */
.chip{display:inline-flex;align-items:center;gap:.3rem;padding:.1rem .55rem;border-radius:999px;border:1px solid var(--line);background:var(--surface);white-space:nowrap}
.w-api{border-color:var(--c-cloud);color:var(--c-cloud)}
.w-router{border-color:var(--c-router);color:var(--c-router)}
.w-cli{border-color:var(--c-cli);color:var(--c-cli)}
.w-spark{border-color:var(--c-spark);color:var(--c-spark)}
.w-mac{border-color:var(--c-mac);color:var(--c-mac)}
.state{display:inline-flex;align-items:center;gap:.3rem}
.not-run{background:repeating-linear-gradient(135deg,transparent 0 7px,var(--hatch) 7px 9px);color:var(--muted)}
/* dialogs */
dialog{border:1px solid var(--line);border-radius:.8rem;background:var(--surface);color:var(--ink);padding:0;max-width:min(46rem,94vw);width:100%}
dialog::backdrop{background:var(--overlay)}
dialog .dlg-h{display:flex;align-items:center;justify-content:space-between;gap:1rem;padding:.8rem 1rem;border-bottom:1px solid var(--line)}
dialog .dlg-b{padding:1rem;max-height:70vh;overflow:auto}
.dlg-search input{width:100%;font:inherit;padding:.6rem .8rem;border:1px solid var(--line);border-radius:.5rem;background:var(--bg);color:var(--ink)}
.dlg-search ul{list-style:none;margin:.75rem 0 0;padding:0}
.dlg-search li a{display:flex;justify-content:space-between;gap:1rem;padding:.5rem .6rem;border-radius:.4rem;text-decoration:none;color:var(--ink)}
.dlg-search li a:hover,.dlg-search li a:focus-visible{background:var(--accent-soft)}
.dlg-search .grp{font-weight:700;margin-top:.8rem;color:var(--muted)}
.keys-table{width:100%;border-collapse:collapse}
.keys-table td{padding:.3rem .2rem;border-bottom:1px solid var(--line)}
kbd{font-family:var(--mono);border:1px solid var(--line);border-bottom-width:2px;border-radius:.3rem;padding:0 .4rem;background:var(--bg)}
.toast{position:fixed;bottom:1rem;left:50%;transform:translateX(-50%);background:var(--ink);color:var(--bg);padding:.4rem .9rem;border-radius:.5rem;opacity:0;pointer-events:none}
.toast.on{opacity:1}
footer.ftr{border-top:1px solid var(--line);padding:1rem;display:flex;gap:1rem;flex-wrap:wrap;align-items:center;background:var(--surface)}
footer.ftr .spacer{flex:1}
table{border-collapse:collapse}
th{text-align:left}
@media (max-width:48rem){.chip{white-space:normal}}
@media (prefers-reduced-motion:no-preference){.card,.btn{transition:border-color .15s,box-shadow .15s}}
@media (forced-colors:active){.not-run{background:none;border:1px dashed CanvasText}.chip{border:1px solid CanvasText}}
@media print{.ribbon,.hdr,.tools,footer.ftr{display:none}}
"""

# One shared script. Theme, search dialog, keys sheet with off switch, facets, sort, card detail.
COMMON_JS = r"""
(function(){
var $=function(s,r){return (r||document).querySelector(s)};
var $$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
function store(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){return null}}
var modes=['system','light','dark'];
function applyTheme(m){var h=document.documentElement;if(m==='light'||m==='dark')h.setAttribute('data-theme',m);else h.removeAttribute('data-theme');var b=$('#theme-btn');if(b){b.setAttribute('aria-label','Theme: '+m+'. Activate to change.');var l=$('.lbl',b);if(l)l.textContent=m.charAt(0).toUpperCase()+m.slice(1)}}
var cur=store('vc-theme')||'system';applyTheme(cur);
function cycle(){cur=modes[(modes.indexOf(cur)+1)%3];store('vc-theme',cur==='system'?'':cur);applyTheme(cur);toast('Theme: '+cur)}
var tb=$('#theme-btn');if(tb)tb.addEventListener('click',cycle);
function toast(t){var el=$('#toast');if(!el)return;el.textContent=t;el.classList.add('on');clearTimeout(toast._t);toast._t=setTimeout(function(){el.classList.remove('on')},1600)}
function open(id){var d=$(id);if(d&&d.showModal&&!d.open)d.showModal();return d}
$$('[data-open]').forEach(function(b){b.addEventListener('click',function(){var d=open(b.getAttribute('data-open'));var i=d&&$('input[type=search]',d);if(i)setTimeout(function(){i.focus()},0)})});
$$('dialog [data-close]').forEach(function(b){b.addEventListener('click',function(){b.closest('dialog').close()})});
$$('dialog').forEach(function(d){d.addEventListener('click',function(e){if(e.target===d)d.close()})});
var keysOn=store('vc-keys')!=='off';var sw=$('#keys-switch');if(sw){sw.checked=keysOn;sw.addEventListener('change',function(){keysOn=sw.checked;store('vc-keys',keysOn?'on':'off')})}
document.addEventListener('keydown',function(e){
  var t=e.target,typing=t&&(t.tagName==='INPUT'||t.tagName==='TEXTAREA'||t.tagName==='SELECT'||t.isContentEditable);
  if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'){e.preventDefault();var d=open('#search-dialog');var i=d&&$('input[type=search]',d);if(i)i.focus();return}
  if(typing||e.metaKey||e.ctrlKey||e.altKey||!keysOn||$('dialog[open]'))return;
  if(e.key==='/'){e.preventDefault();var d2=open('#search-dialog');var i2=d2&&$('input[type=search]',d2);if(i2)setTimeout(function(){i2.focus()},0)}
  else if(e.key==='?'){open('#keys-dialog')}
  else if(e.key==='m'){cycle()}
});
var si=$('#search-dialog input[type=search]');if(si)si.addEventListener('input',function(){var q=si.value.toLowerCase();$$('#search-dialog li').forEach(function(li){li.hidden=q&&li.textContent.toLowerCase().indexOf(q)<0})});
/* facets */
var wall=$('[data-wall]');
if(wall){
  var cards=$$('[data-card]',wall),boxes=$$('input[data-facet]');
  var count=$('#count'),empty=$('#empty');
  function refresh(){
    var sel={};boxes.forEach(function(b){if(b.checked){(sel[b.dataset.facet]=sel[b.dataset.facet]||[]).push(b.value)}});
    var n=0;cards.forEach(function(c){var ok=true;for(var f in sel){var v=(c.dataset[f]||'').split('|');if(!sel[f].some(function(x){return v.indexOf(x)>=0}))ok=false}c.hidden=!ok;if(ok)n++});
    if(count)count.textContent=n;if(empty)empty.hidden=n!==0;
    $$('[data-group]').forEach(function(g){var any=$$('[data-card]',g).some(function(c){return !c.hidden});g.hidden=!any});
  }
  boxes.forEach(function(b){b.addEventListener('change',refresh)});
  var clr=$('#clear');if(clr)clr.addEventListener('click',function(){boxes.forEach(function(b){b.checked=false});refresh()});
  var sort=$('#sort');if(sort)sort.addEventListener('change',function(){var k=sort.value;var list=cards.slice().sort(function(a,b){var x=(a.dataset['s'+k]||''),y=(b.dataset['s'+k]||'');return x<y?-1:x>y?1:0});list.forEach(function(c){c.parentNode.appendChild(c)})});
  $$('[data-detail]',wall).forEach(function(b){b.addEventListener('click',function(){var d=$('#detail-dialog');var src=$('.detail',b.closest('[data-card]'));var tgt=$('.dlg-b',d);tgt.replaceChildren();tgt.appendChild(src.cloneNode(true)).hidden=false;$('.dlg-title',d).textContent=b.getAttribute('data-detail');d.showModal()})});
}
if(window.matchMedia&&window.matchMedia('(max-width:56rem)').matches){$$('.rail-body').forEach(function(r){r.hidden=true});$$('.rail-toggle').forEach(function(b){b.setAttribute('aria-expanded','false')})}
/* tabs-as-anchors for in-page "show output" toggles */
$$('[data-toggle]').forEach(function(b){b.addEventListener('click',function(){var t=$(b.dataset.toggle);if(t){t.hidden=!t.hidden;b.setAttribute('aria-expanded',String(!t.hidden))}})});
})();
"""

def search_dialog(groups):
    """groups: list of (group title, [(label, href, hint)])"""
    items = []
    for g, rows in groups:
        items.append(f'<li class="grp" role="presentation">{E(g)}</li>')
        for label, href, hint in rows:
            items.append(f'<li><a href="{E(href)}"><span>{E(label)}</span><span class="muted">{E(hint)}</span></a></li>')
    return f'''<dialog id="search-dialog" aria-label="Search"><div class="dlg-h"><b>Search</b><button class="btn" data-close type="button">{ic("x")}Close</button></div>
<div class="dlg-b dlg-search"><input type="search" placeholder="Model, test, check or setup" aria-label="Search the site"><ul>{"".join(items)}</ul>
<p class="muted" style="margin-top:1rem">Mockup: search lists a few real pages. The built site searches every result, with accents folded.</p></div></dialog>'''

KEYS_DIALOG = f'''<dialog id="keys-dialog" aria-label="Keyboard keys"><div class="dlg-h"><b>Keyboard keys</b><button class="btn" data-close type="button">{ic("x")}Close</button></div>
<div class="dlg-b"><table class="keys-table"><tr><td><kbd>/</kbd> or <kbd>⌘K</kbd> / <kbd>Ctrl K</kbd></td><td>Search</td></tr><tr><td><kbd>m</kbd></td><td>Change theme (system, light, dark)</td></tr><tr><td><kbd>?</kbd></td><td>This sheet</td></tr></table>
<p style="margin-top:1rem"><label><input type="checkbox" id="keys-switch" checked> Single-key shortcuts on. Untick to turn off <kbd>/</kbd>, <kbd>m</kbd> and <kbd>?</kbd>; <kbd>⌘K</kbd> keeps working.</label></p></div></dialog>'''

def page(direction, fname, title, body, css, nav, active, search_groups, badge, dname, root="../", extra_dialogs="", dirs=None, back_label="All three directions", asset_root="../", production=False):
    nav_html = "".join(
        f'<a href="{E(h)}"{" aria-current=page" if k == active else ""}>{ic(i)}{E(l)}</a>' for k, l, h, i in nav)
    other = "".join(f'<a href="{E(h)}">{E(l)}</a>' for l, h in (dirs or []))
    qualifier = "" if production else f" · mockup {E(badge)}"
    ribbon = "" if production else (
        f'<div class="ribbon" role="note"><b class="badge" aria-hidden="true">{E(badge)}</b>'
        f'<span><b>Direction {E(badge)}: {E(dname)}.</b> Mockup, not the built site.</span>'
        f'<span class="spacer"></span><a href="{root}index.html">{E(back_label)}</a></div>'
    )
    footer_label = "Model Vibe Check" if production else "vibecheck.semanticmachines.fyi (planned)"
    return f'''<!doctype html>
<html lang="en-GB">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)} · Model Vibe Check{qualifier}</title>
<meta name="color-scheme" content="light dark">
{THEME_PREPAINT}
<style>{BASE_CSS}{css}</style></head>
<body>
<a class="skip" href="#main">Skip to content</a>
{ribbon}
<header class="hdr" role="banner"><a class="brand" href="index.html"><span class="logo">{ic("check")}</span>Model Vibe Check</a>
<nav class="nav" aria-label="Main">{nav_html}</nav>
<div class="tools"><button class="btn" type="button" data-open="#search-dialog" aria-label="Search (press /)">{ic("search")}<span class="lbl-s">Search</span></button><button class="btn" type="button" id="theme-btn">{ic("theme")}<span class="lbl">System</span></button></div></header>
<main id="main">{body}</main>
<footer class="ftr"><span>{footer_label}</span><span class="spacer"></span><a href="{E(DATAPOINTS_URL)}">Model Data Points: speed and energy {ic("ext")}</a><button class="btn" type="button" data-open="#keys-dialog">{ic("keyboard")}Keyboard keys</button></footer>
{search_dialog(search_groups)}{KEYS_DIALOG}{extra_dialogs}
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script>{COMMON_JS}</script>
</body></html>'''

DATAPOINTS_URL = "https://datapoints.semanticmachines.fyi/"
