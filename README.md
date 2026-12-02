# Out-of-sample test of a learned global TEC forecaster on the 2024 superstorms

**Result.** A neural forecaster of global ionospheric total electron content, trained only on data from before May 2024, is run without retraining on the May and October 2024 superstorms. Trained correctly it is level with damped persistence at short lead and no better than yesterday's map at long lead. Replacing its fixed climatology with the mean of the same UT hour over the previous 27 days (version 2.1, exploratory) cuts global RMSE over leads 1-24 from **10.09 to 8.03 TECU in May 2024** and from **9.88 to 7.34 TECU in October 2024**. In the same run the 27-day mean alone scores 8.31 and 7.97, yesterday's map plus a damped change 9.69 and 8.95, yesterday's map 10.20 and 9.41, the CODE one-day prediction 10.57 and 10.63, and persistence 25.23 and 29.78. On the ten later storms that pass a truth check the v2.1 network improves on version 2 in 9 of 10, but it is still worse than yesterday's map at 19-24 h in 5 of those 10, so the long-lead problem is smaller, not solved.

**Limits, stated up front.** The version 2 verdicts stand as the confirmatory result: H1, H4 and H5 pass, H2, H3, H6, H7 and H8 fail, the c1pg replication (H2r) is inconclusive, and H4 is confounded. The version 2.1 comparisons were chosen after seeing the version 2 results, so they are exploratory and need new storms. Two windows are left out of the counts: 2025-11-06, where the source maps are corrupt at several hours (the producer's own validation reports 37 to 142 TECU RMS), and 2025-11-12, which lies outside the record. 66 days of 2025 are missing from the archive.

**How to run.** `pip install -r requirements.txt`, then `python -m pytest` (45 tests on synthetic data). `C1PG=data/coefficients_c1pg.npz sh scripts/run_all.sh` reproduces version 2; `C1PG=data/coefficients_c1pg.npz sh scripts/run_v21.sh` reproduces version 2.1. Data and model weights are not in the repository; the scripts say how to fetch and rebuild them.

**Status: version 2.1 (exploratory) on top of version 2.0.1.** A review of
version 1 found that its models had been trained on the storms they were tested
on. The version 1 numbers are kept in `results/v1/` for reference only and are
not findings. Version 2 fixes the pipeline, adds the comparisons a reviewer
would ask for, and sets new pre-registered rules
([`preregistration/PREREGISTRATION_V2.md`](preregistration/PREREGISTRATION_V2.md)).
The rules were written before any version 2 model was trained.

**Question.** A neural forecaster of global TEC, trained only on data from
before May 2024, is run without retraining on the two largest geomagnetic
storms of solar cycle 25 and on later storms chosen by a fixed rule. At 1 to 24
hours of lead, does it beat persistence-type baselines and the operational CODE
one-day prediction? Does the long-lead storm-time shortfall reported by Liu,
Morton and Liu (2022) reappear?

## What was wrong in version 1

| Problem | Effect | Version 2 |
|---|---|---|
| Every arm trained on every valid hour of 2021-2024, including both test windows; the "frozen in 2022" arm had the same training set as M1 | Not an out-of-sample test; H4 compared two climatologies | Training samples restricted to each arm's own period; validation on its last 120 days, no shared hour |
| The one-hour forecast was worse than persistence (May 2024: 7.7 against 6.1 TECU; anomaly persistence 4.4) and barely changed with lead | The "skill" was a smoothed climatology correction, not a forecast | Network predicts the residual from damped persistence; output starts at zero |
| H2 tested the published long-lead shortfall against raw persistence | Raw persistence at 12 h carries the whole day-night difference; Liu et al. (2022) compared against CODE c1pg | H2r against c1pg; diurnal persistence added |
| Storm phases labelled on the flattened (issue, lead) array; every other hour called quiet | 30 % of cells mislabelled on a synthetic storm | Labelled per hour in time order; quiet means \|Dst\| < 30 nT |
| Unweighted grid RMSE | Polar rows counted like equatorial rows | cos-latitude weights (unweighted also reported) |
| One model per arm | Differences of 2-5 % between arms unresolved | Five seeds, ensemble, seed spread in H7 |
| Truth called the IGS combined solution | `igs1` comes from the IGS real-time GIM working group's archive | Described as `igs1`; CODE final maps supported for a sensitivity run |
| Wrong citation, untraceable numbers (0.03 TECU, 0.22/0.48) | | Fixed; every number written by a script |

Evidence: `review/evidence.py` (leak and phase labels) and
`review/bottleneck.py` (the decoder cannot copy the current state) run on
synthetic data in about two minutes. Details are in [`CHANGELOG.md`](CHANGELOG.md).

## Design (version 2)

1. **Truth.** Hourly global maps of the `igs1` product from the UPC IRTG
   archive: 2.5 by 5 degree grid, 20-minute maps, whole hours kept, December
   2021 to December 2024. Check the IONEX header before naming the product in a
   publication. Optional sensitivity run on CODE final maps (`codg`, from 1998),
   which also allows a training record covering a full solar cycle.
2. **Representation.** Real 4-pi normalised spherical harmonics to degree 15
   (256 coefficients). The truncation RMS of every map is stored by
   `build_dataset.py`. Scores are on the band-limited field.
3. **Target.** Departure from a monthly-hourly climatology of the arm's own
   training period. The network predicts the residual from damped persistence
   of the current departure.
4. **Model.** NumPy LSTM, 96 hidden units, 24-hour history, lead-conditioned
   decoder. Gradients are checked against finite differences in the tests.
   Five seeds per arm.
5. **Arms.** M1 to 30 April 2024, without drivers. M2 to 31 December 2022. M3 as
   M1 with eight OMNI drivers (values at issue time only, gaps filled forward).
6. **Baselines.** Persistence; diurnal persistence; climatology; anomaly
   persistence; damped anomaly (v1 fit and training-period fit); IRI-2020;
   CODE c1pg when supplied.
7. **Windows.** 9-14 May 2024 and 8-13 October 2024, plus every storm from 15 May
   2024 to the end of 2025 with Dst at or below -100 nT and two quiet controls,
   chosen by `select_storms.py` before scoring.
8. **Scoring.** Area-weighted RMSE per lead, phase and latitude band. Hypotheses
   use a paired 24-hour block bootstrap (`hypotheses.py`).

## Results

All numbers below are written by `src/tables.py`, `src/hypotheses.py` and
`src/diagnostics.py` from `results/metrics.csv`; nothing here is typed by hand.
Three arms, five seeds each, ensemble of the five seeds, area-weighted RMSE in
TECU on the degree-15 field, mean over leads 1 to 24 and all hours of a window.
The two 2024 storms are the pre-registered main windows; eleven later storms and
one quiet control were chosen by rule in `select_storms.py` before scoring.

### Table 1. Global RMSE, area-weighted (TECU)

| Method | May 2024 | October 2024 |
|---|---|---|
| Persistence | 25.23 | 29.78 |
| Diurnal persistence | 10.20 | 9.41 |
| Climatology | 13.46 | 16.02 |
| IRI-2020 | 13.65 | 19.37 |
| Anomaly persistence | 11.29 | 11.23 |
| Damped anomaly (version 1 fit) | 10.19 | 10.52 |
| Damped anomaly (training-period fit) | 10.20 | 10.35 |
| CODE one-day prediction (c1pg) | 10.57 | 10.63 |
| LSTM frozen at the end of 2022 | 11.52 | 12.86 |
| LSTM | 10.09 | 9.88 |
| LSTM + solar wind | 10.00 | 9.78 |

The same table without area weighting (the version 1 convention) and for every
window is in `results/tables.md` (Tables 1b and 1c); lead-time bins per window are
Tables 2, latitude bands Table 3, seed spread Table 4.

### What the run shows

**In one sentence:** trained correctly, the network is level with damped
persistence. Beyond about 12 hours it is no better than yesterday's map at the
same hour in the two main storms, and worse than yesterday's map in 9 of the
10 later storms that pass the truth check. Solar-wind input adds nothing.

**Short lead (1-6 h).** The network beats raw persistence by a wide margin (H1:
+42.1 % in May, +53.8 % in October). Against damped persistence fitted on its
training period it is level (H5: -0.8 % and +2.3 %). In May the interval
(-1.6 to -0.2 %) lies below zero, so the network is slightly but measurably
worse than that baseline there. In 8 of the 10 later storms, yesterday's map
beats the network even at 1-6 hours (Table 6 in `results/tables.md`).

**Long lead (19-24 h), against yesterday's map.**

| Window | LSTM | diurnal persistence |
|---|---|---|
| May 2024 | 10.11 | 10.42 |
| October 2024 | 9.43 | 9.41 |
| later storms where diurnal persistence is better | 9 of 10 | |

For example, in January 2025 the network scores 9.11 against 5.17 for
yesterday's map, and in September 2025 6.02 against 3.15. H6 (beat it by
10 %) fails in every window.

