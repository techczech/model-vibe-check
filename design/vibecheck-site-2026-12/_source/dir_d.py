"""Round 2 (direction D): A's design system, with a news-style front page and a B-style article."""
from html import escape as E
import data as D
import dir_a
import parts as P
from ui import ic, page, where_chip, DATAPOINTS_URL

SHORT = {"qwen4": "Qwen 4", "inkling": "Inkling 2 Mini", "qwen38": "Qwen 3.8", "gemma4": "Gemma 4"}
BIKES = {c["id"]: c for c in D.BICYCLE}

CSS = dir_a.CSS + """
.wrap-d{max-width:78rem;margin:0 auto;padding:1.2rem 1rem 3rem}
.intro{background:var(--surface);border:1px solid var(--line);border-radius:.9rem;padding:1.1rem 1.4rem;margin-bottom:1.6rem}
.intro h1{font-size:2.3rem;margin-bottom:.5rem}
.intro p{font-size:1.15rem;max-width:56rem}
.facts{display:flex;gap:.5rem;flex-wrap:wrap;margin-top:.6rem}
.facts .k{border:1px solid var(--line);background:var(--bg);border-radius:.6rem;padding:.2rem .7rem;display:flex;gap:.4rem;align-items:baseline}
.facts .k b{font-family:var(--mono);font-size:1.3rem}
h2.sec{font-size:1.7rem;margin:1.8rem 0 .7rem}
.news{background:var(--surface);border:1px solid var(--line);border-radius:.9rem;padding:1.1rem 1.3rem}
.news:hover,.news:has(a:focus-visible){border-color:var(--accent)}
.news.lead{margin-bottom:1.2rem;padding:1.3rem 1.5rem}
.kick{color:var(--muted);display:flex;gap:.4rem .8rem;flex-wrap:wrap;align-items:center;margin-bottom:.2rem}
.news h2{font-size:2.1rem;margin:.2rem 0 .6rem}
.news h3{font-size:1.4rem;margin:.1rem 0 .4rem;line-height:1.25}
.news h2 a,.news h3 a{color:var(--ink);text-decoration:none}
.news h2 a:hover,.news h3 a:hover{text-decoration:underline}
.news p.d{font-size:1.1rem;max-width:56rem}
.sub-h{font-weight:700;margin:.8rem 0 .3rem;display:flex;gap:.4rem;align-items:center}
.strip{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:.7rem}
.strip figure,.mstrip figure{margin:0;background:var(--bg);border:1px solid var(--line);border-radius:.6rem;overflow:hidden}
.strip img{display:block;width:100%;aspect-ratio:16/10;object-fit:cover;object-position:top left;background:#fff;border-bottom:1px solid var(--line)}
.strip figcaption,.mstrip figcaption{padding:.35rem .6rem;display:flex;flex-direction:column;gap:.1rem}
.strip figure.top{border-color:var(--accent);box-shadow:0 0 0 1px var(--accent)}
.mstrip{display:grid;grid-template-columns:repeat(auto-fill,minmax(7rem,1fr));gap:.5rem}
.mstrip img{display:block;width:100%;aspect-ratio:4/3;object-fit:contain;background:#fff;border-bottom:1px solid var(--line)}
.mstrip figcaption{line-height:1.25}
.mstrip .no{aspect-ratio:4/3;display:grid;place-items:center;text-align:center;padding:.3rem;border-bottom:1px dashed var(--line)}
.ind{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.8rem;margin-top:.9rem}
.indc{border:1px solid var(--line);border-radius:.7rem;padding:.55rem .8rem .7rem;background:var(--bg)}
.indc h4{margin:0 0 .35rem;font-size:1rem;display:flex;gap:.4rem;align-items:center;justify-content:space-between}
.win{display:inline-flex;gap:.25rem;align-items:center;background:var(--accent);color:var(--on-accent);border-radius:999px;padding:0 .6rem;font-weight:700;white-space:nowrap}
.win .ic{width:1rem;height:1rem}
.mb{display:grid;gap:.3rem}
.mb .r{display:grid;grid-template-columns:7.6rem minmax(0,1fr) 3.6rem;gap:.5rem;align-items:center}
.mb .bar{height:.95rem;border-radius:.3rem;background:var(--line);overflow:hidden}
.mb .bar i{display:block;height:100%;background:var(--muted);border-radius:.3rem}
.mb .r.top .bar i{background:var(--accent)}
.mb .r.top{font-weight:700}
.mb .v{font-family:var(--mono);text-align:right}
.dots{display:inline-flex;gap:.2rem;vertical-align:middle}
.dots i{width:.85rem;height:.85rem;border-radius:50%;border:2px solid var(--accent);display:inline-block}
.dots i.on{background:var(--accent)}
.dots.sq i{border-radius:.2rem}
.dots.sq i.off{border-color:var(--line);background:repeating-linear-gradient(135deg,transparent 0 3px,var(--hatch) 3px 5px)}
.quotes{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.7rem;margin-top:.9rem}
.qt{background:var(--bg);border:1px solid var(--line);border-radius:.7rem;padding:.55rem .8rem}
.qt q{font-size:1.1rem;display:block;margin:.2rem 0}
.covrow{display:flex;gap:.4rem;flex-wrap:wrap;margin-top:.8rem;align-items:center}
.cta{margin-top:1rem;display:flex;gap:.6rem;flex-wrap:wrap}
.btn.pri{background:var(--accent);color:var(--on-accent);border-color:var(--accent);font-weight:700}
.btn.pri:hover{color:var(--on-accent)}
.newsgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}
.newsgrid .news{display:flex;flex-direction:column;gap:.1rem}
.newsgrid .news p.d{margin-bottom:.5rem}
.browse{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1rem}
.bcol{background:var(--surface);border:1px solid var(--line);border-radius:.9rem;padding:.8rem 1rem 1rem}
.bcol h3{font-size:1.3rem;display:flex;gap:.4rem;align-items:center;margin-bottom:.6rem}
.tile{display:block;text-decoration:none;color:var(--ink);background:var(--bg);border:1px solid var(--line);border-radius:.7rem;padding:.5rem .7rem;margin-bottom:.6rem}
.tile:hover,.tile:focus-visible{border-color:var(--accent)}
.tile b{display:block}
.tile .mstrip{margin:.35rem 0 .2rem;grid-template-columns:repeat(4,minmax(0,1fr))}
.tile .mstrip img{aspect-ratio:4/3}
.tile .q{display:block;font-style:italic;margin:.2rem 0}
.tile .meta{display:block;color:var(--muted)}
/* article */
.art{display:grid;grid-template-columns:13rem minmax(0,50rem);gap:2.2rem;justify-content:center;padding:1.2rem 1rem 3rem}
.art>*{min-width:0}
.toc{position:sticky;top:.8rem;align-self:start}
.toc b{display:block;margin-bottom:.4rem}
.toc a{display:block;padding:.25rem .6rem;text-decoration:none;border-radius:.4rem;color:var(--ink)}
.toc a[aria-current=location]{background:var(--accent-soft);font-weight:700}
article.story h1{font-size:2.5rem;line-height:1.15;margin:.2rem 0 .8rem}
article.story h2{font-size:1.75rem;margin:2.3rem 0 .6rem}
article.story p,article.story li{font-size:1.1rem;line-height:1.6}
.finding{background:var(--surface);border:2px solid var(--accent);border-radius:.9rem;padding:1rem 1.2rem;margin:1rem 0 1rem}
.finding p{font-size:1.2rem;margin:0 0 .5rem}
.winners{display:grid;grid-template-columns:repeat(auto-fit,minmax(9.5rem,1fr));gap:.6rem;margin:.8rem 0 1.4rem}
.winners .w{background:var(--surface);border:1px solid var(--line);border-radius:.7rem;padding:.5rem .7rem}
.winners .w b{display:block;font-size:1.25rem}
.winners .w .win{margin:.15rem 0}
.sbox{background:var(--surface);border:1px solid var(--line);border-radius:.8rem;padding:.2rem 1rem .8rem;margin:1rem 0}
.sbox summary{cursor:pointer;font-weight:700;padding:.5rem 0}
.note{background:var(--bg);border:1px dashed var(--line);border-radius:.7rem;padding:.6rem .9rem;margin:1rem 0}
.secind{display:grid;grid-template-columns:repeat(auto-fit,minmax(16rem,1fr));gap:.8rem;margin:.8rem 0 1rem}
table.heat td{text-align:center;font-family:var(--mono)}
table.heat td.best{font-weight:700}
.dgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(11rem,1fr));gap:.8rem;margin:.8rem 0}
.dgrid figure{margin:0;background:var(--surface);border:1px solid var(--line);border-radius:.7rem;overflow:hidden}
.dgrid img{display:block;width:100%;aspect-ratio:16/10;object-fit:cover;object-position:top left;background:#fff;border-bottom:1px solid var(--line)}
.dgrid figcaption{padding:.4rem .7rem}
.cites{background:var(--surface);border:1px solid var(--line);border-radius:.7rem;padding:.7rem 1rem;margin-top:2rem}
@media (max-width:60rem){
 .strip{grid-template-columns:repeat(2,minmax(0,1fr))}
 .ind,.quotes,.newsgrid,.browse{grid-template-columns:1fr}
 .art{grid-template-columns:1fr}.toc{display:none}
 .news h2{font-size:1.7rem}.intro h1{font-size:2rem}article.story h1{font-size:2rem}
 .mb .r{grid-template-columns:6.6rem minmax(0,1fr) 3.4rem}
 .tile .mstrip{grid-template-columns:repeat(4,minmax(0,1fr))}
}
"""

