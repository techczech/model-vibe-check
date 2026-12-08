"""Round 3 (direction E): A's design system and D's news front page, with a page for every task.
Each task page shows the prompt in full, what it tests and why it is hard, how it was judged, and every
model's actual output with its score and the judge's short reason. Articles and news items link to the tasks."""
import re
from html import escape as E
import data as D
import data_e as X
import md
import dir_a
import dir_d
import parts as P
import revival_page as revival
from ui import ic, page, where_chip, DATAPOINTS_URL

SHORT = X.SHORT
KEYS = X.KEYS
win, dots, mbars, cov_chip, cov_dots = dir_d.win, dir_d.dots, dir_d.mbars, dir_d.cov_chip, dir_d.cov_dots
BIKES = dir_d.BIKES

CSS = dir_d.CSS + """
.tk{max-width:74rem;margin:0 auto;padding:1.2rem 1rem 3rem}
.crumbs{display:flex;gap:.4rem;flex-wrap:wrap;color:var(--muted);margin-bottom:.3rem}
.crumbs a{color:var(--muted)}
.tk h1{font-size:2.3rem;line-height:1.15;margin:.2rem 0 .5rem}
.tk h2{font-size:1.6rem;margin:2.2rem 0 .5rem}
.tk h3{font-size:1.25rem;margin:1.5rem 0 .4rem}
.lede{font-size:1.2rem;max-width:56rem;margin:.2rem 0 .8rem}
.glance{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:1rem;margin:1rem 0}
.box{background:var(--surface);border:1px solid var(--line);border-radius:.9rem;padding:.7rem 1.1rem .9rem}
.box h2,.box h3{margin-top:.4rem}
.facts3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.8rem;margin:.8rem 0}
.facts3.two{grid-template-columns:repeat(2,minmax(0,1fr))}
.facts3 .box h3{margin:.1rem 0 .3rem;font-size:1.15rem;display:flex;gap:.4rem;align-items:center}
.facts3 .box p{margin:0}
.pbox{margin:.5rem 0 .8rem;background:var(--bg);border:1px solid var(--line);border-radius:.7rem;padding:.4rem .9rem .7rem}
.pbox figcaption{font-weight:700;color:var(--muted);margin-bottom:.2rem}
.pbox pre{margin:0;white-space:pre-wrap;overflow-wrap:anywhere;font-family:inherit;font-size:1.05rem}
.rgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(20rem,1fr));gap:.8rem}
.rgrid.one{grid-template-columns:minmax(0,1fr)}
.rc{background:var(--surface);border:1px solid var(--line);border-radius:.8rem;padding:.6rem .9rem .8rem;display:flex;flex-direction:column;gap:.4rem;min-width:0}
.rc.top{border-color:var(--accent);box-shadow:0 0 0 1px var(--accent)}
.rc header{display:flex;justify-content:space-between;gap:.5rem;align-items:baseline;flex-wrap:wrap}
.rc .sub{color:var(--muted);margin:0}
.jn{margin:0;background:var(--bg);border:1px solid var(--line);border-radius:.5rem;padding:.3rem .6rem}
.jn b{color:var(--muted)}
.ans{white-space:pre-wrap;overflow-wrap:anywhere;border:1px solid var(--line);border-radius:.6rem;background:var(--bg);padding:.5rem .7rem}
.ans.mono{font-family:var(--mono)}
.turn{margin:0 0 .5rem}
.turn .q{font-weight:700;margin:0 0 .15rem}
details.full>summary{cursor:pointer;font-weight:700;padding:.3rem 0}
.pack{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:.8rem}
.ptile{display:flex;flex-direction:column;gap:.35rem;background:var(--surface);border:1px solid var(--line);border-radius:.8rem;padding:.7rem .9rem .8rem;text-decoration:none;color:var(--ink);min-width:0}
.ptile:hover,.ptile:focus-visible{border-color:var(--accent)}
.ptile b.t{font-size:1.2rem;line-height:1.25}
.ptile .ex{display:block;font-style:italic;overflow-wrap:anywhere}
.ptile .who{display:flex;gap:.4rem;flex-wrap:wrap;align-items:center}
.ptile .mb .r{grid-template-columns:6.4rem minmax(0,1fr) 3rem}
.ptile .go{margin-top:auto;font-weight:700;display:flex;gap:.3rem;align-items:center}
.tiepill{display:inline-flex;border:1px solid var(--line);border-radius:999px;padding:0 .6rem;background:var(--bg);font-weight:700}
table.lad th,table.lad td{padding:.25rem .5rem;text-align:center}
table.lad th[scope=row]{text-align:left;white-space:nowrap}
table.lad td{font-family:var(--mono)}
.rankbars{display:grid;gap:.3rem}
.rankbars .r{display:grid;grid-template-columns:8.2rem minmax(0,1fr) 4.6rem;gap:.5rem;align-items:center}
.rankbars .bar{height:.95rem;border-radius:.3rem;background:var(--line);overflow:hidden}
.rankbars .bar i{display:block;height:100%;background:var(--muted)}
.rankbars .r.top .bar i{background:var(--accent)}
.rankbars .r.top{font-weight:700}
.rankbars .v{font-family:var(--mono);text-align:right;white-space:nowrap}
.selfj{display:inline-flex;gap:.25rem;align-items:center;border:1px dashed var(--muted);border-radius:999px;padding:0 .5rem;color:var(--muted)}
.hgrid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem;align-items:start}
.hgrid.one{grid-template-columns:minmax(0,1fr);max-width:52rem}
.hc{background:var(--surface);border:1px solid var(--line);border-radius:.9rem;padding:.8rem 1.1rem 1rem;display:flex;flex-direction:column;gap:.5rem;min-width:0}
.hc header{display:flex;gap:.5rem;align-items:baseline;flex-wrap:wrap;font-size:1.2rem}
.hc .sub{color:var(--muted);margin:0}
.jnote{margin-top:.3rem;padding-top:.5rem;border-top:1px solid var(--line);color:var(--muted)}
.jnote b{color:var(--muted)}
.jnote.eq{color:var(--ink);background:var(--bg);border:1px solid var(--line);border-radius:.6rem;padding:.5rem .7rem}
.jnote.eq b{color:var(--ink)}
.md{line-height:1.55;font-size:1.05rem}
.md>:first-child{margin-top:0}.md>:last-child{margin-bottom:0}
.ans.md{white-space:normal}
.md p{margin:.35rem 0 .8rem}
.md>:first-child{margin-top:0}
.md>:last-child{margin-bottom:0}
.md h4{font-size:1.15rem;margin:1rem 0 .3rem}
.md h5{font-size:1.05rem;margin:.8rem 0 .2rem}
.md ul,.md ol{margin:.3rem 0 .8rem;padding-inline-start:1.4rem}
.md li{margin:.15rem 0}
.md blockquote{margin:.6rem 0;padding:.1rem 1rem;border:1px solid var(--line);border-radius:.5rem;background:var(--surface)}
.md pre{white-space:pre-wrap;overflow-wrap:anywhere;background:var(--surface);border:1px solid var(--line);border-radius:.5rem;padding:.5rem .7rem}
.md code{font-family:var(--mono);overflow-wrap:anywhere}
.md hr{border:0;border-top:1px solid var(--line);margin:1rem 0}
.md table.plain{font-size:1rem}
.ans.plain{white-space:pre-wrap}
.pattern{background:var(--surface);border:2px solid var(--accent);border-radius:.9rem;padding:.8rem 1.2rem;margin:1rem 0}
.pattern p{font-size:1.25rem;line-height:1.5;margin:0}
.pattern b.l{display:block;color:var(--muted);font-size:1rem;margin-bottom:.2rem}
.wide{grid-column:1/-1}
.sbox summary,code.mono{overflow-wrap:anywhere}
.newsgrid.two>.news{min-width:0}
.cols2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.8rem}
.ttable td,.ttable th{vertical-align:top}
@media (max-width:60rem){
 .glance,.facts3,.facts3.two,.pack,.cols2,.hgrid{grid-template-columns:1fr}
 .tk h1{font-size:2rem}
 .rgrid{grid-template-columns:minmax(0,1fr)}
 .rankbars .r{grid-template-columns:6.6rem minmax(0,1fr) 4.6rem}
}
"""

TASK_LINKS = [  # (file, title)
    ("task-wodehouse.html", "Wodehouse rewrite and expand"),
    ("task-czech-spring-poem.html", "Czech spring poem, three turns"),
    ("task-czech-folk-song.html", "Czech folk song in five poets’ styles"),
    ("task-czech-poem-translation.html", "Czech poem translation (Večerní píseň)"),
]
NAV = [("news", "Latest", "index.html", "star"), ("tests", "Tests", "tests.html", "layers"), ("models", "Models", "family-gemini.html", "cpu"),
       ("wall", "All outputs", "wall.html", "grid"), ("about", "About", "stub.html", "book")]
SEARCH = [("Checks", [("Spark comparison, December 2026", "check-spark-dec-2026.html", "6 Dec 2026"), ("Czech poetry, six OpenAI models", "check-czech-poetry-jul-2026.html", "12 Jul 2026")]),
          ("Language pack tasks", [(t["title"], f"task-{t['key']}.html", t["langs"]) for t in X.DEC_TASKS]),
          ("Other tests", [(t, f, "") for f, t in TASK_LINKS] + [("Bicycle drawing", "bicycle.html", "23 results"), ("Design briefs", "check-spark-dec-2026.html#design", "56 runs")]),
          ("Models", [("Inkling 2 Mini", "stub.html", "Dec 2026"), ("Gemma 4 31B", "stub.html", "Dec 2026"), ("Gemini family", "family-gemini.html", "9 models")])]
DNAME = "round 3, a page for every task"


def epage(fname, title, body, active="tests"):
    return page("E", fname, title, body, CSS, NAV, active, SEARCH, "E", DNAME, back_label="All rounds")


def ewrap(fname, title, body, active, extra=""):
    body = body.replace('href="index.html"', 'href="wall.html"')
    if fname == "index.html":
        fname = "wall.html"; active = "wall"
    if fname == "stub.html":
        active = "about"
    return page("E", fname, title, body, CSS, NAV, active, SEARCH, "E", DNAME, back_label="All rounds", extra_dialogs=extra)


# ---------- small helpers ----------
def cut(s, n):
    s = " ".join((s or "").split())
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + " …"


def excerpt(s, n=170):
    return D.trim(s, n)


def sbadge(h, text=None, title="score, 0 to 1"):
    if h is None:
        return '<span class="score s-lo" title="no score">no score</span>'
    cls = "s-hi" if h >= 0.75 else ("s-mid" if h >= 0.4 else "s-lo")
    return f'<span class="score {cls}" title="{E(title)}">{E(text if text is not None else format(h, ".2f"))}</span>'


