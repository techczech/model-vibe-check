"""Real content for the Model Vibe Check mockups.

Sources (read at build time or copied from them, nothing invented):
- bicycle.json, czech-transcription.json, gemma-video.json, vibe-run.json in
  semanticmachines/src/data/benchmarks/
- the Dec 2026 Spark task log and the run folder spark-20261205-compare
"""
import json, os, glob, re

SM = os.environ.get("VIBECHECK_BENCHMARKS") or os.path.expanduser("~/gitrepos/07_webapps-websites/02_lovable/semanticmachines/src/data/benchmarks")
RUN = os.environ.get("VIBECHECK_LANGUAGE_RUN") or os.path.expanduser("~/gitrepos/02_writing-creation/ai-creations/tools/benchmark-results/runs/spark-20261205-compare")

DATAPOINTS = "https://datapoints.semanticmachines.fyi/"

# ---------- bicycle ----------
FAMILY = [  # (prefix, family, generation label)
    ("Claude Fable", "Claude", "Fable 5.1"),
    ("Claude Haiku", "Claude", "Haiku 5.5"),
    ("Claude Sonnet", "Claude", "Sonnet 5.5"),
    ("Claude Opus", "Claude", "Opus 5.5"),
    ("Gemini 2.5", "Gemini", "2.5"),
    ("Gemini 3.1", "Gemini", "3.1"),
    ("Gemini 3.5", "Gemini", "3.5"),
    ("Gemini 3.8", "Gemini", "3.8"),
    ("GPT-6", "GPT", "6"),
    ("GLM", "GLM", "5.3"),
    ("Muse", "Muse", "1.x"),
]

def family_of(name):
    for p, f, g in FAMILY:
        if name.startswith(p):
            return f, g
    return "Other", ""

WHERE_LABEL = {
    "api": "Cloud API (direct)",
    "router": "Cloud via OpenRouter",
    "cli": "Vendor command-line tool",
    "spark": "DGX Spark (local)",
    "mac": "Mac (local)",
}

def _where(route):
    if route.startswith("OpenRouter"):
        return "router"
    if "CLI" in route:
        return "cli"
    return "api"

def load_bicycle():
    d = json.load(open(f"{SM}/bicycle.json"))
    out = []
    for r in d["rounds"]:
        for c in r["cards"]:
            fam, gen = family_of(c["name"])
            svg = (c["svg"] or "").replace("/benchmarks/bicycle/", "")
            out.append(dict(
                id=c["id"], name=c["name"], family=fam, gen=gen,
                round=r["id"], round_label=r["label"], date=r["date"],
                effort=c["effort"], tokens=c["tokens"], cost=c["costLabel"],
                route=c["route"], where=_where(c["route"]), status=c["status"],
                attempts=c["attempts"], failure=c["failure"],
                img=("bicycle/" + svg) if (c["status"] == "generated" and svg) else None,
            ))
    return out

BICYCLE = load_bicycle()
BICYCLE_PROMPT = "Make an SVG of a bicyle."  # typo kept, as on the live page

