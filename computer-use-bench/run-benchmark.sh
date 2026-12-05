#!/bin/sh
# ./run-benchmark.sh [--models haiku,terra,luna] [--reps 3] [--jobs web,electron]
cd "$(dirname "$0")" && exec python3 run-benchmark.py "$@"
