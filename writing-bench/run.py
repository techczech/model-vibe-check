"""Run one prompt file on one model through the interview kit's subscription routes.

Uses a snapshot of the interview kit's model_routes.py (model-interview-kit repo).
Codex runs use the Oxford home (~/.codex-enterprise) by Dominik's word of 17 Dec 2026.
Usage: python3 -B run.py <run-folder> <model name> <prompt file> <label>
"""
import json
import shutil
import sys
import tempfile
import time
from pathlib import Path

import os
sys.dont_write_bytecode = True
# Copy of the kit's model_routes.py taken 18 Dec 2026, so the kit's own tests
# can change it without changing these runs. Codex runs use the Oxford home.
os.environ["KIT_CODEX_ACCOUNT"] = "oxford"
sys.path.insert(0, str(Path(__file__).parent))
import model_routes_snapshot as mr  # noqa: E402
_price = mr.list_price


def safe_price(name, usage):
    try:
        return _price(name, usage)
    except (ValueError, KeyError):
        return None


mr.list_price = safe_price


def main():
    root, name, prompt_file, label = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), sys.argv[4]
    prompt = prompt_file.read_text(encoding="utf-8")
    folder = root / "runs" / label
    work = Path(tempfile.mkdtemp(prefix="vc-"))
    (work / "w").mkdir()
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    attempts = 2 if mr.MODELS[name][0] == "agy" else 1
    for attempt in range(1, attempts + 1):
        if folder.exists():
            shutil.move(str(folder), str(folder) + f"-failed-{attempt - 1}")
        record = mr.invoke(name, [prompt], work / "w", folder, tools=False, limit=1200)
        if not record["error"]:
            break
    shutil.rmtree(work, ignore_errors=True)
    record.update(label=label, prompt_file=str(prompt_file.relative_to(root)), started=started,
                  attempts=attempt)
    (folder / "record.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
    with (root / "runs.jsonl").open("a", encoding="utf-8") as log:
        log.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(json.dumps({k: record[k] for k in ("label", "error", "models_reported", "wall_seconds", "tokens")}))


if __name__ == "__main__":
    main()
