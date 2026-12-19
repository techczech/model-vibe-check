"""Build the blind side-by-side page for a writing-bench run folder.

Copy comes from <run>/page.md; outputs from <run>/runs/<label>/answer.md and record.json;
prompts from <run>/prompts/. Writes <run>/index.html (self-contained).
Usage: python3 -B build_page.py [run-folder]
"""
import html
import json
import random
import re
import sys
from pathlib import Path

import markdown
import yaml

HERE = Path(__file__).parent
RUN = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "2026-12-18-astra-neon"

TASKS = [
    {"id": "lyrics", "heading": "Funny lyrics", "prompt": "prompts/lyrics.md", "seed": 25, "kind": "verse",
     "labels": ["lyrics-astra", "lyrics-sol", "lyrics-neon-direct", "lyrics-hydrogen-direct",
                "lyrics-opus", "lyrics-sonnet", "lyrics-haiku", "lyrics-helium-direct"]},
    {"id": "snack", "heading": "A Research Snack as main writer", "prompt": "prompts/snack-writer.md",
     "seed": 124, "kind": "prose",
     "labels": ["snack-astra", "snack-neon", "snack-sonnet", "snack-published", "snack-helium"]},
]

NAMES = {"gpt-6.3-astra": "GPT-6.3 Astra", "gpt-6.2-sol": "GPT-6.2 Sol",
         "gemini-4-neon-high": "Gemini 4 Neon", "gemini-4-hydrogen-high": "Gemini 4 Hydrogen",
         "claude-opus-5-5": "Claude Opus 5.5", "claude-sonnet-5-5": "Claude Sonnet 5.5",
         "claude-haiku-5-5": "Claude Haiku 5.5", "gemini-helium-high": "Gemini Helium"}


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def read_source():
    text = (RUN / "page.md").read_text(encoding="utf-8")
    _, front, body = text.split("---\n", 2)
    meta = yaml.safe_load(front)
    sections, current = {}, None
    for line in body.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            sections[current] = []
        elif current:
            sections[current].append(line)
    return meta, {k: "\n".join(v).strip() for k, v in sections.items()}


def md(text, breaks=False):
    out = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"] + (["nl2br"] if breaks else []))
    # Writers only name charts; show a placeholder instead of a broken image.
    out = re.sub(r'<img alt="([^"]*)" src="([^"]*)"[^>]*>',
                 lambda m: f'<span class="chart">Chart: {html.escape(m[1] or m[2])}</span>', out)
    return out


def source_block(text, heading):
    ref = f'page.md#{slug(heading)}'
    return re.sub(r"<(p|li)>", f'<\\1 data-source-ref="{ref}">', md(text))


def fmt(n):
    return f"{n:,}" if isinstance(n, int) else "–"


def meta_line(rec):
    if rec.get("label") == "snack-published":
        return (f'<p class="who"><strong>Published text</strong></p>'
                f'<p class="facts">{html.escape(rec["written_by"])}. {html.escape(rec["source"])}</p>')
    returned = rec.get("models_reported") or []
    name = rec["requested_name"]
    tok = rec.get("tokens") or {}
    reasoning = tok.get("reasoning_output")
    parts = [f'requested <code>{html.escape(rec["model_requested"])}</code>, '
             f'returned <code>{html.escape(", ".join(returned) or "not reported")}</code>',
             f'reasoning {html.escape(rec["reasoning"])}',
             f'{rec["wall_seconds"]:.0f} s',
             f'tokens in {fmt(tok.get("input"))} (cached {fmt(tok.get("cached_input"))}), '
             f'out {fmt(tok.get("output"))}' + (f' (reasoning {fmt(reasoning)})' if reasoning is not None else '')]
    note = rec.get("note")
    return (f'<p class="who"><strong>{html.escape(name)}</strong></p>'
            f'<p class="facts">{"; ".join(parts)}.</p>' + (f'<p class="facts">{html.escape(note)}</p>' if note else ""))


