# M5 Forecasting — Accuracy & Uncertainty (Kaggle, 2020)

> **One-line takeaway:** gradient boosting across many series won, and won big, but almost all the gain was at aggregated levels. At product × store level it barely beat exponential smoothing. That's the strongest external evidence for our "category first, product later" design.

## At a glance

| | |
|---|---|
| Host | University of Nicosia (Makridakis) with Walmart, on Kaggle |
| Data | Walmart unit sales, **3,049 products × 10 stores × 3 US states** (CA, TX, WI), daily, Jan 2011 – Jun 2016 (~5.4 years) |
| Hierarchy | 12 levels from total down to product × store: **42,840 series** in total |
| Horizon | 28 days |
| Extra information given | Selling prices (weekly per store), event calendar (sporting, cultural, national, religious), SNAP days (a US food-benefit programme that works like a recurring promotion) |
| Metric | WRMSSE: a scaled squared error, weighted by each series' **revenue** |
| Uncertainty track | 9 quantiles (0.5% … 99.5%), scored with a weighted pinball-type loss |
| Teams | 5,507 in Accuracy |

## Why it's relevant to us

- **Large retailer, real hierarchy** (product → department → category → store → state → total), like our product → category → country → Europe.
- Prices, events and promotion-like days are given, just like our promotion/price/launch calendar.
- Many zero-sales days, some of them probably out-of-stock periods with no flag (our censoring problem).
- A separate track for **ranges** (quantiles), like our "range, not a single number".

## What the winners did (from the organisers' paper)

| Place | Approach |
|---|---|
| **1st — YJ_STU** (YeonJun Im, undergraduate student) | **220 LightGBM models**: trained per store (10), per store × category (30) and per store × department (70), each in a *recursive* and a *non-recursive* version. Each product × store forecast = **simple average of 6 models**. Tweedie loss (suits many zeros and skewed sales). Validated on the **last four 28-day windows**, looking at both average error and its *stability*. |
| 2nd — Matthias Anderer | LightGBM per store using only calendar and price features (no past sales!), then **adjusted with multipliers** from an N-BEATS neural network forecast at the top 5 aggregate levels, to capture trend. 50 models, custom asymmetric loss. |
| 3rd — mf | Average of 43 LSTM neural networks (DeepAR-style), ~100 features, Tweedie-type loss. |
| 4th — monsaraida | Non-recursive LightGBM per store, with **a separate model for each week of the horizon** (4 per store, 40 total). No parameter tuning. |
| 5th — Alan Lahoud | Recursive LightGBM per department, then **multipliers so each store × department total matches the previous 28 days**. Poisson loss. |

## The headline numbers

- The winner was **22.4% more accurate** than the best benchmark (bottom-up exponential smoothing); the top 5 were all > 20% better.
- **Only 7.5% of teams (415) beat that exponential smoothing benchmark.** 35.8% beat seasonal naive, and 48.4% beat plain naive.
- Teams often failed to pick their own best submission. With their best-ever submission, 12.2% would have beaten the benchmark. Validation discipline mattered.
- **Gain by level:** the top-50 methods were on average **~40% better than the benchmark at the total level, ~23% at mid levels, but only ~3% at product, product-state and product-store level.**

## The organisers' seven findings (paraphrased)

1. **Simple ML wins.** The first M-competition where all top methods were "pure" ML and clearly beat statistical benchmarks.
2. **Combining helps.** The winner used a plain equal-weight average of 6 models. A combination of exponential smoothing and ARIMA also beat each one alone, and a top-down + bottom-up combination beat either.
3. **Cross-learning.** One model trained across many related series beats one model per series. All top-50 methods did this.
4. **Big gap to standard sales-forecasting benchmarks** (> 20%), though smaller at low levels.
5. **External adjustments help.** Places 2 and 5 aligned product forecasts with higher-level totals using multipliers. That's essentially reconciliation.
6. **Validation strategy matters.** Several rolling windows, and checking stability as well as accuracy.
7. **External variables matter.** Price features were very important for top teams. Exponential smoothing *with* promotions/events beat the same model without them by 6%, and ARIMAX beat ARIMA by 13%.

## Uncertainty track — what to know

- Required 9 quantiles per series. The data showed strong over-dispersion and many zeros, which makes ranges hard.
- Top solutions again leaned on gradient boosting, often blended with neural networks (e.g. the 3rd place blended GBTs and NNs).
- One researcher (Ziel) argued standard LightGBM/XGBoost losses don't fit this kind of data well and that distribution-based models handle it better. That's a useful counterpoint if someone says "just use quantile LightGBM".

## What we learn → where it lands in our design

| Lesson | Our design |
|---|---|
| ML's advantage is large at aggregate level, ~3% at product × store | **v1 at category × country** (Slide 3–4, 7); product level is phase 2, where data quality matters more than model choice |
| Exponential smoothing beat 92.5% of teams | Smoothing is a serious rung of our ladder, not a strawman (Slide 9) |
| Equal-weight averages of a few models win | **Blend per series** (Slide 9) |
| Train one model across many series | Global GBM challenger (Slide 9) |
| Price and event features matter; ESX +6%, ARIMAX +13% vs without | Promotion/price/launch calendar is a top data ask (Slides 6, 8) |
| Multipliers aligning low-level forecasts with high-level trends helped | **Reconciliation** — "make the numbers add up" (Slide 9) |
| A separate model per week of the horizon (4th place) | Train for the forecast distance (Slide 8, rule 4) |
| Rolling-window validation, judging stability as well as accuracy | Replay history + the flip-flopping rule (Slides 9, 11) |

## Where it differs from our case

- **Daily, 28 days ahead** vs our **weekly, 8–12 weeks ahead.** Short horizons favour recent-sales features.
- **Groceries/household** (stable, repeat purchases) vs **games and electronics** (launches, lifecycle, streamers).
- **No stock-out flags** and no planner overrides. No humans in the loop.
- The metric weights by revenue, which is sensible, but it's one metric. We need cost, bias and adoption too.
- 220 models is acceptable in a competition. In production every model is a maintenance cost.

## How to use it in the interview

**Say:** *"In M5, boosting beat exponential smoothing by 22% overall, but at product × store level the advantage was only about 3%. Only 7.5% of teams beat exponential smoothing at all. So I start where the evidence says ML pays off, at aggregate level, and I keep smoothing on the ladder."*

**Likely follow-up:** *"So why not just copy the winner?"* → "I take the ingredients (a global model, price and event features, a simple average of a few models, rolling validation) rather than the 220-model recipe, because ours is weekly, at category level, and must be explained in a planning meeting."

## Sources

- Makridakis, Spiliotis, Assimakopoulos — *The M5 Accuracy competition: Results, findings and conclusions* (IJF 2022): https://statmodeling.stat.columbia.edu/wp-content/uploads/2021/10/M5_accuracy_competition.pdf
- *The M5 Uncertainty competition: Results, findings and conclusions* (IJF 38(4), 2022): https://pure.unic.ac.cy/en/publications/the-m5-uncertainty-competition-results-findings-and-conclusions/
- M5 methods, benchmarks and winners' code: https://github.com/umitkaanusta/m5-methods
- 3rd place Uncertainty — blending GBTs and NNs: https://arxiv.org/abs/2310.13029
- Ziel — on over-dispersion and distributional models in M5: https://arxiv.org/abs/2107.06675
