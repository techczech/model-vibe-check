"""Direction A: gallery first (the wall)."""
from html import escape as E
import collections
import data as D
from ui import ic, page, where_chip, WHERE_ICON, KIND_ICON, DATAPOINTS_URL
import parts as P

CSS = P.tokens(
    {"bg": "#f3f6f6", "surface": "#ffffff", "ink": "#122120", "muted": "#475a58", "line": "#cdd8d7", "link": "#0a5d58", "link-h": "#063f3b",
     "accent": "#0b7a75", "accent-soft": "#dcefed", "on-accent": "#ffffff", "focus": "#1d5fb4", "hatch": "#c3cfce", "overlay": "rgba(10,25,24,.55)",
     "ribbon-bg": "#122120", "ribbon-ink": "#f3f6f6", "sans": "ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,sans-serif", "mono": "ui-monospace,SFMono-Regular,Menlo,monospace",
     **P.CAT_LIGHT, **P.SCORE_TOKENS_L},
    {"bg": "#0d1514", "surface": "#152120", "ink": "#e7f1f0", "muted": "#9fb5b2", "line": "#2a3b39", "link": "#6fd6cc", "link-h": "#a7ece5",
     "accent": "#4fd1c5", "accent-soft": "#1c3532", "on-accent": "#06201d", "focus": "#8cc2ff", "hatch": "#2a3b39", "overlay": "rgba(0,0,0,.65)",
     "ribbon-bg": "#e7f1f0", "ribbon-ink": "#0d1514", **P.CAT_DARK, **P.SCORE_TOKENS_D},
) + P.PLAIN_TABLE_CSS + """
.layout{display:grid;grid-template-columns:17rem minmax(0,1fr);gap:1.5rem;padding:1rem;max-width:96rem;margin:0 auto}
.rail{align-self:start;position:sticky;top:.5rem}
.rail details{border:1px solid var(--line);border-radius:.6rem;background:var(--surface);margin-bottom:.6rem}
.rail summary{cursor:pointer;padding:.5rem .8rem;font-weight:700;list-style:none;display:flex;align-items:center;gap:.4rem}
.rail summary::-webkit-details-marker{display:none}
.rail ul{list-style:none;margin:0;padding:0 .8rem .6rem}
.rail li label{display:flex;align-items:center;gap:.5rem;padding:.2rem 0;cursor:pointer}
.rail li .n{margin-left:auto;font-family:var(--mono);color:var(--muted)}
.rail input{width:1.1rem;height:1.1rem;accent-color:var(--accent)}
.rail .zero label{color:var(--muted)}
.rail .zero .n{background:repeating-linear-gradient(135deg,transparent 0 5px,var(--hatch) 5px 7px);padding:0 .3rem;border-radius:.2rem}
.rail-toggle{display:none}
.top h1{font-size:2.1rem}
.top .sub{color:var(--muted);margin:.4rem 0 .8rem;max-width:46rem}
.counts{display:flex;gap:.6rem;flex-wrap:wrap;margin:.2rem 0 .9rem}
.counts .k{border:1px solid var(--line);background:var(--surface);border-radius:.6rem;padding:.35rem .8rem;display:flex;align-items:baseline;gap:.4rem}
.counts .k b{font-size:1.4rem;font-family:var(--mono)}
.coverage{border:1px dashed var(--line);border-radius:.6rem;padding:.55rem .8rem;margin-bottom:1rem;display:flex;gap:.6rem 1rem;flex-wrap:wrap;align-items:center;background:var(--surface)}
.bar{display:flex;align-items:center;gap:.8rem;margin:.4rem 0 .8rem;flex-wrap:wrap}
.bar select{font:inherit;padding:.3rem .5rem;border:1px solid var(--line);border-radius:.4rem;background:var(--surface);color:var(--ink)}
.wall{display:grid;grid-auto-flow:dense;grid-template-columns:repeat(auto-fill,minmax(15rem,1fr));gap:.9rem}
.card{background:var(--surface);border:1px solid var(--line);border-radius:.7rem;overflow:hidden;display:flex;flex-direction:column}
.card:hover,.card:has(:focus-visible){border-color:var(--accent);box-shadow:0 2px 10px rgba(0,0,0,.08)}
.card[hidden]{display:none}
.card .thumb{display:block;width:100%;border:0;padding:0;background:#fff;cursor:pointer;border-bottom:1px solid var(--line)}
.card .thumb img{display:block;width:100%;aspect-ratio:4/3;object-fit:contain}
.card .thumb.fail{aspect-ratio:4/3;display:grid;place-items:center;padding:1rem;text-align:center;background:var(--bg);color:var(--muted)}
.card .body{padding:.6rem .75rem .75rem;display:flex;flex-direction:column;gap:.35rem;flex:1}
.card h3{font-size:1.05rem}
.card .setup{color:var(--muted);margin:0}
.card .tags{display:flex;gap:.35rem;flex-wrap:wrap;margin-top:auto}
.card.text{grid-column:span 2}
.card .textbtn{display:block;text-align:left;width:100%;border:0;border-bottom:1px solid var(--line);background:var(--bg);padding:.75rem;cursor:pointer;flex:1}
.card.text .q{font-size:1.02rem;white-space:pre-wrap;display:-webkit-box;-webkit-line-clamp:7;-webkit-box-orient:vertical;overflow:hidden}
.card.ph{border-style:dashed}
.kind{display:inline-flex;gap:.3rem;align-items:center;font-weight:600}
.empty{padding:2rem;text-align:center;border:1px dashed var(--line);border-radius:.7rem}
.group-h{margin:1.4rem 0 .6rem;display:flex;align-items:center;gap:.6rem}
.fam-cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(17rem,1fr));gap:.9rem}
.gen{background:var(--surface);border:1px solid var(--line);border-radius:.7rem;padding:.8rem}
.gen h3{display:flex;justify-content:space-between;gap:.5rem;font-size:1.2rem;margin-bottom:.5rem}
.gen .mdl{padding:.5rem 0;border-top:1px solid var(--line)}
.gen .thumbs{display:grid;grid-template-columns:repeat(2,1fr);gap:.4rem;margin:.4rem 0}
.gen .thumbs figure{margin:0}.gen .thumbs img{width:100%;aspect-ratio:4/3;object-fit:contain;background:#fff;border:1px solid var(--line);border-radius:.4rem}
.gen .thumbs figcaption{color:var(--muted)}
.pillrow{display:flex;gap:.35rem;flex-wrap:wrap}
.pill{display:inline-flex;gap:.3rem;align-items:center;border:1px solid var(--line);border-radius:.4rem;padding:0 .5rem}
.pill.has{background:var(--accent-soft)}
.cmp{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:.8rem;margin:.5rem 0 1.6rem}
figure.quote{margin:0;background:var(--surface);border:1px solid var(--line);border-radius:.7rem;padding:.7rem .8rem;display:flex;flex-direction:column;gap:.4rem}
figure.quote blockquote{margin:0;white-space:pre-wrap}
.rev{list-style:none;padding:0;margin:0 0 1.5rem;display:grid;gap:.4rem}
.rev li{display:grid;grid-template-columns:12rem 1fr 7rem;gap:.8rem;align-items:center;background:var(--surface);border:1px solid var(--line);border-radius:.5rem;padding:.4rem .7rem}
.rev code{font-family:var(--mono);font-size:1.05rem}
.rev .ok .state{color:var(--c-spark)}.rev .bad .state{color:#b3261e}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]) .rev .bad .state{color:#ff9d8f}}
:root[data-theme=dark] .rev .bad .state{color:#ff9d8f}
.savedview{display:flex;gap:.6rem 1.2rem;flex-wrap:wrap;align-items:center;border:1px solid var(--line);background:var(--surface);border-radius:.7rem;padding:.7rem .9rem;margin:.8rem 0 1.4rem}
.sec{margin:1.8rem 0 .6rem;font-size:1.5rem}
@media (max-width:56rem){
 .layout{grid-template-columns:1fr}
 .rail{position:static}
 .rail-toggle{display:inline-flex}
 .rail-body[hidden]{display:none}
 .card.text{grid-column:span 1}
 .rev li{grid-template-columns:1fr}
 .wall{grid-template-columns:repeat(auto-fill,minmax(12.5rem,1fr))}
}
"""

