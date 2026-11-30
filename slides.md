# Demand Forecasting for a European Digital-Entertainment Retailer
### HSE Data Science Technical Case — Challenge 2 · Rajinder Singh

*Slide version of `presentation.md`. Each slide has a **headline**, the **content**, and **"Defend it"**: the questions the panel is most likely to ask, with short answers. The reference document has the full detail (section shown under each slide).*

*All numbers are illustrative: "invented to show the reasoning; the first two weeks of the project replace them with real ones."*

> **Don't replace the planners. Replace the spreadsheet.**

| # | Slide | Lifecycle stage |
|---|---|---|
| 1 | The business and how it plans today | Context |
| 2 | The decision we are forecasting for | Problem framing |
| 3 | Data: what we use, and two traps | Data (+ EDA) |
| 4 | Features: what the model sees | Features |
| 5 | Model: start simple, earn complexity | Modelling |
| 6 | Planners in control, and measured | Modelling (human loop) |
| 7 | How we know it works | Validation & metrics |
| 8 | Running it every week | Production & monitoring |
| 9 | Risks, trade-offs and the first 90 days | Risks & trade-offs |

---

## Slide 1 — The business and how it plans today

**Headline:** A strong manual process, run by people who know things before any system does. Our job is to make it faster, scalable and measurable without losing that.

**The company (assumed shape)**
- European retailer of computer parts, peripherals, accessories, video games and consoles.
- ~15 countries · ~30 categories · ~300,000 products → **~450 category × country series**.
- Hundreds of thousands of customers: some loyal and frequent, many new or occasional.
- Frequent promotions, several sales channels, partnerships with streamers and sponsored content.

**Four kinds of products, four different forecasting problems**

| Example | Normal week | Price / margin | What makes it hard |
|---|---|---|---|
| **Gaming Headsets × Germany** | 2,000 | €80 / €20 | 35% of volume sold on promotion; streamer spikes; best-sellers replaced every few months |
| **Consoles × Germany** | 5,000 | €500 / €30 + ~€30 on games bought with it | Supply shortages hide real demand; generation changes |
| **Annual football game** (Europe) | 10,000 | €70 / €12 | Launch spike, then collapses to ~1,500 when next year's edition arrives |
| **Collector's Editions × Austria** | 50 | €150 / €40 | Tiny, lumpy volume: breaks percentage metrics |

**How the planning team works today**
- **Weekly**, in spreadsheets, ~**1 full working day** per cycle.
- Combines sales history with assumptions from four teams:

