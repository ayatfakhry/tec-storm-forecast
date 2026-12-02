Version 2.1, exploratory: reference = mean of the same UT hour over the previous 27 days; 'Climatology' rows are that 27-day mean.

## Table 1. Global RMSE (TECU, area-weighted), mean over leads 1-24, all hours

| Method | may2024 | oct2024 | storm20240628 | storm20240804 | storm20240812 | storm20240917 | storm20241109 | storm20250101 | storm20250416 | storm20250601 | storm20250613 | storm20250930 | storm20251106 | quiet20240521 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Persistence | 25.23 | 29.78 | 16.98 | 19.92 | 24.10 | 26.81 | 27.50 | 23.23 | 25.56 | 13.89 | 13.55 | 22.84 | 35.54 | 22.23 |
| Diurnal persistence (same UT, previous day) | 10.20 | 9.41 | 3.40 | 3.15 | 6.09 | 5.34 | 5.70 | 5.06 | 6.00 | 3.23 | 3.04 | 3.14 | 28.44 | 3.13 |
| Diurnal persistence + damped change (v2.1 baseline) | 9.69 | 8.95 | 3.36 | 3.06 | 5.83 | 5.17 | 5.42 | 4.82 | 5.84 | 3.11 | 2.92 | 3.07 | 29.04 | 3.05 |
| Climatology | 8.31 | 7.97 | 3.03 | 4.73 | 9.58 | 5.52 | 6.01 | 4.74 | 7.54 | 5.78 | 3.15 | 7.71 | 20.83 | 3.80 |
| Anomaly persistence | 9.53 | 8.87 | 3.42 | 4.13 | 7.23 | 5.70 | 6.82 | 5.08 | 6.80 | 4.51 | 3.45 | 5.18 | 28.46 | 3.96 |
| Damped anomaly (v1 fit, Mar-Jun 2023) | 8.08 | 7.46 | 3.04 | 3.74 | 6.74 | 4.94 | 5.75 | 4.33 | 6.05 | 4.18 | 2.93 | 4.96 | 23.80 | 3.38 |
| Damped anomaly (fit on training period) | 8.10 | 7.47 | 3.05 | 3.74 | 6.69 | 4.94 | 5.78 | 4.33 | 6.04 | 4.16 | 2.94 | 4.91 | 23.95 | 3.39 |
| CODE one-day prediction (c1pg) | 10.57 | 10.63 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 5.83 |
| LSTM | 8.03 | 7.34 | 3.11 | 3.64 | 6.24 | 5.07 | 5.90 | 4.35 | 6.55 | 3.81 | 2.83 | 4.58 | 23.68 | 3.27 |
| LSTM + solar wind | 8.04 | 7.38 | 3.15 | 3.65 | 6.21 | 5.05 | 5.94 | 4.32 | 6.48 | 3.92 | 2.84 | 4.59 | 23.96 | 3.27 |

## Table 1b. Same, without area weighting (the v1 convention)

