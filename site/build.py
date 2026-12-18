"""Build the public Model Vibe Check site from the bundled result snapshot."""
import argparse
from collections import defaultdict
from html import escape
import json
from pathlib import Path
import re
import shutil

from approved import DESIGN, SITE, load

TITLE = "Model Vibe Check"
DATA = SITE / "data"
NAV = [
    ("news", "Latest", "index.html", "star"),
    ("tests", "Tests", "tests.html", "layers"),
    ("models", "Models", "models.html", "cpu"),
    ("wall", "All outputs", "wall.html", "grid"),
    ("about", "About", "about.html", "book"),
]
EXHIBIT_CSP = "sandbox allow-scripts; default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; font-src data:"
CSS = """
.tk,.wrap-d,.art,.hdr,.ftr{overflow-wrap:anywhere;padding-inline:16px}
.tk>*{min-width:0}
.site-result,.site-tile,.site-news{min-width:0}
.site-result header{display:flex;flex-wrap:wrap;gap:.2rem .65rem;align-items:baseline}
.site-result .sub{margin:.25rem 0 .75rem}
.site-result .facts{margin:.4rem 0 .8rem}
.site-result img{display:block;width:100%;max-height:34rem;object-fit:contain;background:#fff;border-radius:.5rem}
.site-result h3{font-size:1.15rem}
.site-result .ans{min-width:0}
.site-result[tabindex]:target{outline:3px solid var(--accent);outline-offset:3px}
.site-result p{margin-bottom:.5rem}
.site-tile{display:flex;flex-direction:column;gap:.2rem;text-decoration:none;color:var(--ink)}
.site-tile:hover b{text-decoration:underline}
.site-tile img{background:#fff;aspect-ratio:16/10;object-fit:contain}
.site-links{display:flex;flex-wrap:wrap;gap:.4rem;margin:.7rem 0 0}
.site-links .btn{font-size:.9rem}
.site-kicker{margin-bottom:.5rem}
.site-status{background:var(--mid-bg);color:var(--mid-ink);font-weight:650}
.site-progress{padding:.65rem .85rem;border:1px solid var(--c-cli);border-radius:.5rem;background:var(--mid-bg);color:var(--mid-ink);margin:.75rem 0}
.site-facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,11rem),1fr));gap:.5rem;margin:.55rem 0 .85rem}
.site-facts div{padding:.45rem .6rem;border:1px solid var(--line);border-radius:.45rem;background:var(--bg)}
.site-facts dt{font-size:.84rem;color:var(--muted)}
.site-facts dd{margin:0;font-weight:650}
.site-source{font-size:.83rem;color:var(--muted)}
.site-compact{margin-top:1.1rem}
.site-model .hgrid{margin-top:.45rem}
.site-model .hgrid .hc{height:100%}
.site-exhibit iframe{display:block;border:1px solid var(--line);width:100%;height:75vh;min-height:22rem}
.site-exhibit p{margin:.7rem 0}
.pbox pre{overflow-wrap:anywhere}
.ans pre{white-space:pre-wrap;overflow-wrap:anywhere}
@media(max-width:650px){
  .hdr{gap:.4rem;justify-content:space-between}
  .hdr .nav{order:3;flex:0 0 100%;gap:.1rem}
  .hdr .nav a{font-size:.85rem;padding:.35rem .45rem}
  .hdr .nav .ic{display:none}
  .hdr .tools .lbl,.hdr .tools .lbl-s{display:none}
  .site-news.news,.site-news.news.lead,.intro{padding-inline:1rem}
  .tk h1,.intro h1{font-size:1.95rem}
}
"""

def esc(value):
    return escape(str(value))

def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")

def url(key):
    return f"task-{key}.html"

def model_url(name):
    return f"model-{slug(name)}.html"

def family_url(name):
    return f"family-{slug(name)}.html"

def caption_date(date):
    from datetime import date as iso_date
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        day = iso_date.fromisoformat(date)
        return f"{day.day} {day:%b %Y}"
    return date

def link(href, label, cls="btn"):
    return f'<a class="{cls}" href="{esc(href)}">{esc(label)}</a>'

