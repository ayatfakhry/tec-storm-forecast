## Table 1. Global RMSE (TECU, area-weighted), mean over leads 1-24, all hours

| Method | may2024 | oct2024 | storm20240628 | storm20240804 | storm20240812 | storm20240917 | storm20241109 | storm20250101 | storm20250416 | storm20250601 | storm20250613 | storm20250930 | storm20251106 | quiet20240521 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Persistence | 25.23 | 29.78 | 16.98 | 19.92 | 24.10 | 26.81 | 27.50 | 23.23 | 25.56 | 13.89 | 13.55 | 22.84 | 35.54 | 22.23 |
| Diurnal persistence (same UT, previous day) | 10.20 | 9.41 | 3.40 | 3.15 | 6.09 | 5.34 | 5.70 | 5.06 | 6.00 | 3.23 | 3.04 | 3.14 | 28.44 | 3.13 |
| Diurnal persistence + damped change (v2.1 baseline) | 9.69 | 8.95 | 3.36 | 3.06 | 5.83 | 5.17 | 5.42 | 4.82 | 5.84 | 3.11 | 2.92 | 3.07 | 29.04 | 3.05 |
| Climatology | 13.46 | 16.02 | 7.81 | 6.25 | 13.68 | 20.61 | 14.45 | 18.03 | 5.79 | 5.51 | 3.69 | 10.45 | 21.09 | 10.73 |
| IRI-2020 | 13.65 | 19.37 | 11.51 | 9.51 | 15.46 | 21.70 | 17.79 | 14.50 | 15.67 | 5.62 | 7.07 | 12.46 | 22.69 | 15.35 |
| Anomaly persistence | 11.29 | 11.23 | 5.22 | 5.36 | 9.41 | 12.42 | 8.73 | 11.37 | 6.49 | 4.63 | 3.41 | 7.70 | 28.49 | 6.57 |
| Damped anomaly (v1 fit, Mar-Jun 2023) | 10.19 | 10.52 | 5.21 | 4.81 | 8.93 | 12.13 | 8.39 | 11.28 | 5.47 | 4.13 | 3.05 | 6.86 | 24.07 | 6.29 |
| Damped anomaly (fit on training period) | 10.20 | 10.35 | 5.09 | 4.83 | 8.78 | 11.76 | 8.12 | 10.98 | 5.61 | 4.14 | 3.07 | 6.81 | 24.81 | 6.11 |
| CODE one-day prediction (c1pg) | 10.57 | 10.63 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 5.83 |
| LSTM frozen in 2022 | 11.52 | 12.86 | 7.64 | 7.47 | 12.44 | 13.18 | 16.79 | 14.95 | 8.36 | 4.01 | 3.63 | 7.24 | 23.98 | 8.20 |
| LSTM | 10.09 | 9.88 | 4.71 | 4.58 | 8.23 | 11.23 | 7.65 | 10.89 | 5.36 | 4.00 | 2.98 | 6.57 | 24.37 | 5.68 |
| LSTM + solar wind | 10.00 | 9.78 | 4.53 | 4.59 | 8.11 | 11.13 | 7.52 | 10.68 | 5.35 | 3.89 | 2.91 | 6.54 | 24.62 | 5.55 |

## Table 1b. Same, without area weighting (the v1 convention)