NAV = [("news", "Latest", "index.html", "star"), ("tests", "Tests", "bicycle.html", "image"), ("models", "Models", "family-gemini.html", "cpu"),
       ("wall", "All outputs", "wall.html", "grid"), ("about", "About", "stub.html", "book")]
SEARCH = [("Checks", [("Spark comparison, December 2026", "check-spark-dec-2026.html", "6 Dec 2026"), ("Bicycle test, October 2026", "bicycle.html", "13 Oct 2026")]),
          ("Tests", [("Bicycle drawing", "bicycle.html", "23 results"), ("Rilke title translation", "stub.html", "English and Czech"), ("Design briefs", "check-spark-dec-2026.html#design", "56 runs")]),
          ("Models", [("Inkling 2 Mini", "stub.html", "Dec 2026"), ("Gemma 4 31B", "stub.html", "Dec 2026"), ("Gemini family", "family-gemini.html", "9 models")])]

def dwrap(fname, title, body, active, extra=""):
    body = body.replace('href="index.html"', 'href="wall.html"')
    if fname == "index.html":
        fname = "wall.html"; active = "wall"
    if fname == "stub.html":
        active = "about"
    return page("D", fname, title, body, CSS, NAV, active, SEARCH, "D", "round 2, news front page in A’s design", back_label="All rounds", extra_dialogs=extra)

