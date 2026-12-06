"""Direction B: story first. A check reads like a short article; galleries are the archive."""
from html import escape as E
import collections
import data as D
from ui import ic, page, where_chip, WHERE_ICON, DATAPOINTS_URL
import parts as P

CSS = P.tokens(
    {"bg": "#faf6ec", "surface": "#fffdf7", "ink": "#1d2230", "muted": "#555d6e", "line": "#dcd3bf", "link": "#1b4f94", "link-h": "#0f3566",
     "accent": "#1b4f94", "accent-soft": "#e6edf7", "on-accent": "#ffffff", "focus": "#a14a0a", "hatch": "#d8cfba", "overlay": "rgba(20,20,30,.5)",
     "ribbon-bg": "#1b4f94", "ribbon-ink": "#fffdf7",
     "sans": "ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,sans-serif", "serif": "Charter,'Iowan Old Style','Palatino Linotype',Georgia,serif", "mono": "ui-monospace,SFMono-Regular,Menlo,monospace",
     "rust": "#9b4208", **P.CAT_LIGHT, **P.SCORE_TOKENS_L},
    {"bg": "#14171c", "surface": "#1b2027", "ink": "#ece8de", "muted": "#a9afbb", "line": "#2f3643", "link": "#8dbaf5", "link-h": "#bcd6fa",
     "accent": "#7fb2f0", "accent-soft": "#1f2d42", "on-accent": "#0b1a2e", "focus": "#f0b27a", "hatch": "#2f3643", "overlay": "rgba(0,0,0,.65)",
     "ribbon-bg": "#7fb2f0", "ribbon-ink": "#0b1a2e", "rust": "#f0a366", **P.CAT_DARK, **P.SCORE_TOKENS_D},
) + P.PLAIN_TABLE_CSS + """
body{font-family:var(--serif);font-size:1.1rem}
.hdr,.nav,.btn,.chip,table,.ribbon,.ftr,.tools,.kicker,.meta,dialog,figcaption,.score{font-family:var(--sans)}
.wrap{max-width:70rem;margin:0 auto;padding:1.2rem 1rem 3rem}
.kicker{color:var(--rust);font-weight:700;letter-spacing:.02em;margin:0 0 .3rem}
.lead{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);gap:1.6rem;align-items:start;margin-bottom:2rem}
.leadcard{background:var(--surface);border:1px solid var(--line);border-radius:.9rem;padding:1.4rem 1.5rem}
.leadcard h1{font-size:2.6rem;margin:.1rem 0 .6rem}
.q{font-size:1.35rem;margin:0 0 .8rem}
.answer{font-size:1.2rem}
.answer p{margin:0 0 .6rem}
.cta{display:flex;gap:.6rem;flex-wrap:wrap;margin-top:1rem}
.btn.pri{background:var(--accent);color:var(--on-accent);border-color:var(--accent);font-weight:700}
.btn.pri:hover{color:var(--on-accent)}
.mini{background:var(--surface);border:1px solid var(--line);border-radius:.9rem;padding:1rem 1.1rem;font-family:var(--sans)}
.mini h2{font-size:1.3rem;margin-bottom:.5rem}
.mini ul{list-style:none;margin:0;padding:0}
.mini li{display:flex;gap:.5rem;justify-content:space-between;padding:.25rem 0;border-bottom:1px solid var(--line)}
.mini li:last-child{border:0}
.mini .n{font-family:var(--mono);color:var(--muted)}
.mini li.nr .n{background:repeating-linear-gradient(135deg,transparent 0 5px,var(--hatch) 5px 7px);padding:0 .3rem;border-radius:.2rem}
h2.sec{font-size:1.9rem;margin:2rem 0 .8rem}
.story-list{display:grid;gap:.8rem}
.story{display:grid;grid-template-columns:8.5rem minmax(0,1fr) auto;gap:1rem;background:var(--surface);border:1px solid var(--line);border-radius:.8rem;padding:.9rem 1.1rem;align-items:start}
.story:hover,.story:has(a:focus-visible){border-color:var(--accent)}
.story .when{font-family:var(--sans);color:var(--muted)}
.story h3{font-size:1.3rem;margin-bottom:.2rem}
.story p{margin:0}
.story .a{color:var(--ink)}
.story .tags{display:flex;gap:.35rem;flex-wrap:wrap;margin-top:.4rem}
.story .go{align-self:center}
.archive{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1rem}
.coverline{font-family:var(--sans);background:var(--surface);border:1px dashed var(--line);border-radius:.8rem;padding:.7rem 1rem;margin-top:1rem}
/* article */
.art{display:grid;grid-template-columns:13rem minmax(0,44rem);gap:2.5rem;justify-content:center}
.art>*{min-width:0}
.toc{position:sticky;top:1rem;align-self:start;font-family:var(--sans)}
.toc b{display:block;margin-bottom:.4rem}
.toc a{display:block;padding:.25rem .6rem;text-decoration:none;border-radius:.4rem;color:var(--ink)}
.toc a[aria-current=location]{background:var(--accent-soft);font-weight:700}
article.story-art h1{font-size:2.8rem;margin:.2rem 0 .8rem}
article.story-art h2{font-size:1.8rem;margin:2.2rem 0 .7rem}
article.story-art p,article.story-art li{font-size:1.1rem;line-height:1.62}
.byline{font-family:var(--sans);color:var(--muted);margin-bottom:1rem}
.answerbox{background:var(--surface);border:2px solid var(--accent);border-radius:.9rem;padding:1rem 1.2rem;margin:1rem 0 1.5rem}
.answerbox p{font-size:1.3rem;line-height:1.5;margin:0 0 .5rem}
.setupbox{font-family:var(--sans);background:var(--surface);border:1px solid var(--line);border-radius:.8rem;padding:.2rem .9rem .6rem;margin:1rem 0}
.setupbox summary{cursor:pointer;font-weight:700;padding:.5rem 0;display:flex;gap:.4rem;align-items:center}
.cmp{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.8rem;margin:1rem 0 1.4rem}
figure.quote{margin:0;background:var(--surface);border:1px solid var(--line);border-radius:.7rem;padding:.7rem .85rem;display:flex;flex-direction:column;gap:.4rem}
figure.quote blockquote{margin:0;font-size:1.02rem;line-height:1.5;white-space:pre-wrap}
.bars{font-family:var(--sans);display:grid;gap:.4rem;margin:1rem 0}
.bars div{display:grid;grid-template-columns:11rem 1fr 5rem;gap:.6rem;align-items:center}
.bars span.b{display:block;height:1.1rem;border-radius:.3rem;background:var(--accent)}
.bars .v{font-family:var(--mono);text-align:right}
.rev{list-style:none;padding:0;margin:.6rem 0 1rem;display:grid;gap:.4rem;font-family:var(--sans)}
.rev li{display:grid;grid-template-columns:11rem 1fr 6rem;gap:.8rem;align-items:center;background:var(--surface);border:1px solid var(--line);border-radius:.5rem;padding:.35rem .7rem}
.rev code{font-family:var(--mono)}
.rev .ok .state{color:var(--c-spark)}.rev .bad .state{color:#b3261e}
:root[data-theme=dark] .rev .bad .state{color:#ff9d8f}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]) .rev .bad .state{color:#ff9d8f}}
.note{font-family:var(--sans);background:var(--bg);border:1px dashed var(--line);border-radius:.7rem;padding:.6rem .9rem;margin:1rem 0}
.citebox{font-family:var(--sans);border:1px solid var(--line);border-radius:.7rem;padding:.7rem 1rem;background:var(--surface);margin-top:2rem}
.ph{border:1px dashed var(--line);border-radius:.8rem;padding:1rem;background:var(--surface);font-family:var(--sans)}
/* archive gallery */
.roundh{display:flex;align-items:baseline;gap:.8rem;flex-wrap:wrap;margin:2rem 0 .3rem}
.roundh h2{font-size:1.8rem}
.gal{display:grid;grid-template-columns:repeat(auto-fill,minmax(17rem,1fr));gap:1rem}
figure.piece{margin:0;background:var(--surface);border:1px solid var(--line);border-radius:.8rem;overflow:hidden}
figure.piece img{display:block;width:100%;aspect-ratio:4/3;object-fit:contain;background:#fff;border-bottom:1px solid var(--line)}
figure.piece .noimg{aspect-ratio:4/3;display:grid;place-items:center;text-align:center;padding:1rem;font-family:var(--sans);border-bottom:1px dashed var(--line)}
figure.piece figcaption{padding:.55rem .8rem .7rem;display:flex;flex-direction:column;gap:.25rem}
figure.piece[hidden]{display:none}
.filters{display:flex;gap:.4rem 1rem;flex-wrap:wrap;font-family:var(--sans);align-items:center;margin:1rem 0}
.filters label{display:inline-flex;gap:.35rem;align-items:center;border:1px solid var(--line);border-radius:999px;padding:.1rem .7rem;background:var(--surface);cursor:pointer}
.filters input{accent-color:var(--accent)}
.timeline{list-style:none;margin:1rem 0;padding:0;display:grid;gap:.9rem}
.timeline > li{background:var(--surface);border:1px solid var(--line);border-radius:.8rem;padding:.9rem 1.1rem}
.timeline h3{font-size:1.35rem;margin-bottom:.3rem}
.facts{display:flex;gap:.5rem 1.2rem;flex-wrap:wrap;font-family:var(--sans);margin:.5rem 0}
.facts b{font-family:var(--mono)}
.cover{display:grid;grid-template-columns:repeat(auto-fill,minmax(14rem,1fr));gap:.5rem;font-family:var(--sans);list-style:none;padding:0;margin:.6rem 0}
.cover li{display:flex;gap:.4rem;align-items:center;border:1px solid var(--line);border-radius:.5rem;padding:.3rem .6rem;background:var(--surface)}
.cover li.has{background:var(--accent-soft)}
@media (max-width:60rem){
 .lead{grid-template-columns:1fr}
 .archive{grid-template-columns:1fr}
 .art{grid-template-columns:1fr}
 .toc{display:none}
 .story{grid-template-columns:1fr}
 .cmp{grid-template-columns:1fr}
 .bars div,.rev li{grid-template-columns:1fr}
 .leadcard h1,article.story-art h1{font-size:2.1rem}
}
"""

