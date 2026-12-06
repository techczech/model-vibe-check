from html import escape as E
import data as D
from ui import ic, BASE_CSS, THEME_PREPAINT, COMMON_JS
import parts as P

CSS = P.tokens(
    {"bg": "#f6f7f8", "surface": "#ffffff", "ink": "#14202b", "muted": "#4b5a68", "line": "#d0d8df", "link": "#124fb8", "link-h": "#0b3a8c",
     "accent": "#175cd3", "accent-soft": "#e6eefc", "on-accent": "#fff", "focus": "#b54708", "hatch": "#c9d0db", "overlay": "rgba(10,15,30,.55)",
     "ribbon-bg": "#14202b", "ribbon-ink": "#fff", "sans": "ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,sans-serif", "mono": "ui-monospace,SFMono-Regular,Menlo,monospace",
     **P.CAT_LIGHT, **P.SCORE_TOKENS_L},
    {"bg": "#0e1318", "surface": "#161d24", "ink": "#e8edf2", "muted": "#9fb0bf", "line": "#2a3641", "link": "#8fb7ff", "link-h": "#bfd5ff",
     "accent": "#7fb0ff", "accent-soft": "#17233c", "on-accent": "#08142a", "focus": "#ffbd6e", "hatch": "#2a3641", "overlay": "rgba(0,0,0,.65)",
     "ribbon-bg": "#e8edf2", "ribbon-ink": "#0e1318", **P.CAT_DARK, **P.SCORE_TOKENS_D},
) + P.PLAIN_TABLE_CSS + """
.wrap{max-width:78rem;margin:0 auto;padding:1.2rem 1rem 3rem}
h1{font-size:2.4rem;margin:.3rem 0 .6rem}
.top{background:var(--surface);border:1px solid var(--line);border-radius:.9rem;padding:1.1rem 1.3rem;margin-bottom:1.4rem}
.top .ask{font-size:1.35rem;font-weight:700;margin:0 0 .5rem}
.r2{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);background:var(--surface);border:2px solid var(--accent);border-radius:.9rem;overflow:hidden;margin-bottom:1.4rem}
.r2 img{display:block;width:100%;height:100%;object-fit:cover;object-position:top;background:#fff}
.r2 .in{padding:1rem 1.3rem 1.2rem;display:flex;flex-direction:column;gap:.6rem}
.r2 h2{font-size:1.8rem}.r2 ul{margin:0;padding:0;list-style:none}.r2 li a{display:flex;gap:.4rem;align-items:center}
.r2 .btn.pri{background:var(--accent);color:var(--on-accent);border-color:var(--accent);font-weight:700;justify-content:center}
.kick2{color:var(--muted);margin:0}
.dirs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1rem}
.dir{background:var(--surface);border:1px solid var(--line);border-radius:.9rem;overflow:hidden;display:flex;flex-direction:column}
.dir:has(a:focus-visible){border-color:var(--accent)}
.dir img{display:block;width:100%;aspect-ratio:16/10;object-fit:cover;object-position:top;border-bottom:1px solid var(--line);background:#fff}
.dir .in{padding:.9rem 1.1rem 1.1rem;display:flex;flex-direction:column;gap:.5rem;flex:1}
.dir h2{display:flex;gap:.6rem;align-items:center;font-size:1.5rem}
.dir h2 .bd{display:inline-grid;place-items:center;width:2.6rem;height:2.6rem;border-radius:.6rem;background:var(--ink);color:var(--bg);font-size:1.7rem}
.dir ul{margin:0;padding:0;list-style:none;display:grid;gap:.15rem}
.dir li a{display:flex;gap:.4rem;align-items:center}
.dir .btn.pri{background:var(--accent);color:var(--on-accent);border-color:var(--accent);font-weight:700;justify-content:center}
h2.sec{font-size:1.6rem;margin:2rem 0 .6rem}
.real{background:var(--surface);border:1px dashed var(--line);border-radius:.8rem;padding:.8rem 1.1rem}
@media (max-width:60rem){.r2{grid-template-columns:1fr}.dirs{grid-template-columns:1fr}h1{font-size:2rem}}
"""