# ---------- indicator pieces ----------
def win(label):
    return f'<span class="win">{ic("star")}{E(label)}</span>'

def dots(score, n=4):
    k = round(score)
    return '<span class="dots" aria-hidden="true">' + "".join(f'<i class="{"on" if i < k else ""}"></i>' for i in range(n)) + '</span>'

def mbars(items, top="max", fmt="{}", scale=None):
    """items: [(label, value)], bars scaled to the largest value"""
    vals = [v for _, v in items]
    best = max(vals) if top == "max" else min(vals)
    mx = scale or max(vals)
    out = []
    for lab, v in items:
        w = max(4, v / mx * 100)
        out.append(f'<div class="r{" top" if v == best else ""}"><span>{E(lab)}</span><span class="bar"><i style="width:{w:.0f}%"></i></span><span class="v">{fmt.format(v)}</span></div>')
    return f'<div class="mb">{"".join(out)}</div>'

def cov_chip(label, state, note=""):
    if state == "ran":
        return f'<span class="pill has">{ic("check")}{E(label)}{(" · " + E(note)) if note else ""}</span>'
    return f'<span class="pill not-run">{ic("minus")}{E(label)} not run</span>'

def cov_dots(row):
    out = []
    for t in D.TESTS:
        c = row["cells"].get(t["key"])
        on = bool(c) and c[0] in ("n", "part")
        out.append(f'<i class="{"on" if on else "off"}" title="{E(t["short"])}: {"has results" if on else "not run"}"></i>')
    n = sum(1 for t in D.TESTS if row["cells"].get(t["key"], ("",))[0] in ("n", "part"))
    return f'<span class="dots sq" role="img" aria-label="{n} of 7 tests run">{"".join(out)}</span>', n

# ---------- data for the Dec check ----------
SP = D.SPARK
KEYS = ["qwen4", "inkling", "qwen38", "gemma4"]
speed = [(SHORT[k], SP["speed"][k][0]) for k in KEYS]
pack_on = [(SHORT[k], SP["quality"][k][1]) for k in KEYS]
pack_off = [(SHORT[k], SP["quality"][k][0]) for k in KEYS]
agent = [(SHORT[k], int(SP["agent"][k][0].split("/")[0])) for k in KEYS]
design_o = [(SHORT[k], round(D.DESIGN["overall"][k], 2)) for k in KEYS]

def design_strip(task="frontend-dashboard", label="Studio usage dashboard"):
    order = sorted(KEYS, key=lambda k: -D.DESIGN["best"][(k, task)][0])
    figs = []
    for i, k in enumerate(order):
        sc, sid = D.DESIGN["best"][(k, task)]
        figs.append(f'<figure class="{"top" if i == 0 else ""}"><img loading="lazy" src="../assets/design/{task}-{sid}.jpg" alt="{E(label)} by {E(SHORT[k])}, best attempt, desktop and phone views"><figcaption><b>{E(SHORT[k])}</b><span>{dots(sc)} {sc:.1f} of 4</span></figcaption></figure>')
    return f'<div class="strip">{"".join(figs)}</div>'

def bike_strip(ids, with_fail=0):
    figs = []
    for i in ids:
        c = BIKES[i]
        figs.append(f'<figure><img loading="lazy" src="../assets/{c["img"]}" alt="SVG bicycle by {E(c["name"])}"><figcaption><b>{E(c["name"].replace("Claude ", "").replace("Muse ", "Muse "))}</b><span class="muted">effort {c["effort"]}</span></figcaption></figure>')
    for _ in range(with_fail):
        figs.append('<figure><div class="no not-run">no SVG returned</div><figcaption><b>Ran out of tokens</b><span class="muted">effort high</span></figcaption></figure>')
    return f'<div class="mstrip">{"".join(figs)}</div>'

