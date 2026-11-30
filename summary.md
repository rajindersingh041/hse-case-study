# Demand Forecasting — Proposal Summary
**HSE Data Science Technical Case · Challenge 2** · Rajinder Singh
*All numbers below are illustrative; the first two weeks of the project would replace them with real ones.*

---

**The idea in one line: don't replace the planners — replace the spreadsheet.**
Automate the routine forecasting, keep human judgement for the cases that need it, and measure both.

**Why this challenge.** At Zooplus I owned the outbound (customer-demand) forecast for 25+ countries and the four-month plan built on it with Sales, Marketing, Purchasing and Category Management. I was also the business stakeholder for the inbound SKU forecast, working with the technical team on accuracy improvements. I've been both the builder and the stakeholder, and this case is about winning over the stakeholders of a strong manual process.

**1. Framing and assumptions.** The forecast supports one decision: *how much to commit to buying, 8–12 weeks ahead (supplier lead time + review), per category and country.*
- **v1: category × country × week.** One working day across 300,000 products would be 0.1 seconds per product, so today's process must work at category level (~450 series). Product-level forecasting is phase 2, adding up to v1.
- Forecast (what customers want), plan (what we can get) and target (what Sales wants) are kept separate. *Headsets DE: 2,400 / 2,100 / 3,000. Forecasting the target would buy ~€36k of excess stock.*
- Assumptions are chosen so that being wrong changes settings, not the design. Each one has a week-1 check.

**2. Data.** Every input is a *signal* (customer behaviour), a *driver* (our actions: promotions, price, launches, streamers), a *constraint* (stock, suppliers) or *context* (holidays, competitors). Four rules:
- **Empty shelves hide demand.** *Consoles sold 2,000 a week while in stock 40% of the time → ~5,000 real demand.* History is corrected. Building on the smoothed-demand approach I've seen in production, the smoothed level is frozen during stock-outs, so it doesn't drift to zero.
- **No information the model couldn't have had.** A streamer deal announced after the forecast is a planner override, not a model input.
- **Two kinds of customers sit inside every number.** Loyal customers are steady and pre-order; new ones arrive on promotions, Black Friday and streamer spikes. *Headsets DE: ~1,200 of 2,000 a week are repeat; ~500 of Black Friday's +600 are new.* v1 adds aggregated customer-mix features and monitors mix drift. Phase 2 can forecast the two parts separately. No personal data reaches the model.
- **Every team's input has an owner, a deadline and a score.** Sales, Marketing, Purchasing and Category Management each know things early. Each input gets a contract (owner, format, deadline, default if missing) and is scored like the forecast, and each team gets its results back. *Streamer rule of thumb +45%; ~+7% once a launch-week outlier is removed.*

**3. EDA that scales.** An automated profile for every series: stock-out weeks, promotion share, peak share, demand pattern, difficulty, breaks, data quality. It feeds a portfolio view (value × predictability) and a review of flagged series only. *Example: 25 high-value, very variable series get planner focus; 100 low-value, predictable ones run untouched.* Each finding maps to a design decision, and the same job becomes weekly data monitoring.

**4. Features.** ~15 groups, each known on forecast day and explainable: history (last year, recent averages, stock-out corrected), calendar (country holidays, weeks to Black Friday), promotion (type, depth, supplier-funded), price, lifecycle (new-product share, successor launches), registered events, customer mix (share of repeat vs new customers, loyal pre-orders) and leading signals (search, page views).

**5. Modelling.** A ladder; each step must beat the one below: same-week-last-year → smoothing → regression with drivers → machine learning across all series. Models are **blended per series, weighted by recent accuracy at the 8–12-week distance**, with a margin before switching, to avoid noise and flip-flopping. Launches borrow from similar past launches; streamer effects are estimated cautiously. Numbers are reconciled so country and category totals add up. Output is a range, not one number. Promotion effects are controlled for season: *headsets' apparent +50% uplift is really ~+15%.*

**6. Planners in control.** Every forecast comes with a "why it moved" breakdown (baseline, season, promotion, corrections), which prevents double counting. Planners override with a reason code, and we measure whether overrides help. *Example: planners add value on launch weeks (35% → 22% error) but not on normal weeks (10% → 11%).*

**7. Validation and metrics.** Replay history week by week using only the information available at the time, scored 8–12 weeks ahead and compared with **the planners' own forecast**. Metrics:
- total units wrong (WAPE), bias, skill vs a simple benchmark;
- whether our ranges are honest;
- results by segment;
- business outcomes: stock-outs, excess stock, planner hours.

The range lets each category buy at the right risk level. *Consoles: missing a sale costs ~€60, overstock ~€5 → buy above the likely number. Annual game: €12 vs €15 → buy around it.*

**8. Production and monitoring.** Weekly batch. Every forecast is stored with its data and model version, so it can be replayed. Data checks stop the run rather than publish bad numbers. Monitoring covers data, model, adoption and business, and every alert has a defined automatic and human response, including rollback. Specifically:
- **Drift:** input and demand drift are checked against the same week last year. Drift alone gets investigated; drift plus rising error gets acted on.
- **Error:** two clocks. The 1-week error is the early warning; the 8–12-week error is the true score. Each series is judged against its own normal.
- **League table:** a weekly best/worst list ranked by euros, not %. *Consoles DE: 12% short ≈ €36k/week; Collector's AT: 60% error ≈ €0.8k.* The worst series get the work; the best move to auto-approve.
- **Business outcomes:** every error is priced in euros. Stock-outs and extra stock are checked by error band, and each stock-out is traced to forecast or supply. Retraining:
- blend weights weekly;
- model parameters monthly;
- features and models reviewed quarterly, or after big changes.

New versions go live only if they beat the current one. Override reasons feed the next improvements.

**9. Risks and trade-offs.** The biggest risk is adoption, not accuracy. Others: censored history, overstated promotion effects, late information, market shifts (new console generations), forecasts bent towards targets. Deliberate trade-offs: explainable over the last 1% of accuracy; automate the routine, not the judgement; category before product; weekly, not real-time.

**10. Rollout and value.**
- Weeks 1–2: discovery and EDA.
- Weeks 3–6: side-by-side with the spreadsheet.
- Weeks 7–10: trial in 2 categories × 2 countries against agreed pass/fail gates.
- Weeks 11–13: scale up.
- Next quarter: product level.

Value comes from fewer stock-outs, less excess stock and planner time (~8 hours → under 2 per cycle). It's measured against categories not yet switched over, not just before vs after.

**Success at 90 days: a forecast the planners defend in their own meeting.**