| Method | may2024 | oct2024 | storm20240628 | storm20240804 | storm20240812 | storm20240917 | storm20241109 | storm20250101 | storm20250416 | storm20250601 | storm20250613 | storm20250930 | storm20251106 | quiet20240521 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Persistence | 21.54 | 25.38 | 14.39 | 16.93 | 20.60 | 22.85 | 23.67 | 19.88 | 21.68 | 11.68 | 11.38 | 19.48 | 32.72 | 18.93 |
| Diurnal persistence (same UT, previous day) | 9.07 | 8.50 | 3.16 | 2.93 | 5.54 | 4.78 | 5.25 | 4.67 | 5.39 | 2.87 | 2.70 | 2.87 | 27.21 | 2.91 |
| Diurnal persistence + damped change (v2.1 baseline) | 8.63 | 8.09 | 3.13 | 2.84 | 5.30 | 4.63 | 5.00 | 4.45 | 5.26 | 2.75 | 2.59 | 2.79 | 27.76 | 2.83 |
| Climatology | 7.41 | 7.19 | 2.81 | 4.29 | 8.31 | 5.26 | 5.71 | 4.40 | 6.75 | 5.08 | 2.84 | 6.70 | 20.05 | 3.56 |
| Anomaly persistence | 8.49 | 7.98 | 3.14 | 3.72 | 6.49 | 5.14 | 6.44 | 4.66 | 6.13 | 3.94 | 3.04 | 4.55 | 27.37 | 3.59 |
| Damped anomaly (v1 fit, Mar-Jun 2023) | 7.21 | 6.72 | 2.81 | 3.38 | 5.98 | 4.52 | 5.44 | 3.98 | 5.44 | 3.66 | 2.60 | 4.33 | 22.89 | 3.08 |
| Damped anomaly (fit on training period) | 7.22 | 6.73 | 2.82 | 3.38 | 5.94 | 4.52 | 5.47 | 3.98 | 5.43 | 3.65 | 2.60 | 4.29 | 23.03 | 3.09 |
| CODE one-day prediction (c1pg) | 9.51 | 9.69 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 5.40 |
| LSTM | 7.17 | 6.64 | 2.87 | 3.33 | 5.56 | 4.70 | 5.57 | 3.99 | 5.89 | 3.35 | 2.51 | 4.01 | 22.76 | 2.98 |
| LSTM + solar wind | 7.17 | 6.66 | 2.90 | 3.34 | 5.55 | 4.65 | 5.61 | 3.96 | 5.82 | 3.42 | 2.51 | 4.01 | 23.05 | 2.98 |

## Table 1c. Same, storm phases only (main and recovery)

| Method | may2024 | oct2024 | storm20240628 | storm20240804 | storm20240812 | storm20240917 | storm20241109 | storm20250101 | storm20250416 | storm20250601 | storm20250613 | storm20250930 | storm20251106 | quiet20240521 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Persistence | 26.06 | 29.69 | 18.71 | 20.47 | 24.21 | 26.19 | 26.98 | 23.34 | 26.13 | 14.79 | 14.04 | 22.56 | 46.84 | n/a |
| Diurnal persistence (same UT, previous day) | 12.04 | 11.81 | 3.90 | 3.13 | 7.38 | 5.16 | 7.63 | 6.39 | 6.82 | 3.64 | 3.08 | 3.75 | 36.23 | n/a |
| Diurnal persistence + damped change (v2.1 baseline) | 11.38 | 11.20 | 3.90 | 3.02 | 7.01 | 4.98 | 7.19 | 5.99 | 6.73 | 3.54 | 2.99 | 3.62 | 37.02 | n/a |
| Climatology | 9.45 | 9.21 | 3.89 | 5.42 | 10.68 | 6.26 | 6.13 | 5.43 | 6.50 | 5.44 | 3.10 | 7.44 | 36.36 | n/a |
| Anomaly persistence | 10.92 | 10.60 | 4.17 | 4.30 | 8.20 | 5.97 | 7.74 | 6.15 | 8.38 | 4.69 | 3.73 | 5.19 | 42.38 | n/a |
| Damped anomaly (v1 fit, Mar-Jun 2023) | 9.27 | 8.96 | 3.91 | 4.15 | 7.59 | 5.39 | 6.52 | 5.14 | 6.24 | 4.32 | 3.13 | 4.85 | 39.01 | n/a |
| Damped anomaly (fit on training period) | 9.29 | 8.98 | 3.91 | 4.15 | 7.53 | 5.39 | 6.56 | 5.15 | 6.30 | 4.33 | 3.16 | 4.80 | 39.24 | n/a |
| CODE one-day prediction (c1pg) | 12.13 | 12.88 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| LSTM | 9.22 | 8.91 | 4.01 | 3.96 | 7.14 | 5.62 | 6.79 | 5.19 | 6.31 | 4.02 | 3.10 | 4.54 | 38.97 | n/a |
| LSTM + solar wind | 9.23 | 8.91 | 4.02 | 3.94 | 7.10 | 5.57 | 6.83 | 5.19 | 6.36 | 4.18 | 3.08 | 4.64 | 39.22 | n/a |

