# Demand Forecasting for a European Digital-Entertainment Retailer
### HSE Data Science Technical Case — Challenge 2
Rajinder Singh · Text presentation + defence notes for a 90-minute panel

---

## How to use this document

| Part | What it is | When you use it |
|---|---|---|
| **A. The talk** (slides 1–13) | What you present. Each slide has a *message*, the *content*, the *reasoning*, and *alternatives considered*. | First ~20–25 min |
| **B. Assumption register** | Every assumption, why it is reasonable, what changes if it is wrong, how to validate it. | When asked "why did you assume X?" |
| **C. Decision log** | Each design choice vs. the alternatives, and what would change your mind. | When asked "why not Y?" |
| **D. What else I could have shown** | Deliberate omissions and why. | "What would you add with more time?" |
| **E. Counter-question bank** | ~50 likely questions with short answers. | The remaining ~60 min |
| **F. Numbers & formulas to carry** | Sizing, newsvendor, metric definitions. | When they push on specifics |
| **G. Methods cheat-sheet** | One-paragraph explanations of methods named in the talk. | When they ask you to go deep |

**Suggested 90-minute split:** 20–25 min talk → 60–65 min discussion → 5 min your questions to them.
**Answer pattern for every question:** headline (1 sentence) → reason (1–2 sentences) → what would change my mind (1 sentence) → stop.

---

# PART A — THE TALK

---

## Slide 1 — The one-line thesis

> **Don't replace the planners. Replace the spreadsheet.**
> Automate the mechanics of forecasting, keep the human judgement, and make both measurable.

The brief asks for something *faster, more scalable, easier to evaluate, and trustworthy*. Three of those four are not modelling problems. They are process, data and evaluation problems. So the design is:

1. A **statistical baseline** generated automatically (fast, scalable).
2. The planners' **tacit context captured as structured inputs** (trustworthy, scalable).
3. **Human overrides that are logged and scored**, not suppressed (trustworthy, evaluable).
4. **Every forecast stored and backtested against the current manual forecast** (evaluable).

**Speaker note:** Say this in the first 60 seconds. Everything after is evidence for it.

---

## Slide 2 — Why I chose Challenge 2

**Message:** I chose the one where I can speak from failure modes I have seen, not theory — and where the hardest part is the part the brief emphasises: adoption.

- At Zooplus I owned outbound demand forecasting (country × day, horizons 4 weeks to 2 years) and turned it into a four-month plan with Sales, Marketing, Purchasing and Category Management. I worked alongside the article-level forecasting that fed purchasing (lead-time horizons, MOQ, supplier allocation).
- The case describes a transition I have lived: a **good** manual process being asked to scale without losing its context.

**Why not the others (be fair to them — the panel may own them):**

| Challenge | What makes it interesting | Why I didn't pick it |
|---|---|---|
| 1. Customer valuation | Really a *targeting* problem disguised as a prediction problem: the model predicts who buys, marketing needs who is *persuadable* → uplift modelling. Plus cold-start customers. | Good problem; I'd be reasoning more from theory than from ownership. |
| 3. Pricing / causality | Hardest statistically: discount assignment is confounded (overstock, supplier funding, streamer events). Needs experiments / DML / quasi-experiments. | Requires business willingness to randomise prices; less of my direct experience. |
| **2. Demand forecasting** | Problem is half technical, half organisational. Incumbent is strong. | **Chosen:** I've owned both the model and the adoption problem. |

**Bridge sentence:** "All three challenges share one root issue — confounded, non-random business actions (discounts, campaigns, stock). I'll show where that shows up in forecasting too (promo endogeneity, stockout censoring)."

---

## Slide 3 — Reading the brief: what it says, and what it doesn't

**Message:** The brief is ambiguous on purpose. I list what is given, what is missing, and the assumption I make for each.

**Given:**
- No forecasting model in production. Manual spreadsheets, ~1 working day per cycle.
- Inputs from Sales, Marketing, Purchasing, Category Management.
- Context includes promotions, launches, stock availability, supplier constraints, streamer events, market behaviour.
- The process **performs well**; planners are proud and skeptical of black boxes.
- Planners often have **siloed information before it reaches central systems**.
- Data in a warehouse; data engineers and a PM available.

**Missing → my assumption (details in Part B):**

| Missing | Assumption | One-line reason |
|---|---|---|
| Grain of the forecast | Category × country × week | One working day across a large catalogue only works at aggregate grain |
| Who consumes it | Purchasing / open-to-buy | Brief mentions supplier constraints and stock availability — only relevant if the forecast drives buying |
| Horizon | 8–12 weeks (= lead time + review period) | That's the commitment window purchasing needs |
| Cycle | Weekly (maybe fortnightly) | Retail promo calendars and buying run weekly |
| How "performs well" is measured | It isn't, formally | No model in production ⇒ almost certainly no stored, scored forecasts |
| Stock-out history | Exists in WMS but imperfect | Every retailer has availability data; quality varies |

**Speaker note:** "If any of these is wrong, the architecture survives — the *parameters* change. I'll validate them in week one." Then offer: "Happy to be corrected — if you tell me the real grain, I'll adapt live."

---

## Slide 4 — Framing: the decision, not the prediction

**Message:** A forecast is only valuable through the decision it changes. Here that decision is **how much to commit, 8–12 weeks ahead, by category and country.**

**Three numbers that must not be confused** (this is a common source of planner distrust):

| Number | Meaning | Who owns it |
|---|---|---|
| **Forecast** | Unconstrained expected demand (with uncertainty) | Data science + planners |
| **Plan** | Forecast made feasible against stock, supplier, budget constraints | Planning / purchasing |
| **Target** | What the business wants to happen | Sales / leadership |