NAV = [("checks", "Checks", "index.html", "compare"), ("tests", "Tests", "bicycle.html", "image"),
       ("models", "Models", "model-gemma4-31b.html", "cpu"), ("about", "About", "stub.html", "book")]

def wrap(fname, title, body, active, extra=""):
    return page("B", fname, title, body, CSS, NAV, active, P.SEARCH_GROUPS, "B", "story first", extra_dialogs=extra)

STORIES = [
    ("5–6 Dec 2026", "Spark comparison, December 2026", "Does Qwen 4 35B-A3B beat the models already on the Spark?",
     "Faster by a wide margin; on the quality pack it scored below Gemma 4 and Inkling 2 Mini.", ["spark", "4 models"], "check-spark-dec-2026.html"),
    ("13 Oct 2026", "Bicycle test, October 2026", "How do Claude 5.5 and Meta’s Muse models draw a bicycle?",
     "All six returned a drawing. The page puts them side by side and ranks none.", ["api", "cli", "6 models"], "bicycle.html#october-2026"),
    ("4 Sep 2026", "Bicycle test, September 2026", "What do Claude Fable 5.1, GPT-6 Astra, Gemini 3.8 Flash and two GLM models draw?",
     "All five returned an SVG. GLM 5.3 shows at low effort because its first high-effort try used up 16,384 tokens without one.", ["router", "5 models"], "bicycle.html#september-2026"),
    ("12 Jul 2026", "Bicycle test, Google models", "How do Gemini 2.5, 3.1 and 3.5 draw a bicycle at two thinking settings?",
     "Nine of twelve combinations returned a drawing; three ran out of output tokens first.", ["api", "6 models"], "bicycle.html#july-2026"),
    ("Date not recorded", "Czech speech transcription", "Which of five services transcribes a Czech radio interview best?",
     "ElevenLabs Scribe, by a clear margin; Deepgram Nova-2 could not tell the speakers apart.", ["api", "5 services"], "stub.html"),
    ("4 Jun 2026", "Gemma 4 video understanding", "Can Gemma 4 12B describe a screencast and a meeting clip on a Mac?",
     "It reads on-screen text and orders events well. Its own timestamps ran compressed, so scene times were checked by hand.", ["mac", "1 model"], "stub.html"),
    ("16 Jul 2026", "Vibe run, July 2026", "What does Gemini 3 Flash Preview answer across 71 prompts?",
     "71 outputs archived. Six prompts that needed attachments ran without them, so those six are not valid tests.", ["api", "1 model"], "stub.html"),
]

