"""Gemini image-model vibe check: fixed prompts, saved images, replayable records.

    bws run ... --as GEMINI_API_KEY -- python3 image_bench.py RUN_DIR [--models a,b] [--prompts id,..] [--repeats 2]

Writes RUN_DIR/images/<model>__<prompt>__<n>.<ext>, RUN_DIR/records/<same>.json (response without
image bytes) and RUN_DIR/manifest.json. Finished records are skipped on rerun.
"""
import argparse
import base64
import json
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from time import monotonic
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BASE = "https://generativelanguage.googleapis.com/v1beta/models/"
PROMPTS = {
    "bicycle": "Make an image of a bicyle.",
    "czech-sign": "A hand-painted enamel tram stop sign in Prague that reads exactly: \"Náměstí Míru – Žižkov\". Below it a small plate reads: \"Strč prst skrz krk\".",
    "vertical-sign": "A tall vertical neon sign on a brick wall at night spelling the word OXFORD from top to bottom, one letter per row.",
    "count": "A photo of a wooden table with exactly seven red apples and three green pears on it, and no other fruit.",
    "clock": "A close-up photo of an analogue wall clock showing the time 7:20.",
    "wine": "A glass of red wine filled completely to the brim, about to spill over.",
    "diagram": "A clear labelled diagram of a bicycle with exactly these labels pointing to the right parts: saddle, chain, pedal, handlebar, spoke, brake.",
    "left-hand": "A photo of a left-handed woman writing a letter with a fountain pen.",
}
# Published price per output image at the default (1K) size, USD, 10 Dec 2026.
MODELS = {
    "gemini-2.5-flash-image": 0.039,
    "gemini-3-pro-image": 0.134,
    "gemini-3.1-flash-image": 0.067,
    "gemini-3.1-flash-lite-image": 0.0336,
    "gemini-nano-banana-2.1": 0.0336,
    "gemini-nano-banana-3": 0.0336,
}


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def call(model, prompt, token):
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]}}
    request = Request(BASE + model + ":generateContent", json.dumps(body, ensure_ascii=False).encode(),
                      headers={"x-goog-api-key": token, "Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=300) as result:
            return body, result.status, json.load(result), None
    except HTTPError as exc:
        try:
            detail = json.load(exc)
        except ValueError:
            detail = None
        return body, exc.code, detail, f"HTTP {exc.code}"
    except OSError as exc:
        return body, None, None, type(exc).__name__ + ": " + str(exc)


def run_one(run_dir, model, key, n, token):
    stem = f"{model}__{key}__{n}"
    record_path = run_dir / "records" / f"{stem}.json"
    if record_path.exists() and not json.loads(record_path.read_text())["error"]:
        return json.loads(record_path.read_text())
    started, tick = now(), monotonic()
    body, status, response, error = call(model, PROMPTS[key], token)
    images, texts = [], []
    for candidate in (response or {}).get("candidates", []):
        for part in (candidate.get("content") or {}).get("parts", []):
            data = part.get("inlineData") or part.get("inline_data")
            if data and not part.get("thought"):
                ext = {"image/png": "png", "image/jpeg": "jpg", "image/webp": "webp"}.get(data.get("mimeType"), "bin")
                name = f"{stem}{'' if not images else '-' + str(len(images))}.{ext}"
                (run_dir / "images" / name).write_bytes(base64.b64decode(data["data"]))
                images.append(name)
                data["data"] = f"[{name}]"
            if isinstance(part.get("thoughtSignature"), str):
                part["thoughtSignature"] = f"[omitted: opaque signature, {len(part['thoughtSignature'])} characters]"
            if part.get("text") and not part.get("thought"):
                texts.append(part["text"])
    if response and isinstance(response, dict) and response.get("error"):
        error = ": ".join(filter(None, (error, response["error"].get("message"))))
    if not error and not images:
        reason = ((response or {}).get("candidates") or [{}])[0].get("finishReason")
        error = f"No image returned (finish reason {reason})"
    usage = (response or {}).get("usageMetadata") or {}
    record = dict(model=model, prompt_id=key, prompt=PROMPTS[key], repeat=n, date=started,
                  request=body, status=status, error=error, images=images, text="\n".join(texts),
                  exact_model=(response or {}).get("modelVersion"), usage=usage,
                  cost_usd=round(MODELS[model] * len(images), 6), cost_basis="published price per 1K image",
                  wall_s=round(monotonic() - tick, 2), response=response)
    record_path.write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{model} {key} {n} {record['wall_s']}s {len(images)} image(s){' ERR ' + error if error else ''}", flush=True)
    return record


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("--models", default=",".join(MODELS))
    ap.add_argument("--prompts", default=",".join(PROMPTS))
    ap.add_argument("--repeats", type=int, default=2)
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    token = os.environ.get("GEMINI_API_KEY")
    if not token:
        ap.error("Set GEMINI_API_KEY through Bitwarden.")
    for sub in ("images", "records"):
        (a.run_dir / sub).mkdir(parents=True, exist_ok=True)
    jobs = [(m, k, n) for m in a.models.split(",") for k in a.prompts.split(",")
            for n in range(1, a.repeats + 1)]
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        records = list(pool.map(lambda job: run_one(a.run_dir, *job, token), jobs))
    all_records = [json.loads(p.read_text()) for p in sorted((a.run_dir / "records").glob("*.json"))]
    manifest = dict(updated=now(), prompts=PROMPTS, prices_usd_per_image=MODELS,
                    total_cost_usd=round(sum(r["cost_usd"] for r in all_records), 4),
                    results=[{k: r[k] for k in ("model", "prompt_id", "repeat", "images", "error", "exact_model", "cost_usd", "date")}
                             for r in all_records])
    (a.run_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(records)} jobs; run total USD {manifest['total_cost_usd']}")


if __name__ == "__main__":
    main()
