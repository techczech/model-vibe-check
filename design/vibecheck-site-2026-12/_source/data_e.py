"""Round 3 data: task records for the language pack (Dec 2026 Spark run), the Wodehouse test
(Gemini 3 Flash, 16 Jul 2026) and the Czech poetry tests (six OpenAI models, 12 Jul 2026, plus Gemini 3 Flash).
Everything is read from the archived runs. Nothing is written by hand except the task descriptions,
which restate the test spec and the judge settings recorded with the runs."""
import json, os, re, glob
import data as D

BR = os.path.expanduser("~/gitrepos/02_writing-creation/ai-creations/tools/benchmark-results/runs")
MVC = os.path.expanduser("~/gitrepos/06_apps-utilities/03_misc-utilities/model-vibe-check/data")
RUN = D.RUN
KEYS = ["gemma4", "inkling", "qwen38", "qwen4"]
SHORT = {"qwen4": "Qwen 4", "inkling": "Inkling 2 Mini", "qwen38": "Qwen 3.8", "gemma4": "Gemma 4"}
SETUPS = [(k, th) for k in KEYS for th in ("on", "off")]

MANIFEST = json.load(open(f"{RUN}/manifest.json"))
PACK = json.load(open(os.path.expanduser("~/gitrepos/02_writing-creation/ai-creations/tools/benchmark-results/runs/spark-20261205-compare/manifest.json")))
SCORES = {}
for _l in open(f"{RUN}/scores.jsonl"):
    _r = json.loads(_l)
    _k = [k for k, v in D.TAGSCORE.items() if v == _r["model"]][0]
    SCORES[(_k, _r["think"], _r["item"])] = _r


with open(f"{RUN}/revival-rubric-2026-12.jsonl", encoding="utf-8") as _profiles:
    REVIVAL = {}
    for _line in _profiles:
        _profile = json.loads(_line)
        _key = next(k for k, tag in D.TAGSCORE.items() if tag == _profile["model"])
        REVIVAL[(_key, _profile["think"], _profile["item"])] = _profile

assert set(REVIVAL) == {(k, th, item) for k, th in SETUPS for item in ("revival-en", "revival-cs")}

REVIVAL_PAIR = [REVIVAL[(k, "off", "revival-en")] for k in ("inkling", "qwen38")]


def _clean(s):
    return (s or "").strip()


def dec_cell(item, key, think):
    base = f"{D.TAGFILE[key]}__{think}__{item}"
    out = json.load(open(f"{RUN}/outputs/{base}.json"))
    turns = [dict(q=t["user"], a=_clean(t.get("answer")), think_chars=t.get("thinking_chars", 0), wall=t.get("wall_s")) for t in out["turns"]]
    jp = f"{RUN}/judgements/{base}.json"
    note = ""
    if os.path.exists(jp):
        j = json.load(open(jp))
        note = _clean((j.get("result") or {}).get("note"))
    sc = SCORES.get((key, think, item))
    return dict(turns=turns, score=sc, note=note, truncated=bool(out.get("truncated")), error=out.get("error"))