If the target leaks into the forecast, bias becomes invisible. Keeping them separate is a design decision, not a nicety.

**Scope:**
- **v1:** category × country × week, 8–12 weeks, unconstrained demand with quantiles.
- **Phase 2:** SKU × country × week, horizon per SKU set by supplier lead time; reconciled to v1.
- **Non-goals v1:** price optimisation (Challenge 3), SKU-level purchase orders, automating the planning meeting.

**Success criteria — the brief's four words, made measurable:**

| Brief says | Measured as |
|---|---|
| Faster | Planner time per cycle: ~1 day → < 2 hours. Baseline generated overnight. |
| More scalable | New country/category = data onboarding, not a new spreadsheet. Planner hours flat as coverage grows. |
| Easier to evaluate | 100% of forecasts (model *and* human) stored with inputs and scored out of sample. |
| Trustworthy | Every number has a driver breakdown; override with reason code; override accuracy published. |

**Alternatives considered:**
- *Frame as "maximise accuracy"* → rejected: accuracy is a means; a 10% more accurate forecast that is ignored is worth zero.
- *Frame as inventory optimisation end-to-end* → rejected for v1: too big, couples us to replenishment systems before we've earned trust. Natural phase 3.

---

## Slide 5 — What makes *this* retailer hard

**Message:** The catalogue — not the algorithm — sets the difficulty. Four domain features drive the design.

1. **Product lifecycle and successors.** Annual franchises (e.g. a yearly football game) and hardware generations mean the predecessor's demand collapses when the successor launches. A top seller can become long-tail within weeks. Lifecycle features (weeks since launch, successor announced/released) are mandatory.
2. **A shifting head.** Pareto still holds (~20% of products drive ~80% of demand), but *which* 20% changes with launches, promotions and streamers. A model tuned on last year's head is wrong this year → forecast at category grain first, where the shifting head is averaged out.
3. **Events are heterogeneous and heavy-tailed.**
   - Promotions differ by mechanic, depth, channel, funding (20% off a console ≠ 20% off a cable).
   - Launches have no history of their own.
   - Streamer events are sparse, high-variance and often announced late.
4. **Supply constraints censor history.** Hardware in this sector has had long supply shortages (e.g. console and GPU shortages 2020–22). Sales during those periods measure *supply*, not demand. Train on them naively and the model learns to under-forecast exactly when demand is hottest.

Plus: country-specific holidays/school calendars, Black Friday/Christmas peak, multiple channels (web, marketplace, stores, B2B).

**Speaker note:** "Most forecasting projects fail on censoring, events and context — not on the choice between XGBoost and ARIMA."

---

## Slide 6 — Data and features

**Message:** Every input has one of four roles, and the role decides how it may enter the model.

| Role | Examples | How it's used | Trap to avoid |
|---|---|---|---|
| **Signal** (observed behaviour) | orders, units, traffic, PDP views, search, wishlists, pre-orders | Lags, leading indicators | Signals that arrive too late |
| **Driver** (planned action) | promo calendar, price, launches, streamer events, campaigns | Regressors / uplift features | Drivers are *chosen because* demand is expected → endogeneity |
| **Constraint** (what limited sales) | stock-outs, allocation, MOQ, inbound ETAs | Uncensor history; feasibility of plan | Using it as a demand driver |
| **Context** | holidays, school terms, paydays, competitor prices, market trends | Seasonality, adjustments | Overfitting local holidays |

**Two rules I would state up front:**

1. **Constraints are not drivers.** A stock-out explains why *sales* were low, not why *demand* was low.
2. **The latency rule.** If an input is not known at the time the forecast is produced, it *cannot* be a feature — it can only be a planner override. This keeps backtests honest and is the honest answer to "streamer events are announced late".

**Handling censored history (v1 grain):**
- Flag weeks where in-stock rate < threshold (e.g. 90%).
- Options, in order of sophistication: (a) exclude/down-weight those weeks; (b) scale sales by in-stock rate to estimate latent demand; (c) censored-likelihood (Tobit-style) model. Start with (a)/(b), validate on periods with good availability.

**Data asks to data engineering (prioritised by lift ÷ cost):**
1. Availability/stock-out flags at forecast grain — *without these, history is unreliable.*
2. Promo calendar as structured fields (mechanic, depth, duration, channel, funding).
3. Launch calendar as a feed, not a slide deck.
4. Streamer/influencer event registry (date, creator tier, platform, product mapping).
5. Web analytics aggregated to category × country × day.
6. **Planner override log with reason codes** — this becomes both a feature source and an evaluation set.
7. Competitor price feed (nice to have).

**Alternative considered:** use every available column and let the model sort it out → rejected: leakage risk, no explainability, and the planners can't reason about it.

---

## Slide 7 — Modelling: a ladder, not a leap

**Message:** Deliberately simple in v1. At a few hundred to low-thousand aggregate series, accuracy comes from clean features, censoring and honest evaluation — not model capacity. Simplicity is also an adoption feature.

**The ladder (each rung must beat the one below in backtest to be used):**

| Rung | Model | Purpose |
|---|---|---|
| 0 | Seasonal naive, same-week-last-year | Floor. If we can't beat this, stop. |
| 1 | ETS / Theta per series | Strong classical benchmark |
| 2 | **Dynamic regression (regression + ARIMA errors) per series family** | Main candidate: interpretable coefficients for promo, price, lifecycle, calendar |
| 3 | **Global gradient boosting (LightGBM) across all series** | Main challenger: learns interactions, shares strength across thin series |
| 4 | Zero-shot foundation model (e.g. Chronos/TimesFM) | Cheap benchmark only — tells us if we're leaving accuracy on the table |
| ★ | The current manual forecast | The benchmark that actually matters |

