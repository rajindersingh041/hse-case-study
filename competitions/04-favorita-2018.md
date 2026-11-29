# Corporación Favorita Grocery Sales Forecasting (Kaggle, 2017–18)

> **One-line takeaway:** at product × store × day scale, **LightGBM + neural networks with rolling-statistic features** won. The two ideas worth stealing are **one model per forecast horizon** and **known-future promotions**. A surprise: the winner used only the last 1–5 months of data.

## At a glance

| | |
|---|---|
| Data | Ecuadorian grocery chain: **daily unit sales by product × store**, 54 stores, ~3,900 products, **~210,000 series**, ~55 months of history |
| Horizon | 1–16 days |
| Extra information given | Store/product metadata, **promotion flags (including for the forecast period)**, holidays, oil price (Ecuador's economy depends on it), transactions |
| Metric | NWRMSLE (log error, with perishable items weighted higher) |

## Why it's relevant to us

- **Product × store scale**, like our **phase 2** (300,000 products).
- **Promotions known in advance**, like our promotion calendar.
- Many intermittent (occasional-selling) series, like our long tail.

## What the winners did

**1st place** (per Bojer & Meldgaard's review):
- An **ensemble of gradient boosting and neural networks**: LightGBM + feed-forward NN trained **per forecast horizon** (one model for each of the 16 days), plus a LightGBM for all horizons and a CNN architecture borrowed from the Wikipedia traffic competition.
- **One model per horizon** let each model learn which information matters at that distance. The cost: 16 models instead of 1.
- **Features:** mainly **rolling statistics** (means, spread, exponential moving averages) grouped by store, item, item class and combinations, the same family that won Rossmann.
- **Only recent data:** training windows of **1, 3 or 5 months**, chosen on validation, despite 4+ years being available. The 5th and 6th places did the same. Likely because of a trend and the very short (16-day) horizon.
- Validation: a **time-based holdout** of the same length as the forecast.

**2nd place:** a **WaveNet-style** convolutional neural network (documented in an arXiv paper by Kechyn et al.).

**Other notable approaches:**
- 4th place validated by **holding out whole series** rather than time periods, relying purely on cross-learning.
- Some combined grouped K-fold (one series per fold) with a time-series holdout.
- No simple approaches near the top. The winner's error was **~60% lower than seasonal naive**.

**Also noted in the community:** promotion data had gaps in the training period. Teams had to decide how to treat "unknown" promotion status. That's a reminder that **missing ≠ no**.

## The insights

1. **LightGBM became the default tool** because it's fast enough to try many features. Speed of iteration is a real advantage.
2. **One model per forecast horizon** is a simple, powerful idea. The same idea appeared in M5 (4th place: one model per week) and Recruit Restaurant.
3. **Known-future drivers (promotions) are the most valuable inputs.** They're not lags, they're planned actions.
4. **Recent data can beat long history** when the horizon is short and there's a trend. The right training window is something to *test*, not assume.
5. **Rolling and grouped statistics** let one global model learn per-store and per-item behaviour. That's cross-learning without hand-crafting.

## What we learn → where it lands in our design

| Lesson | Our design |
|---|---|
| One model per horizon | Feature rule 4: train with "weeks ahead" as an input, or one model per distance (Slide 8) |
| Promotions known in advance drive accuracy | **The promotion calendar as structured data, in time** is a top data ask; late promotions → override (Slides 6, 8) |
| Missing promotion status ≠ no promotion | Data-quality checks in the EDA profile; "unknown" is its own value (Slide 7) |
| Training window is a choice | Test 1/2/3/5 years of history in the backtest; with yearly seasonality and 8–12 weeks ahead, we'll likely need ≥ 2 years (Slide 9) |
| Rolling stats grouped by hierarchy | Our history features at category × country, plus group averages (Slide 8) |
| Scale: 210k series → GBM + NN | **Phase 2** at product level; not needed for v1's 450 series |

## Where it differs from our case

- **Very short horizon (16 days)** vs our 8–12 weeks. Recency matters much more for them.
- Grocery: high-frequency repeat purchases; perishables; no launches.
- Daily product × store, our phase 2, not v1.
- No stock-out flags, no overrides, no explainability requirement.

## How to use it in the interview

**Say:** *"Favorita's winner trained a separate model for each day ahead, so each one learns what matters at that distance. And the most valuable inputs were promotions known in advance. That's why I train for the 8–12-week distance and why the structured promotion calendar is my first data ask after stock-outs."*

**Likely follow-up:** *"They used only recent months. Would you?"* → "Only if the backtest says so. Their horizon was 16 days. Ours crosses Black Friday and Christmas, so I'd expect to need at least two years to learn the peaks. I'd test the window, not assume it."

## Sources

- Bojer & Meldgaard (IJF 2021), section 6.5: https://arxiv.org/pdf/2009.07701
- Kechyn et al. — *Sales forecasting using WaveNet within the framework of the Kaggle competition* (2nd place): https://arxiv.org/pdf/1803.04037.pdf
- 5th place write-up (fast.ai forum): https://forums.fast.ai/t/5th-place-solution-of-favorita-grocery-sales-forecasting/10009
- Top-3% LightGBM code: https://github.com/btrotta/kaggle-favorita
- Ceshine Lee — *[Review] Kaggle Corporación Favorita … Part II*: https://medium.com/the-artificial-impostor/review-kaggle-corporaci%C3%B3n-favorita-grocery-sales-forecasting-part-ii-680cca7f9bc5
- M5 paper noting Favorita's winner built on LightGBM: https://statmodeling.stat.columbia.edu/wp-content/uploads/2021/10/M5_accuracy_competition.pdf