def column(letter, label, kind, meta):
    folder = RUN / "runs" / label
    rec = json.loads((folder / "record.json").read_text())
    answer = (folder / "answer.md").read_text(encoding="utf-8").strip()
    if answer:
        body = md(answer, breaks=kind == "verse")
        words = len(answer.split())
    else:
        body = f'<p class="none">{html.escape(meta["no_answer"])}</p>'
        words = 0
    return (f'<article class="col" aria-label="Answer {letter}">'
            f'<header><span class="letter">{letter}</span><span class="words">{fmt(words)} words</span></header>'
            f'<div class="reveal" hidden>{meta_line(rec)}</div>'
            f'<div class="out {kind}">{body}</div></article>')


def main():
    meta, sections = read_source()
    order = {}
    blocks = []
    for task in TASKS:
        labels = task["labels"][:]
        random.Random(task["seed"]).shuffle(labels)
        # Letters already shown to Dominik never move: reuse order.json, append new labels.
        prev = json.loads((RUN / "order.json").read_text()).get(task["id"], {}) if (RUN / "order.json").exists() else {}
        if prev:
            labels = list(prev.values()) + [l for l in task["labels"] if l not in prev.values()]
        letters = "ABCDEFGHIJ"
        order[task["id"]] = dict(zip(letters, labels))
        prompt = (RUN / task["prompt"]).read_text(encoding="utf-8")
        cols = "".join(column(letters[i], lab, task["kind"], meta) for i, lab in enumerate(labels))
        words = len(prompt.split())
        blocks.append(f'''
<section class="task" id="{task["id"]}">
  <h2>{html.escape(task["heading"])}</h2>
  {source_block(sections[task["heading"]], task["heading"])}
  <details class="prompt"><summary>{html.escape(meta["prompt_label"])} ({fmt(words)} words, sent as one message)</summary>
    <pre>{html.escape(prompt)}</pre></details>
  <p><button type="button" class="toggle" aria-pressed="false" data-show="{html.escape(meta["reveal_label"])}" data-hide="{html.escape(meta["hide_label"])}">{html.escape(meta["reveal_label"])}</button></p>
  <div class="grid {task["kind"]}">{cols}</div>
  <label class="fb" for="fb-{task["id"]}">{html.escape(meta["feedback_label"])}</label>
  <textarea id="fb-{task["id"]}" data-feedback-id="prefer-{task["id"]}" rows="3" placeholder="{html.escape(meta["feedback_placeholder"])}"></textarea>
</section>''')
    (RUN / "order.json").write_text(json.dumps(order, indent=2) + "\n")
    intro = source_block(sections["What this is"], "What this is")
    page = f'''<!DOCTYPE html>
<html lang="en-GB"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(meta["title"])}</title>
<style>
:root {{ --ink:#1d2327; --muted:#5b6670; --line:#d9dee2; --bg:#fbfbfa; --card:#fff; --accent:#1f5f8b; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; font:18px/1.55 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; color:var(--ink); background:var(--bg); }}
.top {{ border-bottom:1px solid var(--line); background:var(--card); padding:12px 24px; font-size:15px; color:var(--muted); }}
.top a {{ color:var(--accent); margin-right:16px; }}
main {{ max-width:1680px; margin:0 auto; padding:16px 24px 64px; }}
h1 {{ font-size:28px; line-height:1.25; margin:12px 0 8px; }}
.intro {{ max-width:760px; font-size:20px; }}
h2 {{ font-size:24px; margin:40px 0 8px; border-top:1px solid var(--line); padding-top:24px; }}
.task > p {{ max-width:760px; }}
details.prompt {{ max-width:760px; margin:8px 0 12px; }}
details.prompt summary {{ cursor:pointer; color:var(--accent); }}
details.prompt pre {{ white-space:pre-wrap; font-size:14px; max-height:60vh; overflow:auto; background:#f1f3f4; padding:12px; border-radius:6px; }}
button.toggle {{ font:inherit; font-size:16px; padding:6px 14px; border:1px solid var(--accent); color:var(--accent); background:var(--card); border-radius:6px; cursor:pointer; }}
button.toggle[aria-pressed="true"] {{ background:var(--accent); color:#fff; }}
.grid {{ display:grid; gap:16px; align-items:start; }}
.grid.verse {{ grid-template-columns:repeat(auto-fill, minmax(320px, 1fr)); }}
.grid.prose {{ grid-template-columns:repeat(auto-fit, minmax(300px, 1fr)); }}
.col {{ background:var(--card); border:1px solid var(--line); border-radius:8px; padding:12px 16px; min-width:0; }}
.col header {{ display:flex; justify-content:space-between; align-items:baseline; border-bottom:1px solid var(--line); padding-bottom:6px; margin-bottom:8px; }}
.letter {{ font-size:22px; font-weight:700; }}
.words {{ color:var(--muted); font-size:14px; }}
.reveal {{ background:#eef4f8; border-radius:6px; padding:6px 10px; margin-bottom:8px; font-size:14px; }}
.reveal p {{ margin:2px 0; }}
.reveal .who {{ font-size:16px; }}
.reveal code {{ font-size:13px; }}
pre.verse {{ white-space:pre-wrap; font:inherit; font-size:16px; margin:0; }}
.out {{ font-size:16px; }}
.out.verse h1, .out.verse h2, .out.verse h3 {{ font-size:18px; margin:12px 0 4px; border:0; padding:0; }}
.out.verse p {{ margin:0 0 12px; }}
.out.prose h2 {{ font-size:19px; margin:20px 0 6px; border:0; padding:0; }}
.out.prose h3 {{ font-size:17px; margin:14px 0 4px; }}
.out.prose table {{ border-collapse:collapse; font-size:14px; display:block; overflow-x:auto; max-width:100%; }}
.out.prose th, .out.prose td {{ border:1px solid var(--line); padding:3px 6px; vertical-align:top; }}
.out.prose td {{ font-variant-numeric:tabular-nums; }}
.out pre {{ white-space:pre-wrap; font-size:13px; overflow-x:auto; }}
.chart {{ display:block; border:1px dashed var(--muted); color:var(--muted); padding:8px; font-size:14px; border-radius:4px; }}
.none {{ color:var(--muted); font-style:italic; }}
label.fb {{ display:block; margin-top:20px; font-weight:600; }}
textarea {{ width:100%; max-width:760px; font:inherit; font-size:16px; padding:8px; border:1px solid var(--line); border-radius:6px; }}
@media (min-width:1100px) {{ .grid.prose .out {{ max-height:78vh; overflow-y:auto; padding-right:6px; }} }}
@media (max-width:600px) {{ main {{ padding:12px 14px 48px; }} body {{ font-size:17px; }} .intro {{ font-size:18px; }} .top {{ padding:10px 14px; }} }}
</style></head>
<body>
<nav class="top" aria-label="Tasks"><a href="#lyrics">Funny lyrics</a><a href="#snack">Research Snack writer</a><button type="button" class="toggle" id="all" data-show="{html.escape(meta["reveal_all_label"])}" data-hide="{html.escape(meta["hide_label"])}" aria-pressed="false">{html.escape(meta["reveal_all_label"])}</button></nav>
<main>
<h1>{html.escape(meta["title"])}</h1>
<div class="intro">{intro}</div>
{"".join(blocks)}
</main>
<script>
function setShown(section, on) {{
  section.querySelectorAll('.reveal').forEach(r => r.hidden = !on);
  const b = section.querySelector('button.toggle');
  b.setAttribute('aria-pressed', on); b.textContent = on ? b.dataset.hide : b.dataset.show;
}}
document.querySelectorAll('.task button.toggle').forEach(b => b.addEventListener('click', () => {{
  setShown(b.closest('.task'), b.getAttribute('aria-pressed') !== 'true');
}}));
const all = document.getElementById('all');
all.addEventListener('click', () => {{
  const on = all.getAttribute('aria-pressed') !== 'true';
  document.querySelectorAll('.task').forEach(s => setShown(s, on));
  all.setAttribute('aria-pressed', on); all.textContent = on ? all.dataset.hide : all.dataset.show;
}});
</script>
</body></html>
'''
    (RUN / "index.html").write_text(page, encoding="utf-8")
    print(RUN / "index.html", len(page))


if __name__ == "__main__":
    main()
