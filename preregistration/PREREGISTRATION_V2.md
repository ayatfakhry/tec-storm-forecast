# Pre-registered test plan, version 2

Written on 2 December 2026, after the version 1 results were known and before any
version 2 model was trained or scored. `PREREGISTRATION.md` (version 1) is kept
unchanged. Everything below is evaluated by `src/hypotheses.py` and reported
whatever the outcome.

## Why a second plan

A review of version 1 found defects that make its results invalid as an
out-of-sample test (details in `CHANGELOG.md`):

1. Every arm was trained on every valid hour of the 2021-2024 record, including
   both test storms. The training end date only set the climatology and scaling.
   The "frozen in 2022" arm saw the same training samples as M1.
2. Storm phases were labelled on the flattened (issue, lead) array, which is not
   in time order, and every hour outside main and recovery was called quiet.
3. RMSE weighted every grid node equally, so polar rows counted as much as
   equatorial ones.
4. H2 compared the network with raw persistence. The published long-lead
   degradation (Liu, Morton and Liu, 2022) is relative to the CODE one-day
   predicted maps (c1pg), not to persistence.
5. The network's one-hour forecast was worse than persistence (7.7 against
   6.1 TECU in May 2024). A synthetic test shows the decoder cannot copy the
   current state through its 64-unit bottleneck.

The two 2024 windows are no longer blind: version 1 results on them are known.
The blind parts of version 2 are the additional storms chosen by rule (H8) and
the comparison with c1pg (H2r).

## Fixed design

- Truth: the same `igs1` coefficient series as version 1. A CODE-final rerun
  (`--product codg`) is reported separately as a sensitivity test, not a new
  primary result.
- Arms M1, M2 and M3 as in version 1, each trained only on samples whose inputs
  and targets lie inside its own training period. Validation is the last 120
  days of that period, with no hour shared with training.
- The network predicts the residual from damped persistence of the current
  anomaly. The damping per lead is fitted on the arm's training samples.
- Five seeds per arm (0-4). Each arm is scored as the ensemble mean. The seed
  spread is reported.
- Primary score: area-weighted (cos latitude) RMSE on the degree-15 field.
  Unweighted RMSE is reported next to it.
- Phases come from hourly Dst in time order. Main phase runs from the first
  hour below -50 nT before the minimum up to the minimum. Recovery runs from
  after the minimum until Dst rises above -50 nT. Quiet means |Dst| < 30 nT.
  Anything else is "other". "Storm phases" means main plus recovery: the May
  2024 main phase lasts only a few hours.
- Statistic: mean over the stated leads of the per-lead RMSE. Gain of A over B
  is 1 - RMSE(A)/RMSE(B). Paired moving-block bootstrap with 24-hour blocks and
  2000 resamples.

## Additional windows (rule fixed now, `src/select_storms.py`)

Storms: every separate episode from 15 May 2024 to 31 December 2025 with a
minimum Dst at or below -100 nT in OMNI. Episodes less than 5 days from a
stronger one are merged into it. The window starts at 00 UT two days before
the day of the minimum and lasts 5 days. Quiet controls: two 5-day windows in
the same period with |Dst| < 30 nT throughout, spread evenly. These are
reported, not tested.

## Hypotheses

- **H1-H4**: the version 1 rules, unchanged in wording and threshold, evaluated
  with the corrected pipeline.
- **H2r** (replication as published): at leads 9-24 h in storm phases, M1 RMSE is
  higher than c1pg RMSE in both 2024 storms. If true, the published long-lead
  degradation reproduces. Not evaluable without c1pg files.
- **H5** (short lead): at leads 1-6 h in storm phases, M1 is no more than 2 %
  worse than damped persistence fitted on the training period.
- **H6** (long lead): at leads 19-24 h in storm phases, M1 beats diurnal
  persistence (the same UT one day earlier) by at least 10 %.
- **H7** (drivers, H3 with uncertainty): at leads 12-24 h in storm phases, M3
  beats M1 by at least 10 %. The bootstrap interval of the gain must lie above
  zero, and the gain must exceed twice the standard deviation of the per-seed
  gains.
- **H8** (generalisation): H5 and H6 both hold in at least two thirds of the
  additional storms. Not evaluable with fewer than three additional storms.

No threshold, window, metric or rule above is changed after results are seen.
Any additional analysis is labelled exploratory.