Choose per series family by backtest; possibly a simple ensemble (median of rungs 2–3), which is robust and still explainable via component contributions.

**Events:**
- **Promotions:** decompose baseline + uplift. Estimate uplift by promo type × category with controls for season, price, availability. State the endogeneity plainly: naive uplift is biased upward. v1 controls and backtests; for high-spend categories, phase 2 uses quasi-experimental designs (diff-in-diff, synthetic control) or consumes Challenge 3's causal elasticities.
- **Launches:** analog forecasting (match on platform, franchise, price tier, prior instalment), plus pre-orders and search as leading indicators. Wider intervals in launch weeks.
- **Streamers:** pool events by creator tier/platform, estimate average lift with shrinkage toward zero; don't fit one parameter per event. Late events → structured override.
- **Successor cannibalisation:** lifecycle features at category level; at SKU level (phase 2), explicit predecessor/successor mapping.

**Hierarchy & reconciliation:** category × country → country total, and → European category total. Reconcile with MinT (or bottom-up where series are stable, top-down where thin). *The planner's number and finance's number must be the same number.*

**Uncertainty:** publish quantiles (P10/P50/P90), not a point. Purchasing commits against a service level, i.e. a quantile. Calibrate intervals with conformal methods on backtest residuals if model intervals are off.

**Where "AI" genuinely fits (leadership wants it — so say where it helps, not where it decorates):**
- **LLM-assisted context capture:** streamer emails, agency decks and supplier notes are unstructured. An LLM extracts a *draft* structured event (date, product, creator, expected reach); a planner confirms it. This attacks the real bottleneck — siloed, late context — instead of the model.
- Global ML at SKU scale in phase 2 (hundreds of thousands of intermittent series, cold start).

**Alternatives rejected for v1:** deep learning (DeepAR, TFT, N-BEATS) — too few series to benefit, hard to explain in a planning meeting; Prophet as primary — fine as a benchmark, but weak with many interacting regressors and poor interval calibration in my experience; one global model for everything — kept as a *challenger*, not imposed.

---

## Slide 8 — Human in the loop, by design

**Message:** The planners' edge is early, siloed context. Don't try to out-model it — **instrument it.**

**Weekly workflow:**
1. Overnight: data refresh → model forecast with driver breakdown (baseline, seasonality, promo, launch, price, availability, residual).
2. Planner review (target < 2 h): accept, or override with **reason code + magnitude + expiry**.
3. Planning meeting discusses *exceptions only* (largest deltas, largest uncertainty, largest overrides).
4. Both numbers stored: model forecast and final forecast.

**Why the driver breakdown matters:** it prevents *double counting* — a planner adds +30% for a promotion the model has already included. Without the decomposition, overrides silently double the uplift.

**Forecast Value Added (FVA):** measure accuracy at each step — naive → model → planner-adjusted. Then:
- Planners consistently beat the model in a segment → it's a **feature gap**; we go capture that information.
- Planners consistently lose in a segment → **evidence**, not politics, for reducing manual touches there.

**Risks in this design and how I handle them:**
- *Anchoring:* planners anchor to the model number. Mitigation: track override direction and size; occasional blind forecasts in shadow mode.
- *Override fatigue / rubber-stamping:* track override rate; if it goes to zero, check engagement, not just accuracy.
- *Incentives:* if a team is rewarded for hitting a target, its forecast will drift to the target. Measure bias per team; keep forecast ≠ target.

---

## Slide 9 — Validation and metrics

**Message:** The evaluation must mirror the decision: rolling origin, at the decision horizon, against the human forecast, scored on business outcomes as well as error.

**Backtest design:**
- **Rolling origin:** at each historical forecast date, train only on data available then; forecast the full 8–12 weeks. No random splits.
- **Information-time correctness:** features as they were known at that date (feature availability log). A promo that was planned later must not appear.
- **Score at the horizon the business uses** (e.g. week 8–12 ahead), not one step ahead.
- Final hold-out period untouched until the end, to avoid tuning to the backtest.

**Benchmarks:** seasonal naive, same-week-last-year, **and the manual forecast.** If old spreadsheets exist, reconstruct historical manual forecasts; if not, capture them prospectively from week one. (Caveat: the human forecast may have used later information — compare at equal information cut-off where possible.)

**Metric stack:**

| Layer | Metric | Why this one |
|---|---|---|
| Accuracy | **WAPE** (volume-weighted) | Interpretable in units; robust where MAPE explodes on low volumes |
| Bias | Mean signed error / tracking signal | Systematic over/under-forecasting costs more than noise |
| Skill | **MASE** vs seasonal naive; **FVA** vs manual | Proves value added, not activity |
| Uncertainty | Pinball loss; P80/P90 interval coverage | Commitments depend on the tail |
| Segments | WAPE & bias by country, category, promo weeks, launch weeks | Averages hide the failures that matter |
| Business | Stock-outs on promoted/launch items, excess & obsolescence, service level, weeks of cover | The actual objective |
| Adoption | Override rate, override accuracy, planner hours | Trust is measurable |

**Why not MAPE / RMSE?** MAPE is undefined at zero and over-penalises low-volume series; RMSE is scale-dependent and dominated by the largest categories. WAPE + bias + MASE covers volume, direction and skill.