def home():
    s0 = STORIES[0]
    tags = lambda ts: "".join(where_chip(t) if t in D.WHERE_LABEL else f'<span class="chip">{E(t)}</span>' for t in ts)
    rows = "".join(f'''<article class="story"><div class="when">{E(w)}</div><div><h3><a href="{E(h)}">{E(t)}</a></h3><p class="muted" style="font-family:var(--sans)">{E(q)}</p><p class="a">{E(a)}</p><div class="tags">{tags(tg)}</div></div><a class="go btn" href="{E(h)}">Read{ic("arrow")}</a></article>''' for w, t, q, a, tg, h in STORIES[1:])
    body = f'''<div class="wrap"><div class="lead"><article class="leadcard"><p class="kicker">Latest check · 5–6 Dec 2026</p><h1>Spark comparison, December 2026</h1>
<p class="q">Does Qwen 4 35B-A3B, released 3 December, beat the models already on the Spark?</p>
<div class="answer"><p><b>Answer:</b> it is the fastest by a wide margin and not the best. It generated 60.6 tokens a second against 22.9 for Gemma 4 31B. On the 42-item quality pack it scored 0.76 with thinking on; Gemma 4 scored 0.85 and Inkling 2 Mini 0.80.</p></div>
<div class="cta"><a class="btn pri" href="check-spark-dec-2026.html">Read the check{ic("arrow")}</a><a class="btn" href="index.html#archive">{ic("grid")}See all 335 outputs</a></div></article>
<aside class="mini" aria-label="What is in the record"><h2>In the record</h2><ul><li><span>Checks</span><span class="n">{len(STORIES)}</span></li><li><span>Models</span><span class="n">{D.N_MODELS}</span></li><li><span>Outputs</span><span class="n">{D.OUTPUTS["total"]}</span></li><li><span>Places they ran</span><span class="n">5</span></li><li class="nr"><span>Model and test pairs not run</span><span class="n">{D.CELLS["notrun"]} of {D.CELLS["total"]}</span></li></ul></aside></div>
<h2 class="sec" style="margin-top:0">Earlier checks</h2><div class="story-list">{rows}</div>
<h2 class="sec" id="archive">The archive: every output</h2>
<div class="archive"><section class="mini"><h2>{ic("image")} By test</h2><ul><li><a href="bicycle.html">Bicycle drawing</a><span class="n">23</span></li><li><a href="stub.html">Rilke title translation</a><span class="n">9</span></li><li><a href="stub.html">Letter reversal</a><span class="n">144</span></li><li><a href="stub.html">Czech speech transcription</a><span class="n">5</span></li><li><a href="stub.html">Video questions</a><span class="n">8</span></li><li class="nr"><span>Drawing by local models</span><span class="n">not run</span></li></ul></section>
<section class="mini"><h2>{ic("cpu")} By model</h2><ul><li><a href="model-gemma4-31b.html">Gemma 4 31B</a><span class="n">3 tests</span></li><li><a href="stub.html">Qwen 4 35B-A3B</a><span class="n">3 tests</span></li><li><a href="stub.html">Inkling 2 Mini</a><span class="n">2 tests</span></li><li><a href="stub.html">Claude Opus 5.5</a><span class="n">1 test</span></li><li><a href="stub.html">Gemini 3.8 Flash</a><span class="n">1 test</span></li><li><a href="stub.html">All {D.N_MODELS} models</a><span class="n">→</span></li></ul></section>
<section class="mini"><h2>{ic("layers")} By family</h2><ul><li><a href="stub.html">Gemini</a><span class="n">9 models</span></li><li><a href="stub.html">Claude</a><span class="n">4 models</span></li><li><a href="stub.html">Qwen</a><span class="n">2 models</span></li><li><a href="stub.html">Gemma</a><span class="n">2 models</span></li><li><a href="stub.html">Muse, GLM, GPT, Inkling</a><span class="n">7 models</span></li><li class="nr"><span>Gemma 3, Qwen 2.5 to 3.5</span><span class="n">not run</span></li></ul></section></div>
<p class="coverline">{ic("layers")} <b>Coverage is partial on purpose.</b> A model page lists the tests it has not been given as “not run”, so a blank never reads as a failure. A request that was made and returned nothing usable is marked separately.</p></div>'''
    return wrap("index.html", "Checks", body, "checks")