| Method | may2024 | oct2024 | storm20240628 | storm20240804 | storm20240812 | storm20240917 | storm20241109 | storm20250101 | storm20250416 | storm20250601 | storm20250613 | storm20250930 | storm20251106 | quiet20240521 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Persistence | 21.54 | 25.38 | 14.39 | 16.93 | 20.60 | 22.85 | 23.67 | 19.88 | 21.68 | 11.68 | 11.38 | 19.48 | 32.72 | 18.93 |
| Diurnal persistence (same UT, previous day) | 9.07 | 8.50 | 3.16 | 2.93 | 5.54 | 4.78 | 5.25 | 4.67 | 5.39 | 2.87 | 2.70 | 2.87 | 27.21 | 2.91 |
| Diurnal persistence + damped change (v2.1 baseline) | 8.63 | 8.09 | 3.13 | 2.84 | 5.30 | 4.63 | 5.00 | 4.45 | 5.26 | 2.75 | 2.59 | 2.79 | 27.76 | 2.83 |
| Climatology | 11.75 | 13.58 | 6.89 | 5.89 | 12.00 | 17.63 | 12.74 | 15.87 | 5.12 | 5.07 | 3.49 | 9.27 | 20.31 | 9.60 |
| IRI-2020 | 11.95 | 16.27 | 10.59 | 8.43 | 13.53 | 18.41 | 15.59 | 13.07 | 13.27 | 4.99 | 6.31 | 10.59 | 21.48 | 13.78 |
| Anomaly persistence | 9.94 | 9.83 | 4.61 | 4.83 | 8.37 | 10.74 | 7.89 | 9.99 | 5.80 | 4.08 | 3.03 | 6.84 | 27.43 | 5.79 |
| Damped anomaly (v1 fit, Mar-Jun 2023) | 8.95 | 9.12 | 4.57 | 4.37 | 7.90 | 10.45 | 7.50 | 9.91 | 4.89 | 3.69 | 2.75 | 6.09 | 23.17 | 5.59 |
| Damped anomaly (fit on training period) | 8.97 | 9.00 | 4.46 | 4.38 | 7.78 | 10.14 | 7.29 | 9.65 | 5.02 | 3.68 | 2.76 | 6.05 | 23.88 | 5.41 |
| CODE one-day prediction (c1pg) | 9.51 | 9.69 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 5.40 |
| LSTM frozen in 2022 | 10.06 | 11.10 | 6.65 | 6.64 | 10.90 | 11.32 | 14.81 | 13.12 | 7.25 | 3.50 | 3.13 | 6.35 | 22.88 | 7.23 |
| LSTM | 8.86 | 8.60 | 4.14 | 4.17 | 7.30 | 9.68 | 6.88 | 9.57 | 4.83 | 3.57 | 2.68 | 5.86 | 23.45 | 5.03 |
| LSTM + solar wind | 8.79 | 8.53 | 4.00 | 4.17 | 7.20 | 9.60 | 6.78 | 9.39 | 4.82 | 3.44 | 2.60 | 5.83 | 23.69 | 4.92 |

## Table 1c. Same, storm phases only (main and recovery)

| Method | may2024 | oct2024 | storm20240628 | storm20240804 | storm20240812 | storm20240917 | storm20241109 | storm20250101 | storm20250416 | storm20250601 | storm20250613 | storm20250930 | storm20251106 | quiet20240521 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Persistence | 26.06 | 29.69 | 18.71 | 20.47 | 24.21 | 26.19 | 26.98 | 23.34 | 26.13 | 14.79 | 14.04 | 22.56 | 46.84 | n/a |
| Diurnal persistence (same UT, previous day) | 12.04 | 11.81 | 3.90 | 3.13 | 7.38 | 5.16 | 7.63 | 6.39 | 6.82 | 3.64 | 3.08 | 3.75 | 36.23 | n/a |
| Diurnal persistence + damped change (v2.1 baseline) | 11.38 | 11.20 | 3.90 | 3.02 | 7.01 | 4.98 | 7.19 | 5.99 | 6.73 | 3.54 | 2.99 | 3.62 | 37.02 | n/a |
| Climatology | 14.55 | 15.43 | 7.62 | 6.40 | 14.22 | 20.71 | 15.55 | 19.71 | 8.04 | 4.74 | 3.85 | 11.27 | 36.39 | n/a |
| IRI-2020 | 14.64 | 19.04 | 11.17 | 9.78 | 15.62 | 21.78 | 17.48 | 13.57 | 18.07 | 5.75 | 7.68 | 11.51 | 37.11 | n/a |
| Anomaly persistence | 12.63 | 12.18 | 5.95 | 5.59 | 10.10 | 11.94 | 8.71 | 12.92 | 8.21 | 5.83 | 3.92 | 9.63 | 42.51 | n/a |
| Damped anomaly (v1 fit, Mar-Jun 2023) | 11.24 | 11.06 | 5.53 | 4.93 | 9.42 | 11.71 | 8.83 | 12.37 | 7.32 | 4.88 | 3.46 | 7.86 | 39.29 | n/a |
| Damped anomaly (fit on training period) | 11.30 | 11.01 | 5.46 | 4.97 | 9.30 | 11.28 | 8.44 | 12.10 | 7.43 | 5.03 | 3.51 | 7.96 | 39.88 | n/a |
| CODE one-day prediction (c1pg) | 12.13 | 12.88 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| LSTM frozen in 2022 | 12.46 | 12.93 | 8.13 | 7.70 | 12.70 | 12.88 | 16.97 | 14.84 | 10.58 | 5.58 | 4.12 | 7.60 | 39.11 | n/a |
| LSTM | 11.22 | 10.62 | 5.12 | 4.65 | 8.81 | 10.93 | 8.13 | 12.12 | 7.31 | 4.91 | 3.43 | 7.81 | 39.51 | n/a |
| LSTM + solar wind | 11.18 | 10.63 | 4.90 | 4.57 | 8.76 | 10.75 | 7.90 | 11.95 | 7.33 | 4.79 | 3.38 | 7.90 | 39.73 | n/a |

## Table 2 (may2024). RMSE by lead-time bin, all hours (TECU)