**Cost asymmetry (newsvendor):** under- and over-forecasting don't cost the same, and it differs by category:
- Consoles: thin margin but high cost of a lost sale (customer goes elsewhere, loses attach sales of games/accessories); low obsolescence until next generation → plan at a higher quantile.
- Games: price decays fast after launch; overstock becomes markdowns → lower quantile.
Critical ratio = Cu / (Cu + Co) → the quantile purchasing should commit at. This is *why* we publish quantiles.

**Acceptance gates (illustrative — agree with business before launch):**
- FVA ≥ 0 vs manual in ≥ 70% of category × country series.
- No country worse than manual by > 5% WAPE.
- P80 interval coverage between 75% and 85%.
- No increase in stock-out rate during champion–challenger.

---

## Slide 10 — Production and monitoring

**Message:** Weekly batch is enough. The hard production problem is reproducibility and data quality, not latency.

**Architecture:**
Warehouse sources → ELT → feature tables (with as-of timestamps) → training & backtest → forecast run → planning UI (forecast + drivers + override form) → override & forecast store → evaluation job → dashboards.

**Engineering principles:**
- **Reproducible:** every forecast stored with data snapshot, feature version, model version, parameters. Any past forecast can be re-run and explained.
- **Weekly batch**, orchestrated (e.g. Airflow/Dagster), with data-quality checks that *block* the run (missing weeks, promo coding errors, availability feed lag).
- **Fallback:** if the run fails or data is incomplete, publish the last good forecast + seasonal naive with a visible warning. Never publish silently degraded numbers.
- **Retraining:** monthly, or on regime change (new console generation, new country, taxonomy change).

**Monitoring, four layers:**

| Layer | What |
|---|---|
| Data | freshness, completeness, schema/taxonomy changes, availability feed lag |
| Model | error & bias by segment, interval coverage, feature drift |
| Adoption | override rate and accuracy, active planners, time-to-plan |
| Business | stock-outs, excess, markdown/clearance, service level |

**Alternatives considered:** real-time/daily forecasting → rejected: no decision at 8–12 weeks needs it; adds cost and failure modes. Buying a forecasting suite → possible for the planning UI and orchestration, but the context schema and evaluation are the differentiator, so I would build that layer.

---

## Slide 11 — Risks and trade-offs

| Risk | Likelihood / impact | Mitigation |
|---|---|---|
| Planners bypass the model | High / high | Co-design inputs; shadow mode; driver breakdown; scored overrides |
| Late event intelligence | High / medium | Latency rule → structured override; LLM-assisted capture |
| Censored history | High / high | Availability flags; latent-demand adjustment |
| Promo endogeneity | High / medium | Controls in v1; causal designs/Challenge-3 elasticities later |
| Regime change (new console generation, shortages) | Medium / high | Analogs, wider intervals, mandatory manual review |
| Feedback loop (forecast → stock → sales → forecast) | Medium / medium | Uncensoring; holdouts; don't train on our own constrained outcomes blindly |
| Taxonomy / hierarchy churn | Medium / medium | Versioned mappings; reconciliation tests |
| Incentive misalignment (forecast ≈ target) | Medium / high | Separate forecast/plan/target; bias by team |
| Over-engineering | Medium / medium | Ladder approach; explicit deferrals |

**Explicit trade-offs I'm making:**
- **Accuracy vs explainability** → explainable in v1; earn accuracy through features, not opacity.
- **Automation vs control** → automate mechanics, keep judgement.
- **Granularity vs reliability** → aggregate first, SKU where data supports it.
- **Speed vs rigour** → weekly batch.
- **Point vs distribution** → distribution, so the business chooses its service level.

---

## Slide 12 — Rollout: first 90 days and beyond

| Phase | Weeks | What happens | Exit gate |
|---|---|---|---|
| 0. Discovery & baseline | 1–2 | Validate assumptions (grain, consumer, horizon, data); sit in a planning cycle; reconstruct last cycles' manual forecasts | Assumptions confirmed; data audit done |
| 1. Shadow | 3–6 | Model runs alongside manual; no decisions change; planners review drivers | Planners can explain the model's number |
| 2. Champion–challenger | 7–10 | 2 categories × 2 countries; planners accept/override; KPIs tracked | Gates on Slide 9 met |
| 3. Scale | 11–13 | Expand coverage; formal override workflow; training | Adoption + accuracy gates met |
| 4. Phase 2 (next quarter+) | — | SKU × week for purchasing, reconciled to v1 | Feasible plans at SKU grain |

**Team:** 2 data scientists, 2 data engineers, PM, and the **planning lead as co-owner** (design partner, not a stakeholder to manage).

**Change management:** "The model proposes, the planner disposes." Make planners the heroes of the cases they catch. Never surprise them in a meeting with a number they haven't seen.

**Stop condition:** if shadow mode can't beat the manual forecast after a full cycle, re-scope to where it does work rather than force adoption.

**Measuring impact honestly:** champion–challenger by category × country isn't randomised. Use staggered rollout and compare treated vs untreated segments over time (diff-in-diff on stock-outs/excess), not just before-vs-after.

---

## Slide 13 — Close: three things to remember

1. **The incumbent is good — and the design respects that.** Replace the mechanics, not the judgement.
2. **Three technical points carry the solution:** stock-out censoring, the latency rule, promotion endogeneity.
3. **Success is adoption, measured** — FVA against the manual forecast and business KPIs, not a benchmark score.

*"At 90 days, the deliverable is a forecast the planners defend in their own meeting."*

---
---

# PART B — ASSUMPTION REGISTER

For each: **why I assumed it → what changes if it's wrong → how I validate it.**

