## Table 1. Global RMSE (TECU), mean over leads 1-24, all storm hours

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

## Table 2. RMSE by lead-time bin, May 2024 (TECU)

| Method | 1-6 h | 7-12 h | 13-18 h | 19-24 h |
|---|---|---|---|---|
| Persistence | 15.04 | 28.72 | 27.79 | 14.63 |
| Climatology | 11.75 | 11.78 | 11.77 | 11.72 |
| Anomaly persistence | 7.21 | 11.13 | 11.53 | 9.88 |
| Anomaly persistence (fitted decay) | 6.83 | 9.85 | 10.08 | 9.03 |
| IRI-2020 | 11.95 | 11.97 | 11.97 | 11.91 |
| LSTM frozen in 2022 | 8.66 | 8.71 | 8.82 | 8.96 |
| LSTM | 7.71 | 7.85 | 8.06 | 8.27 |
| LSTM + solar wind | 7.68 | 7.76 | 7.92 | 8.10 |

## Table 3. RMSE by latitude band for the LSTM (TECU)

| Band | May 2024 | October 2024 |
|---|---|---|
| |lat| <= 20 | 10.80 | 10.72 |
| 20 < |lat| <= 45 | 9.24 | 8.73 |
| 45 < |lat| <= 70 | 5.46 | 6.23 |
| |lat| > 70 | 4.01 | 4.65 |

## Table 4. Pre-registered hypotheses, main phase

```
H1 may2024: M1 5.25 vs persistence 13.79 -> +62.0 %
H2 may2024: M1 8.23 vs persistence 21.52 -> +61.8 %
H3 may2024: M3 7.78 vs M1 8.23 -> +5.4 %
H4 may2024: M2 7.44 vs M1 6.89 -> -7.9 % (negative = M2 worse)
   short-lead vs fitted decay: M1 5.25 vs 4.89 -> -7.4 %
   long-lead vs fitted decay:  M1 7.44 vs 8.93 -> +16.7 %
H1 oct2024: M1 7.71 vs persistence 17.76 -> +56.6 %
H2 oct2024: M1 7.58 vs persistence 25.60 -> +70.4 %
H3 oct2024: M3 7.42 vs M1 7.58 -> +2.0 %
H4 oct2024: M2 8.22 vs M1 7.57 -> -8.5 % (negative = M2 worse)
   short-lead vs fitted decay: M1 7.71 vs 6.77 -> -13.8 %
   long-lead vs fitted decay:  M1 7.53 vs 9.44 -> +20.3 %
```