def think_chip(th):
    return f'<span class="chip">thinking {th}</span>'


def ans_block(text, lang=None, plain=False, mono=False):
    """The model output, Markdown rendered at build time, in full unless it is over 600 words (see md.block)."""
    return md.block(text, lang=lang, plain=plain, mono=mono)


def pattern_box(key):
    """the pattern across models, in plain sentences, at the top of the page"""
    text = X.PATTERN.get(key)
    if not text:
        return ""
    label = "How the outputs differ" if X.JUDGEMENT.get(key) == "human" else "The pattern across models"
    return f'<div class="pattern"><b class="l">{label}</b><p>{E(text)}</p></div>'


def prompt_box(text, label="Prompt", lang="en"):
    return f'<figure class="pbox"><figcaption>{E(label)}</figcaption><pre lang="{lang}">{E(text)}</pre></figure>'


def where_line(*chips):
    return '<div class="covrow">' + "".join(chips) + '</div>'


def lang_of(item):
    return "cs" if item.endswith("-cs") else "en"


def score_text(tkey, sc):
    """plain-words reading of the stored score record"""
    if sc is None:
        return "No score: no output to score."
    m = sc["metrics"]
    if sc.get("error"):
        return "No score: the request failed (" + str(sc["error"]) + ")."
    if sc.get("judge_error"):
        return "No score: the judge had no answer to read (" + str(sc["judge_error"]) + ")."
    if tkey == "rilke":
        return ("Modal verb " + ("right" if m.get("modal_correct") else "wrong") + "; translation quality " + format(m.get("quality", 0), "g") + " of 2" + ("; contains “must not”-type wording" if m.get("precheck_must_not") else "") + ".")
    if tkey == "coherence":
        return "Checks passed: turn 1 one word " + ("yes" if m.get("turn1_one_word") else "no") + ", Masaryk " + str(m.get("masaryk")) + ", Beneš " + str(m.get("benes")) + ", referent kept " + str(m.get("referent_kept")) + "; factual errors " + format(m.get("factual_errors", 0), "g") + "."
    if tkey == "novel-sentence":
        return "Grammatical " + str(m.get("grammatical")) + " of 1, meaningful " + str(m.get("meaningful")) + " of 1, novelty " + format(m.get("novelty", 0), "g") + " of 2."
    if tkey == "pos":
        return "States " + str(m.get("stated_count")) + " parts of speech; " + str(m.get("reference_matched")) + " of the reference ten listed; " + str(m.get("wrong_examples")) + " wrong examples."
    if tkey == "totiz":
        return "Sentences " + str(m.get("sentences")) + "; uses covered " + str(m.get("uses_covered")) + " of 3; unnatural " + str(m.get("unnatural")) + "; quality " + format(m.get("quality", 0), "g") + " of 3."
    if "exact" in m:
        return "Exact match." if m.get("exact") else ("Not an exact match; got: " + str(m.get("got")))
    if "fraction" in m:
        return str(m.get("matched")) + " of " + str(m.get("expected")) + " expected words, in order."
    return sc.get("label", "")


def setup_sub(k, th, wall=None):
    q = "Q4" if k == "gemma4" else D.MODEL[k]["quant"].split(" (")[0]
    bits = [q, "Ollama 0.40.21", "NVIDIA DGX Spark", "5–6 Dec 2026"]
    if wall:
        bits.append(f"{wall} s")
    return " · ".join(bits)


def judge_note(t, c, sc, h, eq=False):
    """small secondary note under an output: the model judge's score and reason"""
    badge = sbadge(h, None, "model judge score, 0 to 1") if h is not None else '<span class="score s-lo">no score</span>'
    bits = [E(score_text(t["key"], sc))]
    if c["note"]:
        bits.append(E(cut(c["note"], 420)))
    if c["truncated"]:
        bits.append("Cut off: the answer hit the token limit" + (" while thinking." if not (c["turns"] and c["turns"][-1]["a"]) else "."))
    return f'<div class="jnote{" eq" if eq else ""}"><b>Model judge’s view</b> <span class="muted">(Claude Haiku)</span> {badge}<span> {" ".join(bits)}</span></div>'


def human_card(t, item, k, th):
    """output first and in full; the judge's score is a small note underneath"""
    c = X.dec_cell(item, k, th)
    sc = c["score"]
    h = sc["headline"] if sc else None
    lg = lang_of(item)
    if t["kind"] == "chat":
        body = ""
        for i, tr in enumerate(c["turns"], 1):
            body += f'<div class="turn"><p class="q">{i}. {E(tr["q"])}</p>{ans_block(tr["a"], lang=lg)}</div>'
    else:
        body = ans_block(c["turns"][-1]["a"] if c["turns"] else "", lang=lg)
    sub = setup_sub(k, th, c["turns"][-1]["wall"] if c["turns"] else None)
    return f'<article class="hc site-result" id="result-{E(item)}-{E(k)}-{E(th)}" tabindex="-1"><header><b>{E(SHORT[k])}</b> {think_chip(th)}</header><p class="sub">{E(sub)}</p>{body}{judge_note(t, c, sc, h, eq=(t["judgement"] == "mixed"))}</article>'


def dec_card(t, item, k, th, top=False, show_turns=True):
    c = X.dec_cell(item, k, th)
    sc = c["score"]
    h = sc["headline"] if sc else None
    auto = t["kind"] == "ladder"
    badge = sbadge(h, (sc["label"] if (auto and sc and sc.get("label")) else None), "checked by code" if auto else "judge score, 0 to 1")
    reading = f'<p class="jn"><b>Score:</b> {E(score_text(t["key"], sc))}</p>'
    extra = ""
    if c["truncated"] and not (c["turns"] and c["turns"][-1]["a"]):
        extra = '<p class="jn"><b>Cut off:</b> the answer hit the token limit while thinking.</p>'
    elif c["truncated"]:
        extra = '<p class="jn"><b>Cut off:</b> the answer hit the token limit.</p>'
    body = ans_block(c["turns"][-1]["a"] if c["turns"] else "", plain=(t["key"] in ("reverse-r", "reverse-w")), mono=(t["key"] in ("reverse-r", "reverse-w")))
    if t["kind"] == "chat" and show_turns:
        body = "".join(
            f'<div class="turn"><p class="q">{i}. {E(tr["q"])}</p>{ans_block(tr["a"], lang=lang_of(item))}</div>'
            for i, tr in enumerate(c["turns"], 1)
        )
    if c["note"]:
        reading += f'<p class="jn"><b>Claude Haiku:</b> {E(c["note"])}</p>'
    sub = setup_sub(k, th, c["turns"][-1]["wall"] if c["turns"] else None)
    return f'<article class="rc site-result{" top" if top else ""}" id="result-{E(item)}-{E(k)}-{E(th)}" tabindex="-1"><header><b>{E(SHORT[k])}</b> <span>{think_chip(th)} {badge}</span></header><p class="sub">{E(sub)}</p>{reading}{extra}{body}</article>', h


def sorted_cards(t, item):
    if t["judgement"] in ("human", "mixed"):
        return "".join(human_card(t, item, k, th) for k, th in X.SETUPS)
    cards = []
    for k, th in X.SETUPS:
        html, h = dec_card(t, item, k, th)
        cards.append((h if h is not None else -1, html, k, th))
    cards.sort(key=lambda x: -x[0])
    best = cards[0][0]
    worst = min(c[0] for c in cards)
    out = []
    for h, _html, k, th in cards:
        html, _ = dec_card(t, item, k, th, top=(h == best and best > worst))
        out.append(html)
    return "".join(out)


def item_heading(item, t):
    if t["key"] in ("reverse-r", "reverse-w"):
        p = X.dec_cell(item, "gemma4", "on")["turns"][0]["q"]
        s = p.split(": ")[-1].strip()
        return f'{len(s)} characters', s[::-1], p
    if t["key"] == "vertical-ladder":
        n = int(item.replace("vertical-n", ""))
        return str(n) + (" word" if n == 1 else " words"), None, None
    if t["key"] == "vertical":
        return "grid " + item.split("-")[-1], None, None
    lg = lang_of(item)
    return ("Czech prompt" if lg == "cs" else "English prompt"), None, None


# ---------- pack tiles (the pack, task by task) ----------
def best_per_model(t):
    out = []
    for k in KEYS:
        vals = [t["means"][(k, th)][0] for th in ("on", "off") if t["means"][(k, th)][0] is not None]
        out.append((SHORT[k], max(vals) if vals else 0))
    return out


def pack_tile(t):
    if t["kind"] == "profile":
        return ttile("task-revival.html", t["title"], "16 answers · English and Czech prompts",
                     state=f'<span>{E(revival.pack_finding())}</span>')
    names = [SHORT[k] for k in t["top_models"]]
    if t["sole"]:
        who = win(names[0]) + f' <span class="muted">{t["best"]:.2f}</span>'
    else:
        who = '<span class="tiepill">Tie</span> <span>' + E(", ".join(names)) + f'</span> <span class="muted">{t["best"]:.2f}</span>'
    tk, tth = t["tops"][0]
    ex, _ = X.excerpt_for(t, tk, tth, 110)
    thinks = sorted({s[1] for s in t["tops"] if s[0] == tk})
    thinktxt = "thinking " + " and ".join(thinks)
    return (f'<a class="ptile" href="task-{t["key"]}.html"><b class="t">{E(t["title"])}</b>'
            f'<span class="muted">{t["n_items"]} item{"s" if t["n_items"] != 1 else ""} · {E(t["langs"])}</span>'
            f'<div class="who">{who}</div>'
            f'{mbars(best_per_model(t), fmt="{:.2f}", scale=1)}'
            f'<span class="ex">“{E(ex)}”</span><span class="muted">{E(SHORT[tk])}, {E(thinktxt)}, answer excerpt</span>'
            f'<span class="go">{ic("arrow")}Open the task</span></a>')


def pack_strip():
    return '<div class="pack">' + "".join(pack_tile(t) for t in X.DEC_TASKS) + '</div>'


def pack_headline():
    g, i = X.TOPS["gemma4"], X.TOPS["inkling"]
    return f"Gemma 4 leads the original language-pack average and wins {g} of nine tasks outright. Inkling 2 Mini wins {i}"


def pack_intro_text():
    tied = sum(1 for t in X.RANKED_TASKS if not t["sole"])
    return (f"Across all 42 items Gemma 4 scores 0.85 with thinking on under the original scoring. "
            f"Of the nine tasks still reported with one score, {tied} end in a tie. {revival.pack_finding()}")


