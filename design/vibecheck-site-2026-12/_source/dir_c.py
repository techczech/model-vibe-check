"""Direction C: matrix first. The model x test grid is home; galleries sit behind the cells."""
from html import escape as E
import collections
import data as D
from ui import ic, page, where_chip, WHERE_ICON, KIND_ICON, DATAPOINTS_URL
import parts as P

CSS = P.tokens(
    {"bg": "#f6f7f9", "surface": "#ffffff", "ink": "#0f1729", "muted": "#475467", "line": "#cfd5de", "link": "#124fb8", "link-h": "#0b3a8c",
     "accent": "#175cd3", "accent-soft": "#e6eefc", "on-accent": "#ffffff", "focus": "#b54708", "hatch": "#c9d0db", "overlay": "rgba(10,15,30,.55)",
     "ribbon-bg": "#175cd3", "ribbon-ink": "#ffffff", "tried": "#fdebc8", "tried-ink": "#6a3d00", "na": "#e6e9ef",
     "sans": "ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,sans-serif", "mono": "ui-monospace,SFMono-Regular,Menlo,monospace",
     **P.CAT_LIGHT, **P.SCORE_TOKENS_L},
    {"bg": "#0b0f17", "surface": "#121826", "ink": "#e8edf7", "muted": "#9ba7bd", "line": "#2a3347", "link": "#8fb7ff", "link-h": "#bfd5ff",
     "accent": "#7fb0ff", "accent-soft": "#17233c", "on-accent": "#08142a", "focus": "#ffbd6e", "hatch": "#2a3347", "overlay": "rgba(0,0,0,.65)",
     "ribbon-bg": "#7fb0ff", "ribbon-ink": "#08142a", "tried": "#3d3014", "tried-ink": "#f3cf7d", "na": "#1d2536", **P.CAT_DARK, **P.SCORE_TOKENS_D},
) + P.PLAIN_TABLE_CSS + """
.wrap{max-width:96rem;margin:0 auto;padding:1rem}
h1{font-size:2.1rem}
.sub{color:var(--muted);max-width:52rem;margin:.3rem 0 .8rem}
.legend{display:flex;gap:.5rem 1.2rem;flex-wrap:wrap;align-items:center;margin:.6rem 0}
.sw{display:inline-flex;gap:.4rem;align-items:center}
.sw i{display:inline-block;width:1.6rem;height:1.2rem;border-radius:.25rem;border:1px solid var(--line)}
.sw .f{background:var(--accent-soft);border-color:var(--accent)}
.sw .t{background:var(--tried);border-color:#c28a1a}
.sw .n{background:var(--na)}
.sw .z{background:repeating-linear-gradient(135deg,transparent 0 5px,var(--hatch) 5px 7px)}
.toolbar{display:flex;gap:.6rem 1rem;flex-wrap:wrap;align-items:center;margin:.8rem 0}
.toolbar select,.toolbar input[type=search]{font:inherit;padding:.3rem .5rem;border:1px solid var(--line);border-radius:.4rem;background:var(--surface);color:var(--ink)}
.counts{display:flex;gap:.5rem;flex-wrap:wrap}
.counts .k{border:1px solid var(--line);background:var(--surface);border-radius:.6rem;padding:.25rem .7rem;display:flex;gap:.4rem;align-items:baseline}
.counts .k b{font-family:var(--mono);font-size:1.3rem}
.mwrap{overflow:auto;border:1px solid var(--line);border-radius:.7rem;background:var(--surface);max-height:80vh}
table.mx.hm{min-width:60rem}
table.mx{border-collapse:separate;border-spacing:0;width:100%;min-width:68rem}
table.mx th,table.mx td{border-bottom:1px solid var(--line);border-right:1px solid var(--line);padding:.35rem .6rem;vertical-align:middle}
table.mx thead th{position:sticky;top:0;background:var(--surface);z-index:2;vertical-align:bottom;border-bottom:2px solid var(--ink)}
table.mx thead th a{display:flex;flex-direction:column;gap:.1rem;text-decoration:none;color:var(--ink)}
table.mx thead th a:hover{color:var(--link)}
table.mx thead .when{color:var(--muted);font-weight:400}
table.mx tbody th{position:sticky;left:0;background:var(--surface);z-index:1;min-width:14rem;font-weight:600}
table.mx thead th:first-child{left:0;z-index:3}
table.mx tr.fam th{background:var(--bg);color:var(--muted);text-transform:none;position:sticky;left:0}
table.mx tr.fam th a{color:var(--ink)}
table.mx tr.fam td{background:var(--bg)}
td.c{min-width:8.6rem;font-family:var(--sans)}
td.c a{display:flex;gap:.35rem;align-items:center;text-decoration:none;color:var(--ink);padding:.1rem 0}
td.c.has{background:var(--accent-soft)}
td.c.has a:hover{text-decoration:underline}
td.c.part{background:linear-gradient(90deg,var(--accent-soft) 70%,var(--tried))}
td.c.tried{background:var(--tried);color:var(--tried-ink)}
td.c.tried a{color:var(--tried-ink)}
td.c.na{background:var(--na);color:var(--muted)}
td.c.z{background:repeating-linear-gradient(135deg,transparent 0 7px,var(--hatch) 7px 9px);color:var(--muted)}
tr[hidden]{display:none}
.band{display:flex;gap:1rem;flex-wrap:wrap;margin:1.2rem 0}
.band .box{background:var(--surface);border:1px solid var(--line);border-radius:.7rem;padding:.8rem 1rem;flex:1;min-width:16rem}
.band h2{font-size:1.25rem;margin-bottom:.3rem}
/* bicycle matrix */
.bm td.thumbcell{min-width:11rem;padding:.4rem;text-align:center}
.bm td.thumbcell button{display:block;width:100%;max-width:12rem;margin:0 auto;border:1px solid var(--line);border-radius:.4rem;background:#fff;padding:0;cursor:pointer}
.bm td.thumbcell img{width:100%;aspect-ratio:4/3;object-fit:contain;display:block}
.bm td.thumbcell .cap{display:block;color:var(--muted);margin-top:.15rem}
.bm .nofill{padding:1.2rem .4rem;border:1px dashed #c28a1a;border-radius:.4rem;background:var(--tried);color:var(--tried-ink)}
.bm td.notrun{height:4rem;background:repeating-linear-gradient(135deg,transparent 0 7px,var(--hatch) 7px 9px);color:var(--muted);text-align:center}
/* check matrix */
.hm td{text-align:center;font-family:var(--mono);font-size:1.15rem;padding:.7rem .6rem}
.hm td a{display:block;text-decoration:none;color:var(--ink);font-weight:700}
.hm td.best a::after{content:" best";font-family:var(--sans);font-weight:400;color:var(--muted)}
.cmp{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:.8rem;margin:.6rem 0 1.2rem}
figure.quote{margin:0;background:var(--surface);border:1px solid var(--line);border-radius:.7rem;padding:.7rem .8rem;display:flex;flex-direction:column;gap:.4rem}
figure.quote blockquote{margin:0;white-space:pre-wrap}
.rev{list-style:none;padding:0;margin:.5rem 0 1rem;display:grid;gap:.4rem}
.rev li{display:grid;grid-template-columns:12rem 1fr 7rem;gap:.8rem;align-items:center;background:var(--surface);border:1px solid var(--line);border-radius:.5rem;padding:.35rem .7rem}
.rev code{font-family:var(--mono)}
.rev .ok .state{color:var(--c-spark)}.rev .bad .state{color:#b3261e}
:root[data-theme=dark] .rev .bad .state{color:#ff9d8f}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]) .rev .bad .state{color:#ff9d8f}}
.ph{border:1px dashed var(--line);border-radius:.8rem;padding:1rem;background:var(--surface)}
h2.sec{font-size:1.6rem;margin:1.8rem 0 .5rem}
.cellout{margin:.4rem 0 1rem}
/* phone: each row becomes a block; cells that were not run collapse into one line */
@media (max-width:48rem){
 .mwrap{max-height:none;border:0;background:none}
 table.mx.hm{min-width:0}
 table.mx,table.mx tbody,table.mx tr,table.mx td,table.mx th{display:block;min-width:0;width:100%}
 table.mx thead{position:absolute;left:-999px}
 table.mx tbody th{position:static;border:0;padding:.5rem .7rem 0;background:none}
 table.mx tr:not(.fam){background:var(--surface);border:1px solid var(--line);border-radius:.7rem;margin:0 0 .6rem;padding-bottom:.3rem}
 table.mx tr.fam{margin-top:.8rem}
 table.mx tr.fam td{display:none}
 table.mx td.c{border:0;padding:.2rem .7rem;min-width:0}
 table.mx td.c::before{content:attr(data-label) ": ";font-weight:700;margin-right:.3rem}
 table.mx td.c.z{display:none}
 table.mx tr[data-nr]::after{content:attr(data-nr) " tests not run";display:block;padding:.1rem .7rem;color:var(--muted)}
 .bm tr{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));padding-bottom:.4rem}
 .bm tbody th{grid-column:1/-1}
 .bm td{padding:.3rem;border:0}
 .bm td.thumbcell{min-width:0}
 .bm tr::after{display:none}
 .bm td.notrun{display:block;font-size:1rem}
 .hm td{text-align:left;font-size:1.05rem;padding:.2rem .7rem}
 .hm td::before{content:attr(data-label) ": ";font-weight:700;font-family:var(--sans)}
 .rev li{grid-template-columns:1fr}
}
"""