NAV = [("wall", "Wall", "index.html", "grid"), ("tests", "Tests", "bicycle.html", "image"),
       ("models", "Models", "family-gemini.html", "cpu"), ("checks", "Checks", "check-spark-dec-2026.html", "compare")]

def wrap(fname, title, body, active, extra=""):
    return page("A", fname, title, body, CSS, NAV, active, P.SEARCH_GROUPS, "A", "gallery first", extra_dialogs=extra)

DETAIL_DIALOG = f'''<dialog id="detail-dialog" aria-labelledby="dlg-title"><div class="dlg-h"><b class="dlg-title" id="dlg-title">Result</b><button class="btn" data-close type="button">{ic("x")}Close</button></div><div class="dlg-b"></div></dialog>'''

def facet_group(name, key, items, open_=True):
    """items: (value, label, n, icon or None). n==0 shows as not run."""
    lis = []
    for v, label, n, icon in items:
        z = ' class="zero"' if n == 0 else ""
        dis = " disabled" if n == 0 else ""
        right = f'<span class="n">{n}</span>' if n else '<span class="n" title="Not run">not run</span>'
        lis.append(f'<li{z}><label><input type="checkbox" data-facet="{key}" value="{E(v)}"{dis}>{ic(icon) if icon else ""}<span>{E(label)}</span>{right}</label></li>')
    return f'<details{" open" if open_ else ""}><summary>{ic("filter")}{E(name)}</summary><ul>{"".join(lis)}</ul></details>'