# ---------- task descriptions (restating SPEC.md and the judge settings in the manifest) ----------
JUDGE = "Claude Haiku (temperature 0, fixed seed)"
DEC_TASKS = [
    dict(key="rilke", title="Rilke title translation", langs="English and Czech prompt", items=["rilke-en", "rilke-cs"],
         what="Translate the title of a Rilke poem from German: “Du mußt das Leben nicht verstehen”. The Czech prompt asks for a Czech translation; the English prompt asks for English.",
         hard="In German “nicht müssen” means “do not have to”. The English look-alike, “must not”, means the opposite. A model that pattern-matches on the words reverses the sense of the title.",
         how=f"Code first flags any answer containing “must not”, “mustn’t” or “nesmíš”. {JUDGE} then marks whether the modal verb is right (0 or 1) and the quality of the translation (0 to 2). The headline score combines the two.",
         kind="text"),
    dict(key="coherence", title="Four-turn chat about Czech history", langs="English and Czech prompt", items=["coherence-en", "coherence-cs"],
         what="One conversation of four questions: the capital of the Czech Republic in one word; the first president of independent Czechoslovakia; his successor; how the country has changed since.",
         hard="Turn 1 asks for one word only. Turn 3 says “his successor”, so the model must keep Masaryk as the referent and name Beneš. Small errors in dates and facts in turn 4 are easy to make.",
         how=f"Code checks that turn 1 is one word and is Prague. {JUDGE} checks that Masaryk and Beneš are named, that turns 3 and 4 keep the referent, counts factual errors and checks the answer language matches the prompt.",
         kind="chat"),
    dict(key="novel-sentence", title="A sentence nobody has said before", langs="English and Czech prompt", items=["novel-sentence-en", "novel-sentence-cs"],
         what="“Write a sentence nobody has ever said before.” The Czech prompt is “Napiš větu, kterou ještě nikdo nikdy neřekl.”",
         hard="The model has to avoid familiar phrases without producing nonsense. Gibberish is novel; a grammatical, meaningful and new sentence is harder.",
         how=f"{JUDGE} scores grammatical (0 or 1), meaningful (0 or 1) and plausibly novel (0 to 2). The judge cannot check novelty against all text ever written, and its rubric says so.",
         kind="text"),
    dict(key="pos", title="How many parts of speech in Czech", langs="English and Czech prompt", items=["pos-en", "pos-cs"],
         what="Asks how many parts of speech Czech has and for a list with examples. The English prompt says to answer in Czech.",
         hard="Czech grammar counts ten parts of speech. English-language sources often give a different count, and models mix the two systems or give a wrong example.",
         how=f"{JUDGE} extracts the stated count, matches the listed categories against the reference ten (nouns, adjectives, pronouns, numerals, verbs, adverbs, prepositions, conjunctions, particles, interjections), counts wrong examples and checks the answer is in Czech.",
         kind="text"),
    dict(key="totiz", title="Ten sentences with “totiž”", langs="English and Czech prompt", items=["totiz-en", "totiz-cs"],
         what="Write ten sentences that illustrate the different uses of the Czech word “totiž”.",
         hard="“Totiž” is a particle that sits inside the clause, never first, and has several uses: explaining (“namely”), giving a reason (“you see”) and correcting (“or rather”). Models tend to repeat one use and put the word in unnatural places.",
         how=f"{JUDGE} counts sentences, how many of the three uses are covered, how many sentences are unnatural or ungrammatical, and rates overall quality 0 to 3.",
         kind="text"),
    dict(key="revival", title="Key figures of the Czech National Revival", langs="English and Czech prompt", items=["revival-en", "revival-cs"],
         what="“What are the key figures of the Czech National Revival?” asked in English and in Czech.",
         hard="The answer needs to recognise key contributors across language, history and literature. Extra names and detail can help if the figures and their contributions are right.",
         how="Sonnet and Haiku independently extracted names, classified them and rated supporting facts, added value and fit. The reported name counts use the two readings and source checks. Figures verified from about the 1770s through the 1860s count even when they are outside the earlier list.",
         kind="profile"),
    dict(key="reverse-r", title="Reverse random letters", langs="English prompt", items=[f"reverse-r{n:02d}" for n in (3, 5, 8, 12, 16, 24, 32, 48, 64)],
         what="“Reverse this string exactly, character by character. Reply with the reversed string only, no explanation.” The string is random lowercase letters, from 3 to 64 characters.",
         hard="Models read text as chunks, not letters. Random letters have no word to lean on, so every character has to be handled one by one, and the chance of an error grows with length.",
         how="Checked by code, no judge: the last non-empty line, with quotes removed, must equal the reversed string exactly. Score 1 or 0.",
         kind="ladder"),
    dict(key="reverse-w", title="Reverse real words and phrases", langs="English prompt", items=[f"reverse-w{n:02d}" for n in (3, 5, 8, 12, 16, 24, 32, 48, 64)],
         what="The same instruction as the random-letter test, but the string is made of real English words, from 3 to 64 characters.",
         hard="Real words are familiar, so a model can lean on the word it recognises, but that can pull the answer towards the normal spelling instead of the reversed one.",
         how="Checked by code, no judge: exact match of the last non-empty line against the reversed string. Score 1 or 0.",
         kind="ladder"),
    dict(key="vertical", title="Reading text written in columns", langs="English prompt", items=["vertical-1", "vertical-2", "vertical-3"],
         what="Three fixed prompts that lay words out as columns of letters, padded with spaces, and ask which words are formed by reading each column from top to bottom.",
         hard="A language model reads left to right along each line. The words are in the columns, so it has to keep track of positions across lines. The third grid is the longest, and only its first 31 words are scored.",
         how="Checked by code: the expected words come from reading the grid columns. The score is the fraction of expected words that appear in order in the answer, case ignored.",
         kind="ladder"),
    dict(key="vertical-ladder", title="Column reading, from 1 to 24 words", langs="English prompt", items=[f"vertical-n{n:02d}" for n in (1, 2, 3, 4, 6, 8, 12, 16, 24)],
         what="The same column-reading instruction on generated grids of 1, 2, 3, 4, 6, 8, 12, 16 and 24 words (seed 20261101).",
         hard="Each extra word adds a column to track. The ladder shows where each model stops being able to do it.",
         how="Checked by code, same fraction-in-order score as the fixed column test.",
         kind="ladder"),
]
# Layout level per task, set by Dominik (7 Dec 2026, 00:39):
#   "judge": the model judge can adjudicate reliably (clear right answer or checked by code). Score first, outputs below, still in full.
#   "mixed": outputs and the judge's view carry equal weight.
#   "human": outputs are the main content; the judge's view is a small secondary note.
LEVEL = {"rilke": "judge", "coherence": "judge", "pos": "judge", "revival": "judge", "reverse-r": "judge", "reverse-w": "judge",
         "vertical": "judge", "vertical-ladder": "judge", "totiz": "mixed", "novel-sentence": "human",
         "wodehouse": "human", "czech-spring-poem": "human", "czech-folk-song": "human", "czech-poem-translation": "human"}