| # | Assumption | Why it's reasonable | If wrong | How to validate |
|---|---|---|---|---|
| A1 | Manual forecast is at **category × country** grain | One working day across a large catalogue (hundreds of thousands of SKUs) is impossible at SKU grain; the decision cadence must be aggregate | If they forecast top-N SKUs manually: v1 becomes "aggregate + top-N SKUs", same architecture | Sit in one planning cycle; look at the spreadsheet |
| A2 | Consumer is **purchasing / open-to-buy** | Brief mentions supplier constraints and stock availability — only matter if the forecast drives commitments | If finance/S&OP: horizon lengthens, monthly grain, same reconciliation logic | Ask PM: "Which decision changes when this number changes?" |
| A3 | Horizon **8–12 weeks** | = typical supplier lead time + review period for electronics/games in Europe | Longer lead times (Asia sea freight ~12–16 wks) → extend horizon; architecture unchanged | Lead-time distribution from ERP |
| A4 | **Weekly** cycle | Retail promo calendars and buying run weekly; "one full working day" per cycle fits a weekly/fortnightly rhythm | Monthly → fewer points, but same design | Ask planning team |
| A5 | **No formal measurement** of manual accuracy | No model in production; spreadsheets rarely archived with versions | If they do measure: great — instant benchmark | Ask for past forecasts |
| A6 | **History is censored** by stock-outs | Electronics/console shortages are common; every retailer has stock-outs | If availability ~100%: skip uncensoring step | In-stock rate by category × week from WMS |
| A7 | **Late, siloed event info materially moves demand** | Brief says so explicitly (streamers, influencer campaigns) | If effects are small: simpler model, less override machinery | Event study on past streamer events with known dates |
| A8 | **A few years of clean weekly history** exist | Large established retailer, data warehouse | If short/taxonomy broke: more pooling, analogs, shorter backtest | Data audit week 1 |
| A9 | Promotions are **planned ≥ 2–4 weeks ahead** | Typical promo planning cycle; supplier-funded promos negotiated in advance | If ad hoc: promos become overrides, not features | Promo calendar timestamps |
| A10 | The planning team **wants to keep control** | Brief: "skeptical of replacing a strong human process" | — | — this is a given, design around it |
| A11 | Total demand modelled across **channels combined** in v1 | Purchasing buys stock regardless of channel | If marketplace is drop-ship (no own stock): exclude it from the purchasing forecast | Channel/fulfilment mix |
| A12 | Returns are netted or handled separately | Returns rates in electronics are material, especially online | If high & variable: separate returns forecast | Returns by category |

**Line to use:** "I tried to make assumptions that change *parameters*, not *architecture*. That's deliberate — it means being wrong about them is cheap."

---

# PART C — DECISION LOG (choice vs alternatives)

| Decision | Chosen | Alternatives | Why chosen | What would change my mind |
|---|---|---|---|---|
| Challenge | 2 Forecasting | 1 Valuation, 3 Pricing | Owned it end-to-end; adoption is the crux | — |
| Grain | Category × country × week | SKU × store/day; country only | Matches today's decision; tractable; shifting head averages out; cannibalisation internalised | Purchasing needs SKU now and manual process is top-N SKU |
| Horizon | 8–12 wks | 1–4 wks; 12 months | Commitment window | Real lead times |
| Time bucket | Week | Day; month | Decision cadence; daily adds noise | Daily replenishment use-case |
| Model class | Dynamic regression + global GBM, chosen by backtest | Deep learning; Prophet; pure ARIMA; foundation models | Few series; explainability; strong in practice (M5 winners were GBM) | SKU scale; foundation models clearly win in backtest with covariates |
| Local vs global | Both, compete | Only one | Global shares strength on thin series; local is more explainable | Backtest result |
| Output | Quantiles | Point forecast | Service-level decisions need tails | — |
| Interval method | Model-based + conformal calibration | Bootstrap only | Calibrated coverage is measurable | — |
| Reconciliation | MinT / bottom-up / top-down by level | No reconciliation | One number for planning and finance | — |
| Human role | Override with reason, scored | Full automation; model as advisory only | Tacit context; accountability; adoption | Override FVA consistently negative in a segment → reduce touches there |
| Promo effect | Controlled regression + causal later | Naive uplift; full causal model in v1 | Pragmatic; causal is Challenge 3 territory | Large discount spend at stake early |
| Late events | Latency rule → override | Force as feature | Honest backtests | Event registry becomes timely |
| Rollout | Shadow → champion–challenger → scale | Big-bang | Trust earned by comparison | Low-risk subset could go live faster |
| Build/buy | Build forecast + context layer; buy commodity | Buy suite | Differentiator is schema + evaluation | Suite already encodes promo/launch logic |
| AI/LLM use | Context extraction with human confirm | LLM forecasting the numbers | LLMs are good at structuring text, not at calibrated numeric forecasting | — |

---

# PART D — WHAT ELSE I COULD HAVE SHOWN (and why I didn't)

Be ready to say: "I chose depth on framing, evaluation and adoption over breadth. Here's what I'd add next."