**Why.** The network forecasts the departure from a fixed monthly-hourly
climatology built from December 2021 to April 2024. At the 2024-2025 solar
maximum the diurnal cycle is larger than in that climatology. The forecast
relaxes towards the climatology's shape, and yesterday's map already has the
right shape. That is a design limit of the reference, not of the network.
Version 2.1 tests the obvious fix.

**Against the operational product (H2r).** The network is 1.0 % worse than CODE
c1pg in May and 9.2 % better in October. The intervals are wide (-18.7 to +9.1 %
and -25.2 to +14.1 %), so the comparison is inconclusive. The pre-registered
rule (worse in both storms) is not met.

**Drivers (H3, H7).** +1.3 % and +0.8 %, inside the seed spread.

**Arm frozen in 2022 (H4).** It is worse at every lead (-13.7 % and -29.2 %), but
the comparison is confounded:
- the arm had less training data (its last training sample is in July 2022);
- its climatology predates the solar maximum.

It is not clean evidence that skill needs data from near the test year.

**Quiet control.** The network scores 5.68 against 3.13 for yesterday's map. The
later storms show the same pattern, so this is not a storm-only skill: in
these windows yesterday's map is the stronger forecast.

**Data quality.** Every method scores about 25 TECU in the `storm20251106`
window, even the network at one hour, although Dst only reached -116 nT. That
points to bad truth maps, and the window is excluded from the counts above
pending `src/check_truth.py`. 66 days of 2025 are missing from the archive, so
the strong storm of 12 November 2025 could not be scored.