# ---------- Spark comparison, 5-6 Dec 2026 ----------
SPARK = dict(
    id="spark-20261205-compare",
    date_from="5 Dec 2026", date_to="6 Dec 2026",
    machine="NVIDIA DGX Spark (GB10)",
    models=[
        dict(key="qwen4", name="Qwen 4 35B-A3B", family="Qwen", gen="4", params="35B total, 3B active (MoE)",
             engine="Ollama 0.40.21", quant="Q4_K_M", released="3 Dec 2026"),
        dict(key="inkling", name="Inkling 2 Mini 26B-A5B", family="Inkling", gen="2", params="26B total, 5B active (MoE)",
             engine="Ollama 0.40.21", quant="Q4 (official Ollama build)", released="20 Nov 2026"),
        dict(key="qwen38", name="Qwen 3.8 27B", family="Qwen", gen="3.8", params="27B dense",
             engine="Ollama 0.40.21", quant="Q4", released="earlier"),
        dict(key="gemma4", name="Gemma 4 31B", family="Gemma", gen="4", params="31B dense",
             engine="Ollama 0.40.21", quant="Q4 (Q8 for the video test)", released="earlier"),
    ],
    speed={  # tok/s short, tok/s 32k, first token 8k/32k s, Wh short/32k
        "qwen4": (60.6, 55.2, "4.0 / 13.7", "0.069 / 0.287"),
        "inkling": (33.5, 35.8, "6.1 / 29.0", "0.140 / 0.689"),
        "qwen38": (24.5, 27.6, "6.9 / 29.9", "0.188 / 0.913"),
        "gemma4": (22.9, 21.4, "9.1 / 39.0", "0.231 / 1.171"),
    },
    quality={  # headline mean 0-1, think off / on, 42 items
        "qwen4": (0.48, 0.76), "inkling": (0.68, 0.80), "qwen38": (0.54, 0.74), "gemma4": (0.69, 0.85),
    },
    video=[  # model, condition, off, on
        ("Qwen 4 35B-A3B", "native video, vLLM (FP8)", "28/36", "31/36"),
        ("Qwen 4 35B-A3B", "32 frames, vLLM (FP8)", "27/36", "30/36"),
        ("Qwen 4 35B-A3B", "32 frames, Ollama (Q4)", "24/36", "29/36"),
        ("Gemma 4 31B", "32 frames, Ollama (Q8)", "28/36", "30/36"),
    ],
    agent={  # passing all checks /36, mean check pass, median min, cut off / non-zero
        "qwen38": ("33/36", "0.93", "3.6", "0 / 0"),
        "inkling": ("31/36", "0.90", "3.2", "2 / 2"),
        "qwen4": ("30/36", "0.90", "1.8", "0 / 0"),
        "gemma4": ("24/36", "0.85", "3.7", "1 / 1"),
    },
)
MODEL = {m["key"]: m for m in SPARK["models"]}
TAGFILE = {"qwen4": "qwen4_35b-a3b-q4_K_M", "inkling": "inkling-2-mini_26b-a5b",
           "qwen38": "qwen3.8_27b", "gemma4": "gemma4_31b"}
TAGSCORE = {"qwen4": "qwen4:35b-a3b-q4_K_M", "inkling": "inkling-2-mini:26b-a5b",
            "qwen38": "qwen3.8:27b", "gemma4": "gemma4:31b"}

def spark_output(key, think, item):
    p = f"{RUN}/outputs/{TAGFILE[key]}__{think}__{item}.json"
    t = json.load(open(p))["turns"][0]
    return dict(prompt=t["user"], answer=t["answer"].strip(), wall_s=t["wall_s"],
                tok_s=t.get("gen_tok_per_s"), thinking_chars=t.get("thinking_chars", 0))

def spark_score(key, think, item):
    for l in open(f"{RUN}/scores.jsonl"):
        r = json.loads(l)
        if r["model"] == TAGSCORE[key] and r["think"] == think and r["item"] == item:
            return r
    return None

def trim(s, n=420):
    s = re.sub(r"[*#>]+", "", s)
    s = " ".join(s.split())
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + " …"

# One quoted test, all four models: the Rilke title translation.
RILKE_PROMPT = spark_output("gemma4", "on", "rilke-en")["prompt"]
RILKE = {}
for k in MODEL:
    for th in ("off", "on"):
        o = spark_output(k, th, "rilke-en")
        sc = spark_score(k, th, "rilke-en")
        o["headline"] = sc["headline"]
        o["label"] = sc["label"]
        RILKE[(k, th)] = o

# Letter reversal, 12 letters, think off and on.
REV_PROMPT = spark_output("qwen4", "off", "reverse-r12")["prompt"]
REV_TARGET = "aykjfhkudzvf"
REV = {}
for k in MODEL:
    for th in ("off", "on"):
        o = spark_output(k, th, "reverse-r12")
        sc = spark_score(k, th, "reverse-r12")
        o["headline"] = sc["headline"]
        REV[(k, th)] = o

# ---------- other tests ----------
CZ = json.load(open(f"{SM}/czech-transcription.json"))
GV = json.load(open(f"{SM}/gemma-video.json"))
VIBE = json.load(open(f"{SM}/vibe-run.json"))

