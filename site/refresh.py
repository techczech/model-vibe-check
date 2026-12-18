"""Rebuild the publication snapshot from the named archival runs."""
import argparse
from collections import defaultdict
import gzip
import json
from pathlib import Path
import re
import shutil
import subprocess
from xml.etree import ElementTree

from approved import DESIGN, REPO, SITE, SNAPSHOT

ROOT = Path.home() / "gitrepos"
DEFAULT_RUNS = ROOT / "02_writing-creation/ai-creations/tools/benchmark-results/runs"
DEFAULT_BENCHMARKS = ROOT / "07_webapps-websites/02_lovable/semanticmachines/src/data/benchmarks"
DATA = SITE / "data"
MEDIA = DATA / "media"
LANGUAGE = "spark-20261205-compare"
PRO_BATCH = "cloud-20261208-openrouter-pro"
EMBER_RAISED_CAP = "cloud-20261208-muse-ember-raised-cap"
GEMINI_BATCH = "cloud-20261210-gemini"
CLOUD_BATCHES = ("cloud-20261208-retiring-openai", PRO_BATCH,
                 "cloud-20261208-muse-ember", "cloud-20261208-january-openai", EMBER_RAISED_CAP, GEMINI_BATCH)
IMAGE_RUN = "images-20261210-gemini"
SPEECH_RUN = "tts-20261210-gemini"
IMAGE_TASKS = {
    "bicycle": ("Bicycle picture", "Asked only for a bicycle, all six models drew a dark green city bike with a wicker basket on a cobbled street in their first attempts."),
    "czech-sign": ("Czech tram stop sign", "Every model spelled the Czech accents correctly. Gemini 3.1 Flash-Lite Image printed “Žižkov” twice in its first attempt."),
    "vertical-sign": ("Vertical neon sign", "All six models wrote OXFORD from top to bottom, one letter per row."),
    "count": ("Seven apples and three pears", "Gemini 2.5 Flash Image put five apples on the table in its first attempt. Count the fruit in the other pictures yourself."),
    "clock": ("Clock showing 7:20", "Gemini 2.5 Flash Image showed about 10:10 in both attempts, the time used in most clock advertising. The newer models put the hands at or near 7:20."),
    "wine": ("Wine glass filled to the brim", "Gemini 2.5 Flash Image filled the glass about halfway in both attempts. Most newer models filled it to the rim, with drops running down."),
    "diagram": ("Labelled bicycle diagram", "Gemini 2.5 Flash Image stacked its labels beside the front wheel, with lines that miss the parts named. The newer models put most labels on the right parts."),
    "left-hand": ("Left-handed writer", "In nearly every picture the woman holds the pen in her right hand."),
}
DESIGN_RUN = "agentlab-20261206-design"
SPARK = "NVIDIA DGX Spark (GB10)"
OLLAMA = "Ollama 0.40.21"
HAIKU = "Claude Haiku 5.5"
JUDGES = {"sonnet": "Claude Sonnet 5.5 (high)", "gpt": "GPT Sol 6.2 (medium)"}
SPARK_MODELS = {
    "qwen4:35b-a3b-q4_K_M": ("Qwen 4 35B-A3B", "Qwen", "Q4_K_M"),
    "qwen3.8:27b": ("Qwen 3.8 27B", "Qwen", "Q4"),
    "inkling-2-mini:26b-a5b": ("Inkling 2 Mini 26B-A5B", "Inkling", "Q4"),
    "gemma4:31b": ("Gemma 4 31B", "Gemma", "Q4"),
}
CREATIVE = {
    "wodehouse": ("wodehouse", "Wodehouse rewrite and expansion", "The models all rewrote the scene and expanded it on request. Qwen 4 leaned hardest into comic asides and exaggerated comparisons, while Gemma kept closer to the events of the original.", "Rewrite a short scene in the style of P. G. Wodehouse, then expand the rewrite in the same conversation."),
    "spring": ("czech-spring-poem", "Czech spring poem in three turns", "Gemma 4’s thinking-on draft scored highest for style and Czech grammar among the Spark runs according to Claude Haiku 5.5. Qwen 4 with thinking on reached the token cap before producing its first poem.", "Write a rhyming Czech spring poem, then revise it twice in the same conversation."),
    "nanynka": ("czech-folk-song", "Czech folk song in five poets’ styles", "Qwen 3.8 with thinking on scored highest on style among the Spark runs according to Claude Haiku 5.5. Qwen 4 with thinking on reached the token cap before presenting an answer.", "Rewrite the Czech folk song Šla Nanynka do zelí in the styles of five Czech poets."),
    "poetry-translate": ("czech-poem-translation", "Czech poem translation (Večerní píseň)", "The Spark translations varied in fluency and faithfulness to the Czech. Claude Haiku 5.5 found metre and rhyme weak across the eight Spark settings.", "Translate a Czech poem into English while preserving its poetic qualities."),
}
DESIGN_TASKS = {
    "frontend-landing": ("Driftglass landing page", "The pages use different ways to show how the fictional sketching kit works in the rain. The blind judges gave the highest marks to pages with a clear product illustration and offer."),
    "frontend-dashboard": ("Studio usage dashboard", "The strongest attempts make room comparisons visible at a glance. Others require the reader to search several panels for the same information."),
    "frontend-settings": ("Hush notification settings", "The attempts vary in whether a phone user can see the schedule, defaults and save action together."),
    "frontend-reading": ("Phone-first field note", "The pages give the same field note different treatments, from a quiet reading layout to designs that give the illustration much more space."),
    "generation-animation": ("Siltline explainer animation", "The exported explainers differ in how they connect the moving diagrams to the explanation of the tool."),
    "generation-slides": ("Mossclip and Slatefold slides", "The decks differ in how clearly they show the order of actions a new volunteer needs to take."),
    "generation-mountain-flight": ("Mountain and cloud flight", "The attempts range from layered landscape scenes to fuller 3D flights. Some captured runs required a local replay of the same HTML."),
    "frontend-robot-park": ("Robot Wonderland landing page", "All seven exported pages use a dark science-fiction palette. The differences are in the illustrations, the opening movement and how quickly the visitor can find the attractions or book a ticket."),
    "knowledge-base-extract": ("Ember Quay knowledge base", "All eight exports kept the 18 original documents byte for byte. Six produced an offline browser and the other two supplied notes."),
}

def read(path):
    return json.loads(path.read_text())