DIRS = [
    ("A", "Gallery first", "a-gallery-first",
     "Home is a wall of real outputs, filtered by test, model family and where it ran.",
     "A comparison is a saved set of filters plus notes. Coverage shows as greyed filter values marked “not run”.",
     [("Home: the wall", "index.html"), ("Test gallery: bicycle", "bicycle.html"), ("Family: Gemini", "family-gemini.html"), ("Check: Spark, Dec 2026", "check-spark-dec-2026.html")]),
    ("B", "Story first", "b-story-first",
     "Home is a list of checks. Each one reads as a short article: question, answer in plain sentences, outputs, numbers.",
     "Galleries are the archive behind the articles. Coverage shows in a “what was not run” list on every check and model page.",
     [("Home: checks and archive", "index.html"), ("Check: Spark, Dec 2026", "check-spark-dec-2026.html"), ("Test archive: bicycle", "bicycle.html"), ("Model: Gemma 4 31B", "model-gemma4-31b.html")]),
    ("C", "Matrix first", "c-matrix-first",
     "Home is one grid: every model against every test. Filled cells open the outputs; empty cells say “not run”.",
     "Coverage is the structure of the page, not a note on it. Galleries open from column headings, family names and cells.",
     [("Home: model by test matrix", "index.html"), ("Test gallery: bicycle", "bicycle.html"), ("Family: Qwen", "family-qwen.html"), ("Check: Spark, Dec 2026", "check-spark-dec-2026.html")]),
]

def round_card(kick, title, text, links, folder, img, primary=True):
    lis = "".join(f'<li><a href="{folder}/{h}">{ic("arrow")}{E(t)}</a></li>' for t, h in links)
    return f'''<section class="r2"><a href="{folder}/index.html" tabindex="-1" aria-hidden="true"><img src="screens/{img}" alt="" loading="lazy"></a><div class="in"><p class="kick2">{E(kick)}</p><h2>{E(title)}</h2>
<p style="margin:0">{E(text)}</p><ul>{lis}</ul><a class="btn pri" href="{folder}/index.html">Open {E(kick.split(" ·")[0].lower())}</a></div></section>'''

R3_LINKS = [("Front page: latest checks, with the language pack", "index.html"), ("All tests", "tests.html"), ("Task page: Rilke title translation", "task-rilke.html"), ("Task page: Wodehouse", "task-wodehouse.html"),
            ("Task page: Czech folk song in five poets’ styles", "task-czech-folk-song.html"), ("Article: Dec 2026 Spark comparison", "check-spark-dec-2026.html"), ("Article: Czech poetry", "check-czech-poetry-jul-2026.html")]