NAV = [("matrix", "Matrix", "index.html", "grid"), ("tests", "Tests", "bicycle.html", "image"),
       ("models", "Models", "family-qwen.html", "cpu"), ("checks", "Checks", "check-spark-dec-2026.html", "compare")]

def wrap(fname, title, body, active, extra=""):
    return page("C", fname, title, body, CSS, NAV, active, P.SEARCH_GROUPS, "C", "matrix first", extra_dialogs=extra)

DETAIL_DIALOG = f'''<dialog id="detail-dialog" aria-labelledby="dlg-title"><div class="dlg-h"><b class="dlg-title" id="dlg-title">Result</b><button class="btn" data-close type="button">{ic("x")}Close</button></div><div class="dlg-b"></div></dialog>'''

TEST_HREF = {"bike": "bicycle.html", "cz": "stub.html", "gv": "stub.html", "vibe-jul": "stub.html", "vibe-dec": "check-spark-dec-2026.html", "vid-dec": "check-spark-dec-2026.html#video", "agent": "check-spark-dec-2026.html#agent"}
FAM_HREF = {"Qwen": "family-qwen.html"}

def cell(r, t):
    c = r["cells"].get(t["key"])
    lab = E(t["short"])
    if not c:
        return f'<td class="c z" data-label="{lab}"><span class="state">{ic("minus")}not run</span></td>'
    kind, text = c
    href = TEST_HREF[t["key"]]
    if kind == "n":
        return f'<td class="c has" data-label="{lab}"><a href="{href}">{ic("check")}{E(text)}</a></td>'
    if kind == "part":
        return f'<td class="c part" data-label="{lab}"><a href="{href}">{ic("check")}{E(text)}</a></td>'
    if kind == "fail":
        return f'<td class="c tried" data-label="{lab}"><a href="{href}">{ic("x")}{E(text)}</a></td>'
    return f'<td class="c na" data-label="{lab}"><span class="state">{ic("minus")}{E(text)}</span></td>'