### Pre-registered hypotheses

| Hypothesis | Window | Status | Value | 95 % interval | Detail |
|---|---|---|---|---|---|
| H1 | may2024 | pass | +42.1 % | +33.4 to +42.4 % | m1 11.99 vs persistence 20.72 TECU, 98 issues, 48 cells |
| H2 | may2024 | fail | +46.0 % | +25.9 to +46.3 % | m1 14.79 vs persistence 27.41 TECU, 98 issues, 104 cells |
| H3 | may2024 | fail | +1.3 % | +1.2 to +1.8 % | m3 14.59 vs m1 14.79 TECU, 98 issues, 104 cells |
| H4 | may2024 | pass | -13.7 % |  | M2 worse at 24 of 24 leads; mean gain of M2 over M1 -13.7 % |
| H1 | oct2024 | pass | +53.8 % | +29.9 to +53.9 % | m1 11.31 vs persistence 24.50 TECU, 105 issues, 48 cells |
| H2 | oct2024 | fail | +56.1 % | +40.8 to +57.1 % | m1 14.36 vs persistence 32.71 TECU, 105 issues, 104 cells |
| H3 | oct2024 | fail | +0.8 % | +0.6 to +1.0 % | m3 14.25 vs m1 14.36 TECU, 105 issues, 104 cells |
| H4 | oct2024 | pass | -29.2 % |  | M2 worse at 24 of 24 leads; mean gain of M2 over M1 -29.2 % |
| H4 | both | pass |  |  | gap larger in October: True |
| H2r | may2024 | pass | -1.0 % | -18.7 to +9.1 % | m1 12.01 vs c1pg 11.89 TECU, 98 issues, 1123 cells |
| H5 | may2024 | pass | -0.8 % | -1.6 to -0.2 % | m1 8.88 vs damped_anomaly_train 8.81 TECU, 98 issues, 351 cells |
| H6 | may2024 | fail | +4.9 % | -4.9 to +14.8 % | m1 11.14 vs diurnal_persistence 11.72 TECU, 98 issues, 438 cells |
| H7 | may2024 | fail | +0.2 % | -0.3 to +0.7 % | M3 11.85 vs M1 11.87 TECU; seed-pair gains [-0.015, 0.004, -0.008, 0.014, 0.008], spread 0.012 |
| H2r | oct2024 | fail | +9.2 % | -25.2 to +14.1 % | m1 11.54 vs c1pg 12.71 TECU, 105 issues, 783 cells |
| H5 | oct2024 | pass | +2.3 % | -1.2 to +5.0 % | m1 7.99 vs damped_anomaly_train 8.18 TECU, 105 issues, 255 cells |
| H6 | oct2024 | fail | +7.8 % | -33.7 to +10.2 % | m1 10.94 vs diurnal_persistence 11.87 TECU, 105 issues, 294 cells |
| H7 | oct2024 | fail | -0.6 % | -1.4 to +0.2 % | M3 11.56 vs M1 11.49 TECU; seed-pair gains [-0.007, -0.014, -0.033, 0.006, 0.009], spread 0.017 |
| H8.H5 | storm20240628 | pass | +5.7 % |  | m1 4.03 vs damped_anomaly_train 4.27 TECU, 24 issues, 3 cells |
| H8.H6 | storm20240628 | fail | -11.9 % |  | m1 4.91 vs diurnal_persistence 4.39 TECU, 24 issues, 105 cells |
| H8.H5 | storm20240804 | pass | +1.8 % | +1.8 to +1.8 % | m1 4.06 vs damped_anomaly_train 4.14 TECU, 77 issues, 84 cells |
| H8.H6 | storm20240804 | fail | -38.6 % | -42.1 to -28.7 % | m1 4.33 vs diurnal_persistence 3.13 TECU, 77 issues, 84 cells |
| H8.H5 | storm20240812 | pass | +4.3 % | +3.8 to +6.2 % | m1 6.95 vs damped_anomaly_train 7.26 TECU, 92 issues, 222 cells |
| H8.H6 | storm20240812 | fail | -6.0 % | -21.9 to +10.8 % | m1 7.83 vs diurnal_persistence 7.38 TECU, 92 issues, 222 cells |
| H8.H5 | storm20240917 | pass | +2.1 % | -2.9 to +2.7 % | m1 8.39 vs damped_anomaly_train 8.58 TECU, 120 issues, 162 cells |
| H8.H6 | storm20240917 | fail | -50.0 % | -67.4 to -20.3 % | m1 7.74 vs diurnal_persistence 5.16 TECU, 120 issues, 162 cells |
| H8.H5 | storm20241109 | pass | +4.9 % | -2.9 to +5.0 % | m1 5.97 vs damped_anomaly_train 6.28 TECU, 120 issues, 102 cells |
| H8.H6 | storm20241109 | fail | +2.8 % | -0.8 to +11.5 % | m1 7.42 vs diurnal_persistence 7.63 TECU, 120 issues, 102 cells |
| H8.H5 | storm20250101 | pass | +0.1 % | -1.3 to +1.3 % | m1 8.76 vs damped_anomaly_train 8.76 TECU, 120 issues, 228 cells |
| H8.H6 | storm20250101 | fail | -58.2 % | -105.3 to -19.6 % | m1 10.11 vs diurnal_persistence 6.39 TECU, 120 issues, 228 cells |
| H8.H5 | storm20250416 | pass | -0.5 % | -6.3 to -0.2 % | m1 5.91 vs damped_anomaly_train 5.88 TECU, 120 issues, 90 cells |
| H8.H6 | storm20250416 | fail | -5.9 % | -7.1 to -1.5 % | m1 7.23 vs diurnal_persistence 6.82 TECU, 120 issues, 90 cells |
| H8.H5 | storm20250601 | pass | +1.2 % | +1.2 to +1.7 % | m1 3.80 vs damped_anomaly_train 3.84 TECU, 114 issues, 96 cells |
| H8.H6 | storm20250601 | fail | -52.8 % | -52.8 to -52.8 % | m1 5.56 vs diurnal_persistence 3.64 TECU, 114 issues, 96 cells |
| H8.H5 | storm20250613 | pass | +3.5 % | -16.3 to +4.5 % | m1 2.79 vs damped_anomaly_train 2.89 TECU, 102 issues, 168 cells |
| H8.H6 | storm20250613 | fail | -13.8 % | -40.7 to +12.2 % | m1 3.50 vs diurnal_persistence 3.08 TECU, 102 issues, 168 cells |
| H8.H5 | storm20250930 | pass | +3.6 % | +2.1 to +5.3 % | m1 6.05 vs damped_anomaly_train 6.27 TECU, 120 issues, 186 cells |
| H8.H6 | storm20250930 | fail | -105.4 % | -234.8 to -25.8 % | m1 7.70 vs diurnal_persistence 3.75 TECU, 120 issues, 186 cells |
| H8.H5 | storm20251106 | pass | +2.1 % | +0.1 to +3.6 % | m1 45.74 vs damped_anomaly_train 46.71 TECU, 120 issues, 78 cells |
| H8.H6 | storm20251106 | fail | -0.1 % | -0.1 to -0.1 % | m1 36.24 vs diurnal_persistence 36.23 TECU, 120 issues, 78 cells |
| H8 | extra | fail | +0.0 % |  | 0 of 11 storms |