## Table 2 (may2024). RMSE by lead-time bin, all hours (TECU)

| Method | 1-6 h | 7-12 h | 13-18 h | 19-24 h |
|---|---|---|---|---|
| Persistence | 17.53 | 33.80 | 32.68 | 16.89 |
| Diurnal persistence (same UT, previous day) | 9.88 | 10.17 | 10.32 | 10.42 |
| Diurnal persistence + damped change (v2.1 baseline) | 8.07 | 9.96 | 10.31 | 10.42 |
| Climatology | 8.25 | 8.31 | 8.33 | 8.35 |
| Anomaly persistence | 7.08 | 9.72 | 10.56 | 10.74 |
| Damped anomaly (v1 fit, Mar-Jun 2023) | 6.39 | 7.96 | 8.49 | 9.49 |
| Damped anomaly (fit on training period) | 6.42 | 8.04 | 8.58 | 9.37 |
| CODE one-day prediction (c1pg) | 10.55 | 10.59 | 10.59 | 10.54 |
| LSTM | 6.35 | 7.95 | 8.52 | 9.28 |
| LSTM + solar wind | 6.39 | 7.93 | 8.49 | 9.33 |

## Table 2 (oct2024). RMSE by lead-time bin, all hours (TECU)

| Method | 1-6 h | 7-12 h | 13-18 h | 19-24 h |
|---|---|---|---|---|
| Persistence | 20.67 | 40.60 | 39.17 | 18.68 |
| Diurnal persistence (same UT, previous day) | 9.20 | 9.51 | 9.50 | 9.41 |
| Diurnal persistence + damped change (v2.1 baseline) | 7.53 | 9.37 | 9.50 | 9.41 |
| Climatology | 8.25 | 8.06 | 7.83 | 7.72 |
| Anomaly persistence | 6.59 | 9.28 | 9.84 | 9.78 |
| Damped anomaly (v1 fit, Mar-Jun 2023) | 5.97 | 7.55 | 7.79 | 8.52 |
| Damped anomaly (fit on training period) | 5.99 | 7.62 | 7.86 | 8.40 |
| CODE one-day prediction (c1pg) | 10.89 | 10.75 | 10.49 | 10.39 |
| LSTM | 5.91 | 7.42 | 7.74 | 8.27 |
| LSTM + solar wind | 5.90 | 7.40 | 7.78 | 8.43 |

## Table 3. RMSE by latitude band for the LSTM ensemble (TECU)

| Band | may2024 | oct2024 | storm20240628 | storm20240804 | storm20240812 | storm20240917 | storm20241109 | storm20250101 | storm20250416 | storm20250601 | storm20250613 | storm20250930 | storm20251106 | quiet20240521 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| within 20 deg | 8.97 | 8.29 | 3.58 | 4.18 | 7.58 | 5.78 | 6.51 | 4.81 | 7.55 | 4.81 | 3.40 | 5.83 | 18.84 | 3.92 |
| 20-45 deg | 8.81 | 7.59 | 3.12 | 3.67 | 6.16 | 4.98 | 5.62 | 4.55 | 6.78 | 3.63 | 2.86 | 4.35 | 27.02 | 3.07 |
| 45-70 deg | 5.35 | 5.72 | 2.34 | 2.78 | 4.12 | 4.24 | 5.63 | 3.46 | 4.76 | 2.36 | 1.85 | 2.69 | 26.55 | 2.58 |
| beyond 70 deg | 3.92 | 3.94 | 2.19 | 2.36 | 3.38 | 3.46 | 4.09 | 2.68 | 3.48 | 1.67 | 1.38 | 1.97 | 14.08 | 2.00 |

