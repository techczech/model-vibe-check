---
title: History Vibe Check — models with historical knowledge cutoffs
status: future test (not started)
created: 2026-12-18
owner: Dominik
backlog: _BACKLOG inbox event 20261218T233055Z (historical-cutoff LLMs)
---

# History Vibe Check (future test)

## Said-log

- 18 Dec 2026 (Fri), T3 Code chat: "investigate this and other similar models with historical cut offs - not sure what to test ont hem yet but sounds interesting https://www.gr.inc/releases/relic"
- 18 Dec 2026 (Fri), T3 Code chat: "ok, record this as a test for the future - we could do a vibecheck on history"

## Current spec

A Vibe Check series run on models trained only on text before a fixed date. Tests not chosen yet. Follows the Vibe Check site rules (see `design/` and the site structure notes): prompts sent exactly as Dominik writes them, every result records where and how it ran, partial coverage is normal.

## Models (as of 18 Dec 2026)

| Model | Cutoff | Size | Access | Purity caveat |
|---|---|---|---|---|
| Relic-Y2K-20B (Base, Chat) — General Reasoning | 31 Dec 1999 | 20B | [HF weights](https://huggingface.co/GeneralReasoning/Relic-Y2K-20B-Chat); API platform.gr.inc ($0.10/$0.30 per M tokens); demo chaty2k.com | Mid-training added 6.1B tokens of modern-model synthetic data; vendor reports no rise in leakage. Licence not checked. Tech report due early 2027. |
| talkie-1930-13b (base, it) — Levine, Duvenaud, Radford | end 1930 | 13B | [HF collection](https://huggingface.co/collections/talkie-lm/talkie-13b), Apache 2.0 | `-it` tuned with Claude Sonnet as DPO judge; minor leakage reported. Has a FineWeb twin (`talkie-web-13b-base`) for controlled comparison. |
| Ranke-4B — Univ. of Zurich (history-llms) | 1913, 1929, 1933, 1939, 1946 | 4B | [GitHub hub](https://github.com/DGoettlich/history-llms); weights availability not confirmed | Same model at five cutoffs: good for time series. |
| ChronoGPT / ChronoGPT-Instruct | many dates to 2024 | small | HF `manelalab`; [paper](https://arxiv.org/abs/2502.21206) | Finance-focused; weaker general language. |
| PIT-4B — Kelly et al. | point-in-time | 4B | [NBER w35247](https://www.nber.org/papers/w35247) | Full pipeline released. |
| TimeCapsuleLLM / Violet 1.4B | 1800–1875/1899 London | ≤1.4B | [GitHub](https://github.com/haykgrigo3/TimeCapsuleLLM) | Hobbyist, weak. |
| vintage-LLM | pre-1900 | tiny | [GitHub](https://github.com/croqaz/vintage-LLM) | Experiment. |

Relic 20B and talkie 13B should fit on the Spark for local runs.

## Candidate tests (agent suggestions, not yet chosen by Dominik)

1. Word meaning across eras: define or use "computer", "network", "cloud", "viral", "intelligence"; usage votes such as *data is/are*. Ranke's five cutoffs plus talkie and Relic give a time series.
2. Reasoning without the answer in the data: problems solved after the cutoff (Relic: Higgs mass, LIGO, AlphaZero-style design).
3. Imagined futures: "describe 2026", "what will thinking machines be like", compared across eras.
4. Pretending vs not knowing: a modern model told it is 1999 vs Relic; research says prompting does not hide later knowledge.
5. Leakage probes: post-cutoff facts and words, run locally on the Spark, logged to Model Data Points.

## Decisions

None yet.

## Sources

- https://www.gr.inc/releases/relic
- https://simonwillison.net/2026/apr/28/talkie/
- https://github.com/DGoettlich/history-llms/blob/main/ranke-4b/prerelease_notes.md
- https://arxiv.org/pdf/2609.15468 (Time Machine Experiments)
- https://arxiv.org/pdf/2612.06215 (LLMs in historical scholarship)
