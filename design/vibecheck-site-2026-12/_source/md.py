"""Render a model output's Markdown to safe HTML at build time.

markdown-it-py parses (CommonMark plus tables, raw HTML switched off so any tags in the output are shown as text);
bleach then sanitises the result against an allow list. Single line breaks are kept, so poems keep their lines.
<think> blocks are removed: thinking traces are not shown on this site. No scripts, no CDN."""
import re
from html import escape as E
import bleach
from markdown_it import MarkdownIt

_MD = MarkdownIt("commonmark", {"html": False, "breaks": True, "linkify": False}).enable("table").enable("strikethrough")

TAGS = ["p", "br", "h1", "h2", "h3", "h4", "h5", "h6", "ul", "ol", "li", "strong", "em", "b", "i", "s", "del", "code", "pre", "blockquote",
        "table", "thead", "tbody", "tr", "th", "td", "hr", "a", "sup", "sub"]
ATTRS = {"a": ["href", "title"], "th": ["align"], "td": ["align"], "ol": ["start"]}
PROTOCOLS = ["http", "https", "mailto"]

_THINK = re.compile(r"<think>.*?</think>", re.S | re.I)


def strip_think(text):
    t = text or ""
    t = _THINK.sub("", t)
    if "</think>" in t.lower():  # closing tag without an opening one: the trace came first
        t = re.split(r"</think>", t, flags=re.I)[-1]
    t = re.sub(r"<think>.*\Z", "", t, flags=re.S | re.I)  # unterminated trace
    return t.strip()


def words(text):
    return len(strip_think(text).split())


def render(text, links=True):
    """Markdown to sanitised HTML. Headings in an output are demoted so they never compete with the page's own headings."""
    html = _MD.render(strip_think(text))
    html = bleach.clean(html, tags=TAGS, attributes=ATTRS, protocols=PROTOCOLS, strip=True)
    html = re.sub(r"<(/?)h([1-6])(?=[\s>])", lambda m: "<%sh%s" % (m.group(1), "4" if int(m.group(2)) <= 3 else "5"), html)
    if not links:
        html = bleach.clean(html, tags=[tag for tag in TAGS if tag != "a"], attributes=ATTRS, protocols=PROTOCOLS, strip=True)
    html = html.replace("<a href=", '<a rel="noopener noreferrer" href=')
    html = html.replace("<table>", '<div class="tablewrap"><table class="plain">').replace("</table>", "</table></div>")
    return html


def _split(text, n):
    """text before and after the first paragraph break once n words are reached (never inside a code fence)"""
    parts = re.split(r"\n\s*\n", text)
    head, count = [], 0
    for i, p in enumerate(parts):
        head.append(p)
        count += len(p.split())
        if count >= n and "\n".join(head).count("```") % 2 == 0 and i < len(parts) - 1:
            return "\n\n".join(head), "\n\n".join(parts[i + 1:])
    return text, ""


def block(text, lang=None, plain=False, mono=False, collapse=600, preview=120, links=True):
    """The output as HTML. Shown in full unless it is longer than `collapse` words; then a preview and a 'Show all' control."""
    clean = strip_think(text)
    if not clean:
        return '<p class="muted" style="margin:0">No answer text was recorded.</p>'
    la = f' lang="{lang}"' if lang else ""
    n = len(clean.split())
    cls = "ans md" + (" mono" if mono else "")
    if plain:
        body = f'<div class="ans plain{" mono" if mono else ""}"{la}>{E(clean)}</div>'
        return body
    if n <= collapse:
        return f'<div class="{cls}"{la}>{render(clean, links=links)}</div>'
    head, rest = _split(clean, preview)
    return (f'<div class="{cls}"{la}>{render(head, links=links)}</div><details class="full"><summary>Show all {n:,} words</summary>'
            f'<div class="{cls}"{la}>{render(rest, links=links)}</div></details>')