## Table 4. Seed spread (mean over leads 1-24, all hours)

| Arm | may2024 | oct2024 | storm20240628 | storm20240804 | storm20240812 | storm20240917 | storm20241109 | storm20250101 | storm20250416 | storm20250601 | storm20250613 | storm20250930 | storm20251106 | quiet20240521 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| LSTM | 8.08 +/- 0.03 (5 seeds), ensemble 8.03 | 7.40 +/- 0.09 (5 seeds), ensemble 7.34 | 3.17 +/- 0.03 (5 seeds), ensemble 3.11 | 3.70 +/- 0.02 (5 seeds), ensemble 3.64 | 6.29 +/- 0.07 (5 seeds), ensemble 6.24 | 5.14 +/- 0.08 (5 seeds), ensemble 5.07 | 5.96 +/- 0.04 (5 seeds), ensemble 5.90 | 4.42 +/- 0.06 (5 seeds), ensemble 4.35 | 6.61 +/- 0.09 (5 seeds), ensemble 6.55 | 3.85 +/- 0.09 (5 seeds), ensemble 3.81 | 2.90 +/- 0.03 (5 seeds), ensemble 2.83 | 4.64 +/- 0.11 (5 seeds), ensemble 4.58 | 23.69 +/- 0.01 (5 seeds), ensemble 23.68 | 3.34 +/- 0.04 (5 seeds), ensemble 3.27 |
| LSTM + solar wind | 8.08 +/- 0.04 (5 seeds), ensemble 8.04 | 7.45 +/- 0.04 (5 seeds), ensemble 7.38 | 3.20 +/- 0.05 (5 seeds), ensemble 3.15 | 3.73 +/- 0.03 (5 seeds), ensemble 3.65 | 6.27 +/- 0.06 (5 seeds), ensemble 6.21 | 5.14 +/- 0.13 (5 seeds), ensemble 5.05 | 6.00 +/- 0.10 (5 seeds), ensemble 5.94 | 4.41 +/- 0.05 (5 seeds), ensemble 4.32 | 6.54 +/- 0.07 (5 seeds), ensemble 6.48 | 3.97 +/- 0.08 (5 seeds), ensemble 3.92 | 2.91 +/- 0.03 (5 seeds), ensemble 2.84 | 4.67 +/- 0.11 (5 seeds), ensemble 4.59 | 23.98 +/- 0.03 (5 seeds), ensemble 23.96 | 3.34 +/- 0.05 (5 seeds), ensemble 3.27 |

## Table 5. Pre-registered hypotheses

