# Pre-registered test plan

Written and committed before any forecast was produced. If a hypothesis below
fails, it is reported as a failure; windows, metrics and decision rules are not
changed after seeing results.

## Question

Does a deep-learning global TEC forecaster, trained only on data that existed
before the 2024 superstorms, retain skill at 1-24 h lead when the ionosphere is
driven by a severe geomagnetic storm, and does adding solar-wind drivers close
the long-lead gap the original authors reported?

## Data and target

- Truth: IGS combined global ionosphere maps (product `igs1`, 20-minute, 2.5 deg
  latitude by 5 deg longitude), retrieved from the UPC-IonSAT public archive.
- Target representation: real spherical harmonics to degree 15 (256
  coefficients), 4-pi normalised. Every score is computed on the degree-15
  band-limited field, which is the field the forecaster can represent; the
  truncation error of that representation is reported separately.
- Drivers: OMNI2 hourly F10.7, Kp, Dst, AE, Bz (GSM), dawn-dusk electric field,
  flow pressure, solar wind speed. Only values available at the issue time are
  used, never future drivers.
- Training data end 2024-04-30. No sample from the test windows enters training,
  validation or scaling.

## Test windows (fixed)

- May 2024 superstorm: issues from 2024-05-09T00 to 2024-05-13T23 UT.
- October 2024 storm: issues from 2024-10-08T00 to 2024-10-12T23 UT.
- Storm phase is defined from the Dst record alone: main phase from the first
  hour Dst falls below -50 nT until the Dst minimum; recovery from the minimum
  until Dst rises above -50 nT again. Quiet reference: |Dst| < 30 nT.

## Models

- M1: LSTM trained 2021-12-25 to 2024-04-30, no solar-wind drivers.
- M2: same architecture, trained only to 2022-12-31 ("model frozen in 2022").
- M3: as M1, with the solar-wind and geomagnetic drivers listed above.
- Baselines: persistence (last observed map held constant), training-period
  monthly-diurnal climatology, IRI-2020 driven by observed F10.7.

## Metrics

Primary: RMSE in TECU between forecast and truth, computed per lead hour
(1-24 h), separately for each storm and each phase.
Secondary: mean absolute error; skill score against persistence and against
climatology; RMSE by latitude band (|lat| < 20, 20-45, 45-70, > 70 degrees).
Uncertainty: 95% intervals from a moving-block bootstrap over issue times with
24-hour blocks, 2000 resamples.

## Hypotheses and decision rules

- H1 (short-lead skill): at 1-6 h lead during the main phase, M1 RMSE is at
  least 5 % lower than persistence. Pass/fail on the point estimate; the
  interval is reported alongside.
- H2 (long-lead decay): at 12-24 h lead during the main phase, M1 does not beat
  persistence by more than 2 %. This is the replication target from the original
  papers, and a null or negative result is a finding, not a failure of the study.
- H3 (drivers): M3 reduces RMSE relative to M1 by at least 10 % at 12-24 h lead
  during the main phase.
- H4 (frozen model): M2 is worse than M1 at all leads during both storms, with
  the gap largest in the October storm.

A hypothesis is judged on the pre-registered statistic; the interval informs
how firmly the point estimate can be read but does not redefine the rule.
