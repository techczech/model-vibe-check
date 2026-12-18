# Writing bench

Blind side-by-side comparisons of how models write: the same prompt to each model in a fresh,
prompt-only session through subscription command lines, then one self-contained page where the
outputs sit under shuffled letters with a control that reveals the models.

- `run.py <run-folder> "<model name>" <prompt file> <label>` runs one call and writes
  `<run-folder>/runs/<label>/` (exact prompt, transcript, answer, `record.json` with requested and
  returned model, reasoning level, tokens and time) and appends to `<run-folder>/runs.jsonl`.
  It uses a local copy of the model-interview-kit's `model_routes.py` saved as
  `model_routes_snapshot.py` (not in this public repository). Codex calls use the Oxford Codex home.
  Antigravity (Gemini) calls get two attempts.
- `build_page.py <run-folder>` builds `<run-folder>/index.html` from `<run-folder>/page.md` (all
  page copy), the run outputs and the prompts. The letter order per task comes from a fixed seed and
  is written to `order.json`. Each task has a text box with `data-feedback-id` for ReportScout answers.

Run folders (`YYYY-MM-DD-topic/`) are not committed: they hold private material.