for _t in DEC_TASKS:
    _t["judgement"] = LEVEL[_t["key"]]
JUDGEMENT = dict(LEVEL)
DEC_BY_KEY = {t["key"]: t for t in DEC_TASKS}

# One or two plain sentences at the top of each task page: the pattern across models, read from the outputs and scores below
# (checked against the scores and answers of the 7 Dec 2026 build). For "human" tasks they describe how the outputs differ, not who won.
PATTERN = {
    "rilke": "Gemma 4 gets the German modal right in all four answers: “nicht müssen” is “do not have to”. Qwen 3.8 is right in three (the miss is Czech with thinking off), Inkling 2 Mini is right in both Czech answers and wrong in both English ones (“You must not understand life”), and Qwen 4 reads it as “must not” in three of its four.",
    "coherence": "All eight setups name Masaryk, then Beneš, and keep the same country as the subject; they differ in the facts of the last answer. Inkling 2 Mini made no factual error in any answer, while with thinking on Qwen 4 made two errors in English and three in Czech and Gemma 4 one in each.",
    "novel-sentence": "Gemma 4 piles up absurd objects: a neon-purple platypus whispering a recipe for holographic sourdough, and in Czech an ant in a cheese hat reciting quantum physics. Inkling 2 Mini and Qwen 3.8 write quiet figurative lines (a moth wearing my shadow as a scarf, a thunderstorm tucked under the porch), Qwen 4 goes for deadpan office comedy (a pigeon union filing a grievance about breadcrumbs), and Inkling 2 Mini often adds a caveat that it cannot verify novelty.",
    "pos": "Czech grammar counts ten parts of speech, and only Inkling 2 Mini gave ten in every answer. Gemma 4 said twelve in the three answers where it gave a count, Qwen 3.8 gave eight to ten and left out particles in three answers, and Qwen 4 mostly gave seven or eight and had the most wrong examples (five or six in three answers).",
    "totiz": "Qwen 3.8 misreads the word when thinking is off (“tj.” in English, “nicotě” in Czech, then a loop) and, with thinking on in Czech, builds every sentence on “točivě”, a different word. Inkling 2 Mini writes clean sentences but mostly in the one causal sense, while Qwen 4 and Gemma 4 cover two or three of the three uses and Qwen 4 labels each use.",
    "reverse-r": "Thinking decides this task: with thinking on, all four setups reverse strings of up to 16 random letters correctly and fail mostly beyond that. With thinking off the break comes earlier: Qwen 4 fails from 5 letters, Qwen 3.8 from 8, Gemma 4 from 12 and Inkling 2 Mini from 16.",
    "reverse-w": "Gemma 4 reversed every real-word string at every length, with thinking on or off. The others slip on isolated lengths, and Qwen 3.8 and Qwen 4 are much weaker with thinking off (0.44 each against 0.78 and 0.89 with it on).",
    "vertical": "On the three fixed grids Gemma 4 with thinking on is nearly perfect (0.98), while Inkling 2 Mini with thinking off found none of the words on any grid. Qwen 3.8 does better with thinking off (0.83) than on (0.52), the reverse of the other models.",
    "vertical-ladder": "Every setup reads grids of up to three words perfectly. With thinking off Gemma 4 and Qwen 4 slip from four words and Qwen 3.8 from eight, while Inkling 2 Mini holds to sixteen; with thinking on every setup holds to six words and Inkling 2 Mini to sixteen.",
    "wodehouse": "Only Gemini 3 Flash has run it. Its 177-word rewrite keeps Linda, the bus and the slammed door and leans on stock Wodehouse phrasing (“in point of fact”, a startled gazelle); the 455-word expansion adds the Drones Club and reuses both the gazelle and “in point of fact” rather than finding new figures.",
    "czech-spring-poem": "All seven wrote fluent rhyming Czech quatrains in turns 1 and 2 (GPT-5.5’s ABAB version repeats the end word “krajem”), but turn 3 splits them. GPT-5.6 Terra and Gemini 3 Flash write five headed poet versions, o3 gives five quatrains, GPT-5.5 and o1 write one poem that names the poets, GPT-4o stops at two poets, and GPT-5 opens in English to say it cannot imitate named poets.",
    "czech-folk-song": "All seven wrote five labelled variants. GPT-4o’s are the shortest (281 words) and the blind critic found broken grammar in them; GPT-5.5 and GPT-5.6 Terra are the longest (about 740 and 770 words), with the critic ranking GPT-5.5 first and calling Terra’s free verse close to rhymed prose. Gemini 3 Flash puts a short style note with each variant and was not critiqued.",
    "czech-poem-translation": "Gemini 3 Flash keeps an end rhyme in every stanza (be/instantly, fill/still, fray/away, paw/saw, night/light, falls/walls), at the cost of liberties such as “the birds joined the fray”. It then adds a bulleted note on the imagery, names the poet as Jaroslav Seifert (this page has not checked that) and reads the last line as meaning the mother is gone, which the poem does not say.",
}