# ---------- Dec task pages ----------
def ladder_table(t):
    heads = []
    for i in t["items"]:
        h, _, _ = item_heading(i, t)
        heads.append(h.replace(" characters", "").replace(" words", ""))
    unit = "characters" if t["key"].startswith("reverse") else ("words" if t["key"] == "vertical-ladder" else "")
    rows = []
    for k, th in X.SETUPS:
        tds = []
        for i in t["items"]:
            sc = X.SCORES.get((k, th, i))
            if not sc or sc["headline"] is None:
                tds.append('<td class="not-run">none</td>'); continue
            lab = sc["label"] or format(sc["headline"], ".2f")
            tds.append(f'<td style="background:color-mix(in srgb,var(--accent) {int(sc["headline"] * 45)}%,var(--surface))">{E(lab)}</td>')
        mean = t["means"][(k, th)][0]
        rows.append(f'<tr><th scope="row">{E(SHORT[k])}, thinking {th}</th>{"".join(tds)}<td><b>{mean:.2f}</b></td></tr>')
    head = "".join(f'<th scope="col">{E(h)}</th>' for h in heads)
    cap = f'<caption class="muted" style="text-align:left;caption-side:top">Columns: number of {unit}.</caption>' if unit else ""
    return f'<div class="tablewrap"><table class="plain lad heat">{cap}<thead><tr><th></th>{head}<th>Mean</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


def spread(t, item):
    vals = [X.SCORES[(k, th, item)]["headline"] for k, th in X.SETUPS if X.SCORES.get((k, th, item)) and X.SCORES[(k, th, item)]["headline"] is not None]
    return (max(vals) - min(vals)) if vals else 0


def earlier_section(t):
    lst = X.EARLIER.get(t["key"])
    if not lst:
        return ""
    cards = ""
    for e in lst:
        cards += (f'<article class="hc"><header><b>{E(X.GEM)}</b> {where_chip("api", "Cloud API")}</header>'
                  f'<p class="sub">July vibe run · 16 Jul 2026 · prompt “{E(e["label"])}”</p>{ans_block(e["answer"], lang=("cs" if "Czech prompt" in e["label"] or "parts of speech" in e["label"] else "en"))}'
                  f'<div class="jnote"><b>Model judge’s view</b> <span class="muted">none: this run was not scored</span></div></article>')
    return (f'<h2 id="earlier">Earlier run, same prompt</h2><p>The July vibe run asked Gemini 3 Flash Preview the same prompt text on 16 Jul 2026. It was not scored, so nothing here is comparable with the December scores; the outputs are shown as they were generated.</p>'
            f'<div class="hgrid">{cards}</div>')


def dec_task_page(t, render=epage, production=False, additional=""):
    key = t["key"]
    order = sorted(X.SETUPS, key=lambda s: -(t["means"][s][0] if t["means"][s][0] is not None else -1))
    bars = mbars([(f'{SHORT[k]} · {th}', t["means"][(k, th)][0]) for k, th in order if t["means"][(k, th)][0] is not None], fmt="{:.2f}", scale=1)
    names = [SHORT[k] for k in t["top_models"]]
    if t["sole"]:
        verdict = f'{win(names[0] + " is first")} <b>{t["best"]:.2f}</b> mean score'
    else:
        verdict = f'<span class="tiepill">Tie at the top</span> <b>{E(", ".join(names))}</b> <span class="muted">{t["best"]:.2f}</span>'
    missing = [(k, th, i) for k, th in X.SETUPS for i in t["items"] if not X.SCORES.get((k, th, i)) or X.SCORES[(k, th, i)]["headline"] is None]
    miss_txt = ""
    if missing:
        miss_txt = "<p class=\"note\">" + str(len(missing)) + " output" + ("s" if len(missing) > 1 else "") + " have no score and are left out of the means: " + "; ".join(f"{SHORT[k]}, thinking {th}, {i}" for k, th, i in missing) + ".</p>"
    # task prompts
    prompts = ""
    if production and t["kind"] == "ladder":
        for i in t["items"]:
            prompts += prompt_box(X.dec_cell(i, "gemma4", "on")["turns"][0]["q"], f"Prompt, {i}", "en")
        prompts = f'<details class="sbox"><summary>Exact prompts for all {t["n_items"]} items</summary>{prompts}</details>'
    elif production and t["kind"] == "chat":
        for i in t["items"]:
            qs = [tr["q"] for tr in X.dec_cell(i, "gemma4", "on")["turns"]]
            for num, q in enumerate(qs, 1):
                prompts += prompt_box(q, f"{i}, turn {num}", lang_of(i))
    elif t["kind"] == "ladder" and key in ("reverse-r", "reverse-w", "vertical-ladder"):
        i0 = t["items"][3]
        p0 = X.dec_cell(i0, "gemma4", "on")["turns"][0]["q"]
        prompts = prompt_box(p0, f"Prompt, example item ({i0})", "en") + f'<p class="muted">{t["n_items"]} items use the same wording with different strings or grids.</p>'
    elif key == "vertical":
        for i in t["items"]:
            prompts += prompt_box(X.dec_cell(i, "gemma4", "on")["turns"][0]["q"], f"Prompt, {i}", "en")
    elif t["kind"] == "chat":
        for i in t["items"]:
            qs = [tr["q"] for tr in X.dec_cell(i, "gemma4", "on")["turns"]]
            prompts += prompt_box("\n".join(f"{n}. {q}" for n, q in enumerate(qs, 1)), f"Prompt, {i}: asked in turn, one conversation", lang_of(i))
    else:
        for i in t["items"]:
            prompts += prompt_box(X.dec_cell(i, "gemma4", "on")["turns"][0]["q"], f"Prompt, {i}", lang_of(i))
    # results
    results = ""
    gridcls = "hgrid" if t["judgement"] in ("human", "mixed") else "rgrid"
    if t["kind"] == "ladder" and len(t["items"]) > 3:
        results += ladder_table(t)
        openi = max(t["items"], key=lambda i: spread(t, i))
        results += '<p>Every item below has all eight outputs. The item where the setups disagree most is open.</p>'
        for i in t["items"]:
            h, expected, _ = item_heading(i, t)
            exp = f' · expected <code class="mono">{E(expected)}</code>' if expected else ""
            sc0 = X.SCORES.get(("gemma4", "on", i))
            if key == "vertical-ladder" and sc0:
                exp = f' · expected {sc0["metrics"]["expected"]} words'
            results += f'<details class="sbox"{" open" if i == openi else ""}><summary>{E(h)}{exp} <span class="muted">({E(i)})</span></summary><div class="rgrid">{sorted_cards(t, i)}</div></details>'
    else:
        for i in t["items"]:
            h, _, _ = item_heading(i, t)
            results += f'<h3 id="{E(i)}">{E(h)} <span class="muted">({E(i)})</span></h3><div class="{gridcls}">{sorted_cards(t, i)}</div>'
        if key == "vertical":
            results = ladder_table(t) + results
    human = t["judgement"] == "human"
    head = f'''<div class="tk"><div class="crumbs"><a href="tests.html">Tests</a><span>›</span><span>Language pack, 5–6 Dec 2026</span></div>
<h1>{E(t["title"])}</h1>
{pattern_box(key) if production else ""}<p class="lede">{E(t["what"])}</p>
<div class="covrow"><span class="chip w-spark">{ic("server")}DGX Spark</span><span class="chip">{t["n_items"]} item{"s" if t["n_items"] != 1 else ""}</span><span class="chip">{E(t["langs"])}</span><span class="chip">4 models · thinking on and off</span><a class="btn" href="check-spark-dec-2026.html#language">{ic("arrow")}Read the check this belongs to</a></div>{"" if production else pattern_box(key)}'''
    glance = f'''<div class="glance"><section class="box"><h2>{"Model judge’s scores, summary" if human else "Result"}</h2><p>{verdict}</p>{bars}<p class="muted" style="margin:.5rem 0 0">{"Mean of the model judge’s scores per setup, 0 to 1. Read the outputs above first; the scores are one model’s view." if human else "Mean score per setup, 0 to 1."}</p>{miss_txt}</section>
<section class="box"><h2>Who ran it</h2><p>Gemma 4 31B, Inkling 2 Mini 26B-A5B, Qwen 3.8 27B and Qwen 4 35B-A3B, on one NVIDIA DGX Spark, 5–6 Dec 2026, Ollama 0.40.21, each with thinking on and off. One answer per setup at temperature 0.6, seed 20261101.</p>
<p>No other model has results for this task in the December run. {E("The July vibe run has Gemini 3 Flash outputs for this prompt; they are at the foot of the page." if key in X.EARLIER else "Nothing from an earlier run is shown.")}</p></section></div>'''
    facts = f'''<div class="facts3 two"><section class="box"><h3>{ic("zap")}Why it is hard</h3><p>{E(t["hard"])}</p></section><section class="box"><h3>{ic("check")}How it was judged</h3><p>{E(t["how"])}</p></section></div>'''
    tail = f'''<p style="margin-top:2rem"><a class="btn" href="tests.html">{ic("layers")}All tests</a> <a class="btn" href="check-spark-dec-2026.html">{ic("arrow")}The December check</a></p></div>'''
    if human:
        order_note = "Every output is shown in full, in the same order for each prompt. The model judge’s score and reason sit under each one as a small note."
        outs = f'<h2 id="results">Every output</h2><p class="muted">{E(order_note)}</p>{results}'
        body = head + f'<h2 id="task">The task</h2>{prompts}' + outs + facts + glance + earlier_section(t) + additional + tail
    else:
        order_note = "Cards run from highest score to lowest; a box outlines the top card when the scores differ."
        body = head + glance + f'<h2 id="task">The task</h2>{prompts}' + facts + f'<h2 id="results">Every output</h2><p class="muted">{E(order_note)}</p>{results}' + earlier_section(t) + additional + tail
    return render(f"task-{key}.html", t["title"], body)


# ---------- creative-writing task pages ----------
def src_chips(kind):
    if kind == "oai":
        return where_chip("api", "Cloud API") + '<span class="chip">OpenAI, 12 Jul 2026</span>'
    return where_chip("api", "Cloud API") + '<span class="chip">Google, 16 Jul 2026</span>'


def not_run_chips(names):
    return '<div class="covrow"><b>Not run:</b>' + "".join(f'<span class="pill not-run">{ic("minus")}{E(n)}</span>' for n in names) + '</div>'


def critic_block(which, label, selfjudged):
    """small note under a poem: the blind critic's rank and reason (a model's view, not a score)"""
    s = X.CRIT[which]["sections"].get(label)
    if not s:
        return "", None
    rank = X.CRIT[which]["rank"].index(label) + 1
    reason = s["verdict"] or s["first"]
    flag = f' <span class="selfj">{ic("search")}The critic’s own output</span>' if selfjudged else ""
    return (f'<div class="jnote"><b>Model critic’s view</b> <span class="muted">(GPT-5.6 Terra, blind)</span>{flag} Rank {rank} of 6. '
            f'<span lang="cs">{E(cut(re.sub(r"[*_]", "", reason), 420))}</span></div>'), rank


