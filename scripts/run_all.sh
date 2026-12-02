#!/bin/sh
# Full version 2 pipeline. Needs data/coefficients_igs1.npz and data/omni_hourly.npz
# (see README, "Reproducing it"). SEEDS="0 1" for a quick pass; default is all five.
set -e
SEEDS="${SEEDS:-0 1 2 3 4}"
C1PG="${C1PG:-}"          # e.g. data/coefficients_c1pg.npz to add the CODE prediction baseline
IRI="${IRI:---iri}"       # set IRI="" to skip the IRI baseline

python3 src/select_storms.py
for arm in m1 m2 m3; do
  for s in $SEEDS; do
    python3 src/train.py --arm "$arm" --seed "$s" --outdir models
  done
done
python3 src/evaluate.py --models m1,m2,m3 $IRI ${C1PG:+--c1pg "$C1PG"}
python3 src/hypotheses.py
python3 src/diagnostics.py --truncation data/coefficients_igs1.npz ${C1PG:+$C1PG}
python3 src/tables.py
python3 src/diagnostics.py
python3 src/figures.py