def lines(path):
    if path.suffix == ".gz":
        with gzip.open(path, "rt") as f:
            return [json.loads(line) for line in f]
    return [json.loads(line) for line in path.read_text().splitlines() if line]

def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")

def copy(src, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dest)

def snapshot_sources(runs, benchmarks, repo):
    # Only the four benchmark inputs read by the shared round-3 renderer.
    for filename in ("bicycle.json", "czech-transcription.json", "gemma-video.json", "vibe-run.json"):
        copy(benchmarks / filename, SNAPSHOT / "benchmarks" / filename)
    for run, filename in (
        (LANGUAGE, "manifest.json"), (LANGUAGE, "scores.jsonl"), (LANGUAGE, "revival-rubric-2026-12.jsonl"),
        ("openai-czech-poetry-12-jul-26", "run.json"), (DESIGN_RUN, "run.json"), (DESIGN_RUN, "blind-key.json"),
    ):
        copy(runs / run / filename, SNAPSHOT / "runs" / run / filename)
    for kind in ("outputs", "judgements"):
        for src in sorted((runs / LANGUAGE / kind).glob("*.json")):
            row = read(src)
            for turn in row.get("turns", []):
                turn.pop("thinking", None)
            write(SNAPSHOT / "runs" / LANGUAGE / kind / src.name, row)
    for filename in ("prompts.json", "runs/6e4v2kbxmq3.json"):
        copy(repo / "data" / filename, SNAPSHOT / "prompts" / filename)

def task(key, title, pattern, what, level, prompts=(), **extra):
    return dict(key=key, title=title, pattern=pattern, what=what, level=level, prompts=list(prompts), **extra)

def prompt(label, text, lang="en"):
    return dict(label=label, text=text, lang=lang)

def spark(test, ident, model, thinking, date, source, engine=OLLAMA, **extra):
    name, family, quant = SPARK_MODELS[model]
    return dict(task=test, id=ident, model=name, family=family, machine=SPARK, engine=engine, quant=quant,
                thinking=thinking, date=date[:10], source=source, **extra)

def cloud(test, ident, model, family, engine, thinking, date, source, **extra):
    return dict(task=test, id=ident, model=model, family=family, machine="Provider cloud", engine=engine,
                quant="Undisclosed", thinking=thinking, date=date[:10], source=source, **extra)

def judge(name, criteria):
    return dict(name=name, criteria=criteria)

def raw_reply(response):
    return response.get("message", {}).get("content", "")

def answers(texts, lang="en"):
    return [dict(label=f"Answer {i}" if len(texts) > 1 else "", text=text, lang=lang) for i, text in enumerate(texts, 1)]

def creative(runs, X):
    folder = runs / "wodehouse-czech-poetry-spark-2026-12"
    inputs = read(folder / "inputs.json")
    tasks, results = [], []
    for code, (key, title, pattern, what) in CREATIVE.items():
        lang = "en" if code == "wodehouse" else "cs"
        prompts = [prompt(f"Turn {i}", t["content"], lang if code == "nanynka" else "en")
                   for i, t in enumerate(inputs[code]["steps"], 1)]
        tasks.append(task(key, title, pattern, what, "human", prompts,
                          method="Each follow-up included the earlier answers. Claude Haiku 5.5 scored the Spark answers on a 0–4 scale. Czech metre and rhyme judgements are provisional."))
        for row in lines(folder / "scores.jsonl"):
            if row["task"] != code:
                continue
            raw = read(folder / row["raw"])
            turns = raw["turns"]
            for i, turn in enumerate(turns, 1):
                assert turn["request"]["messages"][-1]["content"] == prompts[i - 1]["text"], (code, i)
            date = next(t["response"]["created_at"] for t in turns if t.get("response", {}).get("created_at"))
            text = [raw_reply(t.get("response") or {}) for t in turns]
            status = ""
            if "length" in row["done_reasons"]:
                status = "Reached the 16,384-token cap while thinking. No answer text was returned." if not any(text) else "Reached the 16,384-token cap."
            criteria = {k: [v["score"], v["reason"]] for k, v in (row["judge"] or {}).items()}
            results.append(spark(key, row["id"], row["model"], row["thinking"], date, f"{folder.name}/{row['raw']}",
                                 answers=answers(text, lang if code in ("spring", "nanynka") else "en"), status=status,
                                 judges=[judge(" / ".join(row["judge_models"]), criteria)] if criteria else []))
        gem = {
            "wodehouse": [X.WODEHOUSE["rewrite"], X.WODEHOUSE["expand"]],
            "spring": X.SPRING_GEM, "nanynka": [X.NANYNKA_GEM], "poetry-translate": [X.VECERNI_GEM],
        }[code]
        results.append(cloud(key, f"{key}-gemini-july", X.GEM, "Gemini", "Google Gemini API", "Unrecorded",
                             "2026-07-16", "model-vibe-check/data/runs/6e4v2kbxmq3.json", answers=answers(gem, lang if code in ("spring", "nanynka") else "en")))
        if code in ("nanynka", "spring"):
            for model, name in X.OAI:
                label = X.LABEL_OF[model] if code == "nanynka" else next(k for k, v in X.CP["blind_label_maps"]["spring"].items() if v == model)
                critique = X.CRIT[code]
                rank = critique["rank"].index(label) + 1
                note = critique["sections"][label]["verdict"]
                text = [X.spring(model, i) for i in (1, 2, 3)] if code == "spring" else [X.nanynka(model)]
                juror = "GPT-5.6 Terra (includes its own output)" if model == "gpt-5.6-terra" else "GPT-5.6 Terra"
                results.append(cloud(key, f"{key}-{model}-july", name, "GPT", "OpenAI", "Unrecorded", "2026-07-12",
                                     "openai-czech-poetry-12-jul-26/run.json", answers=answers(text, "cs"),
                                     judges=[judge(juror, {"Rank among six": [f"{rank}/6", note]})]))
    return tasks, results