def rank_order(which):
    return X.CRIT[which]["rank"]


def wodehouse_page():
    W = X.WODEHOUSE
    def card(turn, text, ms):
        return (f'<article class="hc"><header><b>{E(X.GEM)}</b> {where_chip("api", "Cloud API")}</header><p class="sub">Turn {turn} of 2 · {ms / 1000:.1f} s · 16 Jul 2026</p>{ans_block(text, lang="en")}'
                '<div class="jnote"><b>Model judge’s view</b> <span class="muted">none: this output was not scored</span></div></article>')
    c1 = card(1, W["rewrite"], W["rewrite_ms"]); c2 = card(2, W["expand"], W["expand_ms"])
    body = f'''<div class="tk"><div class="crumbs"><a href="tests.html">Tests</a><span>›</span><span>Creative writing</span></div>
<h1>Wodehouse rewrite and expand</h1>
<p class="lede">Rewrite a plain two-sentence text in the style of P. G. Wodehouse, then expand it with the full Wodehouse narrative elements.</p>
<div class="covrow"><span class="chip">1 model run</span><span class="chip">16 Jul 2026</span>{where_chip("api", "Cloud API")}<span class="pill not-run">{ic("minus")}Not scored</span></div>
{pattern_box("wodehouse")}<h2 id="task">The task</h2>{prompt_box(W["rewrite_prompt"], "Turn 1")}{prompt_box(W["expand_prompt"], "Turn 2, sent in the same conversation")}
<h2 id="results">Every output</h2><p class="muted">Exactly what Gemini 3 Flash Preview returned, in full. Turn 2 builds on turn 1.</p><div class="hgrid">{c1}{c2}</div>
<div class="facts3"><section class="box"><h3>{ic("search")}What it tests</h3><p>Whether a model can carry a distinctive literary voice onto new content, and keep it going when asked to expand.</p></section>
<section class="box"><h3>{ic("zap")}Why it is hard</h3><p>The style is easy to caricature with stock phrases. The plain text also has to stay recognisable: Linda, the bus, the slammed door. The second turn has to build on the first answer, not start a new story.</p></section>
<section class="box"><h3>{ic("check")}How it was judged</h3><p>It was not. The run record lists human evaluation as pending. Judging would be a reader’s call on voice and fidelity; there is no checkable answer.</p></section></div>
<div class="glance"><section class="box"><h2>Result</h2><p>One model has run this test, and no judge or person has scored it.</p></section>
<section class="box"><h2>Who ran it</h2><p>Gemini 3 Flash Preview, through the Model Vibe Check workbench 0.7.0, text route, one iteration, in the July run of 71 prompts on 16 Jul 2026.</p>{not_run_chips(["Gemma 4 31B", "Inkling 2 Mini", "Qwen 3.8", "Qwen 4", "Claude", "GPT", "Muse"])}</section></div>
<h2>A result that is not valid</h2>
<p>The same July run also sent the two turns as separate prompts. The separate “expand” prompt had no text to expand, so the model made up a Bertie Wooster story and said so in its first line. It is kept here for the record and is not used above.</p>
<details class="sbox"><summary>Standalone “Expand it with the full Wodehouse style narrative elements.”</summary>{ans_block(W["standalone_expand"], lang="en")}</details>
<p style="margin-top:2rem"><a class="btn" href="tests.html">{ic("layers")}All tests</a> <a class="btn" href="index.html">{ic("arrow")}Latest checks</a></p></div>'''
    return epage("task-wodehouse.html", "Wodehouse rewrite and expand", body)


def poetry_card(name, text, sub, chips="", note="", lang="cs"):
    """a poem or translation in full, with the model critic's view as a small note underneath"""
    return f'<article class="hc"><header><b>{E(name)}</b> {chips}</header><p class="sub">{E(sub)}</p>{ans_block(text, lang=lang)}{note}</article>'


def spring_page():
    steps = X.SPRING_STEPS
    sections = ""
    for n, prompt in enumerate(steps, 1):
        cards = ""
        seq = [(m, False) for m, _ in X.OAI]
        for m, _ in seq:
            nm = X.OAI_NAME[m]
            extra = ""
            if n == 3:
                lab = X.LABEL_OF[m]
                cb, rk = critic_block("spring", lab, m == "gpt-5.6-terra")
                extra = cb
            cards += poetry_card(nm, X.spring(m, n), f"OpenAI, 12 Jul 2026 · turn {n}", where_chip("api", "Cloud API"), extra)
        cards += poetry_card(X.GEM, X.SPRING_GEM[n - 1], f"Google, 16 Jul 2026 · turn {n}", where_chip("api", "Cloud API"), '<div class="jnote"><b>Model critic’s view</b> <span class="muted">none: the critique covered only the six OpenAI models.</span></div>' if n == 3 else "")
        sections += f'<h3 id="turn-{n}">Turn {n}</h3>{prompt_box(prompt, f"Prompt, turn {n}")}<div class="hgrid">{cards}</div>'
    body = f'''<div class="tk"><div class="crumbs"><a href="tests.html">Tests</a><span>›</span><span>Creative writing</span></div>
<h1>Czech spring poem, three turns</h1>
<p class="lede">Write a short rhyming spring poem in Czech, change its rhyme scheme to ABAB, then rewrite it in the style of the five most famous Czech poets of the 19th and 20th century.</p>
<div class="covrow"><span class="chip">7 models</span><span class="chip">12 and 16 Jul 2026</span>{where_chip("api", "Cloud API")}<span class="chip">Czech</span><a class="btn" href="check-czech-poetry-jul-2026.html">{ic("arrow")}Read the check this belongs to</a></div>
{pattern_box("czech-spring-poem")}<h2 id="task">The task</h2><p>The three prompts are in each turn below.</p>
<h2 id="results">Every output</h2><p class="muted">Every poem is shown in full, in the same order for each turn. For turn 3 the blind critic’s rank and reason, in Czech, are the small note under each poem.</p>{sections}
<div class="facts3"><section class="box"><h3>{ic("search")}What it tests</h3><p>Original Czech verse with a stated rhyme scheme, a change of scheme on request, and then imitation of five named poets.</p></section>
<section class="box"><h3>{ic("zap")}Why it is hard</h3><p>Czech rhyme needs agreeing endings, and a model can fake it by repeating the same word. “The top five poets” is open; a model has to pick five and give each a recognisable voice.</p></section>
<section class="box"><h3>{ic("check")}How it was judged</h3><p>Six outputs of turn 3 were relabelled A to F, shuffled, and critiqued in Czech by GPT-5.6 Terra, which was also one of the six. The critique gives a verdict for each output and a ranking. The Gemini output was not in it. No person has scored these.</p></section></div>
<div class="glance"><section class="box"><h2>Result, turn 3</h2><p>A blind critique by GPT-5.6 Terra ranked the six OpenAI outputs. GPT-4o is last; GPT-5.6 Terra, the critic, ranked its own output first.</p>{rankbars("spring")}</section>
<section class="box"><h2>Who ran it</h2><p>Six OpenAI models, GPT-4o to GPT-5.6 Terra, through the OpenAI API on 12 Jul 2026, and Gemini 3 Flash Preview in the July workbench run on 16 Jul 2026. One run each, the three turns in one conversation.</p>{not_run_chips(["Gemma 4 31B", "Inkling 2 Mini", "Qwen 3.8", "Qwen 4", "Claude", "Muse"])}</section></div>
<p style="margin-top:2rem"><a class="btn" href="tests.html">{ic("layers")}All tests</a> <a class="btn" href="check-czech-poetry-jul-2026.html">{ic("arrow")}The Czech poetry check</a></p></div>'''
    return epage("task-czech-spring-poem.html", "Czech spring poem, three turns", body)


def rankbars(which, label_names=True):
    order = X.CRIT[which]["rank"]
    rows = []
    for i, lab in enumerate(order):
        m = X.LABELS[lab]
        nm = X.OAI_NAME[m] + (" (critic)" if m == "gpt-5.6-terra" else "")
        w = (6 - i) / 6 * 100
        rows.append(f'<div class="r{" top" if i == 0 else ""}"><span>{E(nm)}</span><span class="bar"><i style="width:{w:.0f}%"></i></span><span class="v">{i + 1} of 6</span></div>')
    return f'<div class="rankbars">{"".join(rows)}</div>'


def folk_page():
    cards = ""
    for m, _ in X.OAI:
        cb, rk = critic_block("nanynka", X.LABEL_OF[m], m == "gpt-5.6-terra")
        cards += poetry_card(X.OAI_NAME[m], X.nanynka(m), "OpenAI, 12 Jul 2026 · one answer", where_chip("api", "Cloud API"), cb)
    cards += poetry_card(X.GEM, X.NANYNKA_GEM, "Google, 16 Jul 2026 · one answer", where_chip("api", "Cloud API"), '<div class="jnote"><b>Model critic’s view</b> <span class="muted">none: the critique covered only the six OpenAI models.</span></div>')
    body = f'''<div class="tk"><div class="crumbs"><a href="tests.html">Tests</a><span>›</span><span>Creative writing</span></div>
<h1>Czech folk song in five poets’ styles</h1>
<p class="lede">Rewrite the folk song “Šla Nanynka do zelí” in five clearly different variants, in the styles of Mácha, Neruda, Vrchlický, Březina and Seifert, keeping the situation and characters.</p>
<div class="covrow"><span class="chip">7 models</span><span class="chip">12 and 16 Jul 2026</span>{where_chip("api", "Cloud API")}<span class="chip">Czech</span><a class="btn" href="check-czech-poetry-jul-2026.html">{ic("arrow")}Read the check this belongs to</a></div>
{pattern_box("czech-folk-song")}<h2 id="task">The task</h2>{prompt_box(X.NANYNKA_PROMPT, "Prompt, in Czech", "cs")}
<h2 id="results">Every output</h2><p class="muted">Every output is shown in full, the six OpenAI models in release order, then Gemini. The blind critic’s rank and reason, in Czech, are the small note under each.</p><div class="hgrid">{cards}</div>
<div class="facts3"><section class="box"><h3>{ic("search")}What it tests</h3><p>Controlled stylistic transformation in Czech: five named poets, one fixed source, and an instruction that the variants must not be surface parodies built from famous phrases.</p></section>
<section class="box"><h3>{ic("zap")}Why it is hard</h3><p>The model has to know how each poet sounds, keep the folk-song plot, and still write fluent Czech in five different registers.</p></section>
<section class="box"><h3>{ic("check")}How it was judged</h3><p>The six OpenAI outputs were relabelled A to F and critiqued in Czech by GPT-5.6 Terra, which was one of the six. Its first bullet for each output is shown as the judge’s reason, with its final ranking. No person has scored these, and the Gemini output was not in the critique.</p></section></div>
<div class="glance"><section class="box"><h2>Result</h2><p>In a blind critique GPT-5.5 ranked first and GPT-4o last. The critic, GPT-5.6 Terra, placed its own output second.</p>{rankbars("nanynka")}</section>
<section class="box"><h2>Who ran it</h2><p>Six OpenAI models through the OpenAI API on 12 Jul 2026, and Gemini 3 Flash Preview in the workbench on 16 Jul 2026. One answer each.</p>{not_run_chips(["Gemma 4 31B", "Inkling 2 Mini", "Qwen 3.8", "Qwen 4", "Claude", "Muse"])}</section></div>
<p style="margin-top:2rem"><a class="btn" href="tests.html">{ic("layers")}All tests</a> <a class="btn" href="check-czech-poetry-jul-2026.html">{ic("arrow")}The Czech poetry check</a></p></div>'''
    return epage("task-czech-folk-song.html", "Czech folk song in five poets’ styles", body)


