# Walmart Recruiting — Store Sales Forecasting (Kaggle, 2014)

> **One-line takeaway:** in weekly, department-level data, the closest public match to our v1, **classical time-series methods won**. The trick was borrowing strength across stores and lining up holidays year to year. Extra variables like temperature, fuel price and unemployment didn't help.

## At a glance

| | |
|---|---|
| Data | Weekly **$ sales by store × department**: 45 stores, 81 departments, ~33 months of history |
| Series | ~3,300 (store × department) |
| Horizon | 1–39 weeks ahead |
| Extra information given | Store type and size, holiday flags, markdown (promotion) data, temperature, fuel price, CPI, unemployment |
| Metric | Weighted MAE: **holiday weeks count 5×** |

## Why it's relevant to us

This is the competition that looks most like **our v1**:
- **weekly** buckets (ours: weekly);
- **department level**, not product (ours: category × country);
- a **few years** of history (ours: 3–5 years);
- a **long horizon** up to 39 weeks (ours: 8–12);
- **holiday peaks** that dominate the year (ours: Black Friday and Christmas).

## What the winners did

**1st place** (code: `davidthaler/Walmart_competition_code`):
1. **For each department, build a matrix of stores × weeks** and smooth it with a **truncated SVD**, keeping ~10–15 of 45 components. In plain words: learn the department's common seasonal shape from all stores together, and strip out store-level noise.
2. **Shift the weeks around Christmas** to account for Christmas falling on a different weekday each year.
3. Forecast the cleaned series with **classical methods**: STL decomposition + exponential smoothing, ARIMA, plus simple models (seasonal naive, linear trend + seasonality, averages).
4. **Unweighted average of 6 models.**
5. Notably: **the single SVD + STL + exponential smoothing model would have won on its own.** Its best single model ran in ~5 minutes; the full ensemble improved the score from ~2,366 to ~2,300 and took 30 minutes to 2+ hours.

**2nd place:** a per-department ensemble of ARIMA, an unobserved-components model, random forest, k-nearest neighbours, linear regression and principal-components regression. More complex, and it **did not beat** the simpler winner. The ML parts were weak alone and only added diversity.

**3rd place:** strikingly simple. **Line up holidays, take a weighted average of the two closest weeks from last year, adjust for growth** (plus a warm-days tweak). **Only ~4% worse than the winner.**

**Places 3–8:** simple methods (linear regression or growth-adjusted seasonal naive) with holiday alignment.

## The insights

1. **Holiday alignment was used by all of the top 8.** Getting the calendar right mattered more than the model.
2. **Pooling across stores beat modelling each series alone.** The SVD step is a form of cross-learning, done with statistics instead of ML.
3. **Extra variables were useless.** Temperature, fuel price, CPI, unemployment and markdowns added little. The top 2 and the 4th place didn't use them. Variables that would themselves need forecasting (weather, macro) rarely help.
4. **Simple was nearly as good as complex.** The 3rd place's "same week last year, adjusted" came within 4%.
5. **All top-10 teams still beat seasonal naive by > 20%.** Simple ≠ naive: the gains came from careful calendar handling and pooling.
6. **The metric mirrored the business:** holiday weeks were weighted 5×, so peak accuracy decided the ranking.

## What we learn → where it lands in our design

| Lesson | Our design |
|---|---|
| At weekly, department level, classical methods won | Our ladder's rungs 0–2 (same week last year, smoothing, regression) are **real contenders**, and the backtest decides (Slide 9) |
| Holiday alignment by all of the top 8 | Country-specific calendars; **Black Friday moves week every year**, as does Easter; align them (Slides 5, 8) |
| Pool across stores (SVD) | Share strength across **countries within a category**: hierarchy, pooling, reconciliation (Slide 9) |
| Macro/weather variables didn't help | Feature rule 5: planners suggest, **the backtest decides** (weather example on Slide 8) |
| Best single model ≈ ensemble, 5 min vs 2 h | A few models, not 50. Maintenance cost is part of the choice |
| Peak weeks weighted 5× | Report accuracy **separately for peak and promotion weeks**; agree weights with the business |

## Where it differs from our case

- US grocery/general merchandise, no product launches or lifecycle.
- 2014: before XGBoost/LightGBM were common. Some argue ML might win today. The Bojer & Meldgaard review says this can't be settled, but notes the data (continuous, aggregated, uninformative external variables) suits time-series methods.
- No stock-outs, no human overrides.

## How to use it in the interview

**Say:** *"The public competition that looks most like our v1 (weekly, department level, holiday peaks) was won by classical methods plus two ideas: pool information across stores, and line up holidays across years. Third place, essentially 'same week last year, adjusted', was only 4% behind. That's why I don't jump straight to ML at category level. I let a backtest choose."*

**Likely follow-up:** *"But M5 says ML wins."* → "M5 says ML wins at scale and when there are many related, noisy, promotion-driven series. Even there, its advantage at the most detailed level was small. The two competitions agree once you look at the shape of the data."

## Sources

- Bojer & Meldgaard — *Kaggle forecasting competitions: An overlooked learning opportunity* (IJF 37(2), 2021), section 6.1: https://arxiv.org/pdf/2009.07701
- Bojer — *Learnings from Kaggle Forecasting Competitions: The Walmart Competition*: https://cbojer.github.io/post/kaggle-part-2
- Winner's code and README: https://github.com/davidthaler/Walmart_competition_code