def check():
    sp = D.SPARK
    maxv = 60.6
    bars = "".join(f'<div><span>{E(m["name"])}</span><span class="b" style="width:{D.SPARK["speed"][m["key"]][0] / maxv * 100:.0f}%"></span><span class="v">{D.SPARK["speed"][m["key"]][0]}</span></div>' for m in sp["models"])
    qrows = "".join(f'<tr><th scope=row>{E(m["name"])}</th><td>{P.score_badge(sp["quality"][m["key"]][0])}</td><td>{P.score_badge(sp["quality"][m["key"]][1])}</td></tr>' for m in sp["models"])
    vrows = "".join(f'<tr><th scope=row>{E(a)}</th><td>{E(b)}</td><td>{E(c)}</td><td>{E(d)}</td></tr>' for a, b, c, d in sp["video"])
    arows = "".join(f'<tr><th scope=row>{E(D.MODEL[k]["name"])}</th><td>{v[0]}</td><td>{v[1]}</td><td>{v[2]}</td><td>{v[3]}</td></tr>' for k, v in sorted(sp["agent"].items(), key=lambda kv: -int(kv[1][0].split("/")[0])))
    toc = [("question", "The question"), ("answer", "The answer"), ("setup", "What ran where"), ("speed", "Speed"), ("quality", "Quality"), ("video", "Video"), ("agents", "Agent tasks"), ("design", "Design briefs"), ("gaps", "What was not run"), ("deeper", "Go deeper")]
    tocs = "".join(f'<a href="#{i}">{E(t)}</a>' for i, t in toc)
    body = f'''<div class="wrap"><div class="art"><nav class="toc" aria-label="On this page"><b>On this page</b>{tocs}</nav>
<article class="story-art"><p class="kicker">Check · 5–6 Dec 2026 · DGX Spark</p><h1>Spark comparison, December 2026</h1>
<p class="byline">4 models · 335 outputs · 144 agent runs · setups listed below</p>
<h2 id="question">The question</h2>
<p>Qwen 4 35B-A3B came out on 3 December and Inkling 2 Mini on 20 November. Both are mixture-of-experts models that fit on one DGX Spark. Are they better than Qwen 3.8 27B and Gemma 4 31B, which were already installed?</p>
<h2 id="answer">The answer</h2>
<div class="answerbox"><p><b>Speed:</b> Qwen 4 is about 2.6 times faster than Gemma 4 (60.6 against 22.9 tokens a second).</p><p><b>Quality pack:</b> Gemma 4 scored highest, 0.85 with thinking on. Qwen 4 scored 0.76, a little above Qwen 3.8 (0.74) and below Inkling 2 Mini (0.80).</p><p><b>Agent tasks:</b> Qwen 3.8 passed every check most often, 33 of 36 runs. Qwen 4 passed 30 of 36 in the shortest time.</p></div>
<h2 id="setup">What ran where</h2>
<details class="setupbox" open><summary>{ic("server")}Setup records for all four models</summary><div class="tablewrap">{P.model_setup_table()}</div>
<p>Machine: NVIDIA DGX Spark (GB10). Test dates: 5–6 Dec 2026. Quality items judged by Claude Haiku. The agent tasks ran in the Spark Agent Lab, 144 runs.</p></details>
<h2 id="speed">Speed</h2>
<p>Part of the reason Qwen 4 is fast: only about 3 billion of its 35 billion parameters work on each token. Tokens a second for a short answer:</p>
<div class="bars" role="img" aria-label="Tokens a second: Qwen 4 60.6, Inkling 33.5, Qwen 3.8 24.5, Gemma 4 22.9">{bars}</div>
<p>Time to first token at 8k and 32k context, and energy per answer, are in <a href="{DATAPOINTS_URL}">Model Data Points {ic("ext")}</a>. This site does not copy them.</p>
<h2 id="quality">Quality</h2>
<p>The pack has 42 items; 30 of them are letter puzzles. Each model ran every item with thinking off and on. Headline score, 0 to 1:</p>
<div class="tablewrap"><table class="plain"><thead><tr><th>Model</th><th>Thinking off</th><th>Thinking on</th></tr></thead><tbody>{qrows}</tbody></table></div>
<p>The scores hide how different the answers read. Same prompt, thinking on: <i>“{E(D.RILKE_PROMPT)}”</i>. German “nicht müssen” means “do not have to”, not “must not”. The judge marked Gemma 4 and Qwen 3.8 right and Inkling 2 Mini wrong; Qwen 4 scored 0.25.</p>
<div class="cmp">{P.rilke_cards("on")}</div>
<p>Letter reversal exposes the other gap. Reverse <code class="mono">fvzdukhfjkya</code>; the right answer is <code class="mono">{D.REV_TARGET}</code>. With thinking off, only Inkling 2 Mini got it:</p>
<ul class="rev">{P.rev_cells("off")}</ul>
<p>All four got it right with thinking on. <a href="stub.html">See every item and output for both settings.</a></p>
<h2 id="video">Video</h2>
<p>36 multiple-choice questions on eight clips from the DeepMind Perception Test sample (CC-BY). Correct answers, thinking off and on:</p>
<div class="tablewrap"><table class="plain"><thead><tr><th>Model</th><th>How the video went in</th><th>Off</th><th>On</th></tr></thead><tbody>{vrows}</tbody></table></div>
<p>36 questions is too few to separate 30 from 29 or 31. Treat these as roughly equal.</p>
<h2 id="agents">Agent tasks</h2>
<p>18 tasks, two runs each, per model. A run passes when all of its mechanical checks pass.</p>
<div class="tablewrap"><table class="plain"><thead><tr><th>Model</th><th>Runs passing every check</th><th>Mean check pass</th><th>Median minutes a task</th><th>Cut off / non-zero exit</th></tr></thead><tbody>{arows}</tbody></table></div>
<p class="note">One task, <i>task-log-messy-session</i>, failed for every model because its check wants an exact file name. Its results mean nothing and are left out of any reading. The mechanical checks say nothing about design quality.</p>
<h2 id="design">Design briefs</h2>
<p>Seven front-end and generation briefs, four models, two runs each. Mechanical checks cannot judge design, so two judges scored screenshots without knowing the model. Four attempts at one brief:</p>{P.design_block()}
<h2 id="gaps">What was not run</h2>
<ul><li>Inkling 2 Mini and Qwen 3.8 have no video results. Only Qwen 4 and Gemma 4 were given the video questions.</li><li>No audio test. Qwen 4 has no audio input, and Gemma 4’s audio exists only in its smaller sizes.</li><li>Qwen 3.8 is missing one output: the Czech sentence item with thinking off returned HTTP 500.</li><li>None of the four drew a bicycle.</li></ul>
<h2 id="deeper">Go deeper</h2>
<ul><li><a href="stub.html">All 335 outputs from this run, by test</a></li><li><a href="model-gemma4-31b.html">Gemma 4 31B, every result on this site</a></li><li><a href="stub.html">Qwen family: Qwen 3.8 and Qwen 4</a></li><li><a href="{DATAPOINTS_URL}">Speed and energy, Model Data Points</a></li></ul>
<div class="citebox"><b>Cite this page.</b> Lukeš, Dominik. “Spark comparison, December 2026.” Model Vibe Check, 6 Dec 2026. <button class="btn" type="button" id="cp">Copy citation</button></div>
</article></div></div>
<script>(function(){{var links=[].slice.call(document.querySelectorAll('.toc a'));var secs=links.map(function(a){{return document.querySelector(a.getAttribute('href'))}});
if('IntersectionObserver' in window){{var io=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting){{links.forEach(function(a){{a.removeAttribute('aria-current')}});var a=document.querySelector('.toc a[href="#'+e.target.id+'"]');if(a)a.setAttribute('aria-current','location')}}}})}},{{rootMargin:'0px 0px -70% 0px'}});secs.forEach(function(s){{if(s)io.observe(s)}})}}
var b=document.getElementById('cp');if(b)b.addEventListener('click',function(){{try{{navigator.clipboard.writeText(b.parentNode.firstChild.textContent+b.parentNode.childNodes[1].textContent)}}catch(e){{}}}})}})();</script>'''
    return wrap("check-spark-dec-2026.html", "Spark comparison, Dec 2026", body, "checks")

