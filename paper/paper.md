# Does a learned global TEC forecaster keep its skill in storms it has never seen? A leak-free, pre-registered test on the 2024-2025 storms

Manuscript for version 2.0.0, 2 December 2026. Every number comes from the run
records through `src/tables.py`, `src/hypotheses.py` and `src/diagnostics.py`.

## Abstract

Deep-learning forecasters of global total electron content (TEC) are usually
trained and evaluated within one stretch of the solar cycle. We test a long
short-term memory (LSTM) forecaster of degree-15 spherical harmonic coefficients
trained only on data before May 2024. It is run without retraining on the May
and October 2024 superstorms and on later storms to November 2025 with Dst at
or below -100 nT, under rules fixed in advance.

The network beats raw persistence by a wide margin (+42.1 % and +53.8 % at 1-6
hours), but it is level with damped persistence fitted on its training period
(-0.8 % and +2.3 %). At 19-24 hours it is no better than yesterday's map at the
same UT in the two superstorms (10.11 against 10.42 TECU in May; 9.43 against
9.41 in October). It is worse than yesterday's map in 9 of the 10 later storms
whose truth maps pass a quality check, and in 8 of them even at 1-6 hours.
Against the CODE one-day prediction the comparison is inconclusive: -1.0 % and
+9.2 %, with intervals spanning zero. Solar-wind drivers add nothing measurable.
Of eight pre-registered hypotheses, three pass and five fail.

We trace the long-lead weakness to the forecast reference, a fixed climatology
built before the solar maximum, and set up an exploratory follow-up with a
27-day reference. An earlier version of this study reported large storm-time
skill; that version had trained on the test storms.

## 1. Introduction

Liu, Zou, Yao and Wang (2020) forecast the 256 coefficients of a degree-15
expansion of CODE maps with an LSTM. Its inputs were the coefficient history,
solar EUV flux, Dst and the hour of day. Against CODE, they reported storm-time
RMSE of 1.27 and 2.20 TECU at the first and second hour. Liu, Morton and Liu
(2022) used a convolutional LSTM on maps from October 2014 to July 2021, with
leads up to 24 hours. Their model beat persistence and the CODE one-day
predicted product (c1pg) except in geomagnetic storms at leads beyond eight
hours, where c1pg was slightly better.

Neither model saw the storms of May and October 2024. This paper asks whether a
model of the same class, trained before them, keeps its skill (H1, H5, H6),
whether the long-lead shortfall against c1pg reappears (H2r), whether
solar-wind drivers help (H3, H7), and whether the result holds on later storms
chosen by rule (H8).

## 2. Data

- **Truth.** `igs1` maps from the UPC IRTG archive (2.5 by 5 degrees, 20
  minutes, whole hours kept), 25 December 2021 to the end of 2025. The archive
  belongs to the IGS real-time GIM working group, so the product is named by
  its code, not as the IGS final combination. Sensitivity run: CODE final maps.
- **Operational competitor.** CODE c1pg one-day predicted maps.
- **Drivers.** OMNI2 hourly F10.7, Kp, Dst, AE, Bz (GSM), dawn-dusk electric
  field, flow pressure and solar wind speed. Only values at or before the issue
  time are used; gaps of up to six hours are filled forward.

## 3. Method

### 3.1 Representation
Real 4-pi normalised spherical harmonics to degree 15, fitted by weighted least
squares. Truncation RMS per map, over the 25144 `igs1` maps: median 0.028 TECU,
95th percentile 0.028 TECU, maximum 15.722 TECU (at 2024-11-03T13 UT); for the 1226 c1pg maps
the same three numbers are 0.028, 0.196 and 0.291 TECU (`results/truncation.md`).

### 3.2 Training data and target
Each arm's training samples have every input and target hour inside its
training period. Validation is the last 120 days of that period, with no hour
shared with training. The network predicts the departure of each coefficient
from the training climatology, as a residual from damped persistence. The
damping per lead is fitted on the training samples.

### 3.3 Network
Single-layer LSTM (96 units) over 24 hours of standardised coefficients, drivers
and time features. The decoder is lead-conditioned: a 16-dimensional lead
embedding, a 64-unit tanh layer, and a linear output whose weights start at
zero. Five seeds per arm; the ensemble mean is scored.

### 3.4 Baselines
Persistence, diurnal persistence (same UT one day earlier), climatology,
anomaly persistence, damped anomaly, IRI-2020 (pyIRI, 90-1000 km) and c1pg.

### 3.5 Scoring and hypotheses
Area-weighted RMSE on the degree-15 field, per lead, phase and latitude band.
Phases come from hourly Dst in time order. Paired 24-hour block bootstrap.
Hypotheses H1-H4 (version 1 rules) and H2r, H5-H8 (version 2 rules), as in
`preregistration/`.

## 4. Results

All numbers in this section are written by `src/tables.py`, `src/hypotheses.py`
and `src/diagnostics.py` from the run records; the tables are reproduced in
`results/tables.md`.