| Hypothesis | Window | Status | Value | 95 % interval | Detail |
|---|---|---|---|---|---|
| H1 | may2024 | pass | +51.0 % | +39.4 to +51.3 % | m1 10.15 vs persistence 20.72 TECU, 98 issues, 48 cells |
| H2 | may2024 | fail | +56.8 % | +32.8 to +57.0 % | m1 11.84 vs persistence 27.41 TECU, 98 issues, 104 cells |
| H3 | may2024 | fail | -0.3 % | -0.4 to +0.9 % | m3 11.87 vs m1 11.84 TECU, 98 issues, 104 cells |
| H4 | may2024 | not evaluable |  |  |  |
| H1 | oct2024 | pass | +61.6 % | +37.5 to +61.6 % | m1 9.41 vs persistence 24.50 TECU, 105 issues, 48 cells |
| H2 | oct2024 | fail | +66.8 % | +50.8 to +67.6 % | m1 10.86 vs persistence 32.71 TECU, 105 issues, 104 cells |
| H3 | oct2024 | fail | -0.4 % | -1.9 to -0.4 % | m3 10.91 vs m1 10.86 TECU, 105 issues, 104 cells |
| H4 | oct2024 | not evaluable |  |  |  |
| H2r | may2024 | fail | +17.2 % | +9.6 to +23.2 % | m1 9.85 vs c1pg 11.89 TECU, 98 issues, 1123 cells |
| H5 | may2024 | pass | +0.7 % | -0.2 to +1.0 % | m1 7.60 vs damped_anomaly_train 7.66 TECU, 98 issues, 351 cells |
| H6 | may2024 | pass | +11.2 % | +0.1 to +20.2 % | m1 10.41 vs diurnal_persistence 11.72 TECU, 98 issues, 438 cells |
| H7 | may2024 | fail | -0.1 % | -0.7 to +0.5 % | M3 9.98 vs M1 9.97 TECU; seed-pair gains [0.008, -0.011, 0.006, -0.004, 0.001], spread 0.008 |
| H2r | oct2024 | fail | +24.0 % | +22.8 to +24.7 % | m1 9.66 vs c1pg 12.71 TECU, 105 issues, 783 cells |
| H5 | oct2024 | pass | -0.0 % | -2.4 to +2.6 % | m1 7.00 vs damped_anomaly_train 7.00 TECU, 105 issues, 255 cells |
| H6 | oct2024 | pass | +12.2 % | -11.1 to +26.1 % | m1 10.42 vs diurnal_persistence 11.87 TECU, 105 issues, 294 cells |
| H7 | oct2024 | fail | -0.6 % | -2.6 to -0.1 % | M3 9.91 vs M1 9.84 TECU; seed-pair gains [-0.021, -0.004, -0.005, 0.002, -0.01], spread 0.009 |
| H8.H5 | storm20240628 | fail | -5.3 % |  | m1 4.34 vs damped_anomaly_train 4.12 TECU, 24 issues, 3 cells |
| H8.H6 | storm20240628 | fail | +0.6 % |  | m1 4.37 vs diurnal_persistence 4.39 TECU, 24 issues, 105 cells |
| H8.H5 | storm20240804 | pass | +2.2 % | +2.2 to +2.2 % | m1 3.28 vs damped_anomaly_train 3.35 TECU, 77 issues, 84 cells |
| H8.H6 | storm20240804 | fail | -22.7 % | -31.5 to -22.3 % | m1 3.83 vs diurnal_persistence 3.13 TECU, 77 issues, 84 cells |
| H8.H5 | storm20240812 | pass | +4.9 % | +4.5 to +6.1 % | m1 5.60 vs damped_anomaly_train 5.89 TECU, 92 issues, 222 cells |
| H8.H6 | storm20240812 | fail | +3.6 % | -11.0 to +18.9 % | m1 7.12 vs diurnal_persistence 7.38 TECU, 92 issues, 222 cells |
| H8.H5 | storm20240917 | fail | -4.1 % | -4.4 to -1.4 % | m1 4.72 vs damped_anomaly_train 4.53 TECU, 120 issues, 162 cells |
| H8.H6 | storm20240917 | fail | -10.7 % | -13.5 to -6.8 % | m1 5.71 vs diurnal_persistence 5.16 TECU, 120 issues, 162 cells |
| H8.H5 | storm20241109 | pass | -1.3 % | -1.3 to +1.2 % | m1 5.62 vs damped_anomaly_train 5.55 TECU, 120 issues, 102 cells |
| H8.H6 | storm20241109 | fail | +3.2 % | +2.8 to +3.5 % | m1 7.39 vs diurnal_persistence 7.63 TECU, 120 issues, 102 cells |
| H8.H5 | storm20250101 | fail | -3.5 % | -6.7 to -1.7 % | m1 4.20 vs damped_anomaly_train 4.06 TECU, 120 issues, 228 cells |
| H8.H6 | storm20250101 | pass | +10.3 % | +4.4 to +15.3 % | m1 5.73 vs diurnal_persistence 6.39 TECU, 120 issues, 228 cells |
| H8.H5 | storm20250416 | pass | +0.7 % | -8.5 to +1.3 % | m1 5.08 vs damped_anomaly_train 5.12 TECU, 120 issues, 90 cells |
| H8.H6 | storm20250416 | fail | +0.1 % | +0.1 to +0.6 % | m1 6.82 vs diurnal_persistence 6.82 TECU, 120 issues, 90 cells |
| H8.H5 | storm20250601 | pass | +6.4 % | +0.8 to +7.1 % | m1 3.60 vs damped_anomaly_train 3.84 TECU, 114 issues, 96 cells |
| H8.H6 | storm20250601 | fail | -3.3 % | -3.3 to -3.3 % | m1 3.75 vs diurnal_persistence 3.64 TECU, 114 issues, 96 cells |
| H8.H5 | storm20250613 | pass | +2.9 % | -13.5 to +4.5 % | m1 2.62 vs damped_anomaly_train 2.70 TECU, 102 issues, 168 cells |
| H8.H6 | storm20250613 | fail | -5.6 % | -26.2 to +15.6 % | m1 3.25 vs diurnal_persistence 3.08 TECU, 102 issues, 168 cells |
| H8.H5 | storm20250930 | pass | +7.1 % | +5.6 to +8.1 % | m1 3.71 vs damped_anomaly_train 3.99 TECU, 120 issues, 186 cells |
| H8.H6 | storm20250930 | fail | -2.2 % | -13.6 to +3.4 % | m1 3.83 vs diurnal_persistence 3.75 TECU, 120 issues, 186 cells |
| H8.H5 | storm20251106 | pass | +1.8 % | +0.0 to +3.3 % | m1 44.52 vs damped_anomaly_train 45.35 TECU, 120 issues, 78 cells |
| H8.H6 | storm20251106 | fail | +0.0 % | +0.0 to +0.0 % | m1 36.21 vs diurnal_persistence 36.23 TECU, 120 issues, 78 cells |
| H8 | extra | fail | +0.0 % |  | 0 of 11 storms |