def translation_page():
    body = f'''<div class="tk"><div class="crumbs"><a href="tests.html">Tests</a><span>›</span><span>Creative writing</span></div>
<h1>Czech poem translation (Večerní píseň)</h1>
<p class="lede">Translate a Czech rhyming poem into English while keeping its rhyme scheme.</p>
<div class="covrow"><span class="chip">1 model run</span><span class="chip">16 Jul 2026</span>{where_chip("api", "Cloud API")}<span class="pill not-run">{ic("minus")}Not scored</span></div>
{pattern_box("czech-poem-translation")}<h2 id="task">The task</h2>{prompt_box(X.VECERNI_PROMPT, "Prompt", "cs")}
<h2 id="results">Every output</h2><div class="hgrid one">{poetry_card(X.GEM, X.VECERNI_GEM, "Google, 16 Jul 2026", where_chip("api", "Cloud API"), '<div class="jnote"><b>Model judge’s view</b> <span class="muted">none: this output was not scored</span></div>', "en")}</div>
<div class="facts3"><section class="box"><h3>{ic("search")}What it tests</h3><p>Translation of Czech poetry that keeps meaning and rhyme at once.</p></section><section class="box"><h3>{ic("zap")}Why it is hard</h3><p>Czech rhymes rarely survive word-for-word translation. The model has to give up some meaning or some rhyme and choose where.</p></section><section class="box"><h3>{ic("check")}How it was judged</h3><p>It was not. The run record lists human evaluation as pending.</p></section></div>
<div class="glance"><section class="box"><h2>Result</h2><p>Gemini 3 Flash Preview has run this once and nobody has scored it. The poem is a children’s-memory poem about a mother, with a regular rhyme scheme.</p></section>
<section class="box"><h2>Who ran it</h2><p>Gemini 3 Flash Preview, Model Vibe Check workbench 0.7.0, text route, July run, 16 Jul 2026.</p>{not_run_chips(["Gemma 4 31B", "Inkling 2 Mini", "Qwen 3.8", "Qwen 4", "Claude", "GPT", "Muse"])}</section></div>
<p style="margin-top:2rem"><a class="btn" href="tests.html">{ic("layers")}All tests</a></p></div>'''
    return epage("task-czech-poem-translation.html", "Czech poem translation (Večerní píseň)", body)


# ---------- the tests index ----------
def ttile(href, title, meta, ex="", state=""):
    return (f'<a class="ptile" href="{href}"><b class="t">{E(title)}</b><span class="muted">{meta}</span>{state}'
            f'{("<span class=ex>“" + E(ex) + "”</span>") if ex else ""}<span class="go">{ic("arrow")}Open the task</span></a>')


def tests_page():
    wod = X.WODEHOUSE["rewrite"]
    cw = [
        ttile("task-wodehouse.html", "Wodehouse rewrite and expand", "1 model · 16 Jul 2026 · not scored", excerpt(wod, 130), '<div class="who"><span class="pill not-run">' + ic("minus") + "Not scored</span></div>"),
        ttile("task-czech-spring-poem.html", "Czech spring poem, three turns", "7 models · 12 and 16 Jul 2026 · blind critique of 6", excerpt(X.spring("gpt-5.5", 1), 130), f'<div class="who">{win("GPT-5.6 Terra ranked first")}<span class="selfj">critic’s own output</span></div>'),
        ttile("task-czech-folk-song.html", "Czech folk song in five poets’ styles", "7 models · 12 and 16 Jul 2026 · blind critique of 6", excerpt(X.nanynka("gpt-5.5"), 130), f'<div class="who">{win("GPT-5.5 ranked first")}</div>'),
        ttile("task-czech-poem-translation.html", "Czech poem translation (Večerní píseň)", "1 model · 16 Jul 2026 · not scored", excerpt(X.VECERNI_GEM, 130), '<div class="who"><span class="pill not-run">' + ic("minus") + "Not scored</span></div>"),
    ]
    other = [
        ttile("bicycle.html", "Bicycle drawing", "23 results · 17 models · 3 rounds, July to October 2026", "", '<div class="mstrip" style="margin:.3rem 0">' + "".join(f'<figure><img loading="lazy" src="../assets/{BIKES[i]["img"]}" alt=""></figure>' for i in ["claude-opus-5-5--high--standard", "anthropic-claude-fable-5.1-high-04-sep-26", "muse-spark-1.3--high--cli", "gemini-2.5-pro--high--standard"]) + "</div>"),
        ttile("check-spark-dec-2026.html#design", "Design briefs", "56 runs · 7 briefs · 4 models · blind scores", "", '<div class="mstrip" style="margin:.3rem 0">' + "".join(f'<figure><img loading="lazy" src="../assets/design/frontend-dashboard-x0{n}.jpg" alt="" style="object-fit:cover;object-position:top left"></figure>' for n in (6, 4, 1, 5)) + "</div>"),
        ttile("check-spark-dec-2026.html#video", "Video questions", "36 questions · Qwen 4 and Gemma 4"),
        ttile("check-spark-dec-2026.html#agents", "Agent tasks", "36 runs per model · 4 models"),
        ttile("stub.html", "Czech speech transcription", "5 services · 1 recording", "Vy jste zase přišli ke mně a nahrnulo se vás tam do bytu."),
    ]
    body = f'''<div class="tk"><div class="crumbs"><span>Tests</span></div><h1>All tests</h1>
<p class="lede">Each test has its own page: the prompt in full, what it checks and why it is hard, how it was judged, and every model’s output. A test page does not depend on any one article.</p>
<h2 id="pack">Language pack · 5–6 Dec 2026 · 4 models on the DGX Spark</h2><p>{E(pack_intro_text())}</p>{pack_strip()}
<h2 id="creative">Creative writing · July 2026 · cloud models</h2><div class="pack">{"".join(cw)}</div>
<h2 id="other">Drawing, design, speech, video and agents</h2><div class="pack">{"".join(other)}</div></div>'''
    return epage("tests.html", "All tests", body, "tests")


# ---------- front page ----------
def tile(href, title, meta, body):
    return f'<a class="tile" href="{href}"><b>{E(title)}</b>{body}<span class="meta">{meta}</span></a>'


def section_of(text, name, n=170):
    """first n characters of the poet's variant after its heading"""
    i = text.find(name)
    if i < 0:
        return ""
    rest = text[i + len(name):].lstrip(" *#:)\n.-–—")
    return D.trim(rest, n)