| Method | 1-6 h | 7-12 h | 13-18 h | 19-24 h |
|---|---|---|---|---|
| Persistence | 17.53 | 33.80 | 32.68 | 16.89 |
| Diurnal persistence (same UT, previous day) | 9.88 | 10.17 | 10.32 | 10.42 |
| Diurnal persistence + damped change (v2.1 baseline) | 8.07 | 9.96 | 10.31 | 10.42 |
| Climatology | 13.42 | 13.47 | 13.49 | 13.45 |
| IRI-2020 | 13.63 | 13.66 | 13.67 | 13.63 |
| Anomaly persistence | 8.12 | 12.72 | 13.17 | 11.16 |
| Damped anomaly (v1 fit, Mar-Jun 2023) | 7.71 | 11.27 | 11.53 | 10.24 |
| Damped anomaly (fit on training period) | 7.68 | 11.24 | 11.56 | 10.32 |
| CODE one-day prediction (c1pg) | 10.55 | 10.59 | 10.59 | 10.54 |
| LSTM frozen in 2022 | 8.63 | 12.98 | 13.25 | 11.23 |
| LSTM | 7.69 | 11.13 | 11.41 | 10.11 |
| LSTM + solar wind | 7.61 | 11.00 | 11.29 | 10.08 |

## Table 2 (oct2024). RMSE by lead-time bin, all hours (TECU)

| Method | 1-6 h | 7-12 h | 13-18 h | 19-24 h |
|---|---|---|---|---|
| Persistence | 20.67 | 40.60 | 39.17 | 18.68 |
| Diurnal persistence (same UT, previous day) | 9.20 | 9.51 | 9.50 | 9.41 |
| Diurnal persistence + damped change (v2.1 baseline) | 7.53 | 9.37 | 9.50 | 9.41 |
| Climatology | 16.27 | 16.05 | 15.96 | 15.81 |
| IRI-2020 | 19.50 | 19.32 | 19.35 | 19.30 |
| Anomaly persistence | 8.10 | 12.98 | 13.27 | 10.57 |
| Damped anomaly (v1 fit, Mar-Jun 2023) | 7.94 | 12.12 | 12.19 | 9.81 |
| Damped anomaly (fit on training period) | 7.79 | 11.83 | 11.97 | 9.80 |
| CODE one-day prediction (c1pg) | 10.89 | 10.75 | 10.49 | 10.39 |
| LSTM frozen in 2022 | 9.49 | 14.81 | 15.08 | 12.06 |
| LSTM | 7.52 | 11.16 | 11.41 | 9.43 |
| LSTM + solar wind | 7.40 | 10.97 | 11.28 | 9.48 |

## Table 3. RMSE by latitude band for the LSTM ensemble (TECU)

| Band | may2024 | oct2024 | storm20240628 | storm20240804 | storm20240812 | storm20240917 | storm20241109 | storm20250101 | storm20250416 | storm20250601 | storm20250613 | storm20250930 | storm20251106 | quiet20240521 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| within 20 deg | 12.31 | 12.47 | 5.83 | 5.22 | 9.92 | 14.53 | 8.68 | 13.33 | 6.24 | 4.78 | 3.49 | 7.98 | 19.37 | 7.06 |
| 20-45 deg | 10.20 | 9.53 | 4.59 | 4.60 | 8.16 | 10.60 | 7.98 | 10.62 | 5.50 | 4.04 | 3.03 | 6.37 | 27.78 | 5.32 |
| 45-70 deg | 6.05 | 5.79 | 2.97 | 3.72 | 5.67 | 6.07 | 5.84 | 7.51 | 3.79 | 2.68 | 2.14 | 4.66 | 27.39 | 3.98 |
| beyond 70 deg | 4.39 | 3.88 | 2.09 | 2.56 | 3.83 | 3.80 | 3.57 | 4.02 | 3.04 | 2.00 | 1.61 | 3.36 | 14.62 | 2.57 |

## Table 4. Seed spread (mean over leads 1-24, all hours)

