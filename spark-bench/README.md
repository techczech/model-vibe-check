# Spark open-model bench

Runs selected Model Vibe Check prompts against open models on the DGX Spark (Ollama, localhost:11434).
Python 3 stdlib only. Spec: `SPEC.md`. Models: `models.json` (edit this to add models). Items: `pack.json`
(rebuild with `python3 build_pack.py`, which reads `../data/prompts.json`).

## Sync to the Spark (the Spark has no GitHub credentials)

    git rev-parse HEAD > COMMIT   # optional, recorded in the manifest
    rsync -a --exclude runs/ --exclude smoke/ ./ spark-dominik:gitrepos/model-vibe-check-spark/

## Pull models (on the Spark)

    ssh spark-dominik
    for m in gemma4:e2b gemma4:26b-a4b qwen3.5:0.8b qwen3.5:2b qwen3.5:27b qwen3.5:35b-a3b; do ollama pull $m; done

Models in `models.json` that are not installed are skipped with a message.

## Launch / resume

    cd ~/gitrepos/model-vibe-check-spark
    nohup python3 run.py --run-id spark-20261101-1200 > run.log 2>&1 &
    tail -f run.log

Resume: run the same command with the same `--run-id`; finished outputs and judgements are skipped
(outputs with an error are retried). Flags: `--models tag,glob`, `--items id,glob`, `--phase gen|judge|all`, `--dry-run`.
The judge pass looks up off-checklist revival names on Wikipedia (`wikipedia-lookups.json` in the run folder) and then asks
`gemma4:31b` for verdicts. The Spark can reach Wikipedia; if it ever cannot, run `python3 run.py --run-id X --phase lookup` on the Mac
against the run folder synced back (needs no Ollama), rsync `wikipedia-lookups.json` to the Spark, and run the judge pass with `--no-lookup`.
Judge pass uses `gemma4:31b` and ends by writing `runs/<run-id>/scores.jsonl`.

`./run-full.sh <run-id> --wait-pull <logfile>` runs the first pass, waits until the pull log contains `PULL-DONE`, then runs the second pass and judge.

## Report

    python3 report.py runs/<run-id>        # writes runs/<run-id>/results.html
    scp spark-dominik:gitrepos/model-vibe-check-spark/runs/<run-id>/results.html .

## Archive

    rsync -a spark-dominik:gitrepos/model-vibe-check-spark/runs/<run-id>/ \
      ~/gitrepos/02_writing-creation/ai-creations/tools/benchmark-results/runs/<run-id>/


## Cloud runs

Cloud models are listed in `models.json` and selected explicitly with
`--models`. A run without a model selector still uses the local Ollama set.
OpenAI and OpenRouter use their configured Chat Completions or Responses
endpoint. Requests leave reasoning effort at the provider default and cap
the combined output and reasoning at 16,384 tokens.

Use Bitwarden Secrets Manager to inject exactly one provider credential
(`OPENAI_API_KEY` or `OPENROUTER_API_KEY`) into the generation command.
Use a separate judge command so Claude Code uses the logged-in plan.

    python3 run.py --run-dir /path/to/runs/cloud-batch --phase gen \
      --models o3 --items rilke-en,revival-cs --budget-usd 20 \
      --judge-model claude:haiku
    python3 run.py --run-dir /path/to/runs/cloud-batch --phase gen \
      --models o3 --budget-usd 20 --extras-from /path/to/runs --cloud-jobs 6
    python3 run.py --run-dir /path/to/runs/cloud-batch --phase judge \
      --extras-from /path/to/runs --judge-jobs 4 \
      --wiki-cache-from /path/to/runs/spark-20261205-compare/wikipedia-lookups.json
    python3 report.py /path/to/runs/cloud-batch

The first command supplies two existing pack items for a smoke test. Allow
for those calls when setting the budget and use the same run directory to
reuse completed outputs. Use a new run directory with `--max-output-tokens`
for a changed-cap comparison. A run's dollar ceiling includes its previous
attempts. Allocate a separate portion of the total budget to each batch.
Before sending a request the runner reserves its maximum cost. A failed
request with uncertain billing keeps that reservation. Direct OpenAI cost
is estimated at standard published rates from its returned usage.
OpenRouter's reported costs take precedence over estimates.

`--extras-from` reads the exact bicycle prompt from the Spark bicycle
archive and the four writing conversations from the Spark creative archive.
The latter also supplies its original Haiku assessor. The language pack
and these extra items share `outputs/`, `judgements/` and `scores.jsonl`.
Each cloud turn links to a raw attempt in `raw/`, including its full prompt
history and response, without authorisation headers. A retry leaves earlier
attempts available for reconciliation.