1. **A working prototype on public data** (e.g. M5/Walmart or a Kaggle retail dataset) showing the ladder, rolling-origin backtest and FVA chart. *Why not:* the panel cares about reasoning on *their* problem; a public-data demo risks looking like the answer is the model.
2. **An ROI / business case with numbers.** *Why not:* no baseline; any number would be invented. I'd show the *formula* (planner hours + stock-out reduction × margin + excess reduction × holding/markdown cost) — see Part F.
3. **A mock-up of the planner UI** (forecast, driver waterfall, override form, exception list). Would make the trust story concrete.
4. **The override data model** (fields: series, week, model value, final value, reason code, author, timestamp, expiry, linked event).
5. **A data-quality audit plan** with specific checks per source.
6. **Inventory optimisation link:** how quantiles map to safety stock and reorder points (phase 3).
7. **Event-study design for streamer effects:** pre/post with matched control categories.
8. **SKU-level design in detail:** intermittent demand (Croston/TSB), new-product analogs, predecessor/successor mapping, reconciliation to v1.
9. **Explicit link to Challenges 1 & 3:** Challenge 3's elasticities feed promo uplift here; Challenge 1's customer segments could become demand drivers (e.g. share of loyal customers in a category).
10. **Governance & privacy:** aggregate demand has little personal data; LLM extraction of emails needs EU-hosted models, access controls, and no training on internal data without approval.
11. **Scenario planning:** "what if we run this promo / the launch slips 2 weeks?" — the driver-based model supports this cheaply and is a big trust win with planners.

---

# PART E — COUNTER-QUESTION BANK

## E1. Choice & framing

**Q: Why Challenge 2 and not 1 or 3?**
I've owned this problem — modelling and adoption. 1 is really an uplift/targeting problem; 3 is causal inference with confounded discounts. Both good; here I can speak from experience, and the brief's hardest requirement — trust from a team with a good process — is something I've done.

**Q: If the human process performs well, why change it at all?**
Because "performs well" today means *nobody has measured it*, it costs a day per cycle, scales linearly with headcount, and leaves with the people who run it. The goal isn't to beat the planners; it's to make the process faster, measurable and resilient — and free their time for the judgement calls.

**Q: How do you know the planners are good?**
I don't, yet — neither do they, formally. First step: reconstruct past forecasts from archived spreadsheets, or capture them prospectively, and score them. That's also the benchmark the model has to beat.

**Q: Isn't this just "build a forecasting model"? What's senior about it?**
The model is the easy 30%. The senior parts are: choosing the decision and grain, treating sales ≠ demand, keeping backtests information-time correct, designing for overrides, and measuring adoption.

**Q: Leadership wants AI. Where's the AI?**
In three places where it earns its place: global ML models as challengers; LLM-assisted extraction of streamer/supplier context into structured events; and SKU-scale ML in phase 2. I'd resist AI as decoration — a black box would kill adoption, which is the brief's explicit risk.

**Q: Why not ask an LLM to forecast?**
LLMs are not calibrated numeric forecasters, and they're hard to backtest reproducibly. Use them for what they're good at: turning unstructured text into structured inputs, with human confirmation.

## E2. Scope & grain

**Q: Purchasing buys SKUs. What use is a category-level forecast?**
It sets the envelope — open-to-buy budget, warehouse capacity, supplier negotiations — and it's where today's decision is made. In the interim, SKU allocation can use recent shares within category. Phase 2 builds SKU forecasts reconciled to this envelope. Starting at SKU would delay first value by months and risk credibility.

**Q: Why 8–12 weeks?**
It's lead time plus review period — the window where a commitment is made. It's a parameter, not a principle; I'd set it from the actual lead-time distribution.

**Q: Why weekly not daily?**
No decision in an 8–12 week commitment needs daily; daily adds noise and day-of-week complexity. Daily matters for warehouse staffing — a different use case.

**Q: What about multiple channels?**
v1 forecasts total demand fulfilled from own stock, with channel mix as a feature. If marketplace is drop-ship, it's excluded from the purchasing forecast. Channel-level forecasts come when a decision needs them (e.g. channel-specific promos).

**Q: B2B / key accounts?**
Lumpy and relationship-driven — usually a separate stream with sales input, added on top. Mixing them into the retail series inflates variance.

## E3. Data & features

**Q: How do you handle stock-outs, concretely?**
Flag weeks with in-stock rate below a threshold. Then exclude/down-weight them, or estimate latent demand by scaling sales by availability, or use a censored likelihood. Validate on well-stocked periods. Skip this and the model learns "we sell nothing when we have nothing" — the most common silent failure in retail forecasting.

**Q: What if availability data is unreliable?**
Proxy it: zero-sales weeks for normally-selling items, inbound PO timing, product-page "out of stock" events from web analytics. And make fixing availability data the first data-engineering ask — it's the highest-value input.

**Q: Streamer events are announced late. Doesn't that break the model?**
No — the latency rule. Known in time → feature (average lift by creator tier, shrunk). Known late → structured override with reason, magnitude and expiry. Overrides are scored, so we learn which events matter and can push for earlier capture.

**Q: How do you estimate a streamer effect with so few events?**
Pool by tier/platform/category, use a hierarchical (shrinkage) estimate, and accept wide intervals. Event-study design with control categories to separate the streamer from coincident promos.

**Q: How do you avoid leakage?**
Feature-availability log with as-of timestamps; backtests use features *as known at the decision date*; future promo plans that were added later are excluded. Leakage is the #1 reason backtests look great and production disappoints.

**Q: What leading indicators would you use?**
Pre-orders, wishlists, search volume, product-page views, traffic. Cheap and timely. Validate that their lead time is long enough to help at 8–12 weeks — many only help at 1–4 weeks.

**Q: Competitor prices?**
Useful context, especially for hardware. If scraping exists, use a price-index feature; if not, it's a data request, not a blocker.

## E4. Modelling

**Q: Why not deep learning?**
At a few hundred aggregate series with a few years of weekly history, deep models don't have enough data to beat good classical/GBM approaches, and they're hard to explain in a planning meeting. Where DL can help — very many series — is phase 2, and even there GBM often wins.