def sahara(runs, X):
    folder = runs / "long-text-sahara-spark-2026-12"
    results = []
    exact_prompt = X.PROMPTS["academic-paper-7000"]["steps"][0]["content"]
    for row in lines(folder / "scores.jsonl"):
        raw = read(folder / row["raw"])
        assert raw["request"]["messages"][-1]["content"] == exact_prompt
        text = raw_reply(raw["response"])
        stop = "Gemma stopped partway through and asked to continue." if row["model"].startswith("gemma") else ""
        criteria = {k: [v["score"], v["reason"]] for k, v in (row["judge"] or {}).items()}
        results.append(spark("sahara", row["id"], row["model"], row["thinking"], raw["response"]["created_at"],
                             f"{folder.name}/scores.jsonl#{row['id']}", answers=answers([text]), status=stop,
                             facts=[("Word count", f"{row['words']:,}"), ("Generation", f"{row['tokens_per_second']:.2f} tokens/s")],
                             judges=[judge(HAIKU, criteria)] if criteria else []))
    for row in read(folder / "july-word-counts.json"):
        results.append(cloud("sahara", f"sahara-july-{row['source_id']}", row["name"], "Gemini", "Google Gemini API", "Unrecorded",
                             "2026-07-16", f"{folder.name}/july-word-counts.json",
                             facts=[("Word count", f"{row['words']:,}")], status="Word-count comparison from July. No coherence score."))
    task_record = task("sahara", "A 7,000-word paper about ice cream in the Sahara",
                       "Thinking on helped some models sustain the parody for much longer. Gemma 4’s short thinking-off answer stopped partway through and asked whether to continue.",
                       "Write an academic parody on storing a strategic ice cream stockpile in the Sahara.", "mixed",
                       [prompt("Exact prompt", exact_prompt)],
                       method="Words are counted by whitespace, including headings and references. The benchmark threshold is 5,000 words. Claude Haiku 5.5 scored coherence, academic style, references and verisimilitude out of 4. The papers and their citations are model-generated parody.")
    return [task_record], results

def check_svg(text, name):
    # Preserve the submitted drawing. Render it only as a passive SVG image.
    if re.search(r"<!DOCTYPE|<!ENTITY", text, re.I):
        raise ValueError(f"Document declaration in {name}")
    root = ElementTree.fromstring(text)
    ns = "{http://www.w3.org/2000/svg}"
    if root.tag != ns + "svg":
        raise ValueError(f"Invalid SVG root in {name}")
    for node in root.iter():
        tag = node.tag.removeprefix(ns).lower()
        if not node.tag.startswith(ns) or tag in {"script", "foreignobject", "iframe", "a", "audio", "video"}:
            raise ValueError(f"Active SVG element in {name}")
        for key, value in node.attrib.items():
            key = key.rsplit("}", 1)[-1].lower()
            if key.startswith("on") or (key in {"src", "href"} and not value.startswith("#")):
                raise ValueError(f"Active SVG attribute in {name}")
    if re.search(r"url\(\s*['\"]?(?!#|['\"])", text, re.I) or "@import" in text:
        raise ValueError(f"External SVG resource in {name}")

def safe_svg(src, dest):
    check_svg(src.read_text(), src.name)
    copy(src, dest)

def asset(src, path, svg=False):
    if svg:
        safe_svg(src, MEDIA / path)
    else:
        copy(src, MEDIA / path)
    return f"assets/{path}"

def bicycles(runs, D, design_dir):
    folder = runs / "bicycle-spark-2026-12"
    data = read(folder / "bicycle-models.json")
    results = []
    for row in D.BICYCLE:
        file = row["img"]
        image = asset(design_dir / "assets" / file, f"bicycle/archive-{Path(file).name}", True) if file else None
        results.append(cloud("bicycle", row["id"], row["name"], row["family"], row["route"], row["effort"], row["date"],
                             "semanticmachines/src/data/benchmarks/bicycle.json", image=image, status=row["failure"] or ""))
    for row in data["cards"]:
        raw = read(folder / row["raw"])
        response = raw.get("response") or {}
        date = response.get("created_at") or "2026-12-06"
        model = raw["request"]["model"]
        file = row["svg"]
        image = asset(folder / file, f"bicycle/{Path(file).name}", True) if file else None
        results.append(spark("bicycle", row["id"], model, raw["request"]["think"], date, f"{folder.name}/{row['raw']}",
                             image=image, status=row["failure"] or "",
                             facts=[("Repeat", row["repeat"]), ("Output tokens", row["tokens"])]))
    rerun = runs / "bicycle-gemini-rerun-2026-12"
    now = read(rerun / "bicycle-gemini-rerun-record.json")
    assert now["prompt"] == data["prompt"]
    for model in now["models"]:
        names = {
            "gemini-2.5-flash-lite": "Gemini 2.5 Flash-Lite",
            "gemini-3.1-pro-preview": "Gemini 3.1 Pro preview",
            "gemini-3.6-flash": "Gemini 3.6 Flash",
        }
        for row in model["attempts"]:
            requested = model["model"]
            returned = row["returnedModel"] or requested
            path = row.get("svg") or row.get("providerRerouteSvg")
            if not path:
                candidate = row["rawResponse"].replace("--response.json", "--provider-reroute.svg")
                path = candidate if (rerun / candidate).is_file() else None
            image = asset(rerun / path, f"bicycle/{path}", True) if path else None
            status = {
                "unexpected_model": f"Requested {requested}. Google returned {returned}.",
                "model_unavailable": "Google reported that the requested model was unavailable.",
                "request_error": f"Google returned HTTP {row['httpStatus']}. No drawing was recorded.",
            }.get(row["outcome"], "")
            results.append(cloud("bicycle", f"{requested}-dec-{row['attempt']}", names.get(returned, returned), "Gemini", "Google Gemini API", "High",
                                 row["startedAt"], f"{rerun.name}/{row['rawResponse']}", image=image, status=status,
                                 facts=[("Sample", row["sample"]), ("Attempt", row["attempt"])]))
    return [task("bicycle", "Bicycle drawing", "The same short prompt produced everything from simple outlines to detailed bikes. The December Gemini rerun returned a different model for the Gemini 3.5 Flash request, so those drawings are listed under the returned model.",
                 "Draw a bicycle as SVG from a single sentence.", "human", [prompt("Exact prompt, original spelling", data["prompt"])],
                 method="An automated check verifies that a drawing is a complete SVG. The appearance of each bicycle is for the reader to judge.")], results

