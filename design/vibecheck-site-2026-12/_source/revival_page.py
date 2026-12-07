"""Render the Revival profiles and the matched English comparison for round 3."""
from html import escape as E

import data_e as X

CSS = """
.revival .cols2{align-items:start}
.revival table.profile{width:100%;table-layout:fixed}
.revival table.profile :is(th,td){padding:.45rem;vertical-align:top;overflow-wrap:anywhere}
.revival table.profile th:first-child{width:20%}
.revival .profile-label{display:none}
.revival .ans p{margin:.25rem 0 .7rem}
.revival .ans ul{margin:.4rem 0 .8rem;padding-inline-start:1.2rem}
.revival .ans h4{margin:.9rem 0 .2rem}
.revival .profile-cards{align-items:start}
@media (max-width:64rem){
 .revival table.profile,.revival table.profile tbody{display:block}
 .revival table.profile thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
 .revival table.profile tr{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));margin-bottom:.75rem;border:1px solid var(--line);border-radius:.75rem;background:var(--surface)}
 .revival table.profile th:first-child{width:auto;grid-column:1/-1}
 .revival table.profile :is(th,td){display:block;border:0}
 .revival .profile-label{display:block;color:var(--muted)}
}
"""

RATINGS = (("support", "Supporting facts"), ("added", "Added value"), ("fit", "Fit"))


def summary(row):
    return f'{row["accuracy"]:.0%} accuracy · {row["usefulness"]:g} / 14 usefulness'


def pack_finding():
    count = sum(row["wrong_count"] == 0 for row in X.REVIVAL.values())
    return f"On the Czech National Revival, {count} of 16 answers had no major errors. The rescore reports accuracy and usefulness for each answer."


def rate(row, key):
    sonnet = row["judges"]["sonnet"]["rating"][key]["score"]
    haiku = row["judges"]["haiku"]["rating"][key]["score"]
    if abs(sonnet - haiku) > 1:
        return f"Sonnet {sonnet}, Haiku {haiku}"
    return f'{row["ratings"][key]:g} / 3'


def fields(row):
    return [
        ("Names", str(row["names_given"])),
        ("Verified", str(row["verified_count"])),
        ("Wrong", str(row["wrong_count"])),
        ("Core", f'{len(row["core_matches"])} / 8'),
        *((label, rate(row, key)) for key, label in RATINGS),
        ("Accuracy", f'{row["accuracy"]:.0%}'),
        ("Usefulness", f'{row["usefulness"]:g} / 14'),
        ("Earlier score", f'{row["earlier_score"]:.2f}'),
    ]


def profile_table(item):
    rows = []
    for k, think in X.SETUPS:
        row = X.REVIVAL[(k, think, item)]
        cells = "".join(
            f'<td role="cell"><span class="profile-label" aria-hidden="true">{E(label)}</span>{E(value)}</td>'
            for label, value in fields(row)
        )
        rows.append(f'<tr role="row"><th scope="row" role="rowheader"><a href="#{row["id"]}">{E(X.SHORT[k])}, thinking {think}</a></th>{cells}</tr>')
    labels = "".join(f'<th scope="col" role="columnheader">{E(label)}</th>'
                     for label, _ in fields(X.REVIVAL_PAIR[0]))
    return ('<table class="plain profile" role="table"><thead role="rowgroup"><tr role="row">'
            f'<th scope="col" role="columnheader">Answer</th>{labels}</tr></thead>'
            f'<tbody role="rowgroup">{"".join(rows)}</tbody></table>')


def full_answer(text, lang):
    # Render the simple Markdown used in the matched pair, with all source text escaped.
    import re

    def inline(value):
        value = E(value)
        value = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", value)
        return re.sub(r"\*([^*]+?)\*", r"<em>\1</em>", value)

    blocks = []
    lines = []
    for line in text.splitlines():
        if line.startswith("- ") or line.lstrip().startswith("- "):
            lines.append(f'<li>{inline(line.strip()[2:])}</li>')
            continue
        if lines:
            blocks.append(f'<ul>{"".join(lines)}</ul>')
            lines.clear()
        if line.startswith("### "):
            blocks.append(f'<h4>{inline(line[4:])}</h4>')
        elif line.strip():
            blocks.append(f'<p>{inline(line)}</p>')
    if lines:
        blocks.append(f'<ul>{"".join(lines)}</ul>')
    return f'<div class="ans" style="white-space:normal" lang="{lang}">{"".join(blocks)}</div>'


def compare_card(row, name, label):
    profile = "".join(f'<li><strong>{E(field)}</strong> {E(value)}</li>'
                      for field, value in fields(row)[:-1])
    return (f'<article class="rc"><h3>{E(name)}</h3><p class="sub">{E(label)} · {row["words"]} words</p>'
            f'<p><strong>{E(summary(row))}</strong></p>'
            f'<details class="full"><summary>Full scoring profile</summary><ul>{profile}</ul></details>'
            f'{full_answer(row["answer"], "en")}</article>')