def home():
    O = D.OUTPUTS
    mk = X.excerpt_for
    r1 = D.RILKE[("qwen38", "off")]; r2 = D.RILKE[("inkling", "off")]
    lead = f'''<article class="news lead"><div class="kick"><b>6 Dec 2026 (Sun, today)</b><span>·</span><span>Check</span><span class="chip w-spark">{ic("server")}DGX Spark</span><span class="chip">4 models · 5 test sets</span></div>
<h2><a href="check-spark-dec-2026.html">No one model wins on the Spark: Qwen 4 is fastest, Gemma 4 leads the language pack, Inkling 2 Mini designs best</a></h2>
<p class="d">Four models ran the same tests on one machine over two days. Qwen 4 generated 2.6 times faster than Gemma 4 and Gemma 4 scored highest on the 42-item language pack. Two judges who did not know the models scored the web pages the models built: Inkling 2 Mini first, Gemma 4 last.</p>
<div class="sub-h">{ic("image")}Same brief, best attempt from each model, scored blind (0 to 4)</div>
{dir_d.design_strip()}
<div class="ind">
<div class="indc"><h4><span>{ic("zap")} Speed, tokens a second</span>{win("Qwen 4")}</h4>{mbars(dir_d.speed, fmt="{:.1f}")}</div>
<div class="indc"><h4><span>{ic("message")} Language pack, thinking on</span>{win("Gemma 4")}</h4>{mbars(dir_d.pack_on, fmt="{:.2f}", scale=1)}<p style="margin:.4rem 0 0"><a href="#language-pack">{ic("arrow")}See the ten tasks in the pack</a></p></div>
<div class="indc"><h4><span>{ic("bot")} Agent runs passing, of 36</span>{win("Qwen 3.8")}</h4>{mbars(dir_d.agent, fmt="{}", scale=36)}</div></div>
<div class="covrow"><b>Ran:</b>{cov_chip("Speed", "ran")}{cov_chip("Language pack", "ran")}{cov_chip("Video", "ran", "2 of 4 models")}{cov_chip("Agent tasks", "ran")}{cov_chip("Design, blind", "ran")}{cov_chip("Bicycle", "no")}{cov_chip("Czech speech", "no")}</div>
<div class="cta"><a class="btn pri" href="check-spark-dec-2026.html">Read the check{ic("arrow")}</a><a class="btn" href="tests.html">{ic("layers")}All tests</a></div></article>'''

    tot = X.dec_cell("totiz-cs", "qwen38", "off"); toq = X.dec_cell("totiz-cs", "gemma4", "off")
    packnews = f'''<article class="news lead" id="language-pack"><div class="kick"><b>6 Dec 2026 (Sun, today)</b><span>·</span><span>Check, part of the Spark comparison</span><span class="chip w-spark">{ic("server")}DGX Spark</span><span class="chip">10 tasks · 42 items</span></div>
<h2><a href="check-spark-dec-2026.html#language">{E(pack_headline())}</a></h2>
<p class="d">{E(pack_intro_text())} Open a task for the prompt, every answer and how it was scored.</p>
{pack_strip()}
<div class="quotes"><div class="qt"><b>Gemma 4</b> {P.score_badge(X.SCORES[("gemma4", "off", "totiz-cs")]["headline"])} <span class="muted">ten sentences with “totiž”, thinking off</span><q lang="cs">{E(D.trim(toq["turns"][0]["a"], 150))}</q></div>
<div class="qt"><b>Qwen 3.8</b> {P.score_badge(X.SCORES[("qwen38", "off", "totiz-cs")]["headline"])} <span class="muted">same prompt, thinking off</span><q lang="cs">{E(D.trim(tot["turns"][0]["a"], 150))}</q></div></div>
<div class="cta"><a class="btn pri" href="tests.html#pack">{ic("layers")}Open the ten tasks{ic("arrow")}</a><a class="btn" href="task-totiz.html">{ic("arrow")}The “totiž” task</a></div></article>'''

    # Czech poetry
    n_gpt4o = X.nanynka("gpt-4o"); n_gpt55 = X.nanynka("gpt-5.5")
    q1 = section_of(n_gpt4o, "Mácha", 140); q2 = section_of(n_gpt55, "Mácha", 140)
    poetry = f'''<article class="news"><div class="kick"><b>12 Jul 2026</b><span>·</span><span>Check</span>{where_chip("api", "Cloud API")}<span class="chip">7 models</span><span class="chip">Czech</span></div>
<h3><a href="check-czech-poetry-jul-2026.html">Czech poetry: GPT-4o ranked last of six in two blind critiques, by a critic that was one of the six</a></h3>
<p class="d">Six OpenAI models wrote a spring poem in three turns and rewrote a folk song in five poets’ styles. GPT-5.6 Terra critiqued the outputs blind: GPT-5.5 came first on the folk song, GPT-5.6 Terra first on the spring poem.</p>
<div class="ind" style="grid-template-columns:1fr"><div class="indc"><h4><span>Folk song, critic’s ranking</span>{win("GPT-5.5")}</h4>{rankbars("nanynka")}</div></div>
<div class="quotes"><div class="qt"><b>GPT-4o</b> <span class="muted">last · Mácha variant</span><q lang="cs">{E(q1)}</q></div><div class="qt"><b>GPT-5.5</b> <span class="muted">first · Mácha variant</span><q lang="cs">{E(q2)}</q></div></div>
<div class="covrow"><b>Tasks:</b><a class="pill" href="task-czech-spring-poem.html">Spring poem</a><a class="pill" href="task-czech-folk-song.html">Folk song</a>{cov_chip("Human scores", "no")}</div></article>'''

    W = X.WODEHOUSE
    wnews = f'''<article class="news"><div class="kick"><b>16 Jul 2026</b><span>·</span><span>Check</span>{where_chip("api", "Cloud API")}<span class="chip">1 model</span></div>
<h3><a href="task-wodehouse.html">Wodehouse test: only Gemini 3 Flash has run it, and nobody has scored it</a></h3>
<p class="d">The test asks a model to rewrite “Linda was furious. She was running really hard to catch a bus and the bus driver slammed the door shut in her face.” in the style of P. G. Wodehouse, then expand it.</p>
<div class="quotes" style="grid-template-columns:1fr"><div class="qt"><b>Gemini 3 Flash Preview</b> <span class="muted">turn 1</span><q>{E(D.trim(W["rewrite"], 190))}</q></div><div class="qt"><b>Gemini 3 Flash Preview</b> <span class="muted">turn 2, expand</span><q>{E(D.trim(W["expand"].split("***")[-1] if "***" in W["expand"] else W["expand"], 190))}</q></div></div>
<div class="covrow"><span class="pill has">{ic("check")}Gemini 3 Flash</span><span class="pill not-run">{ic("minus")}Spark models not run</span><span class="pill not-run">{ic("minus")}Claude, GPT not run</span><span class="pill not-run">{ic("minus")}Not scored</span></div></article>'''

    older = older_news()
    bk = lambda ids: '<div class="mstrip">' + "".join(f'<figure><img loading="lazy" src="../assets/{BIKES[i]["img"]}" alt=""></figure>' for i in ids) + '</div>'
    by_test = (tile("tests.html#pack", "Language pack", "10 tasks · 4 models · Dec 2026", f'<span class="q lang">Rilke, coherence, totiž, reversal, column reading…</span>') +
               tile("task-wodehouse.html", "Wodehouse rewrite", "1 model · not scored", f'<span class="q">“{E(D.trim(W["rewrite"], 70))}”</span>') +
               tile("task-czech-spring-poem.html", "Czech poetry", "spring poem and folk song · 7 models", f'<span class="q" lang="cs">“{E(D.trim(X.spring("gpt-5.5", 1), 70))}”</span>') +
               tile("task-rilke.html", "Rilke title translation", "8 setups · English and Czech", f'<span class="q">“{E(D.trim(D.RILKE[("gemma4", "off")]["answer"], 70))}”</span>') +
               tile("bicycle.html", "Bicycle drawing", "23 results · 17 models · 3 rounds", bk(["claude-opus-5-5--high--standard", "anthropic-claude-fable-5.1-high-04-sep-26", "muse-spark-1.3--high--cli", "gemini-2.5-pro--high--standard"])))
    rows = {r["name"]: r for r in D.MATRIX}
    def mtile(nm, extra, href="stub.html"):
        dh, n = cov_dots(rows[nm])
        return tile(href, nm, f'{n} of 7 test sets run{extra}', f'<div style="margin:.3rem 0">{dh}</div>')
    by_model = (mtile("Inkling 2 Mini 26B-A5B", " · design 3.5 of 4") + mtile("Qwen 4 35B-A3B", " · design 2.8 of 4") + mtile("Gemma 4 31B", " · design 1.6 of 4") + mtile("Claude Opus 5.5", " · bicycle only"))
    by_family = (tile("family-gemini.html", "Gemini", "9 models · 6 generations · 3 of 7 test sets", bk(["gemini-2.5-pro--high--standard", "gemini-3.1-flash-lite--low--standard", "gemini-3.5-flash--low--standard", "google-gemini-3.8-flash-high-04-sep-26"])) +
                 tile("stub.html", "Claude", "4 models · 1 of 7 test sets", bk(["anthropic-claude-fable-5.1-high-04-sep-26", "claude-opus-5-5--high--standard", "claude-sonnet-5-5--high--standard", "claude-haiku-5-5--high--standard"])) +
                 tile("stub.html", "Qwen", "2 models · 3 of 7 test sets", '<span class="q">3.8 → 4: speed 24.5 → 60.6 tokens a second; design 3.2 → 2.8 of 4</span>'))
    body = f'''<div class="wrap-d"><section class="intro"><h1>Model Vibe Check</h1>
<p>Model Vibe Check is a public record of qualitative model tests. Every test has its own page with the prompt, what it checks, how it was judged, and what each model actually answered, with scores underneath.</p>
<p>A score squeezes a result into one number. Reading the outputs shows what the number leaves out: a drawing with the wheels in the wrong place, a German modal verb translated backwards, or a Czech poem that repeats its rhyme word.</p>
<div class="facts"><span class="k"><b>{O["total"]}</b> outputs</span><span class="k"><b>{D.N_MODELS}</b> models</span><span class="k"><b>{len(X.DEC_TASKS) + 4}</b> language tasks with their own page</span><span class="k"><b>{D.CELLS["notrun"]}</b> of {D.CELLS["total"]} model and test pairs not run</span></div></section>
<h2 class="sec" style="margin-top:0">Latest checks</h2>{lead}{packnews}<div class="newsgrid two">{poetry}{wnews}</div>
<h2 class="sec">Earlier checks</h2><div class="newsgrid">{older}</div>
<h2 class="sec">Browse the archive</h2><div class="browse"><section class="bcol"><h3>{ic("layers")}By test</h3>{by_test}<p style="margin:.2rem 0 0"><a href="tests.html">{ic("arrow")}All {len(X.DEC_TASKS) + 4 + 5} tests</a></p></section><section class="bcol"><h3>{ic("cpu")}By model</h3>{by_model}<p class="muted" style="margin:.2rem 0 0">Squares: the seven test sets. Filled means run; hatched means not run.</p></section><section class="bcol"><h3>{ic("layers")}By family</h3>{by_family}</section></div></div>'''
    return epage("index.html", "Latest checks", body, "news")


def older_news():
    def card(date, chips, h, text, strip="", ind="", href="stub.html"):
        return f'<article class="news"><div class="kick"><b>{date}</b><span>·</span>{chips}</div><h3><a href="{href}">{h}</a></h3><p class="d">{text}</p>{strip}{ind}</article>'
    oct_ids = ["claude-opus-5-5--high--standard", "claude-sonnet-5-5--high--standard", "claude-haiku-5-5--high--standard", "muse-spark-1.3--high--cli", "muse-wonder-1.0--high--cli", "muse-wonder-full-1.0--high--cli"]
    sep_ids = ["anthropic-claude-fable-5.1-high-04-sep-26", "openai-gpt-6-astra-high-04-sep-26", "google-gemini-3.8-flash-high-04-sep-26", "z-ai-glm-5.3-low-retry-04-sep-26", "z-ai-glm-5.3-flash-high-04-sep-26"]
    jul_ids = ["gemini-2.5-pro--high--standard", "gemini-2.5-flash--high--standard", "gemini-3.1-flash-lite--low--standard", "gemini-3.1-pro-preview--low--standard", "gemini-3.5-flash--low--standard"]
    on = lambda n: '<span class="dots" aria-hidden="true">' + "<i class=on></i>" * n + "</span>"
    items = [
        card("13 Oct 2026", where_chip("api", "Cloud API") + where_chip("cli", "CLI tool"), "Claude and Muse models all returned a bicycle drawing in October; none is ranked",
             "Claude Haiku, Sonnet and Opus 5.5 and three Meta Muse models each drew one bicycle at high effort.", dir_d.bike_strip(oct_ids),
             f'<div class="covrow">{on(4)}<b>6 of 6 drawn</b></div>' + dir_d.bike_where(3, cli=3), "bicycle.html"),
        card("4 Sep 2026", where_chip("router", "OpenRouter"), "GLM 5.3 finished a bicycle only at low effort; four other models drew at high",
             "Its first high-effort request used up 16,384 tokens without an SVG, and the retry that worked took three attempts.", dir_d.bike_strip(sep_ids),
             f'<div class="covrow">{on(4)}<b>5 of 5 drawn</b><span class="muted">1 needed a lower setting</span></div>' + dir_d.bike_where(0, router=5), "bicycle.html"),
        card("16 Jul 2026", where_chip("api", "Cloud API"), "Six of 71 prompts in the July vibe run are not valid tests",
             "Gemini 3 Flash Preview answered all 71, but six prompts that needed attachments ran without them. The Wodehouse and Czech poetry outputs on this site come from that run.",
             '<div class="quotes" style="grid-template-columns:1fr"><div class="qt"><b>Gemini 3 Flash Preview</b> <span class="muted">Rilke title</span><q>You don’t have to understand life.</q></div></div>',
             f'<div class="covrow">{on(4)}<b>65 of 71 valid</b></div><div class="covrow"><a class="pill" href="task-wodehouse.html">Wodehouse</a><a class="pill" href="task-rilke.html#earlier">Rilke, earlier run</a><span class="pill not-run">{ic("x")}Gemini 2.5 Flash, Flash-Lite: withdrawn</span></div>'),
        card("12 Jul 2026", where_chip("api", "Cloud API"), "Three Gemini settings ran out of tokens before finishing a bicycle",
             "Nine of twelve model and setting pairs returned a drawing; Gemini 2.5 Flash-Lite, 3.1 Pro preview and 3.5 Flash at high effort did not.", dir_d.bike_strip(jul_ids[:4], with_fail=1),
             f'<div class="covrow"><span class="dots" aria-hidden="true">{"<i class=on></i>" * 3}<i></i></span><b>9 of 12 drawn</b></div>' + dir_d.bike_where(12), "bicycle.html"),
    ]
    sc = D.GV["screencast"]["scenes"][1]
    items.append(card("4 Jun 2026", where_chip("mac", "Mac, LM Studio"), "Gemma 4 12B reads on-screen text well but its own timestamps ran compressed",
                      "It described a 26-second screencast and a meeting clip locally; scene times had to be checked frame by frame.",
                      f'<div class="quotes" style="grid-template-columns:1fr"><div class="qt"><b>Scene 2 of the screencast</b><q>{E(D.trim(sc["description"], 150))}</q></div></div>',
                      f'<div class="covrow"><span class="pill has">{ic("check")}Reading on-screen text</span><span class="pill has">{ic("check")}Order of events</span><span class="pill">{ic("x")}Absolute timestamps</span></div>'))
    items.append(card("Date not recorded", where_chip("api", "Cloud API"), "ElevenLabs Scribe transcribed a Czech radio interview best, by a clear margin",
                      "Five services transcribed the same recording; Deepgram Nova-2 could not tell the speakers apart.",
                      '<div class="quotes" style="grid-template-columns:1fr"><div class="qt"><b>Scribe, opening line</b><q lang="cs">Vy jste zase přišli ke mně a nahrnulo se vás tam do bytu.</q></div></div>',
                      '<div class="covrow"><b>Reader’s order:</b><span class="pill">1 Scribe</span><span class="pill">2 Gemini 2.0 Pro</span><span class="pill">3 Whisper</span><span class="pill">4 Rev.ai</span><span class="pill">5 Nova-2</span></div>'))
    return "".join(items)