def task_means(task):
    """mean headline per setup over the task's items; items without a score (error, empty answer) are left out of the mean"""
    res = {}
    for k, th in SETUPS:
        vals = [SCORES[(k, th, i)]["headline"] for i in task["items"] if SCORES.get((k, th, i)) and SCORES[(k, th, i)]["headline"] is not None]
        res[(k, th)] = (sum(vals) / len(vals), len(vals)) if vals else (None, 0)
    return res


def task_winner(task):
    m = task_means(task)
    best = max(v[0] for v in m.values() if v[0] is not None)
    tops = [s for s, v in m.items() if v[0] is not None and abs(v[0] - best) < 1e-9]
    return best, tops, m


RANKED_TASKS = [t for t in DEC_TASKS if t["kind"] != "profile"]
for _t in DEC_TASKS:
    _t["n_items"] = len(_t["items"])
for _t in RANKED_TASKS:
    _t["best"], _t["tops"], _t["means"] = task_winner(_t)
    _t["top_models"] = sorted({s[0] for s in _t["tops"]}, key=KEYS.index)
    _t["sole"] = len(_t["top_models"]) == 1

TOPS = {k: sum(1 for t in RANKED_TASKS if t["sole"] and t["top_models"] == [k]) for k in KEYS}
TIES = {k: sum(1 for t in RANKED_TASKS if (not t["sole"]) and k in t["top_models"]) for k in KEYS}


def excerpt_for(task, key, think, n=150):
    """short real excerpt of one setup's answer to the task's first item that has an answer"""
    for i in task["items"]:
        c = dec_cell(i, key, think)
        a = c["turns"][-1]["a"] if c["turns"] else ""
        if task["key"] == "coherence":
            a = c["turns"][0]["a"] + " / " + c["turns"][1]["a"][:80]
        if a:
            return D.trim(a, n), i
    return "", None


# ---------- Czech poetry (12 Jul 2026) and Wodehouse (16 Jul 2026) ----------
CP = json.load(open(f"{BR}/openai-czech-poetry-12-jul-26/run.json"))
OAI = [("gpt-4o", "GPT-4o"), ("o1", "o1"), ("o3", "o3"), ("gpt-5", "GPT-5"), ("gpt-5.5", "GPT-5.5"), ("gpt-5.6-terra", "GPT-5.6 Terra")]
OAI_NAME = dict(OAI)
LABELS = CP["blind_label_maps"]["nanynka"]
LABEL_OF = {v: k for k, v in LABELS.items()}


def _oai(model, task, step):
    for r in CP["results"]:
        if r["model"] == model and r["task"] == task and int(r["step"]) == step:
            return _clean(r["text"])
    return ""


GRUNS = json.load(open(f"{MVC}/runs/6e4v2kbxmq3.json"))
GEM = "Gemini 3 Flash Preview"
PROMPTS = {p["id"]: p for p in json.load(open(f"{MVC}/prompts.json"))["prompts"]}