def matrix_table(rows, with_fam=True):
    head = "".join(f'<th scope="col"><a href="{TEST_HREF[t["key"]].split("#")[0]}"><span class="state">{ic(KIND_ICON[t["kind"]])}{E(t["short"])}</span><span class="when">{E(t["when"])}</span></a></th>' for t in D.TESTS)
    out = [f'<table class="mx"><thead><tr><th scope="col">Model</th>{head}</tr></thead><tbody>']
    last = None
    for r in rows:
        if with_fam and r["family"] != last:
            last = r["family"]
            n = sum(1 for x in rows if x["family"] == last)
            fl = f'<a href="{FAM_HREF[last]}">{E(last)}</a>' if last in FAM_HREF else E(last)
            out.append(f'<tr class="fam" data-family="{E(last)}"><th scope="rowgroup" colspan="{len(D.TESTS) + 1}">{fl} <span class="muted">· {n} model{"s" if n > 1 else ""}</span></th></tr>')
        nr = sum(1 for t in D.TESTS if t["key"] not in r["cells"])
        out.append(f'<tr data-family="{E(r["family"])}" data-nr="{nr}"><th scope="row">{E(r["name"])}</th>{"".join(cell(r, t) for t in D.TESTS)}</tr>')
    out.append("</tbody></table>")
    return "".join(out)