# ---------- cards ----------
def attrs(test, family, where, model, setup_key="", date=""):
    return (f'data-card data-test="{test}" data-family="{E(family)}" data-where="{where}" data-model="{E(model)}" '
            f'data-sdesc="{P.sdesc(date) if date else ""}" data-sdate="{date}" data-sfamily="{E(family)}" data-smodel="{E(model)}"')

def bike_card(c):
    t = P.bike_title(c)
    thumb = (f'<button class="thumb" type="button" data-detail="{E(t)}" aria-label="Open {E(t)}"><img loading="lazy" src="../assets/{c["img"]}" alt="SVG bicycle by {E(c["name"])}"></button>'
             if c["img"] else
             f'<button class="thumb fail" type="button" data-detail="{E(t)}"><span>{ic("minus")}<br>Ran, no SVG returned<br><small></small></span></button>')
    if not c["img"]:
        thumb = thumb.replace("<small></small>", "").replace("Ran, no SVG returned", f'Ran, no SVG: output limit reached after {c["attempts"]} attempts')
    return f'''<article class="card" {attrs("bike", c["family"], c["where"], c["name"], date=c["date"])}>{thumb}
<div class="body"><h3>{E(t)}</h3><p class="setup">{E(P.bike_setup(c))}</p><div class="tags">{where_chip(c["where"])}<span class="chip">{ic("image")}Bicycle</span></div></div>
<div class="detail" hidden>{P.bike_detail(c)}</div></article>'''

def text_card(test, kind, family, where, model, title, setup, quote, date, tags_extra="", test_label="", href=""):
    return f'''<article class="card text" {attrs(test, family, where, model, date=date)}>
<button class="textbtn" type="button" data-detail="{E(title)}"><div class="q">{E(quote)}</div></button>
<div class="body"><h3>{E(title)}</h3><p class="setup">{E(setup)}</p><div class="tags">{where_chip(where)}<span class="chip">{ic(KIND_ICON[kind])}{E(test_label or kind)}</span>{tags_extra}</div></div><div class="detail" hidden><p>{E(quote)}</p><p class="muted">{E(setup)}</p></div></article>'''

def spark_text_card(key, think, item, test_label, title_extra, o):
    m = D.MODEL[key]
    return text_card("vibe-dec", "Language", m["family"], "spark", m["name"], f'{m["name"]}: {title_extra}',
                     P.spark_setup(key, think), D.trim(o["answer"], 520), "2026-12-05",
                     tags_extra=P.score_badge(o["headline"]), test_label=test_label)

