"""Pieces shared by the three directions."""
import re
from html import escape as E
import data as D
from ui import ic, where_chip

def tokens(light, dark):
    def block(d):
        return "".join(f"--{k}:{v};" for k, v in d.items())
    return (f":root{{{block(light)}}}"
            f"@media (prefers-color-scheme:dark){{:root:not([data-theme=light]){{{block(dark)}}}}}"
            f":root[data-theme=dark]{{{block(dark)}}}")

# category colours, same on every page of every direction (blue / teal / amber / green; no purple, no pink)
CAT_LIGHT = {"c-cloud": "#1d5fb4", "c-router": "#0a6b66", "c-cli": "#9a5b00", "c-spark": "#2f7d32", "c-mac": "#5d6b00"}
CAT_DARK = {"c-cloud": "#7db4ff", "c-router": "#5fd3c8", "c-cli": "#f3b25c", "c-spark": "#7fd68a", "c-mac": "#cbd84f"}

def sdesc(date):
    return str(99999999 - int(date.replace("-", ""))).zfill(8)

def first_line(text):
    for ln in text.splitlines():
        s = ln.strip()
        if s and not s.startswith(("Speaker", "**", "#", "I ran", "---")):
            return s
    return ""

def bike_setup(c):
    return f'{c["route"]} · effort {c["effort"]} · {c["round_label"]}'

def bike_title(c):
    return f'{c["name"]}, effort {c["effort"]}'

def spark_setup(key, think):
    m = D.MODEL[key]
    q = "Q4" if key == "gemma4" else m["quant"]
    return f'DGX Spark · {m["engine"]} · {q} · thinking {think} · 5 Dec 2026'

def jdate(d):
    y, m, dd = d.split("-")
    mon = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"][int(m) - 1]
    return f"{int(dd)} {mon} {y}"

def bike_detail(c, with_link=True):
    img = f'<img src="../assets/{c["img"]}" alt="SVG bicycle drawn by {E(c["name"])}" style="width:100%;max-height:22rem;object-fit:contain;background:#fff;border-radius:.5rem;border:1px solid var(--line)">' if c["img"] else f'<p class="not-run" style="padding:2rem;border:1px dashed var(--line);border-radius:.5rem">{E(c["failure"] or "No SVG returned")}</p>'
    rows = [("Model", c["name"]), ("Family", c["family"]), ("Where it ran", D.WHERE_LABEL[c["where"]]), ("Route", c["route"]),
            ("Effort setting", c["effort"]), ("Output tokens", f'{c["tokens"]:,}' if c["tokens"] else "not reported"),
            ("Cost", c["cost"]), ("Attempts", str(c["attempts"])), ("Test date", jdate(c["date"])), ("Prompt", D.BICYCLE_PROMPT)]
    dl = "".join(f"<tr><th scope=row style='padding:.15rem .8rem .15rem 0;font-weight:600;vertical-align:top'>{E(k)}</th><td>{E(v)}</td></tr>" for k, v in rows)
    return f'{img}<table style="margin-top:.8rem">{dl}</table>'

# ---------- the four models, as setup records ----------
def model_setup_table(keys=None):
    out = ['<table class="plain"><thead><tr><th>Model</th><th>Size</th><th>Engine</th><th>Quantisation</th><th>Machine</th></tr></thead><tbody>']
    for m in D.SPARK["models"]:
        if keys and m["key"] not in keys:
            continue
        out.append(f'<tr><th scope=row>{E(m["name"])}</th><td>{E(m["params"])}</td><td>{E(m["engine"])}</td><td>{E(m["quant"])}</td><td>DGX Spark</td></tr>')
    out.append("</tbody></table>")
    return "".join(out)

def score_badge(h):
    cls = "s-hi" if h >= 0.75 else ("s-mid" if h >= 0.4 else "s-lo")
    return f'<span class="score {cls}" title="Haiku judge, 0 to 1">{h:.2f}</span>'

def rilke_cards(think="on", cls="quote"):
    out = []
    for m in D.SPARK["models"]:
        o = D.RILKE[(m["key"], think)]
        txt = D.trim(o["answer"], 330)
        out.append(f'''<figure class="{cls}"><figcaption><b>{E(m["name"])}</b> {score_badge(o["headline"])}<br><span class="muted">{E("Q4" if m["key"] == "gemma4" else D.MODEL[m["key"]]["quant"])} · thinking {think} · {o["wall_s"]} s</span></figcaption><blockquote>{E(txt)}</blockquote></figure>''')
    return "".join(out)