def home():
    C = D.CELLS
    fams = []
    for r in D.MATRIX:
        if r["family"] not in fams:
            fams.append(r["family"])
    opts = "".join(f'<option value="{E(f)}">{E(f)}</option>' for f in fams)
    body = f'''<div class="wrap"><h1>{D.N_MODELS} models by {len(D.TESTS)} tests</h1>
<p class="sub">Each filled cell opens the outputs for that model on that test. Cells with nothing yet say “not run”: {C["notrun"]} of {C["total"]} pairs.</p>
<div class="counts"><span class="k"><b>{D.OUTPUTS["total"]}</b> outputs</span><span class="k"><b>{C["filled"]}</b> pairs with results</span><span class="k"><b>{C["failed"]}</b> tried, nothing usable</span><span class="k"><b>{C["na"]}</b> cannot take the input</span><span class="k"><b>{C["notrun"]}</b> not run</span></div>
<div class="legend" aria-label="Legend"><span class="sw"><i class="f"></i>has outputs</span><span class="sw"><i class="t"></i>tried, nothing usable</span><span class="sw"><i class="n"></i>cannot take this input</span><span class="sw"><i class="z"></i>not run</span></div>
<div class="toolbar"><label>Family <select id="fam"><option value="">All families</option>{opts}</select></label><label><input type="checkbox" id="hide0"> Only the four December 2026 Spark models</label><span><b id="shown">{D.N_MODELS}</b> of {D.N_MODELS} models</span><a class="btn" href="check-spark-dec-2026.html">{ic("compare")}Latest check: Spark, Dec 2026</a></div>
<div class="mwrap" tabindex="0" aria-label="Model by test matrix, scrolls sideways inside this box">{matrix_table(D.MATRIX)}</div>
<div class="band"><div class="box"><h2>{ic("image")} Galleries</h2><p style="margin:0">Click a column heading for every output on that test, or a family name for its line of models. Click a model for everything it has run, with the setup on each result.</p></div>
<div class="box"><h2>{ic("compare")} Checks</h2><p style="margin:0">A check is a curated comparison with a short written answer. It points at cells in this matrix. <a href="check-spark-dec-2026.html">Spark comparison, December 2026</a> uses the four Dec 2026 rows.</p></div>
<div class="box"><h2>{ic("server")} Speed and energy</h2><p style="margin:0">Hard numbers live in <a href="{DATAPOINTS_URL}">Model Data Points {ic("ext")}</a>; this site links to them.</p></div></div></div>
<script>(function(){{var f=document.getElementById('fam'),h=document.getElementById('hide0'),s=document.getElementById('shown');var recent=['Qwen 3.8 27B','Qwen 4 35B-A3B','Inkling 2 Mini 26B-A5B','Gemma 4 31B'];
function go(){{var n=0;document.querySelectorAll('table.mx tbody tr').forEach(function(tr){{var fam=tr.getAttribute('data-family');var ok=!f.value||fam===f.value;if(ok&&h.checked&&!tr.classList.contains('fam')){{var nm=tr.querySelector('th').textContent;ok=recent.indexOf(nm)>=0}}
if(tr.classList.contains('fam')){{tr.hidden=!ok||h.checked&&['Qwen','Inkling','Gemma'].indexOf(fam)<0}}else{{tr.hidden=!ok;if(ok)n++}}}});s.textContent=n}}
f.addEventListener('change',go);h.addEventListener('change',go)}})();</script>'''
    return wrap("index.html", "Matrix", body, "matrix")

BIKE_ROWS = [  # model, [(setting, id)]
]