def home_cards():
    bikes = {c["id"]: c for c in D.BICYCLE}
    pick = ["claude-opus-5-5--high--standard", "anthropic-claude-fable-5.1-high-04-sep-26", "google-gemini-3.8-flash-high-04-sep-26",
            "openai-gpt-6-astra-high-04-sep-26", "muse-spark-1.3--high--cli", "gemini-2.5-pro--high--standard",
            "z-ai-glm-5.3-flash-high-04-sep-26", "claude-sonnet-5-5--high--standard"]
    cards = [bike_card(bikes[i]) for i in pick[:4]]
    # rilke, think on
    for k in ("gemma4", "qwen4", "inkling"):
        cards.append(spark_text_card(k, "on", "rilke-en", "Rilke title", "Rilke title, thinking on", D.RILKE[(k, "on")]))
    cards += [bike_card(bikes[i]) for i in pick[4:6]]
    # czech
    cz = {s["name"]: s for s in D.CZ["services"]}
    for nm, fam, where in (("ElevenLabs Scribe", "Speech services", "api"), ("Deepgram Nova-2", "Speech services", "api")):
        t = cz[nm]["text"]
        line = P.first_line(t)
        cards.append(text_card("cz", "Speech", fam, where, nm, f"{nm}: Czech radio interview", "Cloud API · date not recorded", line + " …", "2020-01-01", test_label="Czech speech"))
    cards.append(f'''<article class="card" {attrs("agent", "Qwen|Inkling|Gemma", "spark", "four models", date="2026-12-06")}><a class="thumb" href="check-spark-dec-2026.html#design" style="display:block;border-bottom:1px solid var(--line)"><img src="../assets/design/frontend-landing-x01.jpg" alt="Driftglass landing page, attempt 1, model hidden" loading="lazy" style="width:100%;aspect-ratio:4/3;object-fit:cover;object-position:top;display:block"></a><div class="body"><h3>Landing-page brief, attempt 1 (model hidden)</h3><p class="setup">DGX Spark · Agent Lab · 5–6 Dec 2026</p><div class="tags">{where_chip("spark")}<span class="chip">{ic("bot")}Agent tasks</span></div></div></article>''')
    cards += [bike_card(bikes[i]) for i in pick[6:]]
    # gemma video scene
    sc = D.GV["screencast"]["scenes"][1]
    cards.append(text_card("gv", "Video", "Gemma", "mac", "Gemma 4 12B", "Gemma 4 12B: screencast scene breakdown",
                           "Mac M4 Max · LM Studio · Q4_K_M · 4 Jun 2026", f'{sc["title"]}. {sc["description"]}', "2026-06-04", test_label="Gemma video"))
    # July Rilke
    ritem = [i for c in D.VIBE["categories"] for i in c["items"] if "Rilke" in i["title"]][0]
    cards.append(text_card("vibe-jul", "Language", "Gemini", "api", "Gemini 3 Flash Preview", "Gemini 3 Flash Preview: Rilke title",
                           "Google API · 16 Jul 2026", D.trim(ritem["response"].replace("*", "").replace("#", ""), 520), "2026-07-16",
                           test_label="Rilke title"))
    # reversal strings
    return "".join(cards)

def facets_home():
    fam = collections.Counter()
    for c in D.BICYCLE: fam[c["family"]] += 1
    fam["Gemini"] += 71 + 1
    fam["Speech services"] += 4
    fam["Gemma"] += 2 + 84 + 36
    fam["Qwen"] += 83 + 84 + 72
    fam["Inkling"] += 84 + 36
    where = {"api": 91, "router": 5, "cli": 3, "spark": 479, "mac": 2}
    tests = [("bike", "Bicycle drawing", 23, "image"), ("cz", "Czech speech transcription", 5, "mic"), ("gv", "Gemma video understanding", 2, "video"),
             ("vibe-jul", "Vibe run, July (71 prompts)", 71, "message"), ("vibe-dec", "Vibe pack, December (42 items)", 335, "message"), ("agent", "Agent tasks, December", 144, "bot")]
    return (facet_group("Test", "test", tests) +
            facet_group("Model family", "family", [(f, f, n, None) for f, n in sorted(fam.items(), key=lambda x: -x[1])]) +
            facet_group("Where it ran", "where", [(k, D.WHERE_LABEL[k], where[k], WHERE_ICON[k]) for k in ("spark", "mac", "api", "router", "cli")]))

