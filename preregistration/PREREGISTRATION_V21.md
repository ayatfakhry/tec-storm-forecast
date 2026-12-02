# Version 2.1: exploratory comparisons, stated before the run

Written on 2 December 2026, after the version 2 results and before any version
2.1 model was trained. The idea comes from the version 2 results, so these are
**exploratory** comparisons, not confirmatory tests. They are reported however
they come out. `PREREGISTRATION.md` and `PREREGISTRATION_V2.md` are unchanged.

## What the version 2 results suggested

Yesterday's map at the same UT (diurnal persistence) was as good as the LSTM at
19-24 hours in the two main windows. It was better than the LSTM in 9 of the 10
later storms that pass the truth check, and in 8 of those at 1-6 hours too
(`results/tables.md`, Table 6). The LSTM forecasts an anomaly relative to a
fixed monthly-hourly climatology built from December 2021 to April 2024. At the
2024-2025 solar maximum the diurnal cycle is larger than in that climatology.
The forecast relaxes towards the climatology's shape, and yesterday's map
already has the right one.

## Change

The reference becomes the mean of the same UT hour over the previous 27 days
(`config/config_v21.json`, `features.recent_reference`). This mean uses only maps
at least 24 hours older than the hour it describes, so it is known at issue
time for every lead up to 24 hours. Everything else is unchanged: the residual
LSTM, five seeds, the windows, area-weighted scoring.

The new baseline `diurnal_damped` is yesterday's map plus a fitted share of
the change since the same hour yesterday. It is added to every run.

## Comparisons (`src/compare_v21.py`)

Each comparison uses point estimates: global band, all hours, ensemble mean.
Windows marked suspect by `src/check_truth.py` are left out and listed.

- **E1.** The v2.1 LSTM beats the v2 LSTM over leads 1-24 in at least two
  thirds of the later storms.
- **E2.** The v2.1 LSTM is no worse than diurnal persistence at 19-24 hours, in
  both main windows and in at least two thirds of the later storms.
- **E3.** The v2.1 LSTM beats `diurnal_damped` at 1-6 hours in both main windows.

Whatever the outcome, the version 2 results stay the reported confirmatory
results. Version 2.1 is presented as a follow-up that was chosen after looking
at them.