def bicycle():
    models = []
    for c in D.BICYCLE:
        if c["name"] not in models:
            models.append(c["name"])
    order = ["Claude Fable 5.1", "Claude Opus 5.5", "Claude Sonnet 5.5", "Claude Haiku 5.5", "Gemini 2.5 Flash", "Gemini 2.5 Flash-Lite", "Gemini 2.5 Pro",
             "Gemini 3.1 Flash-Lite", "Gemini 3.1 Pro preview", "Gemini 3.5 Flash", "Gemini 3.8 Flash", "GPT-6 Astra", "GLM 5.3", "GLM 5.3 Flash",
             "Muse Spark 1.3", "Muse Wonder", "Muse Wonder Full"]
    settings = ["off", "low", "high"]
    rows = []
    for n in order:
        cs = {c["effort"]: c for c in D.BICYCLE if c["name"] == n}
        tds = []
        for s in settings:
            c = cs.get(s)
            if not c:
                tds.append(f'<td class="notrun" data-label="effort {s}">not run</td>')
            elif c["img"]:
                t = P.bike_title(c)
                tds.append(f'<td class="thumbcell" data-card data-label="effort {s}"><button type="button" data-detail="{E(t)}" aria-label="Open {E(t)}"><img loading="lazy" src="../assets/{c["img"]}" alt="SVG bicycle by {E(n)} at effort {s}"></button><span class="cap">{E(c["round_label"])}</span><div class="detail" hidden>{P.bike_detail(c)}</div></td>')
            else:
                t = P.bike_title(c)
                tds.append(f'<td class="thumbcell" data-card data-label="effort {s}"><button type="button" class="nofill" data-detail="{E(t)}">{ic("x")}<br>Ran, no SVG<br>after {c["attempts"]} attempts</button><span class="cap">{E(c["round_label"])}</span><div class="detail" hidden>{P.bike_detail(c)}</div></td>')
        any_c = next(iter(cs.values()))
        rows.append(f'<tr data-nr="{sum(1 for s in settings if s not in cs)}"><th scope="row">{E(n)}<br><span class="muted" style="font-weight:400">{where_chip(any_c["where"])}</span></th>{"".join(tds)}</tr>')
    body = f'''<div class="wrap" data-wall><p class="muted" style="margin:0">Test · Drawing · <a href="index.html">back to the matrix</a></p><h1>Bicycle drawing</h1>
<p class="sub">Prompt, typo kept: <code class="mono">{E(D.BICYCLE_PROMPT)}</code> Rows are models, columns are the effort setting each was run at. Not every model was run at every setting, and the grid shows which were not. Nothing is ranked.</p>
<div class="counts"><span class="k"><b>{len(D.BICYCLE)}</b> results</span><span class="k"><b>{sum(1 for c in D.BICYCLE if c["img"])}</b> drawn</span><span class="k"><b>{sum(1 for c in D.BICYCLE if not c["img"])}</b> no SVG</span><span class="k"><b>{len(order)}</b> models</span><span class="k"><b>{len(order) * 3 - len(D.BICYCLE)}</b> model and setting pairs not run</span></div>
<div class="legend"><span class="sw"><i class="f"></i>drawn</span><span class="sw"><i class="t"></i>ran, no SVG returned</span><span class="sw"><i class="z"></i>not run</span><span class="chip not-run">{ic("server")}Local models (Spark, Mac): not run on this test</span></div>
<div class="mwrap" tabindex="0" aria-label="Bicycle drawings by model and effort"><table class="mx bm"><thead><tr><th scope="col">Model and where it ran</th><th scope="col">Effort off</th><th scope="col">Effort low</th><th scope="col">Effort high</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
<p class="muted" style="margin-top:.8rem">Effort is how much the model was allowed to think before answering. Click a drawing for the setup record: route, engine, tokens, cost, attempts and date.</p></div>'''
    return wrap("bicycle.html", "Bicycle drawing", body, "tests", DETAIL_DIALOG)