def bike_where(api, cli=0, router=0):
    chips = []
    if api: chips.append(where_chip("api", f"Cloud API × {api}"))
    if router: chips.append(where_chip("router", f"OpenRouter × {router}"))
    if cli: chips.append(where_chip("cli", f"CLI tool × {cli}"))
    chips.append('<span class="pill not-run">' + ic("server") + "DGX Spark not run</span>")
    chips.append('<span class="pill not-run">' + ic("laptop") + "Mac not run</span>")
    return f'<div class="covrow">{"".join(chips)}</div>'

# ---------- front page ----------
def home():
    O = D.OUTPUTS
    r1 = D.RILKE[("qwen38", "off")]; r2 = D.RILKE[("inkling", "off")]
    lead = f'''<article class="news lead"><div class="kick"><b>6 Dec 2026</b><span>·</span><span>Check</span><span class="chip w-spark">{ic("server")}DGX Spark</span><span class="chip">4 models · 5 test sets</span></div>
<h2><a href="check-spark-dec-2026.html">No one model wins on the Spark: Qwen 4 is fastest, Gemma 4 leads the language pack, Inkling 2 Mini designs best</a></h2>
<p class="d">Four models ran the same tests on one machine over two days. Qwen 4 generated 2.6 times faster than Gemma 4 and Gemma 4 scored highest on the 42-item pack. Two judges who did not know the models scored the web pages the models built: Inkling 2 Mini first, Gemma 4 last.</p>
<div class="sub-h">{ic("image")}Same brief, best attempt from each model, scored blind (0 to 4)</div>
{design_strip()}
<div class="ind">
<div class="indc"><h4><span>{ic("zap")} Speed, tokens a second</span>{win("Qwen 4")}</h4>{mbars(speed, fmt="{:.1f}")}</div>
<div class="indc"><h4><span>{ic("message")} Language pack, thinking on</span>{win("Gemma 4")}</h4>{mbars(pack_on, fmt="{:.2f}", scale=1)}</div>
<div class="indc"><h4><span>{ic("bot")} Agent runs passing, of 36</span>{win("Qwen 3.8")}</h4>{mbars(agent, fmt="{}", scale=36)}</div></div>
<div class="quotes"><div class="qt"><b>Qwen 3.8</b> {P.score_badge(r1["headline"])} <span class="muted">Rilke title, thinking off</span><q>{E(r1["answer"])}</q></div>
<div class="qt"><b>Inkling 2 Mini</b> {P.score_badge(r2["headline"])} <span class="muted">same prompt</span><q>{E(D.trim(r2["answer"], 160))}</q></div></div>
<div class="covrow"><b>Ran:</b>{cov_chip("Speed", "ran")}{cov_chip("Language pack", "ran")}{cov_chip("Video", "ran", "2 of 4 models")}{cov_chip("Agent tasks", "ran")}{cov_chip("Design, blind", "ran")}{cov_chip("Bicycle", "no")}{cov_chip("Czech speech", "no")}</div>
<div class="cta"><a class="btn pri" href="check-spark-dec-2026.html">Read the check{ic("arrow")}</a><a class="btn" href="wall.html">{ic("grid")}See the outputs on the wall</a></div></article>'''

    def card(date, chips, h, text, strip="", ind="", href="stub.html", extra=""):
        return f'''<article class="news"><div class="kick"><b>{date}</b><span>·</span>{chips}</div><h3><a href="{href}">{h}</a></h3><p class="d">{text}</p>{strip}{ind}{extra}</article>'''

    oct_ids = ["claude-opus-5-5--high--standard", "claude-sonnet-5-5--high--standard", "claude-haiku-5-5--high--standard", "muse-spark-1.3--high--cli", "muse-wonder-1.0--high--cli", "muse-wonder-full-1.0--high--cli"]
    sep_ids = ["anthropic-claude-fable-5.1-high-04-sep-26", "openai-gpt-6-astra-high-04-sep-26", "google-gemini-3.8-flash-high-04-sep-26", "z-ai-glm-5.3-low-retry-04-sep-26", "z-ai-glm-5.3-flash-high-04-sep-26"]
    jul_ids = ["gemini-2.5-pro--high--standard", "gemini-2.5-flash--high--standard", "gemini-3.1-flash-lite--high--standard", "gemini-3.1-pro-preview--low--standard", "gemini-3.5-flash--low--standard"]
    items = []
    items.append(card("13 Oct 2026", where_chip("api", "Cloud API") + where_chip("cli", "CLI tool"), "Claude and Muse models all returned a bicycle drawing in October; none is ranked",
                      "Claude Haiku, Sonnet and Opus 5.5 and three Meta Muse models each drew one bicycle at high effort.",
                      bike_strip(oct_ids), f'<div class="covrow"><span class="dots" aria-hidden="true">{"<i class=on></i>" * 4}</span><b>6 of 6 drawn</b></div>' + bike_where(3, cli=3), "bicycle.html#october-2026"))
    items.append(card("4 Sep 2026", where_chip("router", "OpenRouter"), "GLM 5.3 finished a bicycle only at low effort; four other models drew at high",
                      "Its first high-effort request used up 16,384 tokens without an SVG, and the retry that worked took three attempts.",
                      bike_strip(sep_ids), f'<div class="covrow"><span class="dots" aria-hidden="true">{"<i class=on></i>" * 4}</span><b>5 of 5 drawn</b><span class="muted">1 needed a lower setting</span></div>' + bike_where(0, router=5), "bicycle.html#september-2026"))
    items.append(card("16 Jul 2026", where_chip("api", "Cloud API"), "Six of 71 prompts in the July vibe run are not valid tests",
                      "Gemini 3 Flash Preview answered all 71, but six prompts that needed attachments ran without them.",
                      '<div class="quotes" style="grid-template-columns:1fr"><div class="qt"><b>Gemini 3 Flash Preview</b> <span class="muted">Rilke title</span><q>You don’t have to understand life.</q></div></div>',
                      f'<div class="covrow"><span class="dots" aria-hidden="true">{"<i class=on></i>" * 4}</span><b>65 of 71 valid</b></div><div class="covrow"><span class="pill not-run">{ic("x")}Gemini 2.5 Flash, Flash-Lite: withdrawn</span></div>', "stub.html"))
    items.append(card("12 Jul 2026", where_chip("api", "Cloud API"), "Three Gemini settings ran out of tokens before finishing a bicycle",
                      "Nine of twelve model and setting pairs returned a drawing; Gemini 2.5 Flash-Lite, 3.1 Pro preview and 3.5 Flash at high effort did not.",
                      bike_strip(jul_ids[:4], with_fail=1),
                      f'<div class="covrow"><span class="dots" aria-hidden="true">{"<i class=on></i>" * 3}<i></i></span><b>9 of 12 drawn</b></div>' + bike_where(12), "bicycle.html#july-2026"))
    sc = D.GV["screencast"]["scenes"][1]
    items.append(card("4 Jun 2026", where_chip("mac", "Mac, LM Studio"), "Gemma 4 12B reads on-screen text well but its own timestamps ran compressed",
                      "It described a 26-second screencast and a meeting clip locally; scene times had to be checked frame by frame.",
                      f'<div class="quotes" style="grid-template-columns:1fr"><div class="qt"><b>Scene 2 of the screencast</b><q>{E(D.trim(sc["description"], 150))}</q></div></div>',
                      f'<div class="covrow"><span class="pill has">{ic("check")}Reading on-screen text</span><span class="pill has">{ic("check")}Order of events</span><span class="pill">{ic("x")}Absolute timestamps</span></div>', "stub.html"))
    items.append(card("Date not recorded", where_chip("api", "Cloud API"), "ElevenLabs Scribe transcribed a Czech radio interview best, by a clear margin",
                      "Five services transcribed the same recording; Deepgram Nova-2 could not tell the speakers apart.",
                      '<div class="quotes" style="grid-template-columns:1fr"><div class="qt"><b>Scribe, opening line</b><q>Vy jste zase přišli ke mně a nahrnulo se vás tam do bytu.</q></div></div>',
                      f'<div class="covrow"><b>Reader’s order:</b><span class="pill">1 Scribe</span><span class="pill">2 Gemini 2.0 Pro</span><span class="pill">3 Whisper</span><span class="pill">4 Rev.ai</span><span class="pill">5 Nova-2</span></div>', "stub.html"))

    def tile(href, title, meta, body):
        return f'<a class="tile" href="{href}"><b>{E(title)}</b>{body}<span class="meta">{meta}</span></a>'
    bk = lambda ids: '<div class="mstrip">' + "".join(f'<figure><img loading="lazy" src="../assets/{BIKES[i]["img"]}" alt=""></figure>' for i in ids) + '</div>'
    by_test = (tile("bicycle.html", "Bicycle drawing", "23 results · 17 models · 3 rounds", bk(["claude-opus-5-5--high--standard", "anthropic-claude-fable-5.1-high-04-sep-26", "muse-spark-1.3--high--cli", "gemini-2.5-pro--high--standard"])) +
               tile("stub.html", "Rilke title translation", "9 results · English and Czech", f'<span class="q">“{E(D.trim(D.RILKE[("gemma4", "off")]["answer"], 70))}”</span>') +
               tile("check-spark-dec-2026.html#design", "Design briefs", "56 runs · 7 briefs · blind scores",
                    '<div class="mstrip">' + "".join(f'<figure><img loading="lazy" src="../assets/design/frontend-dashboard-x0{n}.jpg" alt="" style="object-fit:cover;object-position:top left"></figure>' for n in (6, 4, 1, 5)) + '</div>') +
               tile("stub.html", "Czech speech transcription", "5 services · 1 recording", '<span class="q">Vy jste zase přišli ke mně a nahrnulo se vás tam do bytu.</span>'))
    rows = {r["name"]: r for r in D.MATRIX}
    def mtile(nm, extra, href="stub.html"):
        dots_html, n = cov_dots(rows[nm])
        return tile(href, nm, f'{n} of 7 test sets run{extra}', f'<div style="margin:.3rem 0">{dots_html}</div>')
    by_model = (mtile("Inkling 2 Mini 26B-A5B", " · design 3.5 of 4") + mtile("Qwen 4 35B-A3B", " · design 2.8 of 4") + mtile("Gemma 4 31B", " · design 1.6 of 4") + mtile("Claude Opus 5.5", " · bicycle only"))
    by_family = (tile("family-gemini.html", "Gemini", "9 models · 6 generations · 3 of 7 test sets", bk(["gemini-2.5-pro--high--standard", "gemini-3.1-flash-lite--low--standard", "gemini-3.5-flash--low--standard", "google-gemini-3.8-flash-high-04-sep-26"])) +
                 tile("stub.html", "Claude", "4 models · 1 of 7 test sets", bk(["anthropic-claude-fable-5.1-high-04-sep-26", "claude-opus-5-5--high--standard", "claude-sonnet-5-5--high--standard", "claude-haiku-5-5--high--standard"])) +
                 tile("stub.html", "Qwen", "2 models · 3 of 7 test sets", '<span class="q">3.8 → 4: speed 24.5 → 60.6 tokens a second; design 3.2 → 2.8 of 4</span>'))
    body = f'''<div class="wrap-d"><section class="intro"><h1>Model Vibe Check</h1>
<p>Model Vibe Check is a public record of qualitative model tests. For each task it keeps what every model actually produced, with where and how it ran, and puts the scores underneath.</p>
<p>A score squeezes a result into one number. Reading the outputs shows what the number leaves out: a drawing with the wheels in the wrong place, or a translation that gets a German modal verb backwards.</p>
<div class="facts"><span class="k"><b>{O["total"]}</b> outputs</span><span class="k"><b>{D.N_MODELS}</b> models</span><span class="k"><b>5</b> places they ran</span><span class="k"><b>{D.CELLS["notrun"]}</b> of {D.CELLS["total"]} model and test pairs not run</span></div></section>
<h2 class="sec" style="margin-top:0">Latest checks</h2>{lead}<div class="newsgrid">{"".join(items)}</div>
<h2 class="sec">Browse the archive</h2><div class="browse"><section class="bcol"><h3>{ic("image")}By test</h3>{by_test}</section><section class="bcol"><h3>{ic("cpu")}By model</h3>{by_model}<p class="muted" style="margin:.2rem 0 0">Squares: the seven test sets. Filled means run; hatched means not run.</p></section><section class="bcol"><h3>{ic("layers")}By family</h3>{by_family}</section></div></div>'''
    return page("D", "index.html", "Latest checks", body, CSS, NAV, "news", SEARCH, "D", "round 2, news front page in A’s design", back_label="All rounds")

