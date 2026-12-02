---
title: TEC forecasting through the 2024 superstorms
---

## Does a learned global TEC forecaster keep its skill in storms it has never seen?

A neural model of global ionospheric TEC, trained only on data from before May
2024, is tested without retraining on the May and October 2024 superstorms and
on later storms chosen by a fixed rule.

**Result.** Trained correctly, the network is level with damped persistence at
short lead and no better than yesterday's map at long lead. Replacing its fixed
climatology with the mean of the same UT hour over the previous 27 days
(version 2.1, exploratory) cuts global RMSE over leads 1-24 from 10.09 to 8.03
TECU in May 2024 and from 9.88 to 7.34 TECU in October 2024. In the same run the
27-day mean alone scores 8.31 and 7.97, yesterday's map plus a damped change
9.69 and 8.95, yesterday's map 10.20 and 9.41, the CODE one-day prediction 10.57
and 10.63, and persistence 25.23 and 29.78.

[![Global forecast error against lead time, both 2024 storms](figures/fig6_v21_skill.png)](figures/fig6_v21_skill.png)

*Global forecast error against lead time: the 27-day-reference network (black) against the fixed-climatology network (grey) and four baselines, lower is better.*

On the ten later storms that pass a truth check the v2.1 network improves on
version 2 in 9 of 10, but it is still worse than yesterday's map at 19-24 hours
in 5 of those 10. The long-lead problem is smaller, not solved. The version 2
verdicts stand as the confirmatory result, and the version 2.1 comparisons are
exploratory because they were chosen after seeing the version 2 results.

Version 1, which had trained on the test storms, is withdrawn.

- [Repository](https://github.com/ayatfakhry/tec-storm-forecast)
- [What changed](https://github.com/ayatfakhry/tec-storm-forecast/blob/main/CHANGELOG.md)
- [Version 2 test plan](https://github.com/ayatfakhry/tec-storm-forecast/blob/main/preregistration/PREREGISTRATION_V2.md)
- [Version 2.1 comparisons](https://github.com/ayatfakhry/tec-storm-forecast/blob/main/preregistration/PREREGISTRATION_V21.md)