def family_qwen():
    s = D.SPARK
    def sc(k): return s["quality"][k]
    cols = [("Vibe pack, thinking off / on", "vibe"), ("Video questions", "vid"), ("Agent tasks", "agent"), ("Speed", "speed"), ("Bicycle", "bike"), ("Czech speech", "cz"), ("Vibe run (Jul)", "vj")]
    def tdh(inner, cls="has"): return f'<td class="c {cls}">{inner}</td>'
    nr = '<td class="c z"><span class="state">' + ic("minus") + 'not run</span></td>'
    q38 = [tdh(f'<a href="check-spark-dec-2026.html">{sc("qwen38")[0]:.2f} / {sc("qwen38")[1]:.2f}</a>'), nr, tdh(f'<a href="check-spark-dec-2026.html#agent">{s["agent"]["qwen38"][0]} pass</a>'),
           tdh(f'<a href="{DATAPOINTS_URL}">{s["speed"]["qwen38"][0]} tok/s {ic("ext")}</a>'), nr, nr, nr]
    q4 = [tdh(f'<a href="check-spark-dec-2026.html">{sc("qwen4")[0]:.2f} / {sc("qwen4")[1]:.2f}</a>'), tdh('<a href="check-spark-dec-2026.html#video">31/36 native, 6 runs</a>'), tdh(f'<a href="check-spark-dec-2026.html#agent">{s["agent"]["qwen4"][0]} pass</a>'),
          tdh(f'<a href="{DATAPOINTS_URL}">{s["speed"]["qwen4"][0]} tok/s {ic("ext")}</a>'), nr, '<td class="c na"><span class="state">' + ic("minus") + 'no audio input</span></td>', nr]
    old = '<td class="c z" colspan="7"><span class="state">' + ic("minus") + 'Qwen 3.5 and earlier: no results recorded yet. The family page keeps their rows so a gap is visible, not hidden.</span></td>'
    import re as _re
    def lab(lst):
        out = []
        for i, h in enumerate(lst):
            out.append(h.replace("<td class", f'<td data-label="{E(cols[i][0])}" class', 1))
        return out
    q38, q4 = lab(q38), lab(q4)
    head = "".join(f'<th scope="col">{E(c)}</th>' for c, _ in cols)
    body = f'''<div class="wrap"><p class="muted" style="margin:0">Model family · <a href="index.html">back to the matrix</a></p><h1>Qwen</h1>
<p class="sub">The Qwen line as far as this site has run it: 3.8 and 4. One run, the December 2026 Spark comparison, covers both. Each row is a model; each column a test.</p>
<div class="counts"><span class="k"><b>2</b> models</span><span class="k"><b>1</b> run</span><span class="k"><b>3</b> of 7 tests</span><span class="k"><b>2</b> generations with results</span></div>
<div class="mwrap" style="max-height:none"><table class="mx hm" ><thead><tr><th scope="col">Model and setup</th>{head}</tr></thead><tbody>
<tr><th scope="row">Qwen 4 35B-A3B<br><span class="muted" style="font-weight:400">Spark · Ollama 0.40.21 · Q4_K_M · 5 Dec 2026</span></th>{"".join(q4).replace("<td class", "<td style='font-family:var(--sans);font-size:1rem' class")}</tr>
<tr><th scope="row">Qwen 3.8 27B<br><span class="muted" style="font-weight:400">Spark · Ollama 0.40.21 · Q4 · 5 Dec 2026</span></th>{"".join(q38).replace("<td class", "<td style='font-family:var(--sans);font-size:1rem' class")}</tr>
<tr><th scope="row">Earlier generations</th>{old}</tr></tbody></table></div>
<h2 class="sec">Same prompt, both generations</h2>
<p>Rilke title, thinking on. Qwen 4 weighed both readings of “nicht müssen” and chose “must not”; Qwen 3.8 gave “You need not understand life”. The judge marked Qwen 3.8 right and Qwen 4 0.25.</p>
<div class="cmp">{"".join(P.rilke_cards("on").split("</figure>")[i] + "</figure>" for i in (0, 2))}</div>
<p>Letter reversal, thinking off: both got the 12-letter string wrong; both got it right with thinking on. <a href="stub.html">Every Qwen output</a> · <a href="{DATAPOINTS_URL}">speed and energy {ic("ext")}</a></p></div>'''
    return wrap("family-qwen.html", "Qwen family", body, "models")