**Q: Why not just a global LightGBM from day one?**
It's a fair choice — it's my main challenger. I don't *impose* it because per-family dynamic regression gives interpretable coefficients that help early trust. The backtest decides; I'd be happy if GBM wins.

**Q: Why not Prophet?**
Fine as a benchmark. As primary it tends to struggle with many interacting regressors and gives poorly calibrated intervals. It also doesn't solve hierarchy or censoring.

**Q: What about foundation models (Chronos, TimesFM, Moirai)?**
Cheap zero-shot benchmark — worth running. Limits: covariate handling (promos, launches) and explainability. If they win the backtest on baseline, I'd use them as the baseline component and keep explicit event uplift on top.

**Q: How do you forecast a console launch with no history?**
Analogs (previous generation, same platform/franchise, price tier), pre-orders and search as leading indicators, supplier allocation as a constraint, wide intervals, mandatory planner review. Treat launch weeks as their own regime.

**Q: How do you handle the predecessor when a successor launches?**
Lifecycle features: weeks since launch, successor announced, successor released. At category level, cannibalisation is mostly internal. At SKU level, explicit predecessor→successor mapping and transfer of demand.

**Q: Explain hierarchical reconciliation.**
Forecasts at different levels won't add up if made independently. Reconciliation adjusts them to be coherent. MinT uses the error covariance across levels to find the minimum-variance coherent set. Practically: bottom-up where bottom series are stable, top-down where thin, MinT when covariance is estimable.

**Q: How do you produce prediction intervals?**
From the model (quantile loss for GBM, analytical for dynamic regression), then calibrate with conformal prediction on rolling backtest residuals so coverage is what we say it is.

**Q: How do you handle promotional endogeneity specifically?**
Controls for the reasons promotions are chosen (season, prior trend, stock level, lifecycle stage, supplier funding), baseline + uplift decomposition, and validation on held-out promo periods. I'd be explicit it's not causal. For big-spend categories, diff-in-diff or synthetic control, or ideally randomised promo holdouts — that's Challenge 3's toolkit.

**Q: How do you handle structural breaks (COVID, shortages)?**
Flag them; exclude or down-weight; add regime indicators; rely on analogs and wider intervals in new regimes. Don't let the model learn 2020 lockdown demand as seasonality.

**Q: How do you handle new countries with no history?**
Pool with similar countries (hierarchical model), country-level scale factor from early weeks, wide intervals, more manual review at first.

**Q: How many models will you maintain?**
As few as possible: one global GBM plus a small number of dynamic regression families — not one hand-tuned model per series. Maintenance cost is part of the choice.

## E5. Validation & metrics

**Q: Why WAPE and not MAPE?**
MAPE is undefined at zero, explodes on low volumes and is asymmetric. WAPE is volume-weighted and in units the business understands. I add bias and MASE because WAPE alone hides direction and skill.

**Q: How do you prove it beats the spreadsheet?**
FVA against the manual forecast at the decision horizon, by segment, on rolling-origin backtests and in shadow mode. Then business KPIs. Accuracy alone doesn't prove value.

**Q: Is the comparison with the human fair? They might have had later info.**
Good point. Compare at the same information cut-off where possible; in shadow mode it's naturally fair because both are produced the same day. And report it honestly if humans had information we didn't — that's a data gap to close.

**Q: How do you avoid overfitting the backtest?**
Rolling origin, untouched final hold-out, limited hyperparameter search, simple models, segment-level reporting. If gains appear only after heavy tuning, I don't trust them.

**Q: Which quantile should purchasing use?**
Newsvendor: critical ratio Cu/(Cu+Co), per category. Consoles → higher quantile (lost sales and attach); games → lower (fast price decay). The business chooses the service level; we provide the distribution.

**Q: How do you translate accuracy into money?**
Through the decision: simulate the ordering policy on backtest forecasts and compute stock-outs (lost margin) and excess (holding + markdown) — compare manual vs model. That's more convincing than WAPE.

**Q: How do you measure business impact without randomisation?**
Staggered rollout across category × country with diff-in-diff on stock-outs and excess. Acknowledge it's quasi-experimental.

## E6. Adoption & people

**Q: Why would planners trust it?**
Because they keep control, they can see why the number moved, they co-design the inputs, and their overrides are measured, not overruled. Trust comes from being auditable, not from being accurate.

**Q: What if planners are simply better?**
In some segments they will be — launches, key relationships. That's useful: it tells us where the model is missing information. The goal is to be better on the bulk and free their time for the cases where judgement matters.

**Q: What if planners override everything?**
Then we measure it. If overrides add value, the model is missing information — find it. If they don't, the FVA data makes the conversation factual. Also check the UI and workflow: high override rates often mean the model output isn't usable, not that people are stubborn.

**Q: What if they never override (rubber-stamping)?**
Also a risk — the human context stops flowing. Track override rate, sample "blind" forecasts in shadow periods, and highlight exceptions that require explicit sign-off.

**Q: How do you handle a stakeholder who wants the forecast to match the target?**
Keep forecast, plan and target separate and visible. Measure bias by team. The forecast is a measurement, not a commitment.

**Q: Biggest risk?**
Adoption, not accuracy. A model 10% better that's ignored is worth zero.

**Q: When would you stop the project?**
If after a full shadow cycle the model can't beat manual on FVA in any meaningful segment, the scope or data is wrong. Re-scope to where it works.

## E7. Production & scale

**Q: How does this scale to hundreds of thousands of SKUs?**
Phase 2: aggregate sets the envelope; SKU forecasts allocate within it. GBM for the head, intermittent-demand methods (Croston/TSB) for the tail, analogs for new products; reconcile to the aggregate. Compute is not the constraint — data quality and taxonomy are.