def cloud_bench(runs):
    """Import answer exhibits and comparable scores from the authorised cloud batches."""
    creative_tasks = {code: entry[0] for code, entry in CREATIVE.items()}
    engines = {"openai": "OpenAI API", "openrouter": "OpenRouter", "gemini": "Google Gemini API"}
    results = []
    for batch in CLOUD_BATCHES:
        folder = runs / batch
        if not (folder / "scores.jsonl").is_file():
            continue
        manifest = read(folder / "manifest.json")
        models = {model["tag"]: model for model in manifest["models"]}
        scores = {(row["model"], row["item"]): row for row in lines(folder / "scores.jsonl")}
        for src in sorted((folder / "outputs").glob("*.json")):
            out = read(src)
            if not out.get("exact_model") or not out.get("turns"):
                continue
            if batch == CLOUD_BATCHES[0] and out["model"] in {"o3-pro", "gpt-5-pro"}:
                continue  # First-party access probes predate the approved OpenRouter-only Pro comparison.
            key = out["model"], out["item"]
            score = scores.get(key)
            if score is None:
                continue  # A running batch writes individual outputs before refreshing scores.
            task_id = creative_tasks.get(score["test"], score["test"])
            model = models[out["model"]]
            ident = "cloud-" + batch.removeprefix("cloud-") + "-" + src.stem.replace("__", "-")
            judgement_path = folder / "judgements" / src.name
            grade = read(judgement_path) if judgement_path.is_file() else {}
            criteria = {name: [f"{value['score']}/4", value["reason"]]
                        for name, value in (grade.get("judge") or {}).items()}
            if grade.get("result") and not grade.get("error") and score["headline"] is not None:
                criteria = {"Rubric score": [f"{score['headline']:.2f} / 1", grade["result"].get("note", "")]}
            elif task_id == "revival" and score["headline"] is not None:
                m = score["metrics"]
                criteria = {"Checklist recall": [f"{m['on_checklist']} of {m['on_checklist'] + m['missing_key']}",
                            "December Spark checklist and Wikipedia lookup method."]}
            source = f"{batch}/outputs/{src.name}"
            exhibit = [dict(label=f"{out['item']} · turn {i}" if len(out["turns"]) > 1 else out["item"],
                            text=turn["answer"], lang=score["lang"]) for i, turn in enumerate(out["turns"], 1)]
            facts = [("Pack item", out["item"])]
            variant = manifest.get("variant_label") if batch == EMBER_RAISED_CAP else None
            if variant:
                for label, key in (("Output tokens", "eval_count"), ("Reasoning tokens", "reasoning_tokens")):
                    counts = [turn.get(key) for turn in out["turns"]]
                    if all(count is not None for count in counts):
                        facts.append((label, f"{sum(counts):,}"))
            if batch == PRO_BATCH:
                follow_up = manifest.get("vertical_ladder")
                if follow_up:
                    stages = follow_up["models"].get(out["model"], {}).get("attempts", [])
                    if any(stage.get("raw") == out["turns"][0].get("raw") for stage in stages if stage.get("raw")):
                        variant = "Vertical puzzles, hardest first"
                        facts.append(("Rule", "Step down after a miss. Stop at an exact result."))
                    else:
                        facts.append(("Run", "Initial Pro smoke test"))
                else:
                    facts.append(("Planned coverage", "Four vertical-text puzzles and two bicycle attempts"))
                    coverage = manifest.get("coverage", {}).get(out["model"], {})
                    if coverage:
                        count = coverage["pack_returned"] + coverage["bicycles_returned"]
                        facts.append(("Returned responses", f"{count} of 6"))
                    if manifest.get("status") == "blocked by OpenRouter credit":
                        facts.append(("Run status", "Remaining requests blocked by OpenRouter credit"))
            if score["scoring"] == "auto" and score["label"]:
                facts.append(("Format check" if task_id == "bicycle" else "Exact check", score["label"]))
            if out["cost_usd"] is not None:
                estimated = any(turn["cost_source"] != "api" for turn in out["turns"])
                facts.append(("Generation cost" + (" (estimated)" if estimated else ""), f"USD {out['cost_usd']:.6f}"))
            status = out["error"] or ("Reached the output-token cap." if out["truncated"] else "")
            image = None
            if task_id == "bicycle" and score["metrics"].get("valid_svg"):
                for match in re.finditer(r"<svg\b[\s\S]*?</svg\s*>", exhibit[0]["text"], re.I):
                    try:
                        check_svg(match[0], src.name)
                    except (ValueError, ElementTree.ParseError):
                        continue
                    path = Path("bicycle") / f"{ident}.svg"
                    drawing = re.sub(r"(?m)^[ \t]+(?=\r?$)", "", match[0])
                    (MEDIA / path).write_text(drawing + "\n", encoding="utf-8")
                    image = f"assets/{path}"
                    break
            results.append(cloud(task_id, ident, gemini_name(out["exact_model"]) if out["provider"] == "gemini" else out["exact_model"], "Gemini" if out["provider"] == "gemini" else model["family"], engines[out["provider"]],
                                 out["reasoning_effort"], out["date"], source, image=image, status=status,
                                 facts=facts, answers=exhibit, judges=[judge(HAIKU, criteria)] if criteria else [],
                                 **({"variant": variant} if variant else {})))
    return [], results


GEMINI_NAMES = {"gemini-3-flash-preview": "Gemini 3 Flash Preview", "gemini-3.1-pro-preview": "Gemini 3.1 Pro preview",
                "gemini-nano-banana-2.1": "Nano Banana 2.1", "gemini-nano-banana-3": "Nano Banana 3"}

def gemini_name(model_id):
    """Readable name matching the earlier Gemini records, e.g. gemini-3.1-flash-lite -> Gemini 3.1 Flash-Lite."""
    if model_id in GEMINI_NAMES:
        return GEMINI_NAMES[model_id]
    words = model_id.removeprefix("gemini-").replace("flash-lite", "flash_lite").split("-")
    nice = {"tts": "TTS", "flash_lite": "Flash-Lite", "preview": "preview"}
    return "Gemini " + " ".join(nice.get(w, w.capitalize()) for w in words)

def web_image(src, path):
    """Copy a generated picture as a JPEG no wider or taller than 1200 pixels."""
    dest = MEDIA / path
    dest.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["sips", "-Z", "1200", "-s", "format", "jpeg", "-s", "formatOptions", "80",
                    str(src), "--out", str(dest)], check=True, capture_output=True)
    return f"assets/{path}"