CZ_SERVICES = [
    ("ElevenLabs Scribe", "Scribe", "clear winner; accurate at the level of a professional transcriber, with one missed turn and relabelled speakers near the end"),
    ("Gemini 2.0 Pro Experimental", "Gemini", "second best; noticeable errors in names and place names, most of them recoverable"),
    ("Whisper (via Deepgram)", "Whisper", "better than Nova-2; errors in words, names and places; writes numerals where words fit"),
    ("Rev.ai", "Rev", "between Whisper and Nova-2; significant errors but speakers mostly right"),
    ("Deepgram Nova-2", "Nova", "could not tell speakers apart; transcript almost unusable without the original"),
]

# ---------- the matrix: every model that has at least one result ----------
# columns
TESTS = [
    dict(key="bike", name="Bicycle drawing", short="Bicycle", kind="Drawing", when="Jul–Oct 2026"),
    dict(key="cz", name="Czech speech transcription", short="Czech speech", kind="Speech", when="date not recorded"),
    dict(key="gv", name="Gemma video understanding", short="Gemma video", kind="Video", when="Jun 2026"),
    dict(key="vibe-jul", name="Vibe run, 71 prompts", short="Vibe run (Jul)", kind="Language", when="Jul 2026"),
    dict(key="vibe-dec", name="Vibe pack, 42 items", short="Vibe pack (Dec)", kind="Language", when="Dec 2026"),
    dict(key="vid-dec", name="Video questions, 36 MCQ", short="Video MCQ (Dec)", kind="Video", when="Dec 2026"),
    dict(key="agent", name="Agent tasks, 18 tasks", short="Agent tasks (Dec)", kind="Agents", when="Dec 2026"),
]

def bike_counts(prefix):
    cards = [c for c in BICYCLE if c["name"].startswith(prefix)]
    ok = sum(1 for c in cards if c["status"] == "generated")
    bad = len(cards) - ok
    return ok, bad

# model rows: (family, name, where-label, {test: cell})
# cell = ("n", text) filled | ("fail", text) ran, no usable output | ("na", text) cannot take this input | missing = not run
def build_matrix():
    rows = []
    def add(fam, name, **cells):
        rows.append(dict(family=fam, name=name, cells=cells))
    def bike(prefix):
        ok, bad = bike_counts(prefix)
        if ok and bad:
            return ("part", f"{ok} drawn, {bad} no SVG")
        if ok:
            return ("n", f"{ok} drawn" if ok > 1 else "1 drawn")
        return ("fail", f"{bad} no SVG")
    add("Claude", "Claude Fable 5.1", bike=bike("Claude Fable"))
    add("Claude", "Claude Opus 5.5", bike=bike("Claude Opus"))
    add("Claude", "Claude Sonnet 5.5", bike=bike("Claude Sonnet"))
    add("Claude", "Claude Haiku 5.5", bike=bike("Claude Haiku"))
    add("Gemini", "Gemini 2.0 Pro Experimental", cz=("n", "1 transcript"))
    add("Gemini", "Gemini 2.5 Flash", bike=("n", "2 drawn"), **{"vibe-jul": ("fail", "model withdrawn")})
    add("Gemini", "Gemini 2.5 Flash-Lite", bike=("part", "1 drawn, 1 no SVG"), **{"vibe-jul": ("fail", "model withdrawn")})
    add("Gemini", "Gemini 2.5 Pro", bike=("n", "2 drawn"))
    add("Gemini", "Gemini 3 Flash Preview", **{"vibe-jul": ("n", "71 outputs")})
    add("Gemini", "Gemini 3.1 Flash-Lite", bike=("n", "2 drawn"))
    add("Gemini", "Gemini 3.1 Pro preview", bike=("part", "1 drawn, 1 no SVG"))
    add("Gemini", "Gemini 3.5 Flash", bike=("part", "1 drawn, 1 no SVG"))
    add("Gemini", "Gemini 3.8 Flash", bike=bike("Gemini 3.8"))
    add("GPT", "GPT-6 Astra", bike=bike("GPT-6"))
    add("GLM", "GLM 5.3", bike=("n", "1 drawn"))
    add("GLM", "GLM 5.3 Flash", bike=("n", "1 drawn"))
    add("Muse", "Muse Spark 1.3", bike=("n", "1 drawn"))
    add("Muse", "Muse Wonder", bike=("n", "1 drawn"))
    add("Muse", "Muse Wonder Full", bike=("n", "1 drawn"))
    add("Qwen", "Qwen 3.8 27B", **{"vibe-dec": ("part", "83 of 84"), "agent": ("n", "36 runs")})
    add("Qwen", "Qwen 4 35B-A3B", **{"vibe-dec": ("n", "84 outputs"), "vid-dec": ("n", "6 runs"), "agent": ("n", "36 runs"), "cz": ("na", "no audio input")})
    add("Inkling", "Inkling 2 Mini 26B-A5B", **{"vibe-dec": ("n", "84 outputs"), "agent": ("n", "36 runs")})
    add("Gemma", "Gemma 4 12B", gv=("n", "2 clips"))
    add("Gemma", "Gemma 4 31B", **{"vibe-dec": ("n", "84 outputs"), "vid-dec": ("n", "2 runs"), "agent": ("n", "36 runs")})
    add("Speech services", "ElevenLabs Scribe", cz=("n", "1 transcript"))
    add("Speech services", "Whisper (via Deepgram)", cz=("n", "1 transcript"))
    add("Speech services", "Deepgram Nova-2", cz=("n", "1 transcript"))
    add("Speech services", "Rev.ai", cz=("n", "1 transcript"))
    return rows