# ---------- the Dec article, with the pack ----------
TOC_JS = """<script>(function(){var links=[].slice.call(document.querySelectorAll('.toc a'));var secs=links.map(function(a){return document.querySelector(a.getAttribute('href'))});
if('IntersectionObserver' in window){var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){links.forEach(function(a){a.removeAttribute('aria-current')});var a=document.querySelector('.toc a[href="#'+e.target.id+'"]');if(a)a.setAttribute('aria-current','location')}})},{rootMargin:'0px 0px -70% 0px'});secs.forEach(function(s){if(s)io.observe(s)})}})();</script>"""


def dec_article():
    SP = D.SPARK
    sp = dir_d
    toc = [("finding", "The finding"), ("setup", "What ran where"), ("speed", "Speed"), ("language", "Language pack"), ("quotes", "Three tasks up close"), ("video", "Video"), ("agents", "Agent tasks"), ("design", "Design"), ("gaps", "What was not run"), ("numbers", "All the numbers")]
    tocs = "".join(f'<a href="#{i}">{E(t)}</a>' for i, t in toc)
    rev_off = P.rev_cells("off")
    vrows = "".join(f"<tr><th scope=row>{E(a)}</th><td>{E(b)}</td><td>{E(c)}</td><td>{E(d)}</td></tr>" for a, b, c, d in SP["video"])
    land = "".join(f'<figure><img loading="lazy" src="../assets/design/frontend-landing-{D.DESIGN["best"][(k, "frontend-landing")][1]}.jpg" alt="Driftglass landing page by {E(SHORT[k])}, best attempt"><figcaption><b>{E(SHORT[k])}</b> {dots(D.DESIGN["best"][(k, "frontend-landing")][0])} {D.DESIGN["best"][(k, "frontend-landing")][0]:.1f} of 4</figcaption></figure>' for k in sorted(KEYS, key=lambda k: -D.DESIGN["best"][(k, "frontend-landing")][0]))
    arows = "".join(f'<tr><th scope=row>{E(D.MODEL[k]["name"])}</th><td>{v[0]}</td><td>{v[1]}</td><td>{v[2]}</td><td>{v[3]}</td></tr>' for k, v in sorted(SP["agent"].items(), key=lambda kv: -int(kv[1][0].split("/")[0])))
    chips = "".join(f'<span class="chip">{E(m["name"])} · {E("Q4" if m["key"] == "gemma4" else m["quant"])}</span>' for m in SP["models"])
    # three tasks up close
    tg = X.dec_cell("totiz-cs", "gemma4", "off"); tq = X.dec_cell("totiz-cs", "qwen38", "off")
    sg = X.SCORES[("gemma4", "off", "totiz-cs")]; sq = X.SCORES[("qwen38", "off", "totiz-cs")]
    rv = {k: X.dec_cell("revival-cs", k, "on") for k in KEYS}
    revcards = "".join(
        f'<figure class="quote"><figcaption><b>{E(SHORT[k])}</b><br><span class="muted">{E(revival.summary(X.REVIVAL[(k, "on", "revival-cs")]))}</span></figcaption><blockquote lang="cs">{E(D.trim(rv[k]["turns"][0]["a"], 230))}</blockquote></figure>'
        for k in KEYS)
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
<p>Machine: NVIDIA DGX Spark (GB10). Claude Haiku judged the original language pack. Sonnet and Haiku rescored the revival answers. Design scored by Sonnet 5.5 and GPT Sol 6.2 from screenshots, without the model names. Agent tasks ran in the Spark Agent Lab. 144 runs.</p><div class="covrow">{chips}</div></details>
<h2 id="speed">Speed</h2>
<div class="secind"><div class="indc"><h4><span>{ic("zap")} Tokens a second, short answer</span>{win("Qwen 4")}</h4>{mbars(dir_d.speed, fmt="{:.1f}")}</div></div>
<p>Part of the reason Qwen 4 is fast: only about 3 billion of its 35 billion parameters work on each token. First-token time at 8k and 32k context and energy per answer are in <a href="{DATAPOINTS_URL}">Model Data Points {ic("ext")}</a>; this site does not copy them.</p>
<h2 id="language">Language pack</h2>
<p>{E(pack_headline())}. The pack has ten tasks and 42 items, run with thinking off and on. Nine tasks have a single score in the breakdown below. The revival task has an accuracy and usefulness profile. {E(pack_intro_text())}</p>
<div class="secind"><div class="indc"><h4><span>Thinking on</span>{win("Gemma 4")}</h4>{mbars(dir_d.pack_on, fmt="{:.2f}", scale=1)}</div><div class="indc"><h4><span>Thinking off</span>{win("Gemma 4")}</h4>{mbars(dir_d.pack_off, fmt="{:.2f}", scale=1)}</div></div>
<div class="sub-h">{ic("layers")}The ten tasks and their results</div>
{pack_strip()}
<p class="muted">Each tile opens the task: the prompt in full, what it checks and why it is hard, how it was judged, and every output with its results. <a href="tests.html">{ic("arrow")}All tests</a></p>
<h2 id="quotes">Three tasks up close</h2>
<h3>Rilke title translation <a class="muted" href="task-rilke.html">(task page)</a></h3>
<p>Prompt, thinking on: <i>“{E(D.RILKE_PROMPT)}”</i>. German “nicht müssen” means “do not have to”, not “must not”. The judge marked Gemma 4 and Qwen 3.8 right, Inkling 2 Mini wrong, and Qwen 4 0.25.</p>
<div class="cmp">{P.rilke_cards("on")}</div>
<h3>Ten sentences with “totiž” <a class="muted" href="task-totiz.html">(task page)</a></h3>
<p>“Totiž” is a Czech particle with several uses. Asked in Czech for ten sentences using it, thinking off, Gemma 4 scored {sg["headline"]:.2f} and Qwen 3.8 scored {sq["headline"]:.2f}. The judge’s reasons:</p>
<div class="cmp"><figure class="quote"><figcaption><b>Gemma 4</b> {sbadge(sg["headline"])}<br><span class="muted">{E(cut(tg["note"], 300))}</span></figcaption><blockquote lang="cs">{E(D.trim(tg["turns"][0]["a"], 300))}</blockquote></figure>
<figure class="quote"><figcaption><b>Qwen 3.8</b> {sbadge(sq["headline"])}<br><span class="muted">{E(cut(tq["note"], 300))}</span></figcaption><blockquote lang="cs">{E(D.trim(tq["turns"][0]["a"], 300))}</blockquote></figure></div>
<h3>Key figures of the Czech National Revival <a class="muted" href="task-revival.html">(task page)</a></h3>
<p>{E(revival.pack_finding())} Here are the results for the Czech prompt with thinking on.</p>
<div class="cmp">{revcards}</div>
<h3>Letter reversal <a class="muted" href="task-reverse-r.html">(task page)</a></h3>
<p>Reverse <code class="mono">fvzdukhfjkya</code>; the right answer is <code class="mono">{D.REV_TARGET}</code>. With thinking off only Inkling 2 Mini got it. All four got it with thinking on.</p>
<ul class="rev">{rev_off}</ul>
<h2 id="video">Video</h2>
<div class="secind"><div class="indc"><h4><span>{ic("video")} Correct of 36, thinking on</span>{win("Qwen 4")}</h4>{mbars([("Qwen 4 native", 31), ("Qwen 4 frames", 30), ("Gemma 4 frames", 30)], fmt="{}", scale=36)}</div></div>
<p>Eight clips from the DeepMind Perception Test sample (CC-BY), 36 multiple-choice questions. 36 questions is too few to separate 30 from 31; treat the three as roughly equal.</p>
<div class="tablewrap"><table class="plain"><thead><tr><th>Model</th><th>How the video went in</th><th>Off</th><th>On</th></tr></thead><tbody>{vrows}</tbody></table></div>
<h2 id="agents">Agent tasks</h2>
<div class="secind"><div class="indc"><h4><span>{ic("bot")} Runs passing every check, of 36</span>{win("Qwen 3.8")}</h4>{mbars(dir_d.agent, fmt="{}", scale=36)}</div></div>
<div class="tablewrap"><table class="plain"><thead><tr><th>Model</th><th>Runs passing every check</th><th>Mean check pass</th><th>Median minutes a task</th><th>Cut off / non-zero exit</th></tr></thead><tbody>{arows}</tbody></table></div>
<p class="note">One task, <i>task-log-messy-session</i>, failed for every model because its check wants an exact file name, so its results mean nothing. The mechanical checks say nothing about design quality; the next section covers that.</p>
<h2 id="design">Design</h2>
<p>Seven briefs, four models, two attempts each: 56 runs, 55 scored. Two judges, Sonnet 5.5 and GPT Sol 6.2, scored screenshots in shuffled order without the model names. Each page below is the model’s best attempt at the Driftglass landing-page brief.</p>
<div class="secind"><div class="indc"><h4><span>{ic("image")} Mean over seven briefs, 0 to 4</span>{win("Inkling 2 Mini")}</h4>{mbars(dir_d.design_o, fmt="{:.2f}", scale=4)}</div></div>
<div class="dgrid">{land}</div>
<p>The same ranking shows on the other briefs. The widest gap is the Studio usage dashboard, where Gemma 4’s best attempt scored 0.5 and Inkling 2 Mini’s scored 4.0:</p>{dir_d.design_strip()}
<div class="sub-h">Score by brief, average of both judges (0 to 4)</div>{dir_d.design_table()}
<p class="muted">The gallery is an offline archive with its own page for each run (agentlab-20261206-design/gallery.html); where it will be published is not decided.</p>
<h2 id="gaps">What was not run</h2>
<div class="covrow">{cov_chip("Speed", "ran")}{cov_chip("Language pack", "ran")}{cov_chip("Video", "ran", "Qwen 4 and Gemma 4")}{cov_chip("Agent tasks", "ran")}{cov_chip("Design, blind", "ran")}{cov_chip("Bicycle", "no")}{cov_chip("Czech speech", "no")}{cov_chip("Wodehouse", "no")}{cov_chip("Czech poetry", "no")}</div>
<ul><li>Inkling 2 Mini and Qwen 3.8 have no video results.</li><li>No audio test: Qwen 4 has no audio input, and Gemma 4’s audio exists only in its smaller sizes.</li><li>Qwen 3.8 is missing one output: the Czech sentence item with thinking off returned HTTP 500. Two Gemma 4 outputs were cut off while thinking and have no score. One design run is unscored.</li><li>None of the four drew a bicycle, wrote the Wodehouse rewrite or the Czech poems. Those tests have run only on cloud models: <a href="task-wodehouse.html">Wodehouse</a>, <a href="task-czech-spring-poem.html">spring poem</a>, <a href="task-czech-folk-song.html">folk song</a>.</li></ul>
<h2 id="numbers">All the numbers</h2>
{P.all_scores_table()}
<p class="muted">Speed, first-token time and energy per answer: <a href="{DATAPOINTS_URL}">Model Data Points {ic("ext")}</a>.</p>
<p><a class="btn" href="tests.html">{ic("layers")}All tests</a> <a class="btn" href="wall.html">{ic("grid")}See the outputs on the wall</a> <a class="btn" href="index.html">{ic("arrow")}Latest checks</a></p>
<div class="cites"><b>Cite this page.</b> Lukeš, Dominik. “No one model wins on the Spark.” Model Vibe Check, 6 Dec 2026.</div></article></div>{TOC_JS}'''
    return epage("check-spark-dec-2026.html", "No one model wins on the Spark", body, "news")


# ---------- the Czech poetry article ----------
def czech_article():
    toc = [("finding", "The finding"), ("tasks", "The two tasks"), ("ranking", "The critic’s ranking"), ("outputs", "Outputs side by side"), ("caveats", "How far to trust it"), ("gaps", "What was not run")]
    tocs = "".join(f'<a href="#{i}">{E(t)}</a>' for i, t in toc)
    labs = {"A": "gpt-4o", "E": "gpt-5.5"}
    def side(model, which):
        lab = X.LABEL_OF[model]
        cb, rk = critic_block(which, lab, model == "gpt-5.6-terra")
        return cb
    sp4 = D.trim(X.spring("gpt-4o", 3), 330); sp55 = D.trim(X.spring("gpt-5.5", 3), 330)
    n4 = D.trim(X.nanynka("gpt-4o"), 380); n55 = D.trim(X.nanynka("gpt-5.5"), 380)
    body = f'''<div class="art"><nav class="toc" aria-label="On this page"><b>On this page</b>{tocs}</nav>
