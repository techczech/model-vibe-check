"""Gemini speech vibe check: Czech tongue twisters read by each TTS model, transcribed back.

    bws run ... --as GEMINI_API_KEY -- python3 tts_bench.py RUN_DIR TWISTERS_JSON [--models a,b] [--voice Kore]

Writes RUN_DIR/audio/<model>__<slug>.mp3, RUN_DIR/records/<same>.json and RUN_DIR/manifest.json.
Each clip is transcribed by TRANSCRIBER and compared with the text after lower-casing and
removing punctuation. Finished records are skipped on rerun.
"""
import argparse
import base64
import json
import os
import re
import subprocess
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from time import monotonic
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BASE = "https://generativelanguage.googleapis.com/v1beta/models/"
TRANSCRIBER = "gemini-3.5-transcribe"
# Published USD per 1M tokens (text input, audio output), 10 Dec 2026.
MODELS = {
    "gemini-2.5-flash-preview-tts": (0.5, 10),
    "gemini-2.5-pro-preview-tts": (1, 20),
    "gemini-3.1-flash-tts-preview": (1, 20),
    "gemini-3.8-flash-tts": (0.5, 9),
    "gemini-3.8-flash-lite-tts": (0.5, 6),
}


def now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def post(model, body, token):
    request = Request(BASE + model + ":generateContent", json.dumps(body, ensure_ascii=False).encode(),
                      headers={"x-goog-api-key": token, "Content-Type": "application/json"})
    try:
        with urlopen(request, timeout=300) as result:
            return result.status, json.load(result), None
    except HTTPError as exc:
        try:
            detail = json.load(exc)
        except ValueError:
            detail = None
        message = (detail or {}).get("error", {}).get("message") if isinstance(detail, dict) else None
        return exc.code, detail, ": ".join(filter(None, (f"HTTP {exc.code}", message)))
    except OSError as exc:
        return None, None, type(exc).__name__ + ": " + str(exc)


def norm(text):
    text = unicodedata.normalize("NFC", text).lower()
    # Transcribers write the spoken number in tongue twister 8 as digits.
    text = text.replace("333", "tři sta třicet tři")
    return " ".join(re.sub(r"[^\w\s-]", " ", text).replace("-", " ").split())


def run_one(run_dir, model, twister, voice, token, lang=None):
    stem = f"{model}__{twister['slug']}" + (f"__{lang}" if lang else "")
    record_path = run_dir / "records" / f"{stem}.json"
    if record_path.exists() and not json.loads(record_path.read_text())["error"]:
        return json.loads(record_path.read_text())
    started, tick = now(), monotonic()
    body = {"contents": [{"role": "user", "parts": [{"text": twister["text"]}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    if lang:
        body["generationConfig"]["speechConfig"]["languageCode"] = lang
    status, response, error = post(model, body, token)
    audio, transcript, usage = None, None, (response or {}).get("usageMetadata") or {}
    parts = (((response or {}).get("candidates") or [{}])[0].get("content") or {}).get("parts", [])
    data = next((p.get("inlineData") for p in parts if p.get("inlineData")), None)
    if data:
        rate = int((re.search(r"rate=(\d+)", data.get("mimeType", "")) or [0, 24000])[1])
        audio = f"{stem}.mp3"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(rate), "-ac", "1",
                        "-i", "pipe:0", "-b:a", "64k", str(run_dir / "audio" / audio)],
                       input=base64.b64decode(data["data"]), check=True)
        data["data"] = f"[{audio}]"
        mp3 = base64.b64encode((run_dir / "audio" / audio).read_bytes()).decode()
        t_status, t_response, t_error = post(TRANSCRIBER, {"contents": [{"role": "user", "parts": [
            {"inlineData": {"mimeType": "audio/mpeg", "data": mp3}},
            {"text": "Transcribe this Czech speech exactly as spoken. Return only the transcript."}]}]}, token)
        if t_error:
            transcript = None
            error = "Transcription failed: " + t_error
        else:
            t_parts = ((t_response.get("candidates") or [{}])[0].get("content") or {}).get("parts", [])
            transcript = "".join(p.get("text", "") for p in t_parts if not p.get("thought")).strip()
    elif not error:
        error = "No audio returned"
    prompt_tokens = usage.get("promptTokenCount") or 0
    out_tokens = (usage.get("candidatesTokenCount") or 0) + (usage.get("thoughtsTokenCount") or 0)
    price_in, price_out = MODELS[model]
    record = dict(model=model, slug=twister["slug"], text=twister["text"], voice=voice, language_code=lang, date=started,
                  request=body, status=status, error=error, audio=audio, exact_model=(response or {}).get("modelVersion"),
                  transcriber=TRANSCRIBER, transcript=transcript,
                  exact_match=(transcript is not None and norm(transcript) == norm(twister["text"])),
                  usage=usage, cost_usd=round((prompt_tokens * price_in + out_tokens * price_out) / 1e6, 6),
                  cost_basis="usage at published rates; transcription not included",
                  wall_s=round(monotonic() - tick, 2), response=response)
    record_path.write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{model} {twister['slug']} {record['wall_s']}s match={record['exact_match']}"
          f"{' ERR ' + error if error else ''} | {transcript}", flush=True)
    return record


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir", type=Path)
    ap.add_argument("twisters", type=Path)
    ap.add_argument("--models", default=",".join(MODELS))
    ap.add_argument("--voice", default="Kore")
    ap.add_argument("--only", help="comma-separated twister slugs")
    ap.add_argument("--lang", help="speechConfig languageCode, e.g. cs-CZ (default: none sent)")
    ap.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    token = os.environ.get("GEMINI_API_KEY")
    if not token:
        ap.error("Set GEMINI_API_KEY through Bitwarden.")
    twisters = json.loads(a.twisters.read_text(encoding="utf-8"))
    if a.only:
        twisters = [t for t in twisters if t["slug"] in a.only.split(",")]
    for sub in ("audio", "records"):
        (a.run_dir / sub).mkdir(parents=True, exist_ok=True)
    jobs = [(m, t) for m in a.models.split(",") for t in twisters]
    with ThreadPoolExecutor(max_workers=a.jobs) as pool:
        list(pool.map(lambda job: run_one(a.run_dir, *job, a.voice, token, a.lang), jobs))
    records = [json.loads(p.read_text()) for p in sorted((a.run_dir / "records").glob("*.json"))]
    manifest = dict(updated=now(), voice=a.voice, transcriber=TRANSCRIBER, prices_usd_per_m=MODELS,
                    source=str(a.twisters.name), total_cost_usd=round(sum(r["cost_usd"] for r in records), 6),
                    results=[{k: r.get(k) for k in ("model", "slug", "language_code", "text", "audio", "transcript", "exact_match", "error", "exact_model", "cost_usd")}
                             for r in records])
    (a.run_dir / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    by_model = {}
    for r in records:
        by_model.setdefault((r["model"], r.get("language_code")), []).append(r["exact_match"])
    for model, matches in by_model.items():
        print(f"{model}: {sum(matches)}/{len(matches)} exact")
    print(f"run total USD {manifest['total_cost_usd']}")


if __name__ == "__main__":
    main()
