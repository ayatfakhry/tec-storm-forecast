#!/bin/sh
# Version 2.1 (exploratory): truth check, the new baseline on the version 2 models,
# and the LSTM retrained against a 27-day reference. Needs the version 2 data and models.
set -e
SEEDS="${SEEDS:-0 1 2 3 4}"
C1PG="${C1PG:-}"

python3 src/check_truth.py
# version 2 models rescored with the added diurnal + damped change baseline (hypotheses must not change)
python3 src/evaluate.py --models m1,m2,m3 --iri ${C1PG:+--c1pg "$C1PG"}
python3 src/hypotheses.py
python3 src/tables.py
for arm in m1 m3; do
  for s in $SEEDS; do
    python3 src/train.py --config config/config_v21.json --arm "$arm" --seed "$s" --outdir models_v21
  done
done
python3 src/evaluate.py --config config/config_v21.json --models m1,m3 --modeldir models_v21 \
    --outdir results/v21 ${C1PG:+--c1pg "$C1PG"}
python3 src/hypotheses.py --per-issue results/v21/per_issue.npz --out results/v21/hypotheses.csv
python3 src/tables.py --metrics results/v21/metrics.csv --hypotheses results/v21/hypotheses.csv \
    --out results/v21/tables.md \
    --note "Version 2.1, exploratory: reference = mean of the same UT hour over the previous 27 days; 'Climatology' rows are that 27-day mean."
python3 src/diagnostics.py --config config/config_v21.json --models m1,m3 --modeldir models_v21 \
    --out results/v21/diagnostics.md
python3 src/compare_v21.py