def check():
    s = D.SPARK
    ks = ["qwen4", "inkling", "qwen38", "gemma4"]
    cols = [  # label, getter, best: max/min, scale 0..1
        ("Tokens a second", lambda k: s["speed"][k][0], "max", 60.6, "{:.1f}", "check-spark-dec-2026.html#speed"),
        ("Quality, thinking off", lambda k: s["quality"][k][0], "max", 1.0, "{:.2f}", "check-spark-dec-2026.html#quality"),
        ("Quality, thinking on", lambda k: s["quality"][k][1], "max", 1.0, "{:.2f}", "check-spark-dec-2026.html#quality"),
        ("Agent runs passing, of 36", lambda k: int(s["agent"][k][0].split("/")[0]), "max", 36, "{}", "check-spark-dec-2026.html#agent"),
        ("Median minutes a task", lambda k: float(s["agent"][k][2]), "min", 4, "{}", "check-spark-dec-2026.html#agent"),
    ]
    vid = {"qwen4": ("31/36", 31), "gemma4": ("30/36", 30)}
    head = "".join(f'<th scope="col">{E(c[0])}</th>' for c in cols) + '<th scope="col">Video, best of on (36 questions)</th>'
    best = {c[0]: (max if c[2] == "max" else min)(c[1](k) for k in ks) for c in cols}
    rows = []
    for k in ks:
        tds = []
        for c in cols:
            v = c[1](k)
            frac = v / c[3] if c[2] == "max" else 1 - v / c[3]
            tds.append(f'<td data-label="{E(c[0])}" class="{"best" if v == best[c[0]] else ""}" style="background:color-mix(in srgb,var(--accent) {int(max(0.08, frac) * 42)}%,var(--surface))"><a href="{c[5]}">{c[4].format(v)}</a></td>')
        if k in vid:
            tds.append(f'<td data-label="Video" style="background:color-mix(in srgb,var(--accent) 34%,var(--surface))"><a href="#video">{vid[k][0]}</a></td>')
        else:
            tds.append('<td data-label="Video" class="not-run"><span class="state" style="font-family:var(--sans);font-size:1rem">not run</span></td>')
        m = D.MODEL[k]
        rows.append(f'<tr><th scope="row">{E(m["name"])}<br><span class="muted" style="font-weight:400">{E(m["quant"])}</span></th>{"".join(tds)}</tr>')
    vrows = "".join(f'<tr><th scope=row>{E(a)}</th><td>{E(b)}</td><td>{E(c)}</td><td>{E(d)}</td></tr>' for a, b, c, d in s["video"])
    arows = "".join(f'<tr><th scope=row>{E(D.MODEL[k]["name"])}</th><td>{v[0]}</td><td>{v[1]}</td><td>{v[2]}</td><td>{v[3]}</td></tr>' for k, v in sorted(s["agent"].items(), key=lambda kv: -int(kv[1][0].split("/")[0])))
    body = f'''<div class="wrap"><p class="muted" style="margin:0">Check · 5–6 Dec 2026 · <a href="index.html">back to the matrix</a></p><h1>Spark comparison, December 2026</h1>
<p class="sub">Four models on one DGX Spark. Qwen 4 is fastest (60.6 tokens a second, 2.6 times Gemma 4) and scored below Gemma 4 and Inkling 2 Mini on the quality pack. Each number links to the outputs behind it.</p>
<div class="legend"><span class="sw"><i class="f"></i>darker blue is better on that measure</span><span class="sw"><i class="z"></i>not run</span><span class="chip">{ic("server")}Spark · Ollama 0.40.21 · Q4 builds · 5–6 Dec 2026</span></div>
<div class="mwrap" style="max-height:none"><table class="mx hm" ><thead><tr><th scope="col">Model</th>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>
<p class="muted" style="margin-top:.6rem">Inkling 2 Mini and Qwen 3.8 were not given the video questions. Energy per answer and first-token time are in <a href="{DATAPOINTS_URL}">Model Data Points {ic("ext")}</a>. The agent task <i>task-log-messy-session</i> has a defective check and is not meaningful for any model.</p>
<h2 class="sec" id="quality">Open a cell: the same prompt, four answers</h2>
<p>Rilke title, thinking on: “{E(D.RILKE_PROMPT)}”. Scores are the judge’s mark on “nicht müssen”.</p><div class="cmp cellout">{P.rilke_cards("on")}</div>
<h2 class="sec">Reverse twelve letters, thinking off</h2><p>Correct answer <code class="mono">{D.REV_TARGET}</code>.</p><ul class="rev">{P.rev_cells("off")}</ul>
<h2 class="sec" id="video">Video questions</h2><div class="tablewrap"><table class="plain"><thead><tr><th>Model</th><th>How the video went in</th><th>Off</th><th>On</th></tr></thead><tbody>{vrows}</tbody></table></div>
<p class="muted">36 questions is too few to separate 30 from 29 or 31.</p>
<h2 class="sec" id="agent">Agent tasks</h2><p>18 tasks, two runs each, per model. “Passing” means every mechanical check passed; no check judges design quality.</p><div class="tablewrap"><table class="plain"><thead><tr><th>Model</th><th>Runs passing every check</th><th>Mean check pass</th><th>Median minutes a task</th><th>Cut off / non-zero exit</th></tr></thead><tbody>{arows}</tbody></table></div>
<h2 class="sec" id="speed">Speed</h2><p>Numbers live in <a href="{DATAPOINTS_URL}">Model Data Points {ic("ext")}</a>.</p>
<h2 class="sec" id="design">Front-end design briefs</h2>{P.design_block()}</div>'''
    return wrap("check-spark-dec-2026.html", "Spark comparison, Dec 2026", body, "checks")

def stub():
    return wrap("stub.html", "Page in the built site", P.stub_body("c"), "matrix")

def all_pages():
    return {"index.html": home(), "bicycle.html": bicycle(), "family-qwen.html": family_qwen(), "check-spark-dec-2026.html": check(), "stub.html": stub()}