def html():
    cards = []
    for badge, name, folder, l1, l2, links in DIRS:
        lis = "".join(f'<li><a href="{folder}/{h}">{ic("arrow")}{E(t)}</a></li>' for t, h in links)
        cards.append(f'''<section class="dir"><a href="{folder}/index.html" tabindex="-1" aria-hidden="true"><img src="screens/{badge.lower()}-home.png" alt="" loading="lazy"></a><div class="in"><h2><span class="bd" aria-hidden="true">{badge}</span>{E(name)}</h2><p style="margin:0">{E(l1)}</p><p style="margin:0" class="muted">{E(l2)}</p><ul>{lis}</ul><a class="btn pri" href="{folder}/index.html">Open direction {badge}</a></div></section>''')
    R3 = round_card("Round 3 · 6 Dec 2026 (Sun, today), after your verdict on round 2", "A page for every task, and articles that point to the tasks",
                    "Every test now has its own page: the prompt in full, what it checks and why it is hard, how it was judged, and every model’s output with its score and the judge’s reason. That includes all ten tasks in the December language pack, the Wodehouse test and the Czech poetry tests. The front page and the articles show the pack task by task and link to each page.",
                    R3_LINKS, "e-round-3", "e-home.png")
    html = f'''<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Model Vibe Check: site directions</title><meta name="color-scheme" content="light dark">{THEME_PREPAINT}<style>{BASE_CSS}{CSS}</style></head>
<body><a class="skip" href="#main">Skip to content</a>
<div class="ribbon" role="note"><span><b>Mockups for choosing a direction.</b> Nothing is built. Round 3 is the latest. 6 Dec 2026 (Sun, today).</span><span class="spacer"></span><button class="btn" id="theme-btn" type="button">{ic("theme")}<span class="lbl">System</span></button></div>
<main id="main" class="wrap"><h1>Model Vibe Check: site directions</h1>
<div class="top"><p class="ask">Decision required: is round 3 the direction to build, or what should change?</p><p style="margin:0">Round 3 answers your note on round 2: the full language pack is shown, task by task, and articles point to the task pages as well as the model results. Rounds 1 and 2 are below, unchanged.</p></div>
{R3}
<h2 class="sec">Round 2: news-style front page</h2>
<section class="r2"><a href="d-round-2/index.html" tabindex="-1" aria-hidden="true"><img src="screens/d-home.png" alt="" loading="lazy"></a><div class="in"><p class="kick2">Round 2 · 6 Dec 2026 (Sun, today), after your verdict on round 1</p><h2>A’s look with a news-style front page</h2>
<p style="margin:0">The front page opens with a short intro, then the latest checks as news items. Each has a headline that states the finding and a strip of real evidence: output thumbnails, winner badges, mini bars, score dots and a coverage line. A browse band leads into the galleries. The Dec 2026 comparison is now an article.</p>
<ul><li><a href="d-round-2/index.html">{ic("arrow")}Front page: latest checks</a></li><li><a href="d-round-2/check-spark-dec-2026.html">{ic("arrow")}Article: No one model wins on the Spark</a></li><li><a href="d-round-2/bicycle.html">{ic("arrow")}Bicycle gallery (A’s wall)</a></li><li><a href="d-round-2/family-gemini.html">{ic("arrow")}Family page: Gemini (A’s columns)</a></li></ul>
<a class="btn pri" href="d-round-2/index.html">Open round 2</a></div></section>
<h2 class="sec">Round 1: three directions</h2>
<div class="top">
<p style="margin:0">The planned site, vibecheck.semanticmachines.fyi, is a public record of qualitative model tests: you read what models produced, side by side, with scores underneath. It replaces the one-off pages under semanticmachines.fyi/benchmarks. One result is one model on one test, with its setup (provider or machine, engine, quantisation) and date. The three directions differ in what the home page is.</p>
<p style="margin:.7rem 0 0"><b>Round 1 recommendation, now superseded by your verdict: C as the base.</b> It is the only direction where partial coverage is the structure of the page rather than a note, and each new release adds a row without redesign. Take B’s article layout for checks and A’s wall as the view inside each test gallery. If you want only one, C.</p></div>
<div class="dirs">{"".join(cards)}</div>
<h2 class="sec">How each direction meets the four constraints</h2>
<div class="tablewrap"><table class="plain"><thead><tr><th></th><th>A. Gallery first</th><th>B. Story first</th><th>C. Matrix first</th></tr></thead><tbody>
<tr><th scope="row">Partial coverage</th><td>Filter values with no results are greyed and say “not run”; a coverage line on each gallery.</td><td>“What was not run” list on each check; “not run” entries on model and archive pages.</td><td>The grid itself: hatched cells for not run, amber for tried and failed, grey for cannot take the input. {D.CELLS["notrun"]} of {D.CELLS["total"]} pairs are not run.</td></tr>
<tr><th scope="row">Gallery per test</th><td>Filterable wall with a setup record behind every card.</td><td>Archive grouped by round, with a paragraph on how each round ran.</td><td>Model by setting grid of drawings, with “not run” cells visible.</td></tr>
<tr><th scope="row">Per model and family</th><td>Family page: one column per generation, drawings plus a coverage grid.</td><td>Model page: setups, coverage list, results newest first.</td><td>Family page: model rows by test columns, gaps for earlier generations.</td></tr>
<tr><th scope="row">Comparison</th><td>A saved view with pinned outputs; opens as a wall.</td><td>An article with a short answer and outputs in the text.</td><td>A small matrix of the check’s models against measures, each number linking to its outputs.</td></tr>
<tr><th scope="row">Where it ran</th><td>A filter on every wall; a chip on every card.</td><td>A setup box at the top of each check; a chip on every result.</td><td>Setup under each model name; a chip beside each model in test grids.</td></tr></tbody></table></div>
<h2 class="sec">What is real in the mockups</h2>
<div class="real"><p>All outputs, scores, counts and setups are from the record: the bicycle, Czech transcription, Gemma video and July vibe-run pages, and the December 2026 Spark comparison ({D.OUTPUTS["total"]} outputs, {D.N_MODELS} models). Counts such as “{D.CELLS["notrun"]} not run” are computed from that record.</p>
<p>The blind design gallery for the December comparison is shown with four of its screenshots, model names hidden; the full gallery is an offline archive with no public address yet. Speed and energy numbers link to <a href="{P.__dict__.get("DATAPOINTS_URL", "https://datapoints.semanticmachines.fyi/")}">Model Data Points</a> instead of being repeated. Page types without a mockup link to one explanatory page.</p>
<p class="muted">Rules applied in all three: light and dark with a system, light, dark switch; phone width; base text 18px with nothing below it; search on <kbd>/</kbd> and <kbd>⌘K</kbd>; a <kbd>?</kbd> keys sheet with an off switch; no purple or pink. Set up and rebuild: <code>_source/build.py</code>.</p></div></main>
<div class="toast" id="toast" role="status" aria-live="polite"></div><script>{COMMON_JS}</script></body></html>'''
    return html
