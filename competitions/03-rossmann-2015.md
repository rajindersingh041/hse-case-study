# Rossmann Store Sales (Kaggle, 2015)

> **One-line takeaway:** the winner, Gert Jacobusse, won through **features and feature selection, not algorithms**. He used three feature families (recent data, event counters, current trends), validated on a holdout as long as the forecast horizon, and fixed boosting's inability to extrapolate trends with a small linear model.

## At a glance

| | |
|---|---|
| Data | Daily **$ sales for 1,115 Rossmann drugstores** in Germany, ~2.5–3 years of history |
| Horizon | ~6 weeks (1–48 days) |
| Extra information given | Promotions (incl. a 14-day cycle and a quarterly secondary promo), state/school holidays, competitor store openings, store type/assortment; teams also brought in weather and Google Trends |
| Metric | RMSPE (percentage error) |

## Why it's relevant to us

- **German retail**, store-level (aggregate) series, with **promotions and holidays as the main drivers**.
- A **6-week horizon**, closer to our 8–12 weeks than most competitions.
- The winner wrote unusually clear documentation of his *reasoning*, which makes it a great model for explaining choices to a panel.

## What the winner did (from his own documentation)

**Three feature principles.** Every record should have features on:
1. **Recent data.** Store-specific statistics over the last quarter, half year, year and two years: median, mean, harmonic mean, std, skew, kurtosis, 10%/90% percentiles. Further **split by day of week, promotion and holiday**, the three things that explained most of the variation. He deliberately *did not* rely on last month only, "because it wouldn't help predict six weeks ahead".
2. **Temporal information: "day counters".** Days *before / within / after* each event: the 14-day promotion cycle, the quarterly promotion, summer holidays, **store refurbishments**, a competitor opening. Plus holidays this week, last week and next week.
3. **Current trends.** A **ridge regression per store** on day number, day of week and promotion, fitted over the last quarter and last year, to extrapolate trend. (Boosted trees can't extrapolate beyond what they've seen.)

**Plus:** store attributes (type, assortment), store-level ratios (sales on promo vs not, share of Saturdays, share open) and **state weather** (max temperature, rainfall).

**Feature selection & ensembling:**
- Built far more features than he used. "With all features together, the model easily overfit."
- Holdout = **last 6 weeks of training data**, the same length as the forecast.
- Hand-picking features was slow and *"biased by my ideas"*, so he trained **500+ models on random feature subsets**, scored every *pair*, and built ensembles from the best pairs. Then merged their features into **one combined model**. The final ensemble = that model + 2 hand-picked ones.
- Extra stabilisers: models trained only on May–September (the test season), and **"month-ahead models"** that deliberately skip the most recent month, used for the second test month, where recent data wouldn't exist.
- XGBoost only. Log-transformed sales, zero-sales days excluded from training. Final predictions multiplied by **0.995** (a known correction for log-transformed targets under a percentage metric).

**What didn't help:** Google Trends, population/income statistics, other monthly sales sources, and features describing the share of stores on holiday.

**What surprised him:**
1. **Month-ahead models were almost as good** as models using the latest month → recent changes matter little six weeks out; the process is fairly stable.
2. He could select from ~125,000 model pairs on one holdout **without overfitting**.

**Other notable solutions:**
- **3rd place:** a neural network with **entity embeddings**. It learned a numeric "profile" for each store, day, month and so on. This was the first top-3 neural network in a Kaggle forecasting competition (Guo & Berkhahn, 2016).
- A **hybrid** (local ARIMA/exponential smoothing + a global XGBoost on their errors) came 26th, **11% worse** than the winner. A simple median by store × weekday × year × promo was **31% worse**.
- Ensembling multiple XGBoost models gave ~**5%** over the best single model.

## What we learn → where it lands in our design

| Lesson | Our design |
|---|---|
| Features beat algorithms; three families (recent, events, trend) | Our feature table (Slide 8): history, calendar/events, promotion, price, lifecycle |
| **Day counters** (days to/after an event) | "Weeks until Black Friday", "weeks since launch", "weeks until successor launch" (Slide 8) |
| Don't rely on very recent data for a 6-week horizon; "month-ahead" models | **Train for the forecast distance**: at 10 weeks ahead, last week's sales are less relevant (Slide 8, rule 4) |
| Trees can't extrapolate trends → add a linear trend model | Our ladder keeps a **regression model** alongside GBM, and blends (Slide 9) |
| Holdout = forecast length; selection without bias | Replay history at the buying horizon (Slide 11) |
| Hand-picked features are "biased by my ideas" | Planners suggest features, **the backtest decides** (Slide 8, rule 5) |
| Google Trends/macro didn't help | Same rule: test, keep only what helps |
| Store refurbishment day counter | Our equivalents: website relaunches, warehouse moves, **category restructures** as known events |
| Entity embeddings (3rd place) | Phase 2: learned "profiles" for products/categories help **new products** |

## Where it differs from our case

- Drugstores: stable, repeat purchases; no launches or lifecycle.
- Daily, store level, single country.
- No stock-outs; closed-store days were explicit.
- A percentage metric (RMSPE) pushed people to log-transform the target and apply correction multipliers. That's metric-specific engineering we wouldn't need.

## How to use it in the interview

**Say:** *"The Rossmann winner documented that his edge was features, not the algorithm. He used recent statistics, 'days until/after event' counters and a small linear trend model, because boosted trees can't extrapolate. And he found that skipping the latest month barely hurt a six-week forecast. That shaped my feature table and my rule to train for the distance we actually buy at."*

**Likely follow-up:** *"Wasn't it a 500-model process?"* → "Yes, for selection. But his final submission was essentially one combined model plus two others, and single models already scored close. In production I'd keep the discipline and drop the ensemble size."

## Sources

- Gert Jacobusse — *Winning Model Documentation, Rossmann Store Sales* (Dec 2015): https://storage.googleapis.com/kaggle-forum-message-attachments/102102/3454/Rossmann_nr1_doc.pdf
- Bojer & Meldgaard (IJF 2021), section 6.3: https://arxiv.org/pdf/2009.07701
- Guo & Berkhahn — *Entity Embeddings of Categorical Variables* (3rd place): https://arxiv.org/pdf/1604.06737