### 4.1 Overall skill by lead

Over leads 1 to 24 and all hours, the LSTM ensemble reaches 10.09 TECU in May 2024 and 9.88 TECU in October 2024 (Table 1). Raw persistence is far worse (25.23 and 29.78). Diurnal persistence is level with it in May (10.20) and better in October (9.41), and damped persistence fitted on the training period is level with the network (10.20 and 10.35). The CODE one-day prediction is worse than the network in both windows over all hours (10.57 and 10.63). Climatology and IRI-2020 are worse than every persistence-type baseline (13.46 and 16.02 for climatology; 13.65 and 19.37 for IRI-2020).

By lead-time bin (Table 2) the two are close everywhere: in May the network gives 7.69 TECU at 1 to 6 hours against 7.68 for damped persistence, and 10.11 against 10.32 at 19 to 24 hours; in October 7.52 against 7.79 and 9.43 against 9.80. The gap is under half a TECU in every bin and changes sign between windows, which is why the seed spread matters for the comparison.

### 4.2 Storm phases

Restricted to storm phases (Table 1c) the ordering is the same: the network gives 11.22 TECU in May and 10.62 in October against 26.06 and 29.69 for persistence, 12.04 and 11.81 for diurnal persistence, and 12.13 and 12.88 for c1pg. In storm phases the network is the best method in both main windows. Over all hours it is not: diurnal persistence is better in October.

### 4.3 Seed spread

Across the five seeds the single-model RMSE of the network varies by 0.14 TECU in May and 0.07 TECU in October (Table 4), and the ensemble is better than every single seed. The gain of the solar-wind arm over the plain arm is +0.2 % and -0.6 %, with a seed spread of 1.2 % and 1.7 %. At this spread the two arms cannot be separated by these windows.

### 4.4 Latitude bands

Errors grow towards the equator (Table 3): 12.31 TECU within 20 degrees in May against 4.39 beyond 70 degrees, and 12.47 against 3.88 in October. That is the usual latitude distribution of TEC variability, and it holds for every method, so it does not separate them.

### 4.5 Pre-registered hypotheses

Table 5 lists all of them. H1 passes: at leads 1 to 6 hours the network beats persistence by +42.1 % in May and +53.8 % in October. H2 fails: at leads 12 to 24 hours it beats persistence by +46.0 % and +56.1 %, so the long-lead shortfall against raw persistence does not appear. H2r, the replication against c1pg at leads 9 to 24 in storm phases, gives -1.0 % in May and +9.2 % in October: the network is worse than c1pg in May and better in October, so the rule, which asks for worse in both storms, is not met. H3 fails: the solar-wind arm differs from the plain arm by +1.3 % and +0.8 %, well inside the 10 % the rule asks for. H4 passes: the arm frozen at the end of 2022 is worse at 24 of 24 leads in both storms, by -13.7 % and -29.2 % on average. H5 passes: at leads 1 to 6 hours the network is within 2 % of damped persistence fitted on the training period (-0.8 % and +2.3 %). H6 fails: at leads 19 to 24 hours in storm phases the network beats diurnal persistence by +4.9 % and +7.8 %, short of the 10 % the rule asks for. H7 fails: the driver gain is +0.2 % and -0.6 % and its bootstrap interval does not lie above zero and above twice the seed spread in either window.

### 4.6 Additional storms and quiet controls

On the eleven additional storms chosen by rule, the short-lead rule (H5) holds in 11 of 11 and the long-lead rule (H6) in 0 of 11, so H8 fails as pre-registered. Table 6 of `results/tables.md` compares the network with yesterday's map directly. In 9 of the 10 storms with clean truth maps, yesterday's map is better at 19 to 24 hours: for example 5.17 against 9.11 TECU in January 2025 and 3.15 against 6.02 in September 2025. In 8 of them it is better at 1 to 6 hours as well. The quiet control behaves the same way (3.13 against 5.68 TECU over all leads).

One window, `storm20251106`, gives about 25 TECU for every method, including the network at one hour, for a storm that reached only -116 nT. We treat its truth maps as suspect, pending the check in `src/check_truth.py`, and leave it out of the counts above.

### 4.7 Lead dependence of the forecast

The diagnostic in `results/diagnostics.md` compares the spread of each field across the 24 leads with the spread of the observed anomaly. In May 2024 the model field spreads 0.106 against 0.477 for the truth, and in October 0.129 against 0.478. The network changes less with lead than the ionosphere does, which is why the skill-versus-lead curves in Figure 1 flatten: the decoder has learned a damped persistence correction and adds little lead-dependent structure.

### 4.8 Why yesterday's map wins

The damped-persistence baseline and the network both forecast a departure from the fixed monthly-hourly climatology of December 2021 to April 2024, and both relax towards it with lead time. In late 2024 and 2025, near solar maximum, the diurnal cycle is larger than that climatology. A forecast that relaxes towards the climatology takes on the wrong diurnal shape; yesterday's map has the right one. This explains why yesterday's map wins at long lead, and why it also wins at short lead in the storms furthest from the training period. It is a limit of the reference rather than of the network. Section 8 describes the exploratory test of a 27-day reference.