def gemini_images(runs):
    folder = runs / IMAGE_RUN
    if not (folder / "manifest.json").is_file():
        return [], []
    manifest = read(folder / "manifest.json")
    tasks, results = [], []
    for key, (title, pattern) in IMAGE_TASKS.items():
        tasks.append(task(f"image-{key}", title, pattern, "Generate one picture from a single sentence.", "human",
                          [prompt("Exact prompt", manifest["prompts"][key])],
                          method="Each model received the same sentence twice through the Gemini API at its default settings. The pictures are shown as returned, resized for the web. Judging them is left to the reader."))
    for src in sorted((folder / "records").glob("*.json")):
        rec = read(src)
        if rec["error"] or not rec["images"]:
            continue
        image = web_image(folder / "images" / rec["images"][0], f"gemini-images/{src.stem}.jpg")
        facts = [("Attempt", rec["repeat"]), ("Cost (published price)", f"USD {rec['cost_usd']:.4f}")]
        answers_ = [dict(label="Text returned with the picture", text=rec["text"], lang="en")] if rec["text"].strip() else []
        results.append(cloud(f"image-{rec['prompt_id']}", f"gemini-image-{src.stem.replace('__', '-')}",
                             gemini_name(rec["exact_model"] or rec["model"]), "Gemini", "Google Gemini API", "Provider default",
                             rec["date"], f"{IMAGE_RUN}/records/{src.name}", image=image, facts=facts, answers=answers_))
    return tasks, results

