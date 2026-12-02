#!/bin/sh
# Version 1 setup with the version 2 code: training on every hour of the record
# (including the test storms), no residual, single seed, unweighted scores.
# For comparison only; these numbers are not valid out-of-sample results.
set -e
for arm in m1 m2 m3; do
  python3 src/train.py --arm "$arm" --seed 0 --split legacy --no-residual --patience 0 --outdir models_v1
done
python3 src/evaluate.py --models m1,m2,m3 --modeldir models_v1 --outdir results/v1_rerun --unweighted
python3 src/hypotheses.py --per-issue results/v1_rerun/per_issue.npz --out results/v1_rerun/hypotheses.csv
python3 src/tables.py --metrics results/v1_rerun/metrics.csv --hypotheses results/v1_rerun/hypotheses.csv --out results/v1_rerun/tables.md