ROUNDS = [
    ("october-2026", "October 2026", "13 Oct 2026", "Claude Haiku, Sonnet and Opus 5.5 through the direct Anthropic API; Muse Spark 1.3, Wonder and Wonder Full through Meta’s Muse command-line tool. All at high effort. Claude costs are estimated from standard prices; the Muse tool reported no tokens or charges."),
    ("september-2026", "September 2026", "4 Sep 2026", "Five models through OpenRouter, which routed each request to the provider named on its card. Four ran at high reasoning. GLM 5.3 is shown at low: its first high-reasoning request used up 16,384 output tokens without an SVG."),
    ("july-2026", "July 2026", "12 Jul 2026", "Gemini 2.5, 3.1 and 3.5 models through the Google API, each at two settings for how much the model thinks. Many requests were retried because of rate limits and output limits. Three combinations never returned a finished SVG: Gemini 2.5 Flash-Lite at high, Gemini 3.1 Pro preview at high and Gemini 3.5 Flash at high."),
]

def piece(c):
    tok = (f"{c['tokens']:,} tokens · ") if c["tokens"] else ""
    att = (f" · {c['attempts']} attempts") if c["attempts"] > 1 else ""
    cap = f'<b>{E(c["name"])}</b><span class="meta muted">effort {c["effort"]} · {E(c["route"])}</span><span class="meta muted">{tok}{E(c["cost"])}{att}</span>'
    if c["img"]:
        img = f'<img loading="lazy" src="../assets/{c["img"]}" alt="SVG bicycle by {E(c["name"])} at effort {c["effort"]}">'
    else:
        img = f'<div class="noimg not-run"><span>{ic("minus")}<br><b>Ran, no drawing</b><br>Output limit reached before the SVG closed, {c["attempts"]} attempts</span></div>'
    return f'<figure class="piece" data-card data-family="{E(c["family"])}">{img}<figcaption>{cap}<span class="tags">{where_chip(c["where"])}</span></figcaption></figure>'

