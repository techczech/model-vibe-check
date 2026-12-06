---
title: Model Vibe Check site, mockups (rounds 1 to 3)
date: 2026-12-06
status: awaiting Dominik's choice
---

Three clickable HTML mockups of vibecheck.semanticmachines.fyi (planned), made for choosing a direction before anything is built. Open `index.html`.

- `a-gallery-first/` wall of outputs with filters
- `b-story-first/` checks as short articles, galleries as archive
- `c-matrix-first/` model by test grid as home
- `d-round-2/` (round 2) A's look with a news-style front page and the Dec 2026 comparison as an article
- `e-round-3/` (round 3, latest) a page for every task (prompt in full, what it tests, how judged, every model's output with score and judge reason): the ten Dec 2026 language-pack tasks, Wodehouse, three Czech poetry tasks; articles and news items link to them. Wodehouse and Czech poetry outputs come from the July 2026 runs (Gemini 3 Flash; six OpenAI models), not the Dec Spark run.
- `assets/` copies of the real bicycle SVGs and four design-gallery screenshots
- `screens/` home-page screenshots used on the index
- `_source/` Python that generates every page from the real data (`python3 build.py`; `--all` also rebuilds rounds 1 and 2, which are otherwise left as published); it reads the semanticmachines benchmark JSON and the spark-20261205-compare run folder

Outcome of the choice: not yet recorded.