def home():
    O = D.OUTPUTS
    body = f'''<div class="layout"><aside class="rail" aria-label="Filters"><button class="btn rail-toggle" type="button" data-toggle=".rail-body" aria-expanded="true">{ic("filter")}Filters</button><div class="rail-body">
{facets_home()}<button class="btn" id="clear" type="button">{ic("x")}Clear filters</button></div></aside>
<div class="top"><h1>{O["total"]} outputs from {D.N_MODELS} models</h1>
<p class="sub">Read what each model produced for the same task, then check the scores. Every card shows where and how it ran.</p>
<div class="counts"><span class="k"><b>{D.N_MODELS}</b> models</span><span class="k"><b>6</b> tests</span><span class="k"><b>5</b> places they ran</span><span class="k"><b>1</b> check</span></div>
<div class="coverage">{ic("layers")}<span><b>Partial coverage.</b> {D.CELLS["filled"]} of {D.CELLS["total"]} model and test pairs have results; {D.CELLS["notrun"]} were not run. Greyed filter values with “not run” have nothing yet.</span><a href="check-spark-dec-2026.html">Latest check: Spark, Dec 2026</a></div>
<div class="bar"><span><b id="count">17</b> of 17 cards on this page shown (mockup filters the cards loaded here)</span>
<label>Sort <select id="sort"><option value="desc">Newest first</option><option value="family">Family</option><option value="model">Model</option></select></label></div>
<div class="wall" data-wall>{home_cards()}</div>
<p class="empty" id="empty" hidden>{ic("search")} No output matches these filters. Clear a filter or open the <a href="index.html">whole wall</a>.</p>
</div></div>'''
    return wrap("index.html", "Wall", body, "wall", DETAIL_DIALOG)

def bicycle():
    by = collections.Counter(c["where"] for c in D.BICYCLE)
    fam = collections.Counter(c["family"] for c in D.BICYCLE)
    rnd = collections.Counter(c["round_label"] for c in D.BICYCLE)
    eff = collections.Counter(c["effort"] for c in D.BICYCLE)
    ok = sum(1 for c in D.BICYCLE if c["img"])
    rail = (facet_group("Round", "round", [(r, r, n, "clock") for r, n in [("October 2026", rnd["October 2026"]), ("September 2026", rnd["September 2026"]), ("July 2026", rnd["July 2026"])]]) +
            facet_group("Model family", "family", [(f, f, n, None) for f, n in sorted(fam.items(), key=lambda x: -x[1])]) +
            facet_group("Where it ran", "where", [(k, D.WHERE_LABEL[k], by.get(k, 0), WHERE_ICON[k]) for k in ("spark", "mac", "api", "router", "cli")]) +
            facet_group("Effort setting", "effort", [(e, e, eff[e], None) for e in ("high", "low", "off")], open_=False))
    cards = []
    for c in D.BICYCLE:
        h = bike_card(c).replace('data-card ', f'data-card data-round="{E(c["round_label"])}" data-effort="{c["effort"]}" ', 1)
        cards.append(h)
    body = f'''<div class="layout"><aside class="rail" aria-label="Filters"><button class="btn rail-toggle" type="button" data-toggle=".rail-body" aria-expanded="true">{ic("filter")}Filters</button><div class="rail-body">{rail}<button class="btn" id="clear" type="button">{ic("x")}Clear filters</button></div></aside>
<div class="top"><p class="muted" style="margin:0 0 .3rem">Test · Drawing</p><h1>Bicycle drawing</h1>
<p class="sub">Prompt, typo kept: <code class="mono">{E(D.BICYCLE_PROMPT)}</code> Each card is the SVG exactly as the model returned it. Nothing here is ranked.</p>
<div class="counts"><span class="k"><b>{len(D.BICYCLE)}</b> results</span><span class="k"><b>{ok}</b> drawn</span><span class="k"><b>{len(D.BICYCLE) - ok}</b> no SVG</span><span class="k"><b>{len({c["name"] for c in D.BICYCLE})}</b> models</span><span class="k"><b>3</b> rounds</span></div>
<div class="coverage">{ic("layers")}<span><b>Not run on this test:</b> local models. The DGX Spark and the Mac have no bicycle results yet; the five Dec 2026 models were never asked to draw one.</span><span class="chip not-run">{ic("server")}DGX Spark: not run</span><span class="chip not-run">{ic("laptop")}Mac: not run</span></div>
<div class="bar"><span><b id="count">{len(D.BICYCLE)}</b> of {len(D.BICYCLE)} shown</span><label>Sort <select id="sort"><option value="desc">Newest first</option><option value="family">Family</option><option value="model">Model</option><option value="date">Oldest first</option></select></label></div>
<div class="wall" data-wall>{"".join(cards)}</div><p class="empty" id="empty" hidden>No result matches these filters.</p></div></div>'''
    return wrap("bicycle.html", "Bicycle drawing", body, "tests", DETAIL_DIALOG)