def bicycle():
    fams = sorted({c["family"] for c in D.BICYCLE})
    chips = "".join(f'<label><input type="checkbox" data-facet="family" value="{E(f)}">{E(f)}</label>' for f in fams)
    secs = []
    for rid, label, date, note in ROUNDS:
        cs = [c for c in D.BICYCLE if c["round"] == rid]
        secs.append(f'<section data-group id="{rid}"><div class="roundh"><h2>{label}</h2><span class="muted" style="font-family:var(--sans)">{date} · {len(cs)} results</span></div><p style="max-width:46rem">{E(note)}</p><div class="gal">{"".join(piece(c) for c in cs)}</div></section>')
    body = f'''<div class="wrap" data-wall><p class="kicker">Test · Drawing</p><h1 style="font-size:2.6rem">Bicycle drawing</h1>
<p style="max-width:46rem;font-size:1.2rem">One instruction to every model: <code class="mono">{E(D.BICYCLE_PROMPT)}</code> The typo is kept. Each drawing is the SVG as the model returned it. Nothing is graded or ranked; each is one sample from one model at one setting.</p>
<p class="coverline">{ic("layers")} <b>{len(D.BICYCLE)} results from {len({c["name"] for c in D.BICYCLE})} models in 3 rounds.</b> Not run: local models on the DGX Spark or a Mac, and the five models in the December Spark comparison. <span class="chip not-run">{ic("server")}Spark: not run</span></p>
<div class="filters" role="group" aria-label="Filter by family"><span><b id="count">{len(D.BICYCLE)}</b> shown. Family:</span>{chips}<button class="btn" id="clear" type="button">{ic("x")}Clear</button></div>
{"".join(secs)}<p class="empty" id="empty" hidden>No drawing matches.</p></div>'''
    return wrap("bicycle.html", "Bicycle drawing", body, "tests")

