# Changelog

## 2.0.1 and 2.1.0 (exploratory) - 2026-12-02

### 2.0.1: interpretation of the version 2 run corrected

The version 2 numbers and verdicts are unchanged. The write-up was
overstating them, so the following was corrected.
- **Yesterday's map was missing from the summary.** At 19-24 h, diurnal
  persistence is level with the network in the main storms (May 10.11 against
  10.42 TECU, October 9.43 against 9.41). It is better than the network in 9 of
  the 10 later storms with clean truth maps, and in 8 of them at 1-6 h too.
  The manuscript said it was "within about a TECU", and the summary said the
  skill was "a storm-time skill". Both are removed. New Table 6 in
  `results/tables.md`.
- **H5 (May):** the interval lies below zero, so the network is slightly worse
  than damped persistence there, not "level".
- **H2r** is reported as inconclusive (intervals span zero) rather than
  "reproduces in one storm of two".
- **H4** is reported as confounded: the frozen arm also had less training data
  and an older climatology.
- **The `storm20251106` window** gives about 25 TECU for every method, even at
  one hour. It is marked suspect and left out of the counts, pending the new
  `src/check_truth.py`.
- Bold type on the solar-wind arm removed (its gain is inside the seed spread).

### 2.1.0: exploratory follow-up, set up and not yet run

- `features.recent_reference` and `"reference": "recent27"`
  (`config/config_v21.json`): the anomaly is taken relative to the mean of the
  same UT hour over the previous 27 days, known at issue time.
- New baseline `diurnal_damped`: yesterday's map plus a fitted share of the
  change since the same hour yesterday.
- `src/check_truth.py`: missing hours per month, hour-to-hour jumps, truncation
  outliers, and a suspect flag per window.
- `src/compare_v21.py` and `scripts/run_v21.sh`; comparisons E1-E3 stated in
  `preregistration/PREREGISTRATION_V21.md` before the run.
- A model trained with one reference refuses to run on a series built with the
  other.
- 45 tests on synthetic data (32 before), including a version 2.1 train, three
  for the truth-check gap finder and three for merging per-window evaluations.

## 2.0.0 - 2026-12-02

This release comes from a review of 1.0.0 before submission. The 1.0.0
headline was "trained before May 2024, run without retraining, it keeps its
skill". That claim is not supported: the models were trained on the test storms.
The 1.0.0 outputs are kept in `results/v1/` and `figures/v1/` for reference only.

### Fixed (results-changing)
- **Training on the test set.** `train.py` took every valid hour of the whole
  coefficient record (to 31 December 2024) as a training sample and excluded
  only a fixed March-June 2023 validation window. The arm's `train_end` set only
  the climatology and scaling. On a synthetic record with the real dates, M1 got
  2,939 training issues after 30 April 2024 and M2 got 7,307 after 31 December
  2022. Both got 60 issues inside each test window. M1 and M2 had identical
  training sets (`review/evidence.py`). With real data, `models/m1.json` and
  `models/m2.json` from 1.0.0 should show the same `n_train`.
  `features.split_issues` now keeps every input and target hour inside the arm's
  training period, validates on the last 120 days, and leaves a purge gap.
- **Storm phases.** `phase_labels` sliced the flattened (issue, lead) array as if
  it were in time order, and labelled every other hour "quiet". On a synthetic
  May-2024-like Dst curve, 30.5 % of (issue, lead) cells got the wrong label and
  35 "quiet" cells had |Dst| >= 30 nT. Phases are now labelled per hour in time
  order. Quiet means |Dst| < 30 nT, as pre-registered; "other" is the rest.
- **Area weighting.** RMSE weighted every node of the 2.5 x 5 degree grid
  equally. It is now cos-latitude weighted; the unweighted value is still written.
- **Network could not copy the present.** The one-hour RMSE of the 1.0.0 LSTM
  was worse than persistence in both storms (May: 7.7 against 6.1 TECU;
  anomaly persistence 4.4). Its forecast barely changed with lead. In a
  synthetic AR(1) test with the same architecture, the v1 network gave 1.23 at
  one hour against 0.29 for persistence, flat across leads; the residual version
  gave 0.45 (`review/bottleneck.py`, 15 epochs). The network now predicts the
  residual from damped persistence, with the output layer started at zero.
- **Climatology fallback.** A calendar month absent from the training period fell
  back to a flat mean with no diurnal cycle. It now falls back to the mean for
  that hour of day.
- **Driver gaps** were filled by linear interpolation using the next valid value
  (future information). They are now carried forward only.
- **Bootstrap**: 2000 resamples as pre-registered (1.0.0 ran 1000).

### Fixed (documentation)
- Liu et al. (2020) is Liu, Zou, Yao and Wang, not "Liu, Morton and Wu".
- H2 tested the published long-lead degradation against raw persistence. Liu et
  al. (2022) report it against the CODE one-day predicted product (c1pg). Raw
  persistence at 12 h carries the full day-night difference, so "beats
  persistence by 62-70 %" says nothing about that degradation.
- The truth product `igs1` comes from the UPC IRTG archive. That archive is run
  by the IGS real-time GIM working group, and `igs1` sits there next to the
  real-time products `irtg`, `whu0`, `cnes`, `crtg` and `upc1`. It is not shown
  to be the IGS final combined GIM, so it is no longer described as one; check
  the IONEX header.
- The truncation error (0.03 TECU) and the lead spread (0.22 against 0.48) in
  the manuscript were not produced by any script. The truncation RMS is now
  computed for every map by `build_dataset.py` and summarised into
  `results/truncation.md` by `diagnostics.py --truncation`, and the lead spread
  by `diagnostics.py`.
- The README, project page and manuscript no longer state the 1.0.0 results as
  findings.

### Added
- Baselines: diurnal persistence; damped anomaly fitted on the training period;
  CODE c1pg (optional, from a coefficient file).
- Five seeds per arm, ensemble scoring, seed spread.
- `select_storms.py`: additional storms and quiet controls chosen by a fixed Dst
  rule.
- `hypotheses.py`: paired block-bootstrap evaluation of H1-H4 (unchanged) and
  H2r, H5-H8 (`preregistration/PREREGISTRATION_V2.md`).
- CODE final (`codg`) and predicted (`c1pg`) download and parsing (short and
  long file names; `.gz`), and IONEX 24:00 epochs.
- `scripts/run_all.sh` and `scripts/reproduce_v1.sh`.
- 32 tests on synthetic data (there were 2), including an end-to-end run of
  every script, two window-coverage tests, a truncation-summary test and a latitude-band coverage test added
  during the version 2 run.

## 1.0.0

First public version.