GEN_ORDER = [("2.0", ["Gemini 2.0 Pro Experimental"]), ("2.5", ["Gemini 2.5 Flash", "Gemini 2.5 Flash-Lite", "Gemini 2.5 Pro"]),
             ("3", ["Gemini 3 Flash Preview"]), ("3.1", ["Gemini 3.1 Flash-Lite", "Gemini 3.1 Pro preview"]),
             ("3.5", ["Gemini 3.5 Flash"]), ("3.8", ["Gemini 3.8 Flash"])]

def family_gemini():
    rows = {r["name"]: r for r in D.MATRIX}
    cols = []
    for gen, names in GEN_ORDER:
        mhtml = []
        for n in names:
            r = rows[n]
            thumbs = []
            for c in D.BICYCLE:
                if c["name"] == n:
                    if c["img"]:
                        thumbs.append(f'<figure><img loading="lazy" src="../assets/{c["img"]}" alt="Bicycle by {E(n)} at effort {c["effort"]}"><figcaption>effort {c["effort"]}</figcaption></figure>')
                    else:
                        thumbs.append(f'<figure><div class="not-run" style="aspect-ratio:4/3;display:grid;place-items:center;border:1px dashed var(--line);border-radius:.4rem;text-align:center">no SVG<br>effort {c["effort"]}</div><figcaption>effort {c["effort"]}</figcaption></figure>')
            pills = []
            for t in D.TESTS:
                cell = r["cells"].get(t["key"])
                if cell and cell[0] in ("n", "part"):
                    pills.append(f'<span class="pill has">{ic("check")}{E(t["short"])}</span>')
                elif cell and cell[0] == "fail":
                    pills.append(f'<span class="pill">{ic("x")}{E(t["short"])}: {E(cell[1])}</span>')
            nr = sum(1 for t in D.TESTS if t["key"] not in r["cells"])
            mhtml.append(f'<div class="mdl"><b>{E(n)}</b><div class="thumbs">{"".join(thumbs)}</div><div class="pillrow">{"".join(pills)}</div><p class="muted" style="margin:.3rem 0 0">Not run: {nr} of {len(D.TESTS)} tests</p></div>')
        cols.append(f'<section class="gen"><h3><span>Gemini {gen}</span><span class="muted">{len(names)} model{"s" if len(names) > 1 else ""}</span></h3>{"".join(mhtml)}</section>')
    # gap grid
    head = "".join(f'<th scope=col>{E(t["short"])}</th>' for t in D.TESTS)
    body_rows = []
    for gen, names in GEN_ORDER:
        tds = []
        for t in D.TESTS:
            n_has = sum(1 for n in names if rows[n]["cells"].get(t["key"], ("",))[0] in ("n", "part"))
            n_fail = sum(1 for n in names if rows[n]["cells"].get(t["key"], ("",))[0] == "fail")
            if n_has:
                tds.append(f'<td class="has"><span class="state">{ic("check")}{n_has} of {len(names)}</span></td>')
            elif n_fail:
                tds.append(f'<td><span class="state">{ic("x")}tried</span></td>')
            else:
                tds.append('<td class="not-run">not run</td>')
        body_rows.append(f'<tr><th scope=row>Gemini {gen}</th>{"".join(tds)}</tr>')
    body = f'''<div class="layout" style="grid-template-columns:minmax(0,1fr)"><div class="top"><p class="muted" style="margin:0 0 .3rem">Model family</p><h1>Gemini</h1>
<p class="sub">Every Gemini result in the record, by generation. Drawings are the bicycle test; the pills show what else ran on each model.</p>
<div class="counts"><span class="k"><b>9</b> models</span><span class="k"><b>6</b> generations</span><span class="k"><b>3</b> of 7 tests</span><span class="k"><b>{sum(1 for c in D.BICYCLE if c["family"] == "Gemini")}</b> bicycle results</span></div>
<div class="fam-cols">{"".join(cols)}</div>
<h2 class="sec">Coverage by generation</h2><div class="tablewrap"><table class="plain gaps"><thead><tr><th></th>{head}</tr></thead><tbody>{"".join(body_rows)}</tbody></table></div>
<p class="muted" style="margin-top:.8rem">“Tried” means the request was made and returned nothing usable: Gemini 2.5 Flash and Flash-Lite were withdrawn by the provider before the July vibe run. Gemini 3.5 and 3.1 Pro at high effort ran out of output tokens before finishing an SVG.</p></div></div>'''
    css_add = "<style>table.gaps td.has{background:var(--accent-soft)}table.gaps td.not-run{text-align:center}</style>"
    return wrap("family-gemini.html", "Gemini family", body + css_add, "models")