Gains are relative improvements over the named baseline; a negative gain is worse than
the baseline. Intervals are 95 % paired block-bootstrap intervals over 24-hour blocks.

### Figures

| File | Content |
|---|---|
| `figures/fig1_skill_vs_lead.png` | RMSE against lead time, all hours, both main windows |
| `figures/fig1_skill_vs_lead_storm.png` | the same, storm phases only |
| `figures/fig2_maps.png` | truth, model and error maps at one storm-time hour |
| `figures/fig3_latitude.png` | RMSE against lead time by absolute latitude band, four bands |
| `figures/fig4_timeseries.png` | global mean TEC through the May 2024 window at 6 h lead, truth, forecast and Dst |

### Version 1 numbers, for reference only (not valid out-of-sample results)

Global RMSE in TECU, unweighted, mean over leads 1-24, from `results/v1/tables.md`:

| Method | May 2024 | October 2024 |
|---|---|---|
| Persistence | 21.54 | 25.38 |
| Climatology | 11.75 | 13.58 |
| Anomaly persistence | 9.94 | 9.83 |
| Anomaly persistence (fitted decay) | 8.95 | 9.12 |
| IRI-2020 | 11.95 | 16.27 |
| LSTM frozen in 2022 | 8.79 | 8.63 |
| LSTM | 7.97 | 8.01 |
| LSTM + solar wind | 7.87 | 7.82 |