## Table 6. LSTM against yesterday's map (diurnal persistence), all hours, TECU

| Window | LSTM 1-6 h | diurnal persistence 1-6 h | LSTM 19-24 h | diurnal persistence 19-24 h | damped persistence 19-24 h | better at 19-24 h |
|---|---|---|---|---|---|---|
| may2024 | 6.35 | 9.88 | 9.28 | 10.42 | 9.37 | LSTM |
| oct2024 | 5.91 | 9.20 | 8.27 | 9.41 | 8.40 | LSTM |
| storm20240628 | 2.28 | 2.84 | 4.03 | 4.11 | 3.97 | LSTM |
| storm20240804 | 3.12 | 3.09 | 3.56 | 3.23 | 3.53 | diurnal persistence |
| storm20240812 | 4.87 | 6.03 | 6.10 | 6.13 | 6.33 | LSTM |
| storm20240917 | 4.41 | 5.35 | 5.36 | 5.37 | 5.23 | LSTM |
| storm20241109 | 5.04 | 5.77 | 5.95 | 5.61 | 5.87 | diurnal persistence |
| storm20250101 | 3.54 | 4.95 | 4.76 | 5.17 | 4.77 | LSTM |
| storm20250416 | 5.52 | 5.94 | 6.23 | 6.03 | 5.98 | diurnal persistence |
| storm20250601 | 3.01 | 3.14 | 3.67 | 3.37 | 3.82 | diurnal persistence |
| storm20250613 | 2.36 | 2.98 | 3.02 | 3.09 | 3.05 | LSTM |
| storm20250930 | 3.66 | 3.11 | 3.86 | 3.15 | 3.98 | diurnal persistence |
| storm20251106 | 24.32 | 27.94 | 25.36 | 29.22 | 25.57 | LSTM |
| quiet20240521 | 2.82 | 2.95 | 3.32 | 3.36 | 3.34 | LSTM |