def gemini_speech(runs):
    folder = runs / SPEECH_RUN
    if not (folder / "manifest.json").is_file():
        return [], []
    manifest = read(folder / "manifest.json")
    texts = {}
    results = []
    for src in sorted((folder / "records").glob("*.json")):
        rec = read(src)
        texts.setdefault(rec["slug"], rec["text"])
        if not rec["audio"]:
            audio, status = None, rec["error"] or "No audio returned."
        else:
            dest = MEDIA / "gemini-speech" / rec["audio"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(folder / "audio" / rec["audio"], dest)
            audio, status = f"assets/gemini-speech/{rec['audio']}", ""
        facts = [("Twister", rec["text"]), ("Voice", rec["voice"]),
                 ("Transcript check", "Same words" if rec["exact_match"] else "Different words")]
        answers_ = ([dict(label=f"What {manifest['transcriber']} heard", text=rec["transcript"], lang="cs")]
                    if rec.get("transcript") else [])
        row = cloud("czech-twisters-speech", f"gemini-speech-{src.stem.replace('__', '-')}", gemini_name(rec["exact_model"] or rec["model"]),
                    "Gemini", "Google Gemini API", "Provider default", rec["date"], f"{SPEECH_RUN}/records/{src.name}",
                    audio=audio, status=status, facts=facts, answers=answers_)
        if rec.get("language_code"):
            row["variant"] = f"Language code {rec['language_code']} sent with the text"
        results.append(row)
    matches = {}
    for r in manifest["results"]:
        if not r.get("language_code"):
            matches.setdefault(r["model"], []).append(r["exact_match"])
    best = max(matches, key=lambda m: sum(matches[m]))
    tasks = [task("czech-twisters-speech", "Czech tongue twisters read aloud",
                  f"No voice model read all nine twisters so that the transcriber heard the same words. {gemini_name(best)} matched most often ({sum(matches[best])} of 9). "
                  "Lines without vowels, such as Strč prst skrz krk, were often heard as German.",
                  "Read a Czech tongue twister aloud. The model gets only the text, with no instruction and no language setting.", "human",
                  [prompt(f"Twister {i}", text, "cs") for i, text in enumerate(texts.values(), 1)],
                  method=f"Each clip was sent to {manifest['transcriber']} with a request to transcribe Czech speech. The check compares the words after removing punctuation and capitals, and counts “333” as the spoken number. The transcriber also makes mistakes, so listen to the clips before trusting the check. A second set sends the language code cs-CZ with the same text.")]
    return tasks, results

def vertical(runs):
    folder = runs / "vertical-bare-spark-2026-12"
    inputs = read(folder / "inputs.json")["items"]
    by_model = defaultdict(list)
    for row in lines(folder / "scores.jsonl"):
        by_model[row["model"], row["thinking"]].append(row)
    dates = {(r["model"], r["think"]): (r.get("response") or {}).get("created_at", "2026-12-06") for r in lines(folder / "raw.jsonl")}
    results = []
    for i, row in enumerate(read(folder / "results.json"), 1):
        model, thinking = row["model"], row["thinking"]
        n = row["n"]
        facts = [
            ("Words found, with hint", f"{row['instructed_mean']:.1%}"),
            ("Words found, bare", f"{row['bare_mean']:.1%}"),
            ("Fully solved, with hint", f"{row['instructed_exact']}/{n}"),
            ("Fully solved, bare", f"{row['bare_exact']}/{n}"),
            ("Column reading named (Haiku)", f"{row['discovered']}/{n}"),
        ]
        outputs = [dict(label=r["item"], text=r["answer"], lang="en", note=f"{r['bare']['matched']}/{r['bare']['expected']} expected words recovered") for r in by_model[model, thinking]]
        results.append(spark("vertical-bare", f"bare-{i}", model, thinking, dates.get((model, thinking), "2026-12-06"),
                             f"{folder.name}/results.json and paired-baseline.md; trace-analysis.html for the trace findings", facts=facts, answers=outputs))
    task_record = task("vertical-bare", "Vertical text with and without a hint",
                       "Removing the instruction reduced word recovery for every tested setup. Thinking on helped all four models on the bare grids, but no setup solved every grid.",
                       "Recover the words hidden in 12 grids. The hinted prompts tell the model to read down the columns. The bare prompts show just the grid.",
                       "judge", [prompt(f"Bare grid {i}", row["text"]) for i, row in enumerate(inputs, 1)],
                       method="Code checks whole words in order and counts fully solved grids. The earlier thinking-off runs used different output caps: 8,192 tokens with the hint and 16,384 without it. Both thinking-on conditions used 16,384. Claude Haiku judged explicit discovery in the final answer. Claude Sonnet 5.5 read 48 saved thinking-on traces and found that models often tried columns after rows gave gibberish or an indent suggested a word. Inkling solved one long grid in its thinking but ran out of room before answering. Follow-up tests changed the thinking budget and the quantisation or engine, and a third run is applying the same grids to older open-weight models.",
                       related=["thinking-room", "quantisation-engine", "vertical-history", "vertical", "vertical-ladder"])
    return [task_record], results

def variation(runs):
    folder = runs / "novel-sentence-variation-spark-2026-12"
    inputs = read(folder / "inputs.json")
    metrics = read(folder / "metrics.json")
    journals = defaultdict(list)
    for row in lines(folder / "raw.jsonl.gz"):
        journals[row["model"], row["think"], row["lang"]].append(row)
    assert sum(map(len, journals.values())) == metrics["attempted"]
    results = []
    for i, row in enumerate(metrics["conditions"], 1):
        if not row["attempts"]:
            continue
        model, thinking, lang = row["model"], row["thinking"], row["lang"]
        raw = sorted(journals[model, thinking, lang], key=lambda x: x["sample"])
        exact = next(x["text"] for x in inputs["items"] if x["lang"] == lang)
        assert len(raw) == row["attempts"] and all(r["request"]["messages"][-1]["content"] == exact for r in raw)
        scores = row["metrics"]
        facts = [
            ("Language", "English" if lang == "en" else "Czech"), ("Attempts", row["attempts"]),
            ("Selected sentences", scores["answers"]), ("Near-duplicate pairs", scores["near_duplicate_pairs"]),
            ("Embedding clusters (of 100)", scores["clusters"]),
        ]
        if scores.get("pairwise_cosine") is not None:
            facts.append(("Mean similarity (BGE-M3)", f"{scores['pairwise_cosine']:.3f}"))
        if scores.get("motifs"):
            facts.append(("Recurring motifs", ", ".join(f"{word} ({count})" for word, count in scores["motifs"])))
        outs = [dict(label=f"Reply {r['sample']}", text=raw_reply(r.get("response") or {}), lang=lang) for r in raw]
        score = row["judge"]
        ratings = [judge(HAIKU, {"Variation": [f"{score['variation']}/4", score["reason"]]})] if score else []
        results.append(spark("novel-variation", f"variation-{i}", model, thinking, raw[0]["started_at"],
                             f"{folder.name}/raw.jsonl.gz", facts=facts, answers=outs, judges=ratings,
                             answer_summary=f"Read {len(outs)} complete replies"))
    return [task("novel-variation", "How much do 100 supposedly novel sentences vary?",
                 "Every one of the 16 sets scored 1 or 2 out of 4 for variation. Gemma 4’s English set with thinking off collapsed to 17 embedding clusters with 31 near-duplicate pairs, and every thinking-on set had 99 or 100 clusters.",
                 "Repeat the same request in fresh conversations, in English and Czech, to see how much the sentences vary.",
                 "human", [prompt("English" if r["lang"] == "en" else "Czech", r["text"], r["lang"]) for r in inputs["items"]],
                 method="Claude Haiku 5.5 judged each set of 100 after shuffling its replies, and selected the proposed sentence from longer replies. It scored variation out of 4. Counts use those selected sentences. BGE-M3 measures similarity on the same sentences: near-duplicates are pairs with at least 0.85 character-sequence similarity, and a cluster is a group linked by cosine similarity of 0.82 or more. Thinking on raised the cluster count but did not raise Haiku’s variation score above 2. Czech grammar judgements are provisional.",
                 reports=[report(runs, "novel-sentence-variation-spark-2026-12", "results.html", "novel-sentence-variation.html",
                                 "Full report: all 1,600 replies and the BGE-M3 analysis")])], results

VERTICAL = "vertical-bare-spark-2026-12"
REPORTS = MEDIA / "reports"

def report(runs, folder, source, name, label):
    """Copy a self-contained report page into the site and return its link record."""
    REPORTS.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(runs / folder / source, REPORTS / name)
    return dict(label=label, href=f"assets/reports/{name}")

def pp_signed(value):
    return f"{value:+.1f}".replace("-", "\u2212") + " pp"

def thinking_room(runs):
    folder = runs / VERTICAL
    summary = read(folder / "reasoning-sweep/summary.json")
    started = {}
    for row in lines(folder / "reasoning-sweep/raw.jsonl.gz"):
        key = row["arm"], row["condition"]
        started[key] = min(started.get(key, "9"), row["started_at"])
    caps = {"4k": "4,096", "16k": "16,384", "64k": "65,536"}
    order = ["off-16k", "on-4k", "on-16k", "on-64k"]
    results = []
    for row in sorted(summary, key=lambda r: (list(SPARK_MODELS).index(r["model"]),
                                              order.index(r["think"]) if r["think"] in order else 9, r["think"])):
        name = SPARK_MODELS[row["model"]][0]
        setting = row["think"]
        if setting == "off-16k":
            thinking, label = "off, 16,384-token output cap", None
        elif setting.startswith("on-"):
            thinking, label = f"on, {caps[setting[3:]]}-token output cap", None
        else:
            level = setting.removeprefix("effort-")
            thinking, label = f"effort {level}, 16,384-token output cap", "Named effort levels"
        n = row["attempted"]
        facts = [
            ("Words found, with hint", f"{row['instructed']['mean']:.1%}"),
            ("Words found, bare", f"{row['bare']['mean']:.1%}"),
            ("Fully solved, with hint", f"{row['instructed']['exact']}/{row['paired']}"),
            ("Fully solved, bare", f"{row['bare']['exact']}/{row['paired']}"),
            ("Column reading named (Haiku)", f"{row['discovered']}/{row['judged']}"),
            (f"Replies cut off at the cap (of {n})", row["length"]),
            ("Empty answers", row["empty"]),
            ("Mean visible thinking tokens", f"{row['mean_thinking_tokens']:,.0f}"),
            ("Generation time", f"{row['raw_wall_hours']:.2f} hours"),
        ]
        extra = dict(variant=label) if label else {}
        results.append(spark("thinking-room", f"{slug_id(name)}-{setting}", row["model"], thinking,
                             started[row["model"], setting], f"{VERTICAL}/reasoning-sweep/summary.json",
                             facts=facts, context=73728, **extra))
    main_rows = [r for r in summary if r["think"].startswith(("on-", "off-"))]
    def bare(setting):
        rows = [r for r in main_rows if r["think"] == setting]
        assert len(rows) == 4 and all(r["paired"] == 12 for r in rows)
        return sum(r["bare"]["mean"] for r in rows) / 4, sum(r["bare"]["exact"] for r in rows), sum(r["length"] for r in rows)
    small, middle, large = bare("on-4k"), bare("on-16k"), bare("on-64k")
    assert [round(x[0] * 100, 1) for x in (small, middle, large)] == [48.4, 72.9, 77.9]
    assert [x[1] for x in (small, middle, large)] == [22, 30, 30] and [x[2] for x in (small, middle, large)] == [44, 14, 5]
    task_record = task("thinking-room", "How much thinking room helps on the vertical grids",
                       f"Across the four models, bare word recovery rose from {small[0]:.1%} with a 4,096-token cap to {middle[0]:.1%} at 16,384 and {large[0]:.1%} at 65,536. Most of the gain came before 16k, and Gemma 4 and Inkling scored the same at 16k and 64k.",
                       "Give each model the 12 vertical grids, with and without the instruction, while changing how many tokens it may spend on thinking and the answer together.",
                       "judge", [prompt(f"Bare grid {i}", row["text"]) for i, row in enumerate(read(folder / "inputs.json")["items"], 1)],
                       method=(f"Each model answered all 12 grids in both versions at each setting, 24 replies a row. Thinking and the final answer share the output cap. "
                               f"Runs used a 73,728-token context, temperature 0.6 and seed 20261101 on the Spark with Ollama {OLLAMA.split()[-1]}. "
                               f"Across the four models, fully solved bare grids went from {small[1]} to {middle[1]} to {large[1]} of 48, and replies cut off at the cap from {small[2]} to {middle[2]} to {large[2]} of 96 across both versions. "
                               "Named effort levels run at the 16,384 cap. Qwen 4’s medium and high rows matched its plain thinking-on 16k row exactly. "
                               "These reruns use a different context from the first comparison, so their figures differ slightly from the vertical text page. "
                               "Code checks whole words in order. Claude Haiku 5.5 judged explicit discovery in the final answers."),
                       related=["vertical-bare", "quantisation-engine", "vertical-history"],
                       reports=[report(runs, VERTICAL, "reasoning-sweep.html", "thinking-room-sweep.html",
                                       "Full report: every setting and outcome")])
    return [task_record], results

def slug_id(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")

def quantisation(runs):
    folder = runs / VERTICAL
    summary = read(folder / "quant-run/summary.json")
    started = {}
    for row in lines(folder / "quant-run/raw.jsonl.gz"):
        started[row["arm"]] = min(started.get(row["arm"], "9"), row["started_at"])
    by = {(r["a"], r["b"], r["task"], r["sampling"]): r for r in summary}
    labels = {"arithmetic-chain": "Arithmetic chain", "czech-copy": "Czech copying", "digit-reversal": "Digit reversal",
              "letter-count": "Letter counting", "long-copy": "Long copying", "multiply": "Multiplication",
              "retrieval": "Retrieval", "vertical-bare": "Vertical grids, bare", "vertical-instructed": "Vertical grids, with hint"}
    results = []
    for a, b, model, engine, quant, source in (
        ("gemma-q4", "gemma-q8", "gemma4:31b", f"{OLLAMA} (both)", "Q4 vs Q8_0", "Q4 first, Q8_0 second"),
        ("qwen-ollama-q4", "qwen-vllm-fp8", "qwen4:35b-a3b-q4_K_M", f"{OLLAMA} vs vLLM (image vllm/vllm-openai:qwen4)", "Q4_K_M vs FP8", "Ollama Q4_K_M first, vLLM FP8 second"),
    ):
        facts = [("Comparison", source)]
        for task_key, title in labels.items():
            parts = []
            for sampling in ("greedy", "sampled"):
                row = by[a, b, task_key, sampling]
                assert row["paired_fixtures"] == row["planned_fixtures"] == 24
                diff, low, high = (x * 100 for x in row["d_exact"])
                parts.append(f"{sampling} {row['a_exact']:.1%} to {row['b_exact']:.1%} ({pp_signed(diff)}, interval {low:+.1f} to {high:+.1f})".replace("-", "\u2212"))
            facts.append((f"{title}, exact", "; ".join(parts)))
        row = spark("quantisation-engine", f"{slug_id(SPARK_MODELS[model][0])}-{a}-vs-{b}", model, False,
                    min(started[a], started[b]), f"{VERTICAL}/quant-run/summary.json", engine=engine, facts=facts, context=24576)
        row["quant"] = quant
        results.append(row)
    multiply = [by["qwen-ollama-q4", "qwen-vllm-fp8", "multiply", s] for s in ("greedy", "sampled")]
    assert all(0.28 < r["d_exact"][0] < 0.30 and r["d_exact"][1] > 0 for r in multiply)
    task_record = task("quantisation-engine", "Does quantisation or the engine change the answers?",
                       "Gemma 4 at Q4 and Q8_0 differed by at most 5.6 percentage points in exact answers on any task. Qwen 4 got 29.2 points more exact multiplication answers on vLLM FP8 than on Ollama Q4_K_M, a comparison that changes engine, weight format and cache together.",
                       "Run the same small tasks on two builds of the same model and compare exact answers: Gemma 4 at Q4 and Q8_0 in Ollama, and Qwen 4 as Ollama Q4_K_M and as vLLM FP8.",
                       "judge", [],
                       method="Each task has 24 fixed fixtures. Greedy runs use temperature 0. Sampled runs average three seeds at temperature 1.0. The 95% interval resamples paired fixture differences 5,000 times. Thinking was off throughout. The screen asks for a gap of at least 10 percentage points in both greedy and sampled runs, with the same sign and both intervals excluding zero. Only Qwen 4 multiplication met it. Letter counting also favoured vLLM FP8, by 20.8 points greedy and 16.7 sampled, but its greedy interval started at zero. The Gemma comparison disabled drafting. The Qwen comparison changes weight format, runtime and cache settings together, so it does not isolate quantisation. The 60 GB Qwen Q8 download was left out. The tasks are the vertical grids, retrieval, copying, counting and arithmetic probes defined in the full report.",
                       related=["vertical-bare", "thinking-room"],
                       reports=[report(runs, VERTICAL, "quant-probe.html", "quantisation-engine-probe.html",
                                       "Full report: all 36 paired comparisons")])
    return [task_record], results

def vertical_history(runs, vertical_results):
    release = {"Gemma 4 31B": "2 Apr 2026", "Qwen 3.8 27B": "14 Aug 2026",
               "Inkling 2 Mini 26B-A5B": "20 Nov 2026", "Qwen 4 35B-A3B": "4 Dec 2026"}
    results = []
    for row in vertical_results:
        if row["thinking"] is True:
            results.append(dict(row, task="vertical-history", id=f"anchor-{slug_id(row['model'])}",
                                facts=[("Public release", release[row["model"]]), *row["facts"]],
                                answers=[], source=row["source"]))
    assert len(results) == 4
    return [task("vertical-history", "Vertical grids across model releases",
                 "The same 12 grids are being run on open-weight models released between July 2023 and February 2026. None of the 18 earlier checkpoints is scored yet, so only the four December models are shown.",
                 "Run the same 12 grids, with and without the instruction, on older open-weight checkpoints to see when models began naming the column reading unprompted.",
                 "judge", [],
                 method="The four December models ran with thinking on. The earlier checkpoints run one at a time on the Spark with each model’s default thinking setting, temperature 0.6, seed 20261101 and a 16,384-token output cap where the context allows. The provisional timeline lists every checkpoint as pending. A first observed discovery would apply only to this sample and these prompts.",
                 related=["vertical-bare", "thinking-room"], status="In progress",
                 progress="The Spark run is under way and none of the 18 earlier checkpoints is scored yet. The provisional timeline lists all 18 as pending.",
                 reports=[report(runs, VERTICAL, "history-timeline.html", "vertical-history-timeline.html",
                                 "Provisional timeline (in progress)")])], results

def self_contained_html(source):
    text = source.read_text()
    if re.search(r'<(?:script|img|iframe|source|video|audio|object|embed)\b[^>]+\b(?:src|data)\s*=\s*["\'](?!data:|#)|<link\b[^>]+rel\s*=\s*["\']?stylesheet|@import', text, re.I):
        return False
    for value in re.findall(r"""url\(\s*("[^"]*"|'[^']*'|[^)]+)""", text, re.I):
        if not value.strip().strip("\"'").startswith(("data:", "#")):
            return False
    return True

def designs(runs):
    folder = runs / DESIGN_RUN
    archive = read(folder / "runs.json")
    key = read(folder / "blind-key.json")
    first = {"gpt": read(folder / "gpt-judgement.json"), "sonnet": read(folder / "sonnet-judgement.json")}
    follow = {seat: read(folder / f"judge-packet/followup/{seat}-followup.json") for seat in JUDGES}
    tasks = [
        task(code, title, pattern, "Complete the Agent Lab brief in an isolated workspace.",
             "mixed" if code == "knowledge-base-extract" else "human",
             [prompt("Exact Agent Lab brief", archive["briefs"][code])],
             method="Claude Sonnet 5.5 and GPT Sol 6.2 scored anonymised evidence out of 4. The automated checks are shown alongside the model judgements.")
        for code, (title, pattern) in DESIGN_TASKS.items()
    ]
    results = []
    for row in archive["runs"]:
        code = row["task"]
        blind = row["blind"]
        model = key[code][row["label"]]
        ident = f"{code}-{blind}"
        date = f"{row['run'][:4]}-{row['run'][4:6]}-{row['run'][6:8]}"
        bundle = follow if code in ("frontend-robot-park", "knowledge-base-extract") else first
        ratings = [judge(JUDGES[seat] if bundle is follow else JUDGES[seat].split(" (")[0], bundle[seat][code]["ratings"][blind])
                   for seat in JUDGES if isinstance(bundle[seat].get(code, {}).get("ratings", {}).get(blind), dict)]
        image_src = row["assets"].get("evidence")
        image = asset(folder / image_src, f"design/{ident}.jpg") if image_src else None
        design_html = row.get("html")
        embedded = None
        if code == "frontend-robot-park" and design_html and self_contained_html(folder / design_html):
            embedded = asset(folder / design_html, f"exhibits/{ident}.html")
        checks = row.get("checks") or []
        facts = [("Repeat", row["repeat"])]
        if isinstance(checks, list) and checks and isinstance(checks[0], dict):
            facts.append(("Host checks passed", f'{sum(c.get("pass") is True for c in checks)}/{len(checks)}'))
        status = ""
        if not design_html and code == "frontend-robot-park":
            status = "No page was exported. The agent recorded Pi stream errors."
        if not design_html and code == "knowledge-base-extract":
            status = "Notes were exported. No browser was exported."
        results.append(spark(code, ident, model, "Unrecorded", date, f"{folder.name}/runs.json#{row['run']}",
                             engine="Agent Lab / Pi / Ollama", facts=facts, image=image, exhibit=embedded,
                             judges=ratings, status=status, checks=[{"label": c["label"], "pass": c.get("pass")} for c in checks if isinstance(c, dict) and "label" in c] if isinstance(checks, list) else [],
                             context=32768 if bundle is follow else None))
    return tasks, results

def speed(D):
    tasks = [task("speed-spark", "Generation speed on the DGX Spark",
                  "Qwen 4 generated the most tokens per second at both measured context sizes. Inkling 2 Mini came second at both sizes.",
                  "Measure output speed and first-token time on the same machine at two context sizes.", "judge", [],
                  method="Measurements come from the completed, uncontended rerun on the Spark. These are timing measurements. The task log does not reproduce the speed probe’s prompt.",
                  related=["rilke", "frontend-landing"])]
    results = []
    for model, tag in D.TAGSCORE.items():
        short, long, first, energy = D.SPARK["speed"][model]
        results.append(spark("speed-spark", f"speed-{model}", tag, "Unrecorded", "2026-12-05",
                             "_COORDINATION/utilities/_TASK-LOG/2026-12-05-spark-model-compare-qwen4-inkling.md#speed-results-clean-run",
                             facts=[("Short context", f"{short:.1f} tokens/s"), ("32k context", f"{long:.1f} tokens/s"),
                                    ("First token, 8k / 32k", f"{first} s"), ("Energy, 8k / 32k", f"{energy} Wh")]))
    return tasks, results

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, default=DEFAULT_RUNS)
    parser.add_argument("--benchmarks", type=Path, default=DEFAULT_BENCHMARKS)
    parser.add_argument("--repo", type=Path, default=REPO)
    parser.add_argument("--design-source", type=Path, default=DESIGN)
    args = parser.parse_args()
    snapshot_sources(args.runs, args.benchmarks, args.repo)
    from approved import load
    approved = load(args.design_source)
    tasks, results = [], []
    vertical_tasks = vertical(args.runs)
    for extra_tasks, extra_results in (
        creative(args.runs, approved.X), sahara(args.runs, approved.X), bicycles(args.runs, approved.D, args.repo / "design/vibecheck-site-2026-12"),
        vertical_tasks, variation(args.runs), thinking_room(args.runs), quantisation(args.runs),
        vertical_history(args.runs, vertical_tasks[1]), designs(args.runs), speed(approved.D), cloud_bench(args.runs),
        gemini_images(args.runs), gemini_speech(args.runs),
    ):
        tasks.extend(extra_tasks)
        results.extend(extra_results)
    write(DATA / "tasks.json", tasks)
    write(DATA / "results.json", results)
    print(f"Refreshed {len(tasks)} tasks and {len(results)} result records")

if __name__ == "__main__":
    main()