These models were trained on the test windows (see above).

## Limits that remain

- Two of the test windows are no longer blind, because the version 1 results
  on them are known. The blind tests are the later storms (H8) and the c1pg
  comparison (H2r).
- The `igs1` record starts in December 2021. The published studies used about
  seven years of CODE maps. The CODE path in this repository removes that limit.
- Scores are on the degree-15 field, which hides structure above that degree
  for every method alike.
- The c1pg lookup treats the prediction for the target hour as available at
  issue time. That is generous to c1pg for early-day issues.
- IRI is integrated to 1000 km, so it leaves out the plasmasphere contribution
  that GNSS maps include.
- The truth product `igs1` validates against Jason at about 12.6 TECU RMS on a
  sample day (its own IONEX header). Differences of a few tenths of a TECU
  between methods are small next to that.
- The `storm20251106` window looks corrupted, and 66 days of 2025 are missing.

## Version 2.1 (exploratory)

The version 2 result points to a reference problem, so version 2.1 replaces the
fixed climatology with the mean of the same UT hour over the previous 27 days,
known at issue time because it uses only maps at least 24 hours old, and adds a
stronger baseline: yesterday's map plus a fitted share of the change since
yesterday. The idea came from the version 2 results, so E1-E3 were written down
before the run (`preregistration/PREREGISTRATION_V21.md`) and everything here is
**exploratory**. The version 2 verdicts above stand as the confirmatory result.

Global area-weighted RMSE, leads 1-24, all hours, ensemble mean (TECU):

| Method | May 2024 | October 2024 |
|---|---|---|
| **LSTM, 27-day reference (v2.1)** | **8.03** | **7.34** |
| LSTM, fixed climatology (v2) | 10.09 | 9.88 |
| 27-day mean (the v2.1 "climatology") | 8.31 | 7.97 |
| Yesterday's map + damped change | 9.69 | 8.95 |
| Yesterday's map (diurnal persistence) | 10.20 | 9.41 |
| CODE one-day prediction (c1pg) | 10.57 | 10.63 |
| Persistence | 25.23 | 29.78 |