**Q: Build or buy?**
Build the forecast, context and evaluation layer on the warehouse — that's the differentiator. Buy commodity pieces (orchestration, maybe the planning UI).

**Q: How do you monitor?**
Four layers: data, model, adoption, business. Retrain monthly or on regime change. Blocking data-quality checks before each run, and a visible fallback.

**Q: What if the pipeline fails on forecast day?**
Publish last good forecast + seasonal naive with a visible warning. Planners must never get silently degraded numbers.

**Q: ROI?**
Planner time (≈1 day × cycles × planners), fewer stock-outs on promoted/launch items, less excess and markdown. I'd measure the baseline before promising a number.

**Q: Timeline and team realistic?**
For category × country weekly with a few hundred series, 2 DS + 2 DE + PM gets to shadow mode in ~6 weeks if data access is smooth. The risk is data (availability, promo calendar), not modelling.

## E8. Curveballs

**Q: What would you do differently with more time?**
Move faster on the input schema and slower on the model. The schema is the adoption lever; the model is comparatively commodity.

**Q: What's the weakest part of your proposal?**
Promo uplift estimation is correlational in v1, and censoring correction at aggregate level is approximate. I've flagged both and have a path (causal designs, SKU-level uncensoring).

**Q: Your design assumes data exists. What if the promo calendar is just emails?**
Then capturing it structurally is step one — via a simple form owned by marketing, optionally pre-filled by LLM extraction. Until then, promos are overrides.

**Q: How does this connect to customer valuation (Challenge 1)?**
Different decision (who to target vs how much to buy), but campaigns driven by Challenge 1 are a demand driver here, so their calendar must flow in. And Challenge 1's issue — predicting the already-predictable — has a parallel here: a forecast that's only accurate on stable series isn't solving the planners' hard cases.

**Q: Sustainability / ethics?**
Better forecasts reduce over-stock and write-offs. Data is aggregated; minimal personal data. LLM use on internal emails needs governance (EU hosting, access control).

---

# PART F — NUMBERS & FORMULAS TO CARRY

*All illustrative — say so out loud.*

**Series count (v1):** ~30 categories × ~15 countries ≈ 450 bottom series (+ aggregates ≈ 500). Weekly, 3–5 years ⇒ 150–260 points per series. → "few hundred series, a few hundred points each" — classical + GBM regime, not deep learning.

**Planner time:** if ~1 day/week across N planners → 20% of their capacity. Target < 2 h ⇒ ~75% of that time freed for exceptions and judgement.

**ROI formula (not a number):**
Value ≈ planner hours saved × cost
 + Δ stock-outs × units × margin (incl. attach sales)
 + Δ excess × (holding cost + markdown)
 − build & run cost.

**Metric definitions:**
- WAPE = Σ|y − ŷ| / Σ y
- Bias = Σ(ŷ − y) / Σ y (positive = over-forecast)
- MASE = MAE / MAE of seasonal naive in-sample
- FVA = error(previous step) − error(this step), e.g. WAPE(model) − WAPE(model + override)
- Pinball loss for quantile q: q·(y−ŷ) if y ≥ ŷ, else (1−q)·(ŷ−y)
- Coverage = share of actuals inside the P10–P90 band (target ≈ 80%)

**Newsvendor:** optimal quantile = Cu / (Cu + Co).
Example: lost margin + attach Cu = 30, overstock cost Co = 10 ⇒ 0.75 ⇒ commit at P75.

**Acceptance gates:** FVA ≥ 0 in ≥ 70% of series; no country > 5% worse; P80 coverage 75–85%; no stock-out increase.

---

# PART G — METHODS CHEAT-SHEET

- **Seasonal naive:** forecast = same week last season. The floor any model must beat.
- **ETS:** exponential smoothing with error, trend, seasonality components; strong, fast classical baseline.
- **Dynamic regression (ARIMAX / regression with ARIMA errors):** linear effects of regressors (promo, price, holidays) + ARIMA on residuals for autocorrelation. Interpretable coefficients.
- **Global GBM (LightGBM):** one model across all series using lags, rolling stats, calendar, event features and series IDs; learns interactions and shares strength. Quantile objective for intervals. Explain via SHAP.
- **Croston / TSB:** intermittent demand methods — forecast size of non-zero demand and interval between demands separately (TSB updates demand probability, handles obsolescence better).
- **Hierarchical reconciliation (MinT):** adjusts forecasts at all levels to be coherent (sum correctly), using the error covariance to minimise total variance.
- **Conformal prediction:** uses past residuals (from rolling backtests) to calibrate intervals so empirical coverage matches nominal.
- **Censored demand / Tobit:** treats sales in stock-out periods as a lower bound on demand rather than the true value.
- **Analog forecasting:** forecast new products from the trajectory of similar past launches, scaled by leading indicators.
- **Diff-in-diff:** compare change in treated vs untreated groups over time to estimate effect, assuming parallel trends.
- **Synthetic control:** build a weighted combination of untreated units that mimics the treated unit pre-event; the gap after the event estimates the effect.
- **FVA (forecast value added):** accuracy improvement each step of the process contributes; used to decide where human touches help.

---

## Open items to fill before the interview

- [ ] Slide 2 / Part E: pick the 2–3 failure modes of manual forecasting you **personally witnessed** at Zooplus, with one short story each (concrete beats generic).
- [ ] One concrete story about a forecast override that turned out right (or wrong) — panels love this.
- [ ] Decide whether you present at 15 or 25 minutes; if 15, cut Slides 10–11 into Q&A material.