| Arm | may2024 | oct2024 | storm20240628 | storm20240804 | storm20240812 | storm20240917 | storm20241109 | storm20250101 | storm20250416 | storm20250601 | storm20250613 | storm20250930 | storm20251106 | quiet20240521 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| LSTM | 10.15 +/- 0.14 (5 seeds), ensemble 10.09 | 9.95 +/- 0.07 (5 seeds), ensemble 9.88 | 4.78 +/- 0.19 (5 seeds), ensemble 4.71 | 4.67 +/- 0.05 (5 seeds), ensemble 4.58 | 8.29 +/- 0.11 (5 seeds), ensemble 8.23 | 11.28 +/- 0.15 (5 seeds), ensemble 11.23 | 7.72 +/- 0.09 (5 seeds), ensemble 7.65 | 10.94 +/- 0.15 (5 seeds), ensemble 10.89 | 5.47 +/- 0.03 (5 seeds), ensemble 5.36 | 4.05 +/- 0.07 (5 seeds), ensemble 4.00 | 3.06 +/- 0.02 (5 seeds), ensemble 2.98 | 6.62 +/- 0.06 (5 seeds), ensemble 6.57 | 24.39 +/- 0.02 (5 seeds), ensemble 24.37 | 5.74 +/- 0.08 (5 seeds), ensemble 5.68 |
| LSTM frozen in 2022 | 11.52 +/- 0.02 (5 seeds), ensemble 11.52 | 12.86 +/- 0.04 (5 seeds), ensemble 12.86 | 7.64 +/- 0.05 (5 seeds), ensemble 7.64 | 7.47 +/- 0.03 (5 seeds), ensemble 7.47 | 12.44 +/- 0.05 (5 seeds), ensemble 12.44 | 13.18 +/- 0.03 (5 seeds), ensemble 13.18 | 16.79 +/- 0.05 (5 seeds), ensemble 16.79 | 14.95 +/- 0.05 (5 seeds), ensemble 14.95 | 8.37 +/- 0.03 (5 seeds), ensemble 8.36 | 4.01 +/- 0.01 (5 seeds), ensemble 4.01 | 3.63 +/- 0.03 (5 seeds), ensemble 3.63 | 7.24 +/- 0.04 (5 seeds), ensemble 7.24 | 23.98 +/- 0.01 (5 seeds), ensemble 23.98 | 8.21 +/- 0.03 (5 seeds), ensemble 8.20 |
| LSTM + solar wind | 10.08 +/- 0.07 (5 seeds), ensemble 10.00 | 9.87 +/- 0.09 (5 seeds), ensemble 9.78 | 4.64 +/- 0.14 (5 seeds), ensemble 4.53 | 4.71 +/- 0.06 (5 seeds), ensemble 4.59 | 8.20 +/- 0.10 (5 seeds), ensemble 8.11 | 11.19 +/- 0.06 (5 seeds), ensemble 11.13 | 7.62 +/- 0.04 (5 seeds), ensemble 7.52 | 10.75 +/- 0.14 (5 seeds), ensemble 10.68 | 5.47 +/- 0.04 (5 seeds), ensemble 5.35 | 3.99 +/- 0.05 (5 seeds), ensemble 3.89 | 3.03 +/- 0.06 (5 seeds), ensemble 2.91 | 6.63 +/- 0.07 (5 seeds), ensemble 6.54 | 24.65 +/- 0.03 (5 seeds), ensemble 24.62 | 5.64 +/- 0.04 (5 seeds), ensemble 5.55 |

## Table 5. Pre-registered hypotheses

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

## Table 6. LSTM against yesterday's map (diurnal persistence), all hours, TECU

| Window | LSTM 1-6 h | diurnal persistence 1-6 h | LSTM 19-24 h | diurnal persistence 19-24 h | damped persistence 19-24 h | better at 19-24 h |
|---|---|---|---|---|---|---|
| may2024 | 7.69 | 9.88 | 10.11 | 10.42 | 10.32 | LSTM |
| oct2024 | 7.52 | 9.20 | 9.43 | 9.41 | 9.80 | diurnal persistence |
| storm20240628 | 3.42 | 2.84 | 4.70 | 4.11 | 4.86 | diurnal persistence |
| storm20240804 | 4.00 | 3.09 | 4.24 | 3.23 | 4.19 | diurnal persistence |
| storm20240812 | 6.31 | 6.03 | 7.27 | 6.13 | 7.53 | diurnal persistence |
| storm20240917 | 8.64 | 5.35 | 8.17 | 5.37 | 8.44 | diurnal persistence |
| storm20241109 | 5.95 | 5.77 | 6.31 | 5.61 | 6.43 | diurnal persistence |
| storm20250101 | 7.73 | 4.95 | 9.11 | 5.17 | 9.06 | diurnal persistence |
| storm20250416 | 4.76 | 5.94 | 5.46 | 6.03 | 5.70 | LSTM |
| storm20250601 | 3.19 | 3.14 | 4.11 | 3.37 | 4.25 | diurnal persistence |
| storm20250613 | 2.43 | 2.98 | 3.15 | 3.09 | 3.20 | diurnal persistence |
| storm20250930 | 5.13 | 3.11 | 6.02 | 3.15 | 5.97 | diurnal persistence |
| storm20251106 | 25.03 | 27.94 | 25.98 | 29.22 | 26.47 | LSTM |
| quiet20240521 | 4.50 | 2.95 | 4.46 | 3.36 | 4.48 | diurnal persistence |