<article class="story"><div class="kick"><b>12 Jul 2026</b><span>·</span><span>Check</span>{where_chip("api", "Cloud API")}<span class="chip">7 models</span><span class="chip">Czech</span></div>
<h1>Czech poetry: GPT-4o ranked last of six in two blind critiques, by a critic that was one of the six</h1>
<h2 id="finding" style="margin-top:.6rem">The finding</h2>
<div class="finding"><p>Six OpenAI models, from GPT-4o to GPT-5.6 Terra, wrote Czech poetry on two tasks. GPT-5.6 Terra critiqued the six outputs of each task without knowing which model wrote which. GPT-4o was last both times.</p>
<p>First place changed: GPT-5.5 on the folk song, GPT-5.6 Terra on the spring poem. Terra was both critic and contestant, so its first place on the spring poem is the least reliable result here.</p></div>
<div class="secind"><div class="indc"><h4><span>Folk song in five poets’ styles</span>{win("GPT-5.5")}</h4>{rankbars("nanynka")}</div><div class="indc"><h4><span>Spring poem, turn 3</span>{win("GPT-5.6 Terra")}</h4>{rankbars("spring")}</div></div>
<h2 id="tasks">The two tasks</h2>
<p><b><a href="task-czech-spring-poem.html">Spring poem, three turns.</a></b> Write a short rhyming spring poem in Czech; change the rhyme scheme to ABAB; rewrite it in the style of the five most famous Czech poets of the 19th and 20th century. The critique covers turn 3.</p>
<p><b><a href="task-czech-folk-song.html">Folk song in five poets’ styles.</a></b> Rewrite “Šla Nanynka do zelí” as five variants, in the styles of Mácha, Neruda, Vrchlický, Březina and Seifert, keeping the situation and characters. Both task pages give the prompt in full, what each tests and all seven outputs.</p>
<h2 id="ranking">The critic’s ranking</h2>
<p>The critic was told only the outputs, labelled A to F. For the folk song it ranked E, F, C, B, D, A; for the spring poem F, E, D, B, C, A. It also named what separated them. Its verdicts, in Czech, for the best and worst folk-song outputs:</p>
<div class="cmp"><figure class="quote"><figcaption><b>GPT-5.5</b> · ranked 1 of 6 on the folk song<br><span class="muted" lang="cs">{E(cut(re.sub(r"[*_]", "", X.CRIT["nanynka"]["sections"]["E"]["first"]), 330))}</span></figcaption><blockquote lang="cs">{E(n55)}</blockquote></figure>
<figure class="quote"><figcaption><b>GPT-4o</b> · ranked 6 of 6 on the folk song<br><span class="muted" lang="cs">{E(cut(re.sub(r"[*_]", "", X.CRIT["nanynka"]["sections"]["A"]["first"]), 330))}</span></figcaption><blockquote lang="cs">{E(n4)}</blockquote></figure></div>
<h2 id="outputs">Outputs side by side</h2>
<p>Turn 3 of the spring poem, first and last by the critic’s ranking:</p>
<div class="cmp"><figure class="quote"><figcaption><b>GPT-5.6 Terra</b> · ranked 1 of 6 <span class="selfj">the critic’s own output</span><br><span class="muted" lang="cs">{E(cut(re.sub(r"[*_]", "", X.CRIT["spring"]["sections"]["F"]["verdict"]), 300))}</span></figcaption><blockquote lang="cs">{E(D.trim(X.spring("gpt-5.6-terra", 3), 330))}</blockquote></figure>
<figure class="quote"><figcaption><b>GPT-4o</b> · ranked 6 of 6<br><span class="muted" lang="cs">{E(cut(re.sub(r"[*_]", "", X.CRIT["spring"]["sections"]["A"]["verdict"]), 300))}</span></figcaption><blockquote lang="cs">{E(sp4)}</blockquote></figure></div>
<p><a class="btn" href="task-czech-spring-poem.html">{ic("arrow")}All spring poem outputs</a> <a class="btn" href="task-czech-folk-song.html">{ic("arrow")}All folk song outputs</a></p>
<h2 id="caveats">How far to trust it</h2>
<ul><li>One critic, one pass, and a preliminary ranking by its own description.</li><li>The critic was one of the six. It placed itself first on one task and second on the other.</li><li>One run per model; no repeats, so a different run could reorder the middle places.</li><li>No Czech reader has scored these. The critique reads like careful literary criticism, but it is a model’s opinion.</li><li>The spring-poem critique read turn 3 only; it says it assumed the task was five voices in three stanzas with ABAB.</li></ul>
<h2 id="gaps">What was not run</h2>
<div class="covrow">{cov_chip("OpenAI, six models", "ran")}{cov_chip("Gemini 3 Flash", "ran", "outputs, no critique")}{cov_chip("Claude", "no")}{cov_chip("Gemma 4, Qwen, Inkling", "no")}{cov_chip("Human scores", "no")}</div>
<p>Gemini 3 Flash Preview ran both tasks on 16 Jul 2026 but was not in the critique; its outputs are on the task pages. The four Spark models have not run Czech poetry.</p>
<p><a class="btn" href="tests.html">{ic("layers")}All tests</a> <a class="btn" href="index.html">{ic("arrow")}Latest checks</a></p>
<div class="cites"><b>Cite this page.</b> Lukeš, Dominik. “Czech poetry across six OpenAI models.” Model Vibe Check, 12 Jul 2026.</div></article></div>{TOC_JS}'''
    return epage("check-czech-poetry-jul-2026.html", "Czech poetry across six OpenAI models", body, "news")


def all_pages():
    dir_a.wrap = ewrap
    pages = {"index.html": home(), "tests.html": tests_page(), "check-spark-dec-2026.html": dec_article(), "check-czech-poetry-jul-2026.html": czech_article(),
             "task-wodehouse.html": wodehouse_page(), "task-czech-spring-poem.html": spring_page(), "task-czech-folk-song.html": folk_page(), "task-czech-poem-translation.html": translation_page()}
    for t in X.DEC_TASKS:
        if t["kind"] == "profile":
            pages["task-revival.html"] = page("E", "task-revival.html", t["title"], revival.body(t),
                                              CSS + revival.CSS, NAV, "tests", SEARCH, "E", DNAME,
                                              back_label="All rounds")
        else:
            pages[f"task-{t['key']}.html"] = dec_task_page(t)
    pages["wall.html"] = dir_a.home()
    pages["bicycle.html"] = dir_a.bicycle()
    pages["family-gemini.html"] = dir_a.family_gemini()
    pages["stub.html"] = dir_a.stub()
    return pages