| Team | What they bring |
|---|---|
| Sales | Targets, large orders, marketplace deals |
| Marketing | Promotion calendar, campaigns, **streamer deals** (often known days ahead, in someone's inbox) |
| Purchasing | Supplier lead times, allocations, minimum order sizes |
| Category Management | Launches, delistings, successor products |

- It **performs well** and the team is proud of it. It is also unmeasured, hard to scale to new countries, and depends on who's in the room.

**What the forecast drives**

| Decision | Who | How far ahead |
|---|---|---|
| **How much to buy from suppliers** (main decision, v1 target) | Purchasing | **8–12 weeks** |
| Is there stock for the planned promotion? | Marketing + Planning | 4–10 weeks |
| Launch buy quantity; when to clear the outgoing edition | Category Mgmt | 8–16 weeks |
| Negotiating allocation when supply is short | Purchasing | 8–12 weeks |
| Budget and cash for stock | Finance *(assumed)* | Quarter |

**Defend it**
- *Why assume category level, not product?* One working day = 28,800 seconds. Across 300,000 products that's 0.1 seconds each; across 450 series it's ~1 minute each. Today's process can only be at category level.
- *Why 8–12 weeks?* ~8 weeks supplier lead time + ~2 weeks until the next order review. Next week's stock is already on a ship.

*Ref: presentation.md Slides 0, 2, 3; Part B (A1–A4)*

---

## Slide 2 — Problem framing: the decision, not the prediction

**Headline:** We forecast what customers will want 8–12 weeks ahead, per category × country × week, as a range, so Purchasing can choose how much risk to buy at.

**Three numbers people mix up** — *Headsets DE, week 46:*

| Number | Value | Meaning | Owner |
|---|---|---|---|
| **Forecast** | 2,400 | What customers will probably want | Data science + planners |
| **Plan** | 2,100 | What we can actually get (supplier limit) | Purchasing |
| **Target** | 3,000 | What Sales would like to sell | Sales |

Forecast set to the target → ~600 extra headsets × €60 cost ≈ **€36,000** of stock that ends up discounted. Keeping the three separate is a design decision.

**Scope**
- **v1:** category × country × week, 8–12 weeks ahead, with a range.
- **Phase 2:** individual products, adding up to v1.
- **Not in scope:** pricing (Challenge 3), automatic purchase orders, replacing the planning meeting.

**The thesis in numbers:** of ~450 series, a typical week has ~400 "business as usual" and ~50 with a launch, big promotion or streamer event. The model handles the 400; planners spend their time on the 50.

**The brief's four words, made measurable**

| Brief | Measured as | Target |
|---|---|---|
| Faster | Planner hours per cycle | 8 → under 2 |
| Scalable | Planner hours per extra country | ~0 |
| Easier to evaluate | Share of forecasts stored and scored | 100%, model *and* human |
| Trustworthy | Can a planner explain every number? | Every number has a "why it moved" |

**Key assumptions** (each changes settings, not the design; each checked in week 1)
- Main user is Purchasing; cycle is weekly; manual accuracy isn't formally measured; history is distorted by stock-outs; late, siloed events (streamers) really move demand; most orders are linked to a customer ID.

**Defend it**
- *Why not just maximise accuracy?* A forecast 10% more accurate that nobody uses is worth €0. Adoption is the real constraint.
- *What if your assumptions are wrong?* If they forecast top products by hand, v1 becomes "category + top products", same architecture. If the horizon is longer, extend it. Only the settings change.

*Ref: Slides 1, 3, 4; Part B*

---

## Slide 3 — Data: what we use, and two traps

**Headline:** Not all data is used the same way. Sort every input by what it is, correct history for empty shelves, and never use information we wouldn't have had on forecast day.

**Four kinds of input**

| Kind | Meaning | Examples | Used as |
|---|---|---|---|
| **Signal** | What customers did | Orders, searches, wishlists, pre-orders | Target and leading indicators |
| **Driver** | What *we* plan to do | Promotions, price, launches, streamer deals | Features (if known in time) |
| **Constraint** | What limited sales | Stock-outs, supplier allocations | Correct history; shape the *plan* |
| **Context** | The world around us | Holidays, Black Friday, competitor prices | Features |

**Trap 1 — Empty shelves hide demand.**
*Consoles DE:* sold 2,000 in a week with stock only 40% of the time → ~**5,000** real demand. Learn from 2,000 and we re-order 2,000 and run out again: ~€180k lost margin a week.
- **What I've seen work in production** (inbound SKU forecast, where I was business stakeholder): models fed exponentially *smoothed* demand, not raw sales. Short stock-outs only dent the series; dead products fade to zero by themselves.
- **Where it breaks:** a long shortage. After 6 weeks out of stock it says 1,310 when customers want 5,000.
- **My extension:** *freeze* the smoothed value while out of stock; correct partly-in-stock weeks by sales ÷ in-stock rate; let lifecycle status, not zeros, decide when demand ends.

**Trap 2 — If we didn't know it on forecast day, the model can't use it.**
Forecast made Sunday; Marketing hears on Wednesday that a streamer features our headsets Friday → **planner override** with a reason code ("+800, streamer tier A, week 47"), not a model input. Otherwise the backtest looks better than reality can ever be.

**Who knows what, and when** — each team's input gets a **contract**: owner, format, deadline, default if missing.
*Promotion calendar:* owner Marketing · structured fields (type, depth, who pays) · locked Thursday for Sunday's run · if missing → no promotion assumed, series flagged for review.

**Diverse customers sit inside every number.** *Headsets DE:* ~1,200 of 2,000 a week are repeat customers (steady, pre-order); ~500 of Black Friday's +600 are new customers (price-sensitive, promotion- and streamer-driven). The mix changes how demand reacts, so it becomes a feature and a drift check, using aggregates only.

**EDA that scales:** an automated profile for every series, not 450 charts. *Consoles DE: 17% of weeks short of stock, erratic, "same week last year" error 35%.* Portfolio view: 300 steady, 90 erratic, 40 occasional, 20 lumpy. **25 high-value, very variable series get planner focus; 100 low-value predictable ones run untouched.** Every finding becomes a design decision; the same job runs weekly as data monitoring.

**Data asks to data engineering, in priority order:** stock-out history → structured promotion calendar → launch calendar feed → streamer register → web traffic/search → **override log with reasons**.

**Defend it**
- *Why not throw every column in?* Hard to explain, and easy to leak information we wouldn't have had.
- *Stock-out flags are unreliable?* Then fall back to plain smoothing plus planner flags, and fix the flag as data request #1.

*Ref: Slides 5, 6, 6b, 7*

---

## Slide 4 — Features: what the model actually sees

**Headline:** ~15 feature groups, each known on forecast day and explainable in the planning meeting.

*Headsets DE, forecasting week 46 from the Sunday of week 36 (10 weeks ahead):*

| Group | Example feature | Value | Known on that Sunday? |
|---|---|---|---|
| History | Same week last year; last 13 weeks (stock-out corrected) | 2,250; 2,000 | Yes |
| Calendar | Weeks to Black Friday; holidays in Germany | 2; 0 | Yes |
| Promotion | Planned? type, depth, supplier-funded? | Yes, 20%, Yes | Only if on calendar 10+ weeks ahead; else override |
| Price | Planned price vs last 8 weeks; vs competitors | −20%; +5% | Yes; last known value |
| Lifecycle | Share of sales from products < 12 weeks old; successor launch? | 30%; No | Yes |
| Events | Registered streamer events | 1 large | Only if registered in time; else override |
| Customer mix | Repeat vs new share; loyal pre-orders | 60/40; 140 | Yes (aggregates) |
| Leading signals | Searches / page views vs last year | +12% | Yes, with a lag |

**Five rules**
1. **Known on the day.** Every feature has an as-of date; the replay test enforces it.
2. **Few and meaningful.** The same features power the "why it moved" breakdown (Slide 6).
3. **Same features for every series.** That's what scales to new countries.
4. **Forecast distance matters.** Ten weeks ahead, "last 4 weeks" is 10 weeks old: use "weeks ahead" as an input, or a model per distance.
5. **Planners suggest, the backtest decides.** "What do you look at?" → candidate feature → kept only if it improves the replay test.

**Deliberately not a feature:** current stock. It corrects past sales and constrains the plan; it doesn't predict what customers want.

**Defend it**
- *Leading signals?* Cheap and timely, but many only help 1–4 weeks out. Kept only if they help at 8–12.
- *Why not hundreds of auto-generated lags?* Useful for product level later, with leakage tests. In v1 they cost explainability for little gain.

*Ref: Slide 8*

---

## Slide 5 — Model: start simple, earn complexity

**Headline:** A ladder of models; each step must beat the one below, and the bar that matters is today's manual forecast.

| Step | Model | Error at 10 weeks ahead |
|---|---|---|
| 0 | Same week last year | 22% |
| 1 | Smoothed trend + seasonality | 18% |
| 2 | Regression with promotions, price, holidays, lifecycle | 13% |
| 3 | Machine learning across all 450 series (gradient boosting) | 12% |
| ★ | **Today's manual forecast** | **14%** |

**The average hides the story:**

| Week type | Manual | Model | Meaning |
|---|---|---|---|
| Normal | 13% | 10% | Model does these |
| Promotion | 15% | 20% | Planners know something → capture it as data |
| Launch | 30% | 35% | Both struggle → wide ranges + mandatory review |

**Choosing the model per series — from production, improved.**
On the SKU forecast I worked with, each SKU used whichever model had the lowest error over the last 8–12 weeks. Simple, automatic, explainable. Its weaknesses, and my fixes:
- *Lucky winners* (18% vs 19% is noise) and *flip-flopping* (300 → 360 → 305) → **blend models weighted by recent accuracy**; switch only on a clear, repeated win. *Example: 0.37×300 + 0.35×360 + 0.28×330 ≈ 330.*
- *Scored at the wrong distance* → score at 8–12 weeks ahead, where we buy.
- *Slow sellers* have too little history → choose per demand-pattern group, not per product.

**Events**
- **Promotions:** headset promo weeks sell 3,000 vs 2,000 → looks like +50%. But they fall on Black Friday, when sales would be ~2,600 anyway → real effect **~+15%**. Get this wrong and we over-buy for every promotion.
- **Launches:** borrow from similar past launches. Last two football editions: 40,000 and 46,000 in launch week; pre-orders +10% → ~47,000–50,000, wide range.
- **Streamers:** past events +5%, +120%, +10%. The +120% coincided with a launch → use a cautious ~+15% with a wide range; planners override the exceptional ones.

**Output:** a **range**, not one number (*"likely 2,400; 8 in 10 chance 1,900–3,100"*), and **numbers that add up** across category and country totals (reconciliation).

**Next rungs (phase 2):** separate forecasts for repeat and new customers (*Black Friday: 1,300 narrow + 1,300 wide = 2,600*); product level with intermittent-demand methods for the long tail.

**Where AI helps:** an LLM turns streamer emails and agency decks into structured entries (date, product, creator, size) that a planner confirms in one click. It structures context; it doesn't forecast numbers.

**Defend it**
- *Why not deep learning?* 450 series × a few years is small data. If a foundation model wins the replay test with our drivers, it earns its rung.
- *Promotion effects are causal — isn't this Challenge 3?* Yes, partly. v1 controls for season in a regression; proper experiments come later.

*Ref: Slide 9; Part C; Part H*

---

## Slide 6 — Planners in control, and it's measured

**Headline:** Planners know things early that no system knows. Don't try to beat that: capture it, and measure whether it helps.

**Weekly routine**
1. **Sunday:** model produces every forecast with a "why it moved" breakdown.
2. **Monday:** planners review the ~50 exceptions only; accept or override **with a reason code**.
3. **Planning meeting:** discuss big changes and big disagreements only.
4. Both numbers are stored: what the model said, what the planner decided.

**"Why it moved"** — *Headsets DE, week 46:*

| Baseline | Pre-Black-Friday | 20% promotion | Stock-out correction | Competitor prices | **Forecast** |
|---|---|---|---|---|---|
| 2,000 | +200 | +300 | +100 | −200 | **2,400** |

Without it, a planner who knows about the promotion adds +30% on top → 3,120. The promotion is already in. That double-count is ~700 surplus headsets ≈ **€42,000**.

**Does the human touch add value?** *(Forecast Value Added)*

| Segment | Model | After override | Verdict |
|---|---|---|---|
| Launch weeks | 35% | 22% | Keep human review |
| Streamer weeks | 28% | 18% | Capture streamer data earlier |
| Normal weeks | 10% | 11% | Stop spending time here |

This turns "model vs planners" from a political argument into a factual one. The same scoring applies to each team's inputs: *the streamer rule of thumb (+45%) is ~+7% once the launch-week outlier is removed.* Each team gets its scorecard back.

**Defend it**
- *Planners override everything?* Measure if it helps. If yes, the model is missing information. If no, check the screen: high override rates often mean the output isn't usable.
- *Planners never override?* Also a risk: context stops flowing. Track override rate; require sign-off on exceptions.
- *Sales wants the forecast to match the target?* Forecast, plan and target stay separate; bias is measured per team.

*Ref: Slides 6b, 10; E6*

---

## Slide 7 — How we know it works: validation and metrics

**Headline:** Test it the way it will be used: 8–12 weeks ahead, with only the information available at the time, against the planners. Count money, not just error.

**Replay history.** Pretend it's 1 March 2024; give the model only data up to then; forecast weeks 8–12; compare. Move one week, repeat for two years → ~100 realistic tests, each a real buying decision. *(Rolling-origin backtest; random shuffling would leak the future.)*

**Score at the buying distance**

| | 1 week ahead | 10 weeks ahead |
|---|---|---|
| Model A | 8% | 25% |
| Model B | 12% | 15% |

A dashboard would pick A. **Purchasing needs B.**

**Choose metrics that match the business**

| Series | Actual | Forecast | Units off | % off |
|---|---|---|---|---|
| Headsets DE | 2,000 | 2,200 | 200 | 10% |
| Collector's AT | 50 | 100 | 50 | 100% |
| Consoles DE | 5,000 | 4,500 | 500 | 10% |

- Average % error (MAPE) = **40%**, driven by 50 units nobody cares about.
- Total units off ÷ total sold (WAPE) = 750 ÷ 7,050 ≈ **11%**, matches reality.
- **Bias** = −250 → we under-forecast, mainly consoles. A consistent lean costs more than random error.

**Under- and over-buying don't cost the same** → the range is the product

| | Consoles | Football game |
|---|---|---|
| Missing one unit | €60 | €12 |
| One unit too many | €5 | €15 |
| Buy at | 60 ÷ 65 ≈ **92%** chance of not running out | 12 ÷ 27 ≈ **44%** |

**What we report:** WAPE · bias · skill vs "same week last year" (MASE) · **FVA vs planners** · range coverage (*"8 in 10" should hold ~80% of actuals*) · all of it by country, category, promotion and launch weeks · business: stock-outs, leftover stock, planner hours.

**Pass/fail gates, agreed before the trial**
- At least as good as manual in ≥ 70% of series.
- No country more than 5% worse than manual.
- "8 in 10" ranges contain 75–85% of actuals.
- No increase in stock-outs.

**Defend it**
- *Overfitting the backtest?* Untouched final hold-out, limited tuning, simple models. Gains that appear only after heavy tuning aren't trusted.
- *How do you show business value?* Simulate the ordering rule on backtest forecasts: lost margin + leftover stock, model vs manual. And roll out by category, comparing with categories not yet switched, not before vs after.

*Ref: Slide 11; E5*

---

## Slide 8 — Running it every week: production and monitoring

**Headline:** A weekly batch that is reproducible, stops rather than publishes bad numbers, and has a defined response for every alert.

**Flow:** warehouse → data checks → features → models → forecast + "why it moved" → planner screen → overrides stored → weekly scoring → dashboards.
**Build:** a scheduler (e.g. Airflow), forecasts and overrides as warehouse tables, a model registry (e.g. MLflow), planner screen in the existing BI tool or a spreadsheet export so planners keep a familiar tool. Build the forecast, context and evaluation layer; buy the commodity parts.

**When things go wrong**

| Event | Rule |
|---|---|
| Stock-out feed 3 days late | Run **stops**; last good forecast published with a warning |
| Category split into new ones | Categories versioned; history re-mapped, not broken |
| New console generation | Retrain, widen ranges, mandatory planner review |
| "Why did we buy 3,000 in March?" | Every forecast stored with data, model version and overrides → replayable |

**Monitoring, four layers**
- **Data drift.** Inputs compared with the *same week last year*, so Black Friday isn't an alarm. Promotion depth 15% → 40% in March: strategy change or a units bug? Customer mix: new-customer share in Consoles DE 30% → 50% after a launch → widen ranges. *Drift is a question; error is the answer.* Drift alone → investigate; drift + rising error → act.
- **Error, on two clocks.** True score (8–12 weeks ahead) arrives 10 weeks late, so the 1-week error is the early warning. Each series against **its own normal**: Collector's AT normally 60%, Headsets 12%. Alert at 1.5× normal for 3 weeks, or bias beyond ±5% for 4 weeks.
- **League table, ranked by money, not %:**

| | Series | Error | Bias | Cost / week | Action |
|---|---|---|---|---|---|
| Worst | Consoles DE | 18% | −12% | **€36,000** | Root cause; exception list |
| | Football game (launch) | 20% | +15% | **€22,500** | Launch analogues |
| | Collector's AT | 60% | +40% | €800 | Worst %, lowest priority |
| Best | Keyboards & Mice DE | 6% | +1% | ~€1,000 | Auto-approve → planner time saved |

- **Business outcomes.** Every error priced in euros. Stock-outs and leftover stock compared by error band: if they don't fall with error, the bottleneck is ordering or supply, not the forecast. Each stock-out traced: *Consoles DE wk 48: forecast 5,000, ordered 5,000, delivered 3,000* → a supply problem, not counted against the model.
- **Adoption.** Override rate in Italy 20% → 0%: are planners still looking?

**Retraining:** blend weights weekly · parameters monthly · features and ladder quarterly or after big changes. A new version goes live **only if it beats the current one** on the replay test and gates; automatic rollback otherwise. Override reasons feed the improvement backlog: *if streamer overrides beat the model by 10 points for two quarters, that's the business case for the streamer register.*

**Governance:** aggregated data only, no personal customer data; the LLM helper is EU-hosted and every extracted event is human-confirmed; one page of documentation per model version.

**Defend it**
- *Why not real-time?* No decision needs it; more cost and failure points.
- *Pipeline fails on forecast day?* Last good forecast + simple fallback, with a visible warning. Never silently degraded numbers.

*Ref: Slide 12; E7*

---

## Slide 9 — Risks, trade-offs and the first 90 days

**Headline:** The biggest risk is adoption, not accuracy. A model 10% better that's ignored is worth zero.

| Risk | Example | Mitigation |
|---|---|---|
| Planners ignore it | Spreadsheet runs in parallel forever | Co-design, side-by-side first, "why it moved", scored overrides |
| Teams stop feeding inputs | Streamer register goes empty | Input contracts; one-click AI capture; teams get their scorecards |
| Censored history | Shortage teaches "2,000/week" | Frozen smoothing + in-stock correction |
| Promotion effects overstated | +50% that is really +15% | Control for season; experiments later |
| Market shifts | New console generation | Launch analogues, wider ranges, human review |
| Forecast bent to targets | Region always forecasts its target | Forecast/plan/target separate; bias per team |
| Over-engineering | 6 months on a deep model | Ladder: complexity must earn its place |

**Trade-offs, on purpose**
- **Explainable over the last 1% of accuracy.** Accuracy comes from better data, not a black box.
- **Automate the routine, not the judgement.**
- **Category first, products later.**
- **Weekly, not real-time.**
- **A range, not one number**, so each category buys at its own risk level.

**First 90 days**

| Weeks | Phase | Move on when |
|---|---|---|
| 1–2 | Discovery: sit in a planning cycle, check assumptions, collect past forecasts | Assumptions confirmed, data checked |
| 3–6 | Side-by-side with the spreadsheet; nothing changes for the business | Planners can explain the model's numbers |
| 7–10 | Trial: Headsets & Consoles × DE & FR start from the model | Gates (Slide 7) met |
| 11–13 | Scale to all categories and countries | Adoption and accuracy gates met |
| Next quarter | Product level, adding up to v1 | Usable product-level plans |

**Value** (illustrative, per €100m sales, measured before promised): fewer stock-outs ~€75k/year · less leftover stock ~€110k/year · planner time 8 → under 2 hours per cycle. Measured against categories not yet switched over.

**Team:** 2 data scientists, 2 data engineers, a PM, and the **planning lead as co-owner**. *"The model proposes, the planner decides."*
**Stop rule:** if after a full side-by-side cycle the model can't beat the spreadsheet anywhere meaningful, re-scope.

> **Success at 90 days: a forecast the planners defend in their own meeting.**

*Ref: Slides 13–15; Part C*