def rev_cells(think="off"):
    out = []
    for m in D.SPARK["models"]:
        o = D.REV[(m["key"], think)]
        ok = o["headline"] >= 1
        out.append(f'<li class="{"ok" if ok else "bad"}"><span>{E(m["name"])}</span><code>{E(o["answer"])}</code><span class="state">{ic("check") if ok else ic("x")}{"correct" if ok else "wrong"}</span></li>')
    return "".join(out)

PLAIN_TABLE_CSS = """
table.plain{width:100%}
table.plain th,table.plain td{padding:.45rem .7rem;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
table.plain thead th{border-bottom:2px solid var(--line);color:var(--muted)}
.tablewrap{overflow-x:auto}
.score{display:inline-block;min-width:3rem;text-align:center;border-radius:.4rem;padding:0 .4rem;font-family:var(--mono);font-weight:700;border:1px solid var(--line)}
.s-hi{background:var(--hi-bg);color:var(--hi-ink)}.s-mid{background:var(--mid-bg);color:var(--mid-ink)}.s-lo{background:var(--lo-bg);color:var(--lo-ink)}
.muted{color:var(--muted)}
"""

SCORE_TOKENS_L = {"hi-bg": "#dcefe0", "hi-ink": "#12501a", "mid-bg": "#fff0cc", "mid-ink": "#6b4300", "lo-bg": "#fde0d4", "lo-ink": "#8a2a0a"}
SCORE_TOKENS_D = {"hi-bg": "#1b3a22", "hi-ink": "#9be3a7", "mid-bg": "#3d3114", "mid-ink": "#f3cf7d", "lo-bg": "#40241a", "lo-ink": "#f4ab8f"}

def all_scores_table():
    rows = []
    for m in D.SPARK["models"]:
        k = m["key"]
        off, on = D.SPARK["quality"][k]
        sp = D.SPARK["speed"][k]
        ag = D.SPARK["agent"][k]
        rows.append(f'<tr><th scope=row>{E(m["name"])}</th><td>{sp[0]}</td><td>{score_badge(off)}</td><td>{score_badge(on)}</td><td>{ag[0]}</td></tr>')
    return ('<div class="tablewrap"><table class="plain"><thead><tr><th>Model</th><th>Tokens a second</th><th>Pack, thinking off</th><th>Pack, thinking on</th><th>Agent tasks passing every check</th></tr></thead><tbody>'
            + "".join(rows) + '</tbody></table></div>')

SEARCH_GROUPS = [
    ("Tests", [("Bicycle drawing", "bicycle.html", "23 results"), ("Czech speech transcription", "stub.html", "5 results"), ("Rilke title translation", "stub.html", "English and Czech"), ("Letter reversal", "stub.html", "Dec 2026")]),
    ("Models", [("Gemma 4 31B", "stub.html", "Dec 2026"), ("Qwen 4 35B-A3B", "stub.html", "Dec 2026"), ("Gemini 3.8 Flash", "stub.html", "Sep 2026")]),
    ("Checks", [("Spark comparison, December 2026", "stub.html", "5–6 Dec 2026")]),
]

def stub_body(kind):
    return f'''<div class="wrap" style="max-width:44rem;margin:2rem auto;padding:0 1rem"><h1>This page exists in the built site</h1>
<p>The mockup draws four page types in full: home, one test gallery (bicycle), one model or family page and one check. Everything else with the same type uses the same layout with its own results.</p>
<p>Links here go to the matching page type.</p><p><a class="btn" href="index.html">{ic("arrow")}Back to home</a></p></div>'''


DESIGN_NOTE = ("Blind design gallery from the same Spark run: 7 briefs, 56 runs, scored by two judges (Sonnet 5.5 and GPT Sol 6.2) who saw the screenshots in shuffled order. "
               "Shown: the “Driftglass” landing-page brief, attempts 1 to 4, model names hidden as in the gallery. The full gallery is an offline archive "
               "(agentlab-20261206-design/gallery.html); where it will be published is not decided.")

def design_block(cls="designgrid"):
    figs = "".join(f'<figure><img loading="lazy" src="../assets/design/frontend-landing-x0{i}.jpg" alt="Driftglass landing page, attempt {i}, as shown to the judges: desktop and phone views"><figcaption>Attempt {i} · model hidden</figcaption></figure>' for i in (1, 2, 3, 4))
    return (f'<div class="{cls}">{figs}</div><p class="muted">{E(DESIGN_NOTE)}</p>'
            '<style>.designgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(15rem,1fr));gap:.8rem;margin:.6rem 0}.designgrid figure{margin:0;background:var(--surface);border:1px solid var(--line);border-radius:.7rem;overflow:hidden}.designgrid img{display:block;width:100%;aspect-ratio:3/2;object-fit:cover;object-position:top;background:#fff;border-bottom:1px solid var(--line)}.designgrid figcaption{padding:.4rem .7rem}</style>')