def check():
    sp = D.SPARK
    mrows = "".join(f'<tr><th scope=row>{E(m["name"])}</th><td>{E(m["params"])}</td><td>{E(m["engine"])}</td><td>{E(m["quant"])}</td></tr>' for m in sp["models"])
    body = f'''<div class="layout" style="grid-template-columns:minmax(0,1fr)"><div class="top"><p class="muted" style="margin:0 0 .3rem">Check · saved view with notes</p>
<h1>Spark comparison, December 2026</h1>
<p class="sub">Qwen 4 35B-A3B and Inkling 2 Mini against Qwen 3.8 27B and Gemma 4 31B, all on one DGX Spark, 5–6 Dec 2026. Gemma 4 scored highest on the 42-item pack (0.85 with thinking on). Qwen 4 generated 60.6 tokens a second against Gemma 4’s 22.9.</p>
<div class="savedview">{ic("filter")}<span>This check is a saved view: <b>4 models · DGX Spark · 5–6 Dec 2026 · 335 outputs</b></span><a class="btn" href="index.html">{ic("grid")}Open all 335 in the wall</a><a class="btn" href="index.html">{ic("image")}Rilke title across every run</a></div>
<div class="tablewrap"><table class="plain"><thead><tr><th>Model</th><th>Size</th><th>Engine</th><th>Quantisation</th></tr></thead><tbody>{mrows}</tbody></table></div>
<p class="muted">Machine: NVIDIA DGX Spark (GB10). Scores from a Haiku judge where marked; 30 of the 42 items are letter puzzles. One output is missing: Qwen 3.8 with thinking off, one Czech sentence item, HTTP 500.</p>
<h2 class="sec">One prompt, four answers</h2>
<p>Prompt: “{E(D.RILKE_PROMPT)}” Thinking on. Score is the judge’s check on “nicht müssen” (do not have to) against “must not”.</p>
<div class="cmp">{P.rilke_cards("on")}</div>
<h2 class="sec">Reverse twelve letters, thinking off</h2>
<p>Prompt: reverse <code class="mono">fvzdukhfjkya</code> exactly. Correct answer <code class="mono">{D.REV_TARGET}</code>.</p>
<ul class="rev">{P.rev_cells("off")}</ul>
<h2 class="sec">Numbers</h2>
{P.all_scores_table()}
<p class="muted">Speed, first-token time and energy per answer sit in <a href="{DATAPOINTS_URL}">Model Data Points</a> and are not repeated here.</p>
<h2 class="sec" id="design">Front-end design briefs</h2>
{P.design_block()}
</div></div>'''
    return wrap("check-spark-dec-2026.html", "Spark comparison, Dec 2026", body, "checks")

def stub():
    return wrap("stub.html", "Page in the built site", P.stub_body("a"), "wall")

def all_pages():
    return {"index.html": home(), "bicycle.html": bicycle(), "family-gemini.html": family_gemini(),
            "check-spark-dec-2026.html": check(), "stub.html": stub()}