def evidence_card(row, k, lang):
    errors = ""
    for error in row["wrong"]:
        source = f' <a href="{E(error["source"])}">Source</a>' if error["source"] else ""
        errors += f'<li><strong>{E(error["name"])}</strong> {E(error["reason"])}{source}</li>'
    count_labels = {"names": "Names", "verified": "Verified", "wrong_listed": "Errors flagged", "core": "Core"}
    sonnet = row["judges"]["sonnet"]["raw_counts"]
    haiku = row["judges"]["haiku"]["raw_counts"]
    gaps = "".join(f'<li>{label}. Sonnet {sonnet[key]}, Haiku {haiku[key]}.</li>'
                   for key, label in count_labels.items() if abs(sonnet[key] - haiku[key]) > 1)
    if gaps:
        gaps = f'<p><strong>Judge counts that differed by more than one</strong></p><ul>{gaps}</ul>'
    if errors:
        errors = f'<p><strong>Hallucinated or wrong</strong></p><ul>{errors}</ul>'
    else:
        errors = '<p>No major errors flagged.</p>'
    judges = ""
    for seat, label in (("sonnet", "Sonnet"), ("haiku", "Haiku")):
        ratings = row["judges"][seat]["rating"]
        judge_lines = "".join(f'<li>{E(title)} {ratings[key]["score"]} / 3. {E(ratings[key]["reason"])}</li>'
                              for key, title in RATINGS)
        judges += f'<h4>{label}</h4><ul>{judge_lines}</ul>'
    offlist = "".join(f'<li>{E(person["identity"])} · <a href="{E(person["source"])}">Source</a></li>'
                      for person in row["people"] if person["verified"] and not person["on_earlier_list"])
    if offlist:
        offlist = f'<p><strong>Verified outside the earlier list</strong></p><ul>{offlist}</ul>'
    raw = row["accuracy_before_penalty"]
    penalty = row["wrong_count"] * 10
    return (f'<article class="rc" id="{row["id"]}"><header><b>{E(X.SHORT[k])}</b><span>Thinking {row["think"]}</span></header>'
            f'<p>{E(summary(row))}</p><p>{row["verified_count"]} verified / {row["names_given"]} given = {raw:.0%}. '
            f'Penalty {penalty} percentage points. Earlier score {row["earlier_score"]:.2f}.</p>'
            f'{errors}<details class="full"><summary>Sources and both judges’ ratings</summary>{offlist}{gaps}{judges}</details>'
            f'<details class="full"><summary>Read the answer</summary><div class="ans" lang="{lang}">{E(row["answer"])}</div></details></article>')


def body(task):
    inkling, qwen = X.REVIVAL_PAIR
    pair = compare_card(inkling, "Inkling 2 Mini", "Short answer") + compare_card(qwen, "Qwen 3.8", "Essay")
    tables = []
    answers = []
    for lang, label in (("en", "English"), ("cs", "Czech")):
        item = f"revival-{lang}"
        prompt = X.REVIVAL[("inkling", "off", item)]["prompt"]
        tables.append(f'<h3 id="{item}">{label} prompt</h3><figure class="pbox"><pre lang="{lang}">{E(prompt)}</pre></figure>{profile_table(item)}')
        cards = "".join(evidence_card(X.REVIVAL[(k, think, item)], k, lang) for k, think in X.SETUPS)
        answers.append(f'<h3>{label} prompt</h3><div class="rgrid profile-cards">{cards}</div>')
    core = ", ".join(inkling["core_set"])
    if inkling["accuracy"] > qwen["accuracy"] and inkling["usefulness"] >= qwen["usefulness"]:
        verdict = "Inkling’s shorter answer is the better reply to this prompt. Qwen’s essay gives more context, but errors make that detail less dependable."
    else:
        verdict = "Inkling’s short answer is better for a quick, reliable list. Qwen’s headings and explanations offer a broader introduction, with factual errors to check."
    return f'''<div class="tk revival"><div class="crumbs"><a href="tests.html">Tests</a><span>›</span><a href="check-spark-dec-2026.html#language">December Spark comparison</a></div>
<h1>{E(task["title"])}</h1>
<p class="lede">{E(verdict)}</p>
<p><a href="#profiles">Compare all 16 answers</a> · <a href="#scoring">How we scored</a></p>
<h2 id="comparison">The short answer and the essay</h2>
<p>Same English prompt, thinking off. Qwen credits Havlíček with editing <i>Národní listy</i>, which started after his death, and gives the early eighteenth-century scholar Matthias Bel a role in founding a nineteenth-century institution. <a href="#{qwen["id"]}">See the checked claims.</a></p>
<div class="cols2">{pair}</div>
<h2 id="profiles">Scoring profiles</h2>
<p>The four models answered each prompt on the DGX Spark with thinking on and off. The percentages are rounded for display. Each row links to the raw answer, errors and judge ratings.</p>
{"".join(tables)}
<h2 id="scoring">How we scored</h2>
<p>{E(task["how"])}</p>
<p><strong>Accuracy</strong> is the verified share of people offered as revival figures, minus ten percentage points per person flagged for a major error, with a floor of zero. A real figure can be verified and still carry a wrongly attributed work. Clearly labelled precursors and later legacy figures sit outside the name count.</p>
<p><strong>Usefulness</strong> adds core coverage (up to eight), added value (up to three) and fit (up to three). Supporting facts get a separate rating from zero to three. The table gives the two ratings when they differ by more than one point. The usefulness calculation uses the means for added value and fit.</p>
<p><strong>The eight core names</strong> span language codification, national history, Slavonic scholarship and literature. {E(core)}.</p>
<p><strong>Earlier score</strong> is the share of 27 names from a Czech Wikipedia revision that the answer included. The old report tracked unverified names separately. It gave no headline credit for off-list figures such as Tyl, Havlíček Borovský and Erben. The earlier 0.26 was the best two-language mean.</p>
<h2 id="answers">Answers and evidence</h2>{"".join(answers)}
<p><a href="#profiles">Back to the profiles</a> · <a href="tests.html">All tests</a></p></div>'''