# ---------- the article ----------
def design_table():
    head = "".join(f'<th scope="col">{E(n)}</th>' for _, n in D.DESIGN_TASKS)
    rows = []
    for k in sorted(KEYS, key=lambda k: -D.DESIGN["overall"][k]):
        tds = []
        for t, _ in D.DESIGN_TASKS:
            v = D.DESIGN["means"][k].get(t)
            tds.append(f'<td style="background:color-mix(in srgb,var(--accent) {int(v / 4 * 45)}%,var(--surface))">{v:.2f}</td>' if v is not None else '<td class="not-run">missing</td>')
        rows.append(f'<tr><th scope="row">{E(SHORT[k])}</th>{"".join(tds)}<td><b>{D.DESIGN["overall"][k]:.2f}</b></td></tr>')
    return f'<div class="tablewrap"><table class="plain heat"><thead><tr><th></th>{head}<th>Mean</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'

def article():
    toc = [("finding", "The finding"), ("setup", "What ran where"), ("speed", "Speed"), ("language", "Language pack"), ("video", "Video"), ("agents", "Agent tasks"), ("design", "Design"), ("gaps", "What was not run"), ("numbers", "All the numbers")]
    tocs = "".join(f'<a href="#{i}">{E(t)}</a>' for i, t in toc)
    rev_off = P.rev_cells("off")
    vrows = "".join(f'<tr><th scope=row>{E(a)}</th><td>{E(b)}</td><td>{E(c)}</td><td>{E(d)}</td></tr>' for a, b, c, d in SP["video"])
    land = "".join(f'<figure><img loading="lazy" src="../assets/design/frontend-landing-{D.DESIGN["best"][(k, "frontend-landing")][1]}.jpg" alt="Driftglass landing page by {E(SHORT[k])}, best attempt"><figcaption><b>{E(SHORT[k])}</b> {dots(D.DESIGN["best"][(k, "frontend-landing")][0])} {D.DESIGN["best"][(k, "frontend-landing")][0]:.1f} of 4</figcaption></figure>' for k in sorted(KEYS, key=lambda k: -D.DESIGN["best"][(k, "frontend-landing")][0]))
    arows = "".join(f'<tr><th scope=row>{E(D.MODEL[k]["name"])}</th><td>{v[0]}</td><td>{v[1]}</td><td>{v[2]}</td><td>{v[3]}</td></tr>' for k, v in sorted(SP["agent"].items(), key=lambda kv: -int(kv[1][0].split("/")[0])))
    chips = "".join(f'<span class="chip">{E(m["name"])} · {E("Q4" if m["key"] == "gemma4" else m["quant"])}</span>' for m in SP["models"])
    body = f'''<div class="art"><nav class="toc" aria-label="On this page"><b>On this page</b>{tocs}</nav>
<article class="story"><div class="kick"><b>6 Dec 2026</b><span>·</span><span>Check</span><span class="chip w-spark">{ic("server")}DGX Spark</span><span class="muted">tests ran 5–6 Dec</span></div>
<h1>No one model wins on the Spark: Qwen 4 is fastest, Gemma 4 leads the language pack, Inkling 2 Mini designs best</h1>
<h2 id="finding" style="margin-top:.6rem">The finding</h2>
<div class="finding"><p>Qwen 4 35B-A3B and Inkling 2 Mini, two new models, ran the same tests as Qwen 3.8 27B and Gemma 4 31B on one DGX Spark. Each model led one measure and trailed on another.</p>
<p>Qwen 4 is about 2.6 times faster than Gemma 4. Gemma 4 scored highest on the 42-item language pack, then scored lowest when two blind judges rated the web pages it built. Inkling 2 Mini scored highest on design, 3.5 of 4, and Qwen 3.8 passed the most agent runs.</p></div>
<div class="winners">
<div class="w"><span class="muted">Speed</span>{win("Fastest")}<b>Qwen 4</b><span>60.6 tokens a second</span></div>
<div class="w"><span class="muted">Language pack</span>{win("Highest")}<b>Gemma 4</b><span>0.85, thinking on</span></div>
<div class="w"><span class="muted">Agent runs passing</span>{win("Most")}<b>Qwen 3.8</b><span>33 of 36</span></div>
<div class="w"><span class="muted">Video questions</span>{win("Most")}<b>Qwen 4</b><span>31 of 36, native video</span></div>
<div class="w"><span class="muted">Design, blind</span>{win("Highest")}<b>Inkling 2 Mini</b><span>3.5 of 4</span></div></div>
<h2 id="setup">What ran where</h2>
<details class="sbox" open><summary>{ic("server")} Setup records for all four models</summary><div class="tablewrap">{P.model_setup_table()}</div>
<p>Machine: NVIDIA DGX Spark (GB10). Language pack scored by Claude Haiku; design scored by Sonnet 5.5 and GPT Sol 6.2 from screenshots, without the model names. Agent tasks ran in the Spark Agent Lab. 144 runs.</p><div class="covrow">{chips}</div></details>
<h2 id="speed">Speed</h2>
<div class="secind"><div class="indc"><h4><span>{ic("zap")} Tokens a second, short answer</span>{win("Qwen 4")}</h4>{mbars(speed, fmt="{:.1f}")}</div></div>
<p>Part of the reason Qwen 4 is fast: only about 3 billion of its 35 billion parameters work on each token. First-token time at 8k and 32k context and energy per answer are in <a href="{DATAPOINTS_URL}">Model Data Points {ic("ext")}</a>; this site does not copy them.</p>
<h2 id="language">Language pack</h2>
<p>42 items, 30 of them letter puzzles, each run with thinking off and on. Score 0 to 1.</p>
<div class="secind"><div class="indc"><h4><span>Thinking on</span>{win("Gemma 4")}</h4>{mbars(pack_on, fmt="{:.2f}", scale=1)}</div><div class="indc"><h4><span>Thinking off</span>{win("Gemma 4")}</h4>{mbars(pack_off, fmt="{:.2f}", scale=1)}</div></div>
<p>The scores hide how different the answers read. Prompt, thinking on: <i>“{E(D.RILKE_PROMPT)}”</i>. German “nicht müssen” means “do not have to”, not “must not”. The judge marked Gemma 4 and Qwen 3.8 right, Inkling 2 Mini wrong, and Qwen 4 0.25.</p>
<div class="cmp">{P.rilke_cards("on")}</div>
<p>Letter reversal shows a different gap. Reverse <code class="mono">fvzdukhfjkya</code>; the right answer is <code class="mono">{D.REV_TARGET}</code>. With thinking off only Inkling 2 Mini got it. All four got it with thinking on.</p>
<ul class="rev">{rev_off}</ul>
<h2 id="video">Video</h2>
<div class="secind"><div class="indc"><h4><span>{ic("video")} Correct of 36, thinking on</span>{win("Qwen 4")}</h4>{mbars([("Qwen 4 native", 31), ("Qwen 4 frames", 30), ("Gemma 4 frames", 30)], fmt="{}", scale=36)}</div></div>
<p>Eight clips from the DeepMind Perception Test sample (CC-BY), 36 multiple-choice questions. 36 questions is too few to separate 30 from 31; treat the three as roughly equal.</p>
<div class="tablewrap"><table class="plain"><thead><tr><th>Model</th><th>How the video went in</th><th>Off</th><th>On</th></tr></thead><tbody>{vrows}</tbody></table></div>
<h2 id="agents">Agent tasks</h2>
<div class="secind"><div class="indc"><h4><span>{ic("bot")} Runs passing every check, of 36</span>{win("Qwen 3.8")}</h4>{mbars(agent, fmt="{}", scale=36)}</div></div>
<div class="tablewrap"><table class="plain"><thead><tr><th>Model</th><th>Runs passing every check</th><th>Mean check pass</th><th>Median minutes a task</th><th>Cut off / non-zero exit</th></tr></thead><tbody>{arows}</tbody></table></div>
<p class="note">One task, <i>task-log-messy-session</i>, failed for every model because its check wants an exact file name, so its results mean nothing. The mechanical checks say nothing about design quality; the next section covers that.</p>
<h2 id="design">Design</h2>
<p>Seven briefs, four models, two attempts each: 56 runs, 55 scored. Two judges, Sonnet 5.5 and GPT Sol 6.2, scored screenshots in shuffled order without the model names. Each page below is the model’s best attempt at the Driftglass landing-page brief.</p>
<div class="secind"><div class="indc"><h4><span>{ic("image")} Mean over seven briefs, 0 to 4</span>{win("Inkling 2 Mini")}</h4>{mbars(design_o, fmt="{:.2f}", scale=4)}</div></div>
<div class="dgrid">{land}</div>
<p>The same ranking shows on the other briefs. The widest gap is the Studio usage dashboard, where Gemma 4’s best attempt scored 0.5 and Inkling 2 Mini’s scored 4.0:</p>{design_strip()}
<div class="sub-h">Score by brief, average of both judges (0 to 4)</div>{design_table()}
<p class="muted">The gallery is an offline archive with its own page for each run (agentlab-20261206-design/gallery.html); where it will be published is not decided.</p>
<h2 id="gaps">What was not run</h2>
<div class="covrow">{cov_chip("Speed", "ran")}{cov_chip("Language pack", "ran")}{cov_chip("Video", "ran", "Qwen 4 and Gemma 4")}{cov_chip("Agent tasks", "ran")}{cov_chip("Design, blind", "ran")}{cov_chip("Bicycle", "no")}{cov_chip("Czech speech", "no")}</div>
<ul><li>Inkling 2 Mini and Qwen 3.8 have no video results.</li><li>No audio test: Qwen 4 has no audio input, and Gemma 4’s audio exists only in its smaller sizes.</li><li>Qwen 3.8 is missing one output: the Czech sentence item with thinking off returned HTTP 500. One design run is unscored.</li><li>None of the four drew a bicycle.</li></ul>
<h2 id="numbers">All the numbers</h2>
{P.all_scores_table()}
<p class="muted">Speed, first-token time and energy per answer: <a href="{DATAPOINTS_URL}">Model Data Points {ic("ext")}</a>.</p>
<p><a class="btn" href="wall.html">{ic("grid")}See the outputs on the wall</a> <a class="btn" href="bicycle.html">{ic("image")}Bicycle gallery</a> <a class="btn" href="index.html">{ic("arrow")}Latest checks</a></p>
<div class="cites"><b>Cite this page.</b> Lukeš, Dominik. “No one model wins on the Spark.” Model Vibe Check, 6 Dec 2026.</div></article></div>
<script>(function(){{var links=[].slice.call(document.querySelectorAll('.toc a'));var secs=links.map(function(a){{return document.querySelector(a.getAttribute('href'))}});
if('IntersectionObserver' in window){{var io=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting){{links.forEach(function(a){{a.removeAttribute('aria-current')}});var a=document.querySelector('.toc a[href="#'+e.target.id+'"]');if(a)a.setAttribute('aria-current','location')}}}})}},{{rootMargin:'0px 0px -70% 0px'}});secs.forEach(function(s){{if(s)io.observe(s)}})}}}})();</script>'''
    return page("D", "check-spark-dec-2026.html", "No one model wins on the Spark", body, CSS, NAV, "news", SEARCH, "D", "round 2, news front page in A’s design", back_label="All rounds")

def all_pages():
    dir_a.wrap = dwrap
    pages = {"index.html": home(), "check-spark-dec-2026.html": article()}
    pages["wall.html"] = dir_a.home()
    pages["bicycle.html"] = dir_a.bicycle()
    pages["family-gemini.html"] = dir_a.family_gemini()
    pages["stub.html"] = dir_a.stub()
    return pages