**E1 met.** The v2.1 network beats the v2 network at leads 1-24 in 9 of 10 later storms. At 19-24 h it improves on version 2 in 9 of the 10.

**E2 not met.** The v2.1 network is no worse than yesterday's map at 19-24 h in
7 of 12 windows, short of the two thirds the rule asks for. It is better in
both main windows (9.28 against 10.42 in May, 8.27 against 9.41 in October) but loses in 5 of the 10 later storms, for example 20240804 (3.56 against 3.23), 20241109 (5.95 against 5.61).

**E3 met.** At 1-6 h the v2.1 network beats yesterday's map plus damped change in
both main windows (6.35 against 8.07 in May, 5.91 against 7.53 in October).

Against yesterday's map at 1-6 h the v2.1 network is better in 8 of the 10 later storms, so the short-lead result is
not limited to the two main windows.

The 27-day mean on its own is a strong baseline: it beats yesterday's map in
both windows (8.31 against 10.20 and 7.97 against 9.41). If a 27-day mean
beats yesterday's map, that is an exploratory finding that needs new storms to
confirm; it is not a version 2 result.

Run: `C1PG=data/coefficients_c1pg.npz sh scripts/run_v21.sh`. Outputs:
`results/truth_check.md`, `results/v21/tables.md`, `results/v21/comparison.md`.

## Repository layout

```
src/acquire_gim.py      download daily IONEX (igs1 from UPC IRTG; codg, c1pg from CODE/AIUB)
src/acquire_omni.py     download and parse OMNI2 hourly drivers
src/build_dataset.py    raw maps to hourly coefficient series, with truncation RMS
src/features.py         hourly grid, climatology, leak-free train/validation split
src/model.py            LSTM with lead-conditioned decoder, NumPy only
src/train.py            train one arm and seed
src/forecast.py         every forecast for one window (shared by scoring and figures)
src/select_storms.py    additional storm and quiet windows by a fixed Dst rule
src/evaluate.py         area-weighted scoring, phases, bootstrap, per-issue errors
src/hypotheses.py       pre-registered hypotheses with paired bootstrap
src/tables.py           result tables from the results files
src/diagnostics.py      lead dependence of each forecast; truncation error of the maps
src/figures.py          figures
scripts/run_all.sh      the full version 2 pipeline
scripts/reproduce_v1.sh the version 1 setup with version 2 code, for comparison
review/                 evidence for the version 1 defects (synthetic data)
preregistration/        version 1 plan (unchanged) and version 2 plan
results/v1, figures/v1  version 1 outputs, kept for reference
tests/                  45 tests on synthetic data, including an end-to-end run
```

## Reproducing it

```bash
pip install -r requirements.txt
python -m pytest                     # 45 tests, synthetic data, about one minute
python3 src/acquire_gim.py --start 2021-11-15 --end 2025-12-31 --product igs1
python3 src/acquire_omni.py --start-year 2021 --end-year 2025
python3 src/build_dataset.py --raw data/gim_raw --out data/coefficients_igs1.npz
# optional operational competitor (Liu et al. 2022):
python3 src/acquire_gim.py --start 2024-05-01 --end 2025-12-31 --product c1pg --out data/c1pg_raw
python3 src/build_dataset.py --raw data/c1pg_raw --product c1pg --out data/coefficients_c1pg.npz
C1PG=data/coefficients_c1pg.npz sh scripts/run_all.sh
```

`SEEDS="0 1" sh scripts/run_all.sh` gives a quick pass. The full run trains 15
models of about two minutes each on one core.

## Data

`igs1` maps: UPC IRTG archive (`chapman.upc.es/irtg/.ionex`). CODE final and
predicted maps: AIUB (`ftp.aiub.unibe.ch/CODE`). OMNI2: NASA SPDF. IRI-2020:
pyIRI. Coastlines: Natural Earth 110m.

## References

Liu, L., Zou, S., Yao, Y., and Wang, Z. (2020). Forecasting global ionospheric
TEC using deep learning approach. Space Weather, 18, e2020SW002501.

Liu, L., Morton, Y. J., and Liu, Y. (2022). ML prediction of global ionospheric
TEC maps. Space Weather, 20, e2022SW003135.

## License

MIT. See [`LICENSE`](LICENSE).
