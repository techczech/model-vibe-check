# Computer-use benchmark harness

Runner and scorer comparing models on identical computer-use jobs (web page with planted defects; ReportScout over CDP). Moved here from the coordination hub on 4 Dec 2026, because the hub keeps text records only.

- Rerun: `./run-benchmark.sh [--models haiku,terra,luna] [--reps 3] [--jobs web,electron] [--stamp NAME]`. Output goes to `results/<stamp>/` (ignored here) and appends to `history.csv`.
- Full method, scoring rules, caveats and the run log: `~/gitrepos/_COORDINATION/agents/model-trials/computer-use/README.md`. The hub also keeps the 27 Oct 2026 results and a frozen copy of `history.csv`. Copy each new `summary.md` and history row back there as the record.