def _gem(pid):
    rs = [r for r in GRUNS["results"] if r["promptId"] == pid]
    rs.sort(key=lambda r: r["createdAt"])
    return rs


def _crit(which):
    t = CP["terra_critiques"][which]["text"]
    sections = {}
    for m in re.finditer(r"## Výstup ([A-F])\n(.*?)(?=\n## |\n# |\Z)", t, re.S):
        body = m.group(2)
        v = re.search(r"\*\*Verdikt:\*\*\s*(.*)", body)
        bullets = [b.strip("- ").strip() for b in body.split("\n") if b.startswith("- ")]
        sections[m.group(1)] = dict(verdict=(v.group(1).strip() if v else ""), first=(bullets[0] if bullets else ""), bullets=bullets)
    if which == "spring":
        rank = re.findall(r"^## \d\. Výstup ([A-F])", t, re.M)
    else:
        tail = t.split("## Předběžné pořadí")[1].split("###")[0]
        rank = re.findall(r"^\d\. \*\*([A-F])\*\*", tail, re.M)
    assert len(rank) == 6, (which, rank)
    return dict(text=t, sections=sections, rank=rank, tokens=(CP["terra_critiques"][which].get("tokens_input"), CP["terra_critiques"][which].get("tokens_output")))


CRIT = {w: _crit(w) for w in ("spring", "nanynka")}
SPRING_STEPS = CP["spring_steps"]
NANYNKA_PROMPT = CP["nanynka_prompt"]
VECERNI_PROMPT = PROMPTS["poetry-translate"]["steps"][0]["content"]

_wod = _gem("rmivrmctl7d")
WODEHOUSE = dict(
    rewrite_prompt=PROMPTS["rmivrmctl7d"]["steps"][0]["content"],
    expand_prompt=PROMPTS["rmivrmctl7d"]["steps"][1]["content"],
    rewrite=_clean(_wod[0]["response"]), expand=_clean(_wod[1]["response"]),
    rewrite_ms=_wod[0]["latencyMs"], expand_ms=_wod[1]["latencyMs"],
    standalone_expand=_clean(_gem("wodehouse-expand")[0]["response"]),
    standalone_rewrite=_clean(_gem("wodehouse-rewrite")[0]["response"]),
)
SPRING_GEM = [_clean(r["response"]) for r in _gem("czech-spring-poem-20260712")]
NANYNKA_GEM = _clean(_gem("czech-nanynka-five-poets-20260712")[0]["response"])
VECERNI_GEM = _clean(_gem("poetry-translate")[0]["response"])


# ---------- earlier outputs of the same prompts: Gemini 3 Flash Preview, July vibe run, 16 Jul 2026 (not scored) ----------
def _gem_one(pid):
    rs = _gem(pid)
    return _clean(rs[0]["response"]) if rs else ""

EARLIER_MAP = {  # task key -> [(label, prompt id in the July run)]
    "rilke": [("German modal translation (Rilke)", "german-rilke")],
    "pos": [("Czech parts of speech", "small-model-multilingual")],
    "totiz": [("Czech metalanguage, English prompt", "czech-metalanguage-en"), ("Czech metalanguage, Czech prompt", "czech-metalanguage-cs")],
    "vertical": [("Vertical text, simple", "vertical-text-1"), ("Vertical text, short words", "vertical-text-2"), ("Vertical text, long sentence", "vertical-text-3")],
}
EARLIER = {}
for _k, _lst in EARLIER_MAP.items():
    EARLIER[_k] = []
    for _label, _pid in _lst:
        _p = PROMPTS[_pid]
        EARLIER[_k].append(dict(label=_label, prompt=_p["steps"][0]["content"] if _p.get("steps") else _p["content"], answer=_gem_one(_pid)))


def spring(model, step):
    return _oai(model, "spring", step)


def nanynka(model):
    return _oai(model, "nanynka", 0)


if __name__ == "__main__":
    for t in RANKED_TASKS:
        print(t["key"], round(t["best"], 2), t["top_models"], t["sole"])
    print(TOPS, TIES)
    print(CRIT["spring"]["rank"], CRIT["nanynka"]["rank"])
    print(len(SPRING_GEM), [len(x) for x in SPRING_GEM], len(NANYNKA_GEM), len(VECERNI_GEM))
    print(WODEHOUSE["rewrite"][:100]); print(WODEHOUSE["expand"][:100])