def chip(label, cls=""):
    return f'<span class="chip {cls}">{esc(label)}</span>'

def facts(rows):
    return '<dl class="site-facts">' + "".join(f'<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>' for k, v in rows) + "</dl>" if rows else ""

def grouped(rows, key):
    out = defaultdict(list)
    for row in rows:
        out[row[key]].append(row)
    return out

def heading(title, lead, crumb="Tests", href="tests.html"):
    return f'<div class="crumbs">{link(href, crumb, "muted")}</div><h1>{esc(title)}</h1><p class="lede">{esc(lead)}</p>'

class Site:
    def __init__(self, source):
        self.approved = load(source)
        self.ui = __import__("ui")
        self.md = __import__("md")
        self.lang = self.approved.X
        # The approved task bodies render model-authored links as text in production.
        # Primary evidence links in editorial and Revival markup remain clickable.
        self.approved.ans_block = lambda text, lang=None, plain=False, mono=False: self.md.block(
            text, lang=lang, plain=plain, mono=mono, links=False
        )
        self.extra_tasks = json.loads((DATA / "tasks.json").read_text())
        self.tasks = {
            row["key"]: row for row in [
                *self.lang.DEC_TASKS,
                *self.extra_tasks,
            ]
        }
        self.results = json.loads((DATA / "results.json").read_text())
        for path in sorted((DATA / "results").glob("*.json")):
            self.results.append(json.loads(path.read_text()))
        self.by_task = grouped(self.results, "task")
        self.all_results = self.results + self.language_results()
        self.by_model = grouped(self.all_results, "model")
        self.by_family = grouped(self.all_results, "family")
        assert len(self.tasks) == len(self.lang.DEC_TASKS) + len(self.extra_tasks)
        assert all(r["task"] in self.tasks for r in self.all_results)
        assert len({(r["task"], r["id"]) for r in self.all_results}) == len(self.all_results)
        assert len({slug(m) for m in self.by_model}) == len(self.by_model)
        self.search = [
            ("Checks", [("December Spark comparison", "check-spark-dec-2026.html", "5–7 Dec 2026"),
                        ("Czech poetry compared", "check-czech-poetry-jul-2026.html", "July and December 2026")]),
            ("Tasks", [(t["title"], url(t["key"]), t.get("status", "")) for t in self.tasks.values()]),
            ("Models", [(m, model_url(m), self.by_model[m][0]["family"]) for m in sorted(self.by_model)]),
            ("Families", [(f, family_url(f), "") for f in sorted(self.by_family)]),
        ]

    def language_results(self):
        out = []
        for t in self.lang.DEC_TASKS:
            for key, thinking in self.lang.SETUPS:
                entry = self.approved.D.MODEL[key]
                for item in t["items"]:
                    cell = self.lang.dec_cell(item, key, thinking)
                    ident = f"{item}-{key}-{thinking}"
                    if t["key"] == "revival":
                        anchor = self.lang.REVIVAL[key, thinking, item]["id"]
                    else:
                        anchor = f"result-{item}-{key}-{thinking}"
                    out.append(dict(
                        id=ident, task=t["key"], model=entry["name"], family=entry["family"],
                        machine="NVIDIA DGX Spark (GB10)", engine=entry["engine"],
                        quant=entry["quant"].split(" (")[0], thinking=thinking, date="5–6 Dec 2026",
                        href=f"{url(t['key'])}#{anchor}",
                        answers=[dict(text=cell["turns"][-1]["a"] if cell["turns"] else "", lang=self.approved.lang_of(item))],
                    ))
            for i, row in enumerate(self.lang.EARLIER.get(t["key"], [])):
                out.append(dict(id=f"{t['key']}-gemini-july-{i}", task=t["key"], model=self.lang.GEM,
                                family="Gemini", machine="Provider cloud", engine="Google Gemini API",
                                quant="Undisclosed", thinking="Unrecorded", date="2026-07-16",
                                href=f"{url(t['key'])}#earlier", answers=[dict(text=row["answer"], lang="en")]))
        return out

    def page(self, filename, title, body, active="tests", extra_css=""):
        return self.ui.page("", filename, title, body, self.approved.CSS + CSS + extra_css,
                            NAV, active, self.search, "", "", production=True,
                            extra_dialogs="""<script>
function openResult() {
  var target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
  if (!target) return;
  var detail = target.closest('details');
  while (detail) { detail.open = true; detail = detail.parentElement.closest('details'); }
  target.scrollIntoView();
}
addEventListener('hashchange', openResult);
if (location.hash) openResult();
</script>""")

    def setup(self, row):
        think = row["thinking"]
        if think in (True, False, "on", "off"):
            think = "On" if think in (True, "on") else "Off"
        return f'{esc(caption_date(row["date"]))} · {esc(row["machine"])} · {esc(row["engine"])} · Quantisation {esc(row["quant"])} · Thinking {esc(think.lower())}'

    def result_url(self, row):
        return row.get("href") or f"{url(row['task'])}#result-{row['id']}"

    def ratings(self, row):
        panels = []
        for judge in row.get("judges", []):
            if not judge["criteria"]:
                continue
            values = []
            for title, value in judge["criteria"].items():
                score, note = value if isinstance(value, (list, tuple)) else (value, "")
                values.append(f'<li><strong>{esc(title.replace("_", " ").capitalize())}</strong> {esc(score)}. {esc(note)}</li>')
            panels.append(f'<details class="full"><summary>{esc(judge["name"])}’s scores</summary><ul>{"".join(values)}</ul></details>')
        return "".join(panels)

    def result(self, row):
        header = (f'<header><h3>{link(model_url(row["model"]), row["model"], "result-model")}</h3>'
                  f'{link(url(row["task"]), "Task and prompt", "site-source")}</header>'
                  f'<p class="sub">{self.setup(row)}</p>')
        variant = f'<p class="sub">{esc(row["variant"])}</p>' if row.get("variant") else ""
        status = f'<p class="note">{esc(row["status"])}</p>' if row.get("status") else ""
        cards = ""
        if row.get("image"):
            alt = f'{self.tasks[row["task"]]["title"]} by {row["model"]}'
            cards += f'<img loading="lazy" src="{esc(row["image"])}" alt="{esc(alt)}">'
        if row.get("audio"):
            cards += f'<audio controls preload="none" src="{esc(row["audio"])}"></audio>'
        if row.get("exhibit"):
            cards += f'<p>{link("exhibit-" + row["id"] + ".html", "Open the generated page")}</p>'
        outs = []
        for answer in row.get("answers", []):
            if answer["label"]:
                outs.append(f'<h4>{esc(answer["label"])}</h4>')
            if answer.get("note"):
                outs.append(f'<p class="muted">{esc(answer["note"])}</p>')
            outs.append(self.md.block(answer["text"], answer["lang"], links=False))
        if row.get("answer_summary"):
            preview = next((a["text"] for a in row["answers"] if a["text"]), "")
            cards += self.md.block(preview, row["answers"][0]["lang"], links=False)
            cards += f'<details class="sbox"><summary>{esc(row["answer_summary"])}</summary>{"".join(outs)}</details>'
        else:
            cards += "".join(outs)
        check_list = ""
        if row.get("checks"):
            checks = "".join(f'<li>{esc(x.get("label", ""))} <b>{"Pass" if x.get("pass") else "Did not pass"}</b></li>' for x in row["checks"] if isinstance(x, dict))
            if checks:
                check_list = f'<details class="full"><summary>Host checks</summary><ul>{checks}</ul></details>'
        context = f'<p class="sub">Context window {row["context"]:,} tokens</p>' if row.get("context") else ""
        inline_facts = facts(row.get("facts"))
        body = inline_facts + cards if self.tasks[row["task"]].get("level") == "judge" else cards + inline_facts
        return (f'<article class="hc site-result" id="result-{esc(row["id"])}" tabindex="-1">'
                f'{header}{variant}{status}{body}{context}{check_list}{self.ratings(row)}'
                f'<details class="site-source"><summary>Source record</summary><code>{esc(row["source"])}</code></details></article>')

    def result_grid(self, rows):
        main = [row for row in rows if not row.get("variant")]
        variants = grouped([row for row in rows if row.get("variant")], "variant")
        cards = "".join(self.result(row) for row in main)
        extra = []
        for label, group in variants.items():
            variant_cards = "".join(self.result(row) for row in group)
            extra.append(f'<details class="sbox"><summary>{esc(label)}</summary><div class="hgrid">{variant_cards}</div></details>')
        return f'<div class="hgrid">{cards}</div>' + "".join(extra)

    def task_page(self, t):
        key = t["key"]
        prompts = "".join(self.approved.prompt_box(p["text"], p["label"], p["lang"]) for p in t["prompts"])
        if len(t["prompts"]) > 4:
            prompts = f'<details class="sbox"><summary>All {len(t["prompts"])} exact prompts</summary>{prompts}</details>'
        setup = f'<section id="task"><h2>The task</h2><p>{esc(t["what"])}</p>{prompts}</section>'
        progress = f'<div class="site-progress"><strong>{esc(t["status"])}</strong> · {esc(t["progress"])}</div>' if t.get("status") else ""
        reports = self.report_links(t.get("reports", []))
        related = self.task_links(t.get("related", []))
        methods = f'<section id="method"><h2>How it was assessed</h2><p>{esc(t.get("method", ""))}</p>{related}</section>'
        rows = self.by_task[key]
        if key == "bicycle":
            spark = [r for r in rows if r["machine"].startswith("NVIDIA")]
            dec = [r for r in rows if r["date"].startswith("2026-12") and r not in spark]
            google = [r for r in dec if r["engine"] == "Google Gemini API"]
            cloud = [r for r in dec if r["engine"] != "Google Gemini API"]
            earlier = [r for r in rows if r not in dec and r not in spark]
            results = "".join(
                f'<h3>{title}</h3><div class="hgrid">{"".join(self.result(row) for row in group)}</div>'
                for title, group in (("December · DGX Spark", spark), ("December · Google Gemini API", google),
                                     ("December · Cloud APIs", cloud), ("Earlier comparisons", earlier)) if group
            )
        else:
            results = self.result_grid(rows)
        placement = methods if t["level"] == "judge" else ""
        end = "" if placement else methods
        body = (f'<div class="tk">{heading(t["title"], t["pattern"])}{progress}{reports}'
                f'<p>{link("#task", "Exact prompt and brief" if prompts else "Benchmark method")} {link("#results", "Results")}</p>'
                f'{setup}{placement}<h2 id="results">Results</h2>{results}{end}</div>')
        return self.page(url(key), t["title"], body)

    def report_links(self, reports):
        return '<div class="site-links">' + "".join(link(r["href"], r["label"]) for r in reports) + "</div>" if reports else ""

    def task_links(self, keys):
        return '<div class="site-links">' + "".join(link(url(key), self.tasks[key]["title"]) for key in keys) + "</div>" if keys else ""

    def tile(self, t, image=None, href=None):
        thumb = f'<img loading="lazy" src="{esc(image)}" alt="">' if image else ""
        status = chip(t["status"], "site-status") if t.get("status") else ""
        return (f'<a class="ptile site-tile" href="{esc(href or url(t["key"]))}">{thumb}'
                f'<b class="t">{esc(t["title"])}</b>{status}<span class="muted">{esc(t.get("pattern", self.lang.PATTERN.get(t["key"], "")))}</span></a>')

    def tiles(self, keys, visual=False):
        parts = []
        for key in keys:
            image = next((r["image"] for r in self.by_task.get(key, []) if r.get("image")), None) if visual else None
            parts.append(self.tile(self.tasks[key], image))
        return '<div class="pack">' + "".join(parts) + "</div>"

    def news(self, title, text, target, keys, date="7 Dec 2026", inner="", lead=False, reports=()):
        return (f'<article class="news site-news{" lead" if lead else ""}"><div class="kick">{esc(date)}</div>'
                f'<h{"2" if lead else "3"}><a href="{esc(target)}">{esc(title)}</a></h{"2" if lead else "3"}>'
                f'<p class="d">{esc(text)}</p>{inner}{self.task_links(keys)}{self.report_links(reports)}</article>')

    def home(self):
        bars = self.approved.mbars(
            [(self.approved.SHORT[k], v[0]) for k, v in sorted(self.approved.D.SPARK["speed"].items(), key=lambda item: -item[1][0])],
            fmt="{:.1f}",
        )
        lead = self.news("Qwen 4 generated fastest on the Spark. The language tests tell a different story.",
                         "Four models ran the same December language pack. Gemma 4 led on the original aggregate score with thinking on, and the new Revival rubric shows how answer length and accuracy can pull in different directions.",
                         "check-spark-dec-2026.html", ["speed-spark", "rilke", "revival", "vertical-bare"], lead=True,
                         inner=f'<div class="ind"><div class="indc"><h4>Short-answer tokens per second</h4>{bars}</div>'
                               f'<div class="indc"><h4>Czech National Revival</h4><p>{esc(self.approved.revival.pack_finding())}</p></div>'
                               f'<div class="indc"><h4>Without the hint</h4><p>{esc(self.tasks["vertical-bare"]["pattern"])}</p></div></div>')
        robot_image = next(r["image"] for r in self.by_task["frontend-robot-park"] if r.get("image"))
        bike_image = next(r["image"] for r in self.by_task["bicycle"] if r.get("image") and r["machine"].startswith("NVIDIA"))
        gemini_news = []
        if "image-clock" in self.tasks:
            sign = next(r["image"] for r in self.by_task["image-czech-sign"] if r.get("image"))
            gemini_news.append(self.news(
                "Gemini models, old and new, on the same tasks",
                "Eleven Gemini text models ran the language pack. Six image models each drew eight pictures, and five voice models read Czech tongue twisters aloud.",
                "tests.html#gemini-pictures-and-speech", ["image-clock", "image-left-hand", "image-czech-sign", "czech-twisters-speech", "bicycle"], date="10 Dec 2026",
                inner=f'<div class="mstrip"><figure><img src="{sign}" alt="A Prague tram stop sign drawn by a Gemini image model"></figure></div>'))
        news = gemini_news + [
            self.news("Four local models try Wodehouse and Czech poetry", self.tasks["czech-spring-poem"]["pattern"],
                      "check-czech-poetry-jul-2026.html", ["wodehouse", "czech-spring-poem", "czech-folk-song", "czech-poem-translation"]),
            self.news("How long can a model sustain an academic parody?", self.tasks["sahara"]["pattern"], url("sahara"), ["sahara"]),
            self.news("Seven different takes on Robot Wonderland", self.tasks["frontend-robot-park"]["pattern"],
                      url("frontend-robot-park"), ["frontend-robot-park", "knowledge-base-extract"],
                      inner=f'<div class="mstrip"><figure><img src="{robot_image}" alt="Robot Wonderland desktop and mobile designs"></figure></div>'),
            self.news("One sentence, many bicycles", self.tasks["bicycle"]["pattern"], url("bicycle"), ["bicycle"],
                      inner=f'<div class="mstrip"><figure><img src="{bike_image}" alt="A bicycle drawn by a Spark model"></figure></div>'),
            self.news("A hundred sentences nobody has said before", self.tasks["novel-variation"]["pattern"],
                      url("novel-variation"), ["novel-variation", "novel-sentence"], date="8 Dec 2026",
                      reports=self.tasks["novel-variation"]["reports"]),
        ]
        spark_follow_ups = [
            self.news("Does more thinking room help?", self.tasks["thinking-room"]["pattern"],
                      url("thinking-room"), ["thinking-room", "vertical-bare"], date="8 Dec 2026",
                      reports=self.tasks["thinking-room"]["reports"]),
            self.news("Does quantisation or the engine change the answers?", self.tasks["quantisation-engine"]["pattern"],
                      url("quantisation-engine"), ["quantisation-engine", "vertical-bare"], date="8 Dec 2026",
                      reports=self.tasks["quantisation-engine"]["reports"]),
        ]
        news = news[:len(gemini_news)] + spark_follow_ups + news[len(gemini_news):]
        body = (
            f'<div class="wrap-d"><section class="intro"><h1>{TITLE}</h1>'
            '<p>Read what AI models actually produced when asked to write, draw or solve the same task. Each test shows the brief as sent and the set-up for each result.</p></section>'
            f'<h2 class="sec">Latest checks</h2>{lead}<div class="newsgrid two">{"".join(news)}</div>'
            f'<h2 class="sec">Browse the archive</h2><p>{link("tests.html", "All tasks and prompts")} {link("models.html", "By model and family")} {link("wall.html", "All outputs")}</p></div>'
        )
        return self.page("index.html", "Latest checks", body, "news")

    def tests(self):
        groups = [
            ("December language pack", [t["key"] for t in self.lang.DEC_TASKS]),
            ("Writing and drawing", ["wodehouse", "czech-spring-poem", "czech-folk-song", "czech-poem-translation", "sahara", "novel-variation", "bicycle"]),
            ("Vertical text and speed", ["vertical-bare", "vertical-history", "speed-spark"]),
            ("Thinking room and quantisation", ["thinking-room", "quantisation-engine"]),
            ("Gemini pictures and speech", [t["key"] for t in self.extra_tasks if t["key"].startswith("image-")] + ["czech-twisters-speech"]),
            ("Agent Lab", [t["key"] for t in self.extra_tasks if t["key"].startswith(("frontend-", "generation-", "knowledge-"))]),
        ]
        content = "".join(f'<h2 id="{slug(name)}">{esc(name)}</h2>{self.tiles(keys, True)}' for name, keys in groups)
        return self.page("tests.html", "Tests", f'<div class="tk"><h1>Tests</h1><p class="lede">Find the exact prompts, full outputs and how each task was assessed.</p>{content}</div>')

    def spark_article(self):
        parts = [
            ("speed", "Speed", "Qwen 4 generated 60.6 tokens per second on short answers and 55.2 at 32k context. Inkling 2 Mini followed at 33.5 and 35.8.", ["speed-spark"]),
            ("language", "Language pack", self.approved.pack_intro_text(), [t["key"] for t in self.lang.DEC_TASKS]),
            ("vertical", "Removing the vertical-text hint", self.tasks["vertical-bare"]["pattern"], ["vertical-bare", "vertical", "vertical-ladder"]),
            ("thinking", "Thinking room, quantisation and engine", self.tasks["thinking-room"]["pattern"], ["thinking-room", "quantisation-engine", "vertical-history"]),
            ("design", "Agent Lab", self.tasks["frontend-robot-park"]["pattern"], ["frontend-landing", "frontend-dashboard", "frontend-robot-park", "knowledge-base-extract"]),
            ("writing", "Writing", self.tasks["novel-variation"]["pattern"], ["wodehouse", "czech-spring-poem", "czech-folk-song", "czech-poem-translation", "sahara", "novel-variation"]),
            ("drawing", "Bicycle drawings", self.tasks["bicycle"]["pattern"], ["bicycle"]),
        ]
        contents = "".join(f'<a href="#{key}">{esc(title)}</a>' for key, title, _, _ in parts)
        sections = "".join(f'<section id="{key}"><h2>{esc(title)}</h2><p>{esc(copy)}</p>{self.tiles(keys)}</section>' for key, title, copy, keys in parts)
        title = "What four local models did on the DGX Spark"
        body = (f'<div class="art"><nav class="toc" aria-label="On this page"><b>On this page</b>{contents}</nav>'
                f'<article class="story">{heading(title, "Qwen 4 generated fastest. Gemma 4 led the original aggregate language score with thinking on. Inkling 2 Mini scored highest across the original seven design briefs.", "Latest checks", "index.html")}'
                f'<p class="muted">5–7 Dec 2026 · NVIDIA DGX Spark (GB10)</p>{sections}</article></div>')
        return self.page("check-spark-dec-2026.html", title, body, "news")

    def poetry_article(self):
        keys = ["wodehouse", "czech-spring-poem", "czech-folk-song", "czech-poem-translation"]
        title = "Writing comparisons from July and December"
        body = (f'<div class="tk">{heading(title, "The July runs tested cloud models. The December run adds four models on the DGX Spark, each with thinking on and off.", "Latest checks", "index.html")}'
                '<p>Claude Haiku 5.5 rated the December outputs. GPT-5.6 Terra’s July critique includes its own output among the poems it ranked. Each task page puts the actual answers ahead of those assessments.</p>'
                f'{self.tiles(keys)}</div>')
        return self.page("check-czech-poetry-jul-2026.html", title, body, "news")

    def models(self):
        families = "".join(f'<a class="ptile site-tile" href="{family_url(f)}"><b>{esc(f)}</b><span class="muted">{len({r["model"] for r in rows})} models</span></a>'
                           for f, rows in sorted(self.by_family.items()))
        models = "".join(f'<a class="ptile site-tile" href="{model_url(m)}"><b>{esc(m)}</b><span class="muted">{len({r["task"] for r in rows})} tasks</span></a>'
                         for m, rows in sorted(self.by_model.items()))
        return self.page("models.html", "Models", '<div class="tk"><h1>Models</h1><p class="lede">Each gallery lists the tasks with recorded results for that model.</p>'
                         f'<h2>Model families</h2><div class="pack">{families}</div><h2>Models</h2><div class="pack">{models}</div></div>', "models")

    def gallery_tile(self, row):
        image = f'<img src="{esc(row["image"])}" loading="lazy" alt="">' if row.get("image") else ""
        first = next((x.get("text", "") for x in row.get("answers", []) if x.get("text")), "")
        if first:
            first = self.approved.D.trim(first, 180)
        label = self.tasks[row["task"]]["title"]
        return (f'<article class="hc site-result">{image}<h3>{link(self.result_url(row), label, "result-task")}</h3>'
                f'<p class="sub">{self.setup(row)}</p><p>{esc(first or row.get("status") or "")}</p>'
                f'{link(url(row["task"]), "Task and exact prompt", "site-source")}</article>')

    def model_page(self, name, rows):
        family = rows[0]["family"]
        sections = []
        for key, items in grouped(rows, "task").items():
            tiles = "".join(self.gallery_tile(r) for r in items)
            sections.append(f'<section><h2>{link(url(key), self.tasks[key]["title"], "result-task")}</h2><div class="hgrid">{tiles}</div></section>')
        body = (f'<div class="tk site-model">{heading(name, f"Recorded outputs across {len(sections)} tasks.", "Models", "models.html")}'
                f'<p>{link(family_url(family), family + " family")}</p>{"".join(sections)}</div>')
        return self.page(model_url(name), name, body, "models")

    def family_page(self, name, rows):
        models = grouped(rows, "model")
        listing = "".join(f'<a class="ptile site-tile" href="{model_url(m)}"><b>{esc(m)}</b></a>' for m in sorted(models))
        tasks = list(dict.fromkeys(r["task"] for r in rows))
        picks = [r for r in rows if r.get("image")][:12]
        images = "".join(self.gallery_tile(r) for r in picks)
        body = (f'<div class="tk">{heading(name + " family", "Browse the models and the tasks they ran.", "Models", "models.html")}'
                f'<h2>Models</h2><div class="pack">{listing}</div><h2>Tasks with results</h2>{self.tiles(tasks)}'
                f'{f"<h2>Visual results</h2><div class=hgrid>{images}</div>" if images else ""}</div>')
        return self.page(family_url(name), name + " family", body, "models")

    def wall(self):
        groups = []
        for key, t in self.tasks.items():
            rows = self.by_task.get(key)
            if rows is None:
                rows = [r for r in self.all_results if r["task"] == key]
            picks = [r for r in rows if r.get("image")][:4]
            shown = "".join(self.gallery_tile(r) for r in picks)
            groups.append(f'<section><h2>{link(url(key), t["title"], "result-task")}</h2><p>{esc(t.get("pattern", self.lang.PATTERN.get(key, "")))}</p><div class="hgrid">{shown}</div>{link(url(key), "All outputs for this task")}</section>')
        return self.page("wall.html", "All outputs", f'<div class="tk"><h1>All outputs</h1><p class="lede">Browse the drawings, pages and written answers by task.</p>{"".join(groups)}</div>', "wall")

    def about(self):
        return self.page("about.html", "About", '<div class="tk"><h1>About Model Vibe Check</h1>'
                         '<p class="lede">Model Vibe Check records how models respond to specific tasks across local machines and cloud providers.</p>'
                         '<p>Each result belongs to a task, model, set-up and date. Coverage varies by task. Model ratings are attributed and shown alongside the evidence. Tasks involving style or design lead with the outputs.</p>'
                         '<p><a href="tests.html">Browse the tasks and prompts</a> or <a href="models.html">browse by model and family</a>.</p></div>', "about")

    def exhibits(self):
        for row in self.results:
            if not row.get("exhibit"):
                continue
            title = f'Robot Wonderland · {row["model"]}'
            filename = f"exhibit-{row['id']}.html"
            body = (f'<div class="tk site-exhibit">{heading(title, "The generated landing page, presented as an interactive exhibit.")}'
                    f'<p>{link(self.result_url(row), "Back to the result and task")}</p>'
                    f'<iframe title="{esc(title)}" sandbox="allow-scripts" src="{esc(row["exhibit"])}"></iframe></div>')
            yield filename, self.page(filename, title, body)

    def pages(self):
        yield "index.html", self.home()
        yield "tests.html", self.tests()
        yield "wall.html", self.wall()
        yield "models.html", self.models()
        yield "about.html", self.about()
        yield "check-spark-dec-2026.html", self.spark_article()
        yield "check-czech-poetry-jul-2026.html", self.poetry_article()
        yield "bicycle.html", self.page("bicycle.html", "Bicycle drawing", '<div class="tk"><h1>Bicycle drawing</h1><p><a href="task-bicycle.html">See the bicycle drawings and exact prompt</a>.</p></div>')
        for task in self.lang.DEC_TASKS:
            rows = self.by_task.get(task["key"], [])
            additional = ""
            if rows:
                note = ("<p>Cloud answers use the original 27-name checklist, Haiku and Wikipedia lookups.</p>"
                        if task["key"] == "revival" else "")
                additional = f'<h2 id="cloud-results">December cloud runs</h2>{note}{self.result_grid(rows)}'
            if task["key"] == "revival":
                yield url("revival"), self.page(url("revival"), task["title"], self.approved.revival.body(task, additional), extra_css=self.approved.revival.CSS)
            else:
                yield url(task["key"]), self.approved.dec_task_page(task, self.page, production=True, additional=additional)
        for task in self.extra_tasks:
            yield url(task["key"]), self.task_page(task)
        for name, rows in sorted(self.by_model.items()):
            yield model_url(name), self.model_page(name, rows)
        for name, rows in sorted(self.by_family.items()):
            yield family_url(name), self.family_page(name, rows)
        yield from self.exhibits()
        yield "404.html", self.page("404.html", "Page not found", '<div class="tk"><h1>Page not found</h1><p><a href="index.html">Latest checks</a> · <a href="tests.html">All tests</a></p></div>')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=SITE / "dist")
    parser.add_argument("--design-source", type=Path, default=DESIGN)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists() and not (output / ".vibecheck-build").is_file():
        parser.error(f"Output already exists and is not a Vibe Check build: {output}")
    site = Site(args.design_source)
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)
    (output / ".vibecheck-build").touch()
    for filename, html in site.pages():
        (output / filename).write_text(html)
    shutil.copytree(DATA / "media", output / "assets")
    (output / "_headers").write_text(
        "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: no-referrer\n"
        "/assets/exhibits/*\n  Content-Security-Policy: " + EXHIBIT_CSP + "\n"
        "/assets/bicycle/*\n  Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; sandbox\n"
        "/assets/reports/*\n  Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; img-src data:; sandbox\n"
    )
    print(f"Built {len(list(output.glob('*.html')))} pages and {len(site.tasks)} task pages")

if __name__ == "__main__":
    main()