## 5. What went wrong in the first version, and why it matters

Three defects together produced a convincing but invalid result.

1. Training samples were drawn from the whole record, including the test
   storms. Only the climatology respected the training end date.
2. The decoder could not reproduce the current state. Its one-hour forecast
   was worse than persistence, and its forecast hardly changed with lead.
   A forecast that is flat in lead loses to persistence at short lead and beats
   a decaying baseline at long lead. That pattern was read as long-lead skill.
3. The replication target was misstated. Raw persistence at 12 hours carries
   the whole day-night difference, so beating it says nothing about the
   published shortfall against c1pg.

None of these is visible in a table of mean RMSE. A one-hour comparison with
persistence and a check of which dates feed the training set would have shown
the first two.

## 6. Limitations
The `igs1` record is short. Two of the windows were seen in version 1. Scores
are on the band-limited field. c1pg availability at issue time is approximated
generously. IRI excludes the plasmasphere.

## 7. Conclusions

A learned global TEC forecaster of the published class, trained strictly before
the May 2024 storm and run without retraining, beats raw persistence in every
window we scored. That margin does not decide whether the forecast is useful.

Against the baselines a forecaster would actually use, the result is negative:
- The network is level with damped persistence at short lead.
- At long lead it is no better than yesterday's map in the two superstorms, and
  worse than yesterday's map in most later storms.
- Against the operational one-day prediction the comparison is inconclusive.
- Solar-wind drivers at issue time add nothing measurable.
- The arm frozen at the end of 2022 is worse, but it also had less training data
  and an older climatology, so it does not isolate the effect of training
  period.

Three lessons transfer beyond this dataset.
1. The baseline decides the verdict: the same model is about 50 % better than
   persistence at long lead and no better than yesterday's map.
2. A forecast that relaxes towards a fixed climatology inherits that
   climatology's errors when the solar cycle moves on. The reference should be
   recent (Section 8).
3. A skill claim should name its baseline, its truth product and the training
   dates of every sample it was scored on. Our first version failed the last of
   these.

## 8. Exploratory follow-up (version 2.1)

Version 2 left a reference problem: the network forecasts a departure from a fixed
monthly-hourly climatology built before the solar maximum, so at 19-24 hours it was
no better than yesterday's map. Version 2.1 replaces that reference with the mean
of the same UT hour over the previous 27 days, which is known at issue time, and
adds a baseline of yesterday's map plus a damped share of the change since
yesterday. E1-E3 were stated before the run; everything in this section is
exploratory and the version 2 results remain the confirmatory ones.

The change is large. Over leads 1-24 and all hours the v2.1 network reaches 8.03 TECU in May 2024 and 7.34 in October, against 10.09 and 9.88 for the same architecture with the fixed climatology (Table 1 of `results/v21/tables.md`). In the same run the 27-day mean scores 8.31 and 7.97, yesterday's map plus damped change 9.69 and 8.95, yesterday's map 10.20 and 9.41, c1pg 10.57 and 10.63, and persistence 25.23 and 29.78.

E1 is met: the v2.1 network beats the v2 network in 9 of 10 of the later
storms. E3 is met: at 1-6 hours it beats yesterday's map plus damped change in
both main windows (6.35 against 8.07 and 5.91 against 7.53). E2 is not met: at 19-24 hours the
network is no worse than yesterday's map in 7 of 12 windows, short of two
thirds, and it loses to yesterday's map at that lead in 5 of the
10 later storms. The long-lead problem is smaller than in version 2 but
it is not solved.

Two caveats belong with these numbers. The 27-day mean is itself a strong baseline
that beats yesterday's map in both main windows, so part of the improvement is the
reference rather than the network. And the comparisons were chosen after seeing the
version 2 results, so they need independent storms before they can be treated as
confirmatory.


## References

Bilitza, D., et al. (2017). International Reference Ionosphere 2016: From
ionospheric climate to real-time weather predictions. Space Weather, 15, 418-429.

Hochreiter, S., and Schmidhuber, J. (1997). Long short-term memory. Neural
Computation, 9, 1735-1780.

King, J. H., and Papitashvili, N. E. (2005). Solar wind spatial scales in and
comparisons of hourly Wind and ACE plasma and magnetic field data. Journal of
Geophysical Research, 110, A02104.

Liu, L., Zou, S., Yao, Y., and Wang, Z. (2020). Forecasting global ionospheric
TEC using deep learning approach. Space Weather, 18, e2020SW002501.

Liu, L., Morton, Y. J., and Liu, Y. (2022). ML prediction of global ionospheric
TEC maps. Space Weather, 20, e2022SW003135.

Schaer, S., Gurtner, W., and Feltens, J. (1998). IONEX: The ionosphere map
exchange format version 1.0. Proceedings of the IGS Analysis Centre Workshop,
Darmstadt.
