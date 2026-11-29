# Forecasting competitions — what to learn for the HSE case

Five public competitions closest to our problem: a European digital-entertainment retailer, demand forecast at category × country × week, 8–12 weeks ahead, phase 2 at product level. Each file has: the problem, what the winners did, the insights, how each lesson maps to our design, where it differs, and a line to use in the interview.

| # | Competition | Closest to our… | Winner's approach in one line | File |
|---|---|---|---|---|
| 1 | **M5 — Walmart** (2020) | Hierarchy, prices/events, ranges; phase 2 scale | 220 LightGBM models, simple average of 6 per series; +22% vs exponential smoothing, but only ~3% at product × store | [01-m5-walmart-2020.md](01-m5-walmart-2020.md) |
| 2 | **Walmart Store Sales** (2014) | **v1 itself**: weekly, department level, holiday peaks | Classical methods after pooling across stores (SVD) and aligning holidays; "same week last year, adjusted" only 4% behind | [02-walmart-store-sales-2014.md](02-walmart-store-sales-2014.md) |
| 3 | **Rossmann** (2015) | Promotions + holidays, 6-week horizon, Germany | XGBoost won on features: recent stats, "days until/after event" counters, linear trend model | [03-rossmann-2015.md](03-rossmann-2015.md) |
| 4 | **Favorita** (2018) | Product × store scale; known-future promotions | LightGBM + NNs, **one model per forecast day**, rolling stats, only recent months | [04-favorita-2018.md](04-favorita-2018.md) |
| 5 | **Predict Future Sales — 1C** (playground) | **Same product world**: games, consoles, accessories | Full shop × item grid with zeros, lags, lagged mean encodings; new items forecast from attributes | [05-predict-future-sales-1c.md](05-predict-future-sales-1c.md) |

## The cross-cutting lessons

1. **The shape of the data decides the winner, not fashion.**
   - Weekly, aggregated, smooth data → classical methods won (Walmart 2014).
   - Many noisy, related, promotion-driven series → gradient boosting won (Rossmann, Favorita, M5).
   - In M5, the ML advantage fell from ~40% at the total level to ~3% at product × store.

   → v1 runs both on our ladder and lets the backtest decide.
2. **Simple baselines are strong.** In M5 only **7.5%** of 5,507 teams beat exponential smoothing. In Walmart 2014, "same week last year, adjusted" was within 4% of the winner.
3. **Features > algorithms.** Recent statistics, "days to/after event" counters, prices and promotions (Rossmann, M5). External macro/weather variables rarely helped (Walmart, Rossmann).
4. **Known-future information is gold.** Planned promotions (Favorita), prices and events (M5). For us: a structured promotion/launch/streamer calendar.
5. **Train for the forecast distance.** One model per horizon (Favorita; M5 4th place); "month-ahead models" (Rossmann).
6. **Borrow strength across series.** SVD across stores (Walmart), global models (M5: all top 50).
7. **Simple averages of a few models win.** M5 winner: equal-weight average of 6. Combinations beat their parts.
8. **Calendar alignment is make-or-break.** All of Walmart's top 8 lined up holidays year to year. For us: Black Friday, Easter, country school holidays.
9. **Align detailed forecasts with the totals.** M5's 2nd and 5th places used multipliers to match higher-level trends, a form of reconciliation.
10. **Validation discipline.** Holdouts as long as the horizon, several rolling windows, and checking stability, not just accuracy. Many M5 teams couldn't identify their own best submission.
11. **The single best model is often enough.** The Walmart winner's single model would have won. Rossmann's single models were close to the ensemble. Every extra model is maintenance.
12. **New items and the long tail are their own problems** (1C): attributes, analogs, and zeros in the training data.

## Where competitions mislead (say this; it shows seniority)

- Clean data handed over. In reality, stock-out flags and promotion calendars are most of the work.
- One metric, one horizon. Real value is measured in money and adoption.
- No explainability requirement, no planners, no overrides.
- Big ensembles and leaderboard tricks (e.g. correction multipliers tuned to the public leaderboard) don't survive production.
- Static data: no drift, retraining, or regime change (new console generations).
- Promotions are "features", not causal effects. "Should we discount?" is Challenge 3.

## Honourable mentions (not written up)

| Competition | Why it's interesting for us |
|---|---|
| **Recruit Restaurant Visitor Forecasting** (Kaggle, 2018) | **Reservations** were a leading indicator, the equivalent of our **pre-orders and wishlists**. Also a clever holiday trick: treat a rare holiday as a Saturday, and the days around it as Friday/Monday, to learn from little data |
| **Rohlik Orders Forecasting** (Kaggle, 2024) | Daily **orders per warehouse** across CZ, DE, AT, HU, RO: the **outbound** forecasting you owned at Zooplus |
| **VN2 Inventory Planning** (2025, not Kaggle) | Scored on **cost** (lost sales + holding), not error. Winner: global CatBoost forecast + cost-aware ordering policy with stock-out-aware features. Exactly our "judge by the decision" point |
| **Wikipedia Web Traffic** (Kaggle, 2017) | Neural networks (seq2seq) won when data was huge and had no useful external variables: the opposite conditions to ours |

## Main sources

- Makridakis et al. — M5 Accuracy results paper: https://statmodeling.stat.columbia.edu/wp-content/uploads/2021/10/M5_accuracy_competition.pdf
- Bojer & Meldgaard — *Kaggle forecasting competitions: An overlooked learning opportunity* (IJF 2021): https://arxiv.org/pdf/2009.07701
- Rossmann winner's documentation: https://storage.googleapis.com/kaggle-forum-message-attachments/102102/3454/Rossmann_nr1_doc.pdf
- Walmart 2014 winner's code: https://github.com/davidthaler/Walmart_competition_code
- VN2 winner report: https://arxiv.org/abs/2601.18919