MATRIX = build_matrix()
N_MODELS = len(MATRIX)

def count_cells():
    filled = sum(1 for r in MATRIX for t in TESTS if r["cells"].get(t["key"], (None,))[0] in ("n", "part"))
    failed = sum(1 for r in MATRIX for t in TESTS if r["cells"].get(t["key"], (None,))[0] == "fail")
    na = sum(1 for r in MATRIX for t in TESTS if r["cells"].get(t["key"], (None,))[0] == "na")
    total = N_MODELS * len(TESTS)
    return dict(filled=filled, failed=failed, na=na, notrun=total - filled - failed - na, total=total)

CELLS = count_cells()

# output counts (one output = one model, one test item, one setup)
OUTPUTS = dict(
    bike=len(BICYCLE), cz=5, gv=2, vibe_jul=71, vibe_dec=335, agent=144,
)
OUTPUTS["total"] = sum(OUTPUTS.values())


# ---------- Spark design benchmark (blind, two judges), 6 Dec 2026 ----------
AL = os.environ.get("VIBECHECK_DESIGN_RUN") or os.path.expanduser("~/gitrepos/02_writing-creation/ai-creations/tools/benchmark-results/runs/agentlab-20261206-design")
TAG2KEY = {v: k for k, v in TAGSCORE.items()}
DESIGN_TASKS = [("frontend-landing", "Driftglass landing page"), ("frontend-dashboard", "Studio usage dashboard"),
                ("frontend-settings", "Hush notification settings"), ("frontend-reading", "Phone-first field note"),
                ("generation-animation", "Siltline animation"), ("generation-slides", "Volunteer slide deck"),
                ("generation-mountain-flight", "Mountain flight")]

def load_design():
    d = json.load(open(f"{AL}/run.json")); bk = json.load(open(f"{AL}/blind-key.json"))
    sub = {s["id"]: s for s in d["subjects"]}
    rows = {}
    for r in d["rounds"]:
        for s in r["scores"]:
            if s["criterion"] == "overall" and s["score"] is not None:
                rows.setdefault(s["subject"], {}).setdefault(s["judge"], []).append(s["score"])
    per = {}; best = {}
    for sid, js in rows.items():
        task = sid.split("/")[0]; letter = sub[sid]["name"].split()[-1][0]
        key = TAG2KEY[bk[task][letter]]
        ps = sum(sum(v) / len(v) for v in js.values()) / len(js)
        per.setdefault(key, {}).setdefault(task, []).append(ps)
        if (key, task) not in best or ps > best[(key, task)][0]:
            best[(key, task)] = (ps, sid.split("/")[1])
    means = {k: {t: sum(v) / len(v) for t, v in tt.items()} for k, tt in per.items()}
    overall = {k: sum(v.values()) / len(v) for k, v in means.items()}
    return dict(means=means, overall=overall, best=best, scored=len(rows), total=len(d["subjects"]))

DESIGN = load_design()
