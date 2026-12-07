"""Load the shared round-3 renderer against the bundled source snapshot."""
import os
import sys
from pathlib import Path

SITE = Path(__file__).resolve().parent
REPO = SITE.parent
DESIGN = REPO / "design/vibecheck-site-2026-12/_source"
SNAPSHOT = SITE / "data/round3"

def load(source=DESIGN):
    sys.path.insert(0, str(source))
    os.environ.update(
        VIBECHECK_BENCHMARKS=str(SNAPSHOT / "benchmarks"),
        VIBECHECK_RUNS=str(SNAPSHOT / "runs"),
        VIBECHECK_LANGUAGE_RUN=str(SNAPSHOT / "runs/spark-20261205-compare"),
        VIBECHECK_DESIGN_RUN=str(SNAPSHOT / "runs/agentlab-20261206-design"),
        VIBECHECK_PROMPTS_DIR=str(SNAPSHOT / "prompts"),
    )
    import dir_e
    return dir_e