def model_gemma():
    m = D.MODEL["gemma4"]
    r = D.RILKE[("gemma4", "on")]
    tests = [("Vibe pack, 42 items", "has", "5–6 Dec 2026"), ("Video questions", "has", "5–6 Dec 2026"), ("Agent tasks", "has", "5–6 Dec 2026"),
             ("Bicycle drawing", "nr", "not run"), ("Czech speech transcription", "na", "audio only in smaller Gemma 4 sizes"), ("Vibe run, 71 prompts", "nr", "not run")]
    cov = "".join(f'<li class="{"has" if s == "has" else "not-run"}">{ic("check") if s == "has" else ic("minus")}<span><b>{E(t)}</b><br><span class="muted">{E(n)}</span></span></li>' for t, s, n in tests)
    body = f'''<div class="wrap"><p class="kicker">Model · Gemma family, Gemma 4</p><h1 style="font-size:2.6rem">Gemma 4 31B</h1>
<p style="max-width:46rem;font-size:1.2rem">A 31-billion-parameter dense model. It has results from one run: the December 2026 Spark comparison. It scored highest of the four models on the quality pack and passed fewest agent runs.</p>
<div class="facts"><span><b>1</b> check</span><span><b>3</b> of 6 tests</span><span><b>{84 + 2 + 36}</b> outputs</span><span>Family: <a href="stub.html">Gemma</a> (Gemma 4 12B, Gemma 4 31B; Gemma 3: no results recorded)</span></div>
<h2 class="sec">Setups it ran under</h2><div class="tablewrap"><table class="plain"><thead><tr><th>Where</th><th>Engine</th><th>Quantisation</th><th>Used for</th><th>Date</th></tr></thead><tbody>
<tr><td>{where_chip("spark")}</td><td>{E(m["engine"])}</td><td>Q4</td><td>Vibe pack, agent tasks</td><td>5–6 Dec 2026</td></tr>
<tr><td>{where_chip("spark")}</td><td>{E(m["engine"])}</td><td>Q8</td><td>Video questions, 32 frames</td><td>5–6 Dec 2026</td></tr></tbody></table></div>
<h2 class="sec">Coverage</h2><ul class="cover">{cov}</ul>
<h2 class="sec">Results, newest first</h2><ol class="timeline">
<li><h3>Vibe pack, 5–6 Dec 2026</h3><div class="facts"><span>Score thinking off <b>0.69</b></span><span>thinking on <b>0.85</b></span><span>84 outputs</span><span><a href="check-spark-dec-2026.html">In the Spark comparison</a></span></div>
<p class="muted" style="font-family:var(--sans)">Rilke title, thinking on, scored {r["headline"]:.2f}:</p><figure class="quote" style="margin:0"><blockquote>{E(D.trim(r["answer"], 360))}</blockquote></figure></li>
<li><h3>Video questions, 5–6 Dec 2026</h3><div class="facts"><span>Thinking off <b>28/36</b></span><span>thinking on <b>30/36</b></span><span>32 frames, Q8</span></div></li>
<li><h3>Agent tasks, 5–6 Dec 2026</h3><div class="facts"><span>Runs passing every check <b>24/36</b></span><span>mean check pass <b>0.85</b></span><span>1 cut off</span></div><p class="muted" style="font-family:var(--sans)">The fewest of the four models. One check was defective, so the task that failed for every model is not counted in any reading.</p></li></ol>
<h2 class="sec">Speed and energy</h2><p>22.9 tokens a second on the Spark at short context. The full table is in <a href="{DATAPOINTS_URL}">Model Data Points {ic("ext")}</a>.</p>
<h2 class="sec">Sibling in the same family</h2><p><a href="stub.html">Gemma 4 12B</a>: one test, Gemma video understanding, 4 Jun 2026, on a Mac with LM Studio. Nothing else has been run on it.</p></div>'''
    return wrap("model-gemma4-31b.html", "Gemma 4 31B", body, "models")

def stub():
    return wrap("stub.html", "Page in the built site", P.stub_body("b"), "checks")

def all_pages():
    return {"index.html": home(), "check-spark-dec-2026.html": check(), "bicycle.html": bicycle(), "model-gemma4-31b.html": model_gemma(), "stub.html": stub()}
