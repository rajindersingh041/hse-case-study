# Predict Future Sales — 1C Company (Kaggle playground)

> **One-line takeaway:** the closest *product world* to our retailer, **video games and software**. Its hardest problem wasn't the model but **new items with no history** and a **long tail of rarely-sold products**. Exactly our launch and phase-2 challenges.

*Note on sources: this is a learning ("playground") competition attached to a Coursera course. There are no officially documented prize-winner write-ups. Everything below comes from widely shared public notebooks and write-ups, so treat it as common practice, not "what the winner did".*

## At a glance

| | |
|---|---|
| Company | 1C, a Russian software/games developer and distributor |
| Data | Daily sales Jan 2013 – Oct 2015 (34 months), **60 shops, ~22,000 items, 84 categories** (games by platform, consoles, accessories, software, music, films, gifts) |
| Target | **Monthly units per shop × item**, scored **clipped to 0–20** |
| Forecast | One month ahead (November 2015) |
| Test set | 214,200 shop × item pairs: **every** combination of 42 shops × 5,100 items, so most pairs sell 0. A noticeable share of test items **never appeared in training** (one notebook counts 363 of 5,100 entirely new; many more absent from recent months). |
| Metric | RMSE |

## Why it's relevant to us

- **Same catalogue**: games for PS/Xbox/PC, consoles, accessories. Product categories (in Russian in the original data; translated versions are shared) look like ours, e.g. "Games – PS4", "Accessories – PS4".
- **New-release dynamics**: a game sells most in its launch month, then decays.
- A huge **long tail**: most shop × item pairs sell nothing in a given month.
- **Category names carry structure** ("Games – PS4", "Games – XBOX ONE"), useful for grouping and for new items.

## What participants commonly did

1. **Build the full grid.** For every month, create *all* shop × item combinations (including zeros), not only pairs that sold. Otherwise the model never learns what "zero" looks like, and the test set is mostly zeros. (One notebook's grid had ~10.9 million rows.)
2. **Clip the target to 0–20** to match the scoring, and handle outliers (huge one-off sales, negative "sales" that are really returns).
3. **Clean shop and item data:** merge duplicate shops (same shop with slightly different names), and extract **city** from shop names and **type/platform** from category names ("Games – PS4" → type = Games, platform = PS4).
4. **Lag features:** sales 1, 2, 3, 6 and 12 months ago; price lags; "months since first sale" and "months since last sale".
5. **Mean (target) encodings, lagged:** average sales by item, by category, by shop × category, by city… always computed from *past* months only to avoid leakage.
6. **New items handled separately:** with no history, a new item can only be forecast from **what it is** (category, platform, name text, price) and **how similar new items sold**, e.g. average first-month sales of new items in that category and shop. Text features from item names (franchise words, platform, "collector's edition") helped some participants.
7. **Model:** LightGBM/XGBoost on the grid, sometimes stacked with linear models. Time-based validation: train on months ≤ 32, validate on 33.
8. **Benchmark for perspective:** "same as last month" scored ~1.17 RMSE on the public leaderboard. Good LightGBM solutions reached roughly 0.85–0.90.

## The insights

1. **Zeros must be in the data.** Forecasting only from rows where something sold massively overestimates demand.
2. **New items are a different problem from existing items.** Many participants effectively split the test set: items with history (time-series features) vs new items (attribute features only).
3. **Category and name text are your launch-forecasting tools.** "Same franchise, same platform, last year's edition" is the natural analog.
4. **Lifecycle shows up as "months since first sale".** One of the most useful features for games.
5. **The metric drove the design** (clipping at 20). In real life we wouldn't clip: the big launches *are* the business.

## What we learn → where it lands in our design

| Lesson | Our design |
|---|---|
| Games sell most at launch, then decay | Lifecycle features: weeks since launch, successor announced/released (Slides 5, 8) |
| New items need attribute-based forecasts | **Analog forecasting**: the last two editions of the football game → this year's launch estimate (Slide 9) |
| Category/platform text gives structure | Use platform, franchise, edition and price tier as attributes in phase 2; an LLM can help extract them from product names |
| Zeros matter; most pairs sell nothing | Phase 2 needs intermittent-demand methods and the "occasional/lumpy" classification (Slide 7) |
| "Months since last sale" | Combined with stock-out flags, separates **"no stock"** from **"no demand"** (Slide 6) |
| Leakage via target encodings | Every feature computed from data *known at forecast time* (Slides 6, 8) |

## Where it differs from our case

- **One month ahead**, shop × item. Our v1 is weekly at category level, 8–12 weeks ahead.
- Russia, 2013–15, physical shops; our retailer is European, multi-channel, with streamer and influencer effects.
- No promotion calendar, no stock data, no human context.
- Learning competition: no documented winners, and the leaderboard was heavily probed over the years.

## How to use it in the interview

**Say:** *"The public dataset closest to this retailer is a games and software chain. What stands out there is that the hard part was new releases and the long tail, not the model. New items could only be forecast from attributes: platform, franchise, category. That's why my launch approach borrows from similar past launches, and why the product-level work is phase 2."*

**Likely follow-up:** *"How would you forecast a brand-new game?"* → "Find analogs: previous editions of the franchise, the same platform and price tier. Scale them by pre-orders, wishlists and search. Use a wide range, and have the category manager review it. Then track how each launch compares to its analog, so the method improves every launch."

## Sources

- Competition page: https://www.kaggle.com/c/competitive-data-science-predict-future-sales
- Example end-to-end notebook (grid, lags, mean encodings, validation scheme, benchmark): https://tdody.github.io//Sales-Forecast
- Notes on new items and target clipping (summary of approaches): https://github.imc.re/Fedorov-Artem/kaggle-1C
- Additional write-ups: https://swang41.github.io/machinelearning/2021/02/01/Week4-Predict-Future-Sales.html · https://github.com/caioaao/hse-aml-final-project
