# Demand Forecasting for a European Digital-Entertainment Retailer
### HSE Data Science Technical Case — Challenge 2 · Rajinder Singh

*Slide version of `presentation.md`, in sync with `HSE_demand_forecasting.pptx`. Each slide has a **headline**, the **content**, and **"Defend it"**: the questions the panel is most likely to ask, with short answers. The reference document has the full detail (section shown under each slide).*

*Numbering follows the agenda: Slide N here is page N + 2 in the deck (page 1 is the title, page 2 the agenda). Lines marked *(speaker notes)* are in the deck's notes, not on the slide.*

*All numbers are illustrative: "invented to show the reasoning; the first two weeks of the project replace them with real ones."*

> **Don't replace the planners. Replace the spreadsheet.**

**`[AI]` tag** marks where AI (an LLM) helps. One rule everywhere: **AI handles text, code and investigation; the forecasting model does the numbers; a human approves.** AI never changes a forecast number.

| Where | Slide | What AI does | Human step |
|---|---|---|---|
| Input contract checks | 3 | Writes validation code from plain-language contracts; summarises failures | Approves checks once |
| EDA that scales | 3 | Explains volatile series against calendars; drafts the weekly profile summary | Planner confirms the explanation |
| Override reasons | 3, 6 | Turns free-text overrides into reason codes | Planner confirms in one click |
| Streamer emails | 5 | Extracts events into the register | Planner confirms in one click |
| "Why it moved" + exceptions | 6 | Writes the breakdown as a sentence; briefs the ~50 exceptions | Planner reads, decides |
| Monitoring triage | 9 | Drafts a root-cause note for top-cost series | Analyst decides the action |

| # | Slide | Lifecycle stage |
|---|---|---|
| 1 | The business and how it plans today | Context |
| 2 | The decision we forecast for | Problem framing |
| 3 | Data: what we use, and two considerations | Data and EDA |
| 4 | Features: what the model sees | Features |
| 5 | Model: start simple, earn complexity | Modelling |
| 6 | Planners in control, and measured | Modelling: human loop |
| 7 | How we know it works | Validation and metrics |
| 8 | Backtesting honestly | Validation: real-world limits |
| 9 | Running it every week | Production and monitoring |
| 10 | Risks and trade-offs | Risks and trade-offs |
| 11 | The first 90 days | Rollout |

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

**What these decisions mean** *(speaker notes)*
- **Launch buy:** the first order for a new product (new console, GPU generation, next football game) placed before it has any sales history. *New headset launches week 46: order 3,000 and sell 1,500 → the rest is discounted; order 800 → sold out in 3 days.* The forecast gives category demand and the new product's likely share. Up to 16 weeks because launch orders are committed early.
- **Clearing the outgoing edition:** when a successor launches, the old version loses demand fast and is sold off with markdowns before it becomes unsellable. *Each week of full-price FIFA 25 stock after FIFA 26 launches loses value.* The forecast shows how fast demand falls, so we stop re-ordering in time and discount early enough. It is the other half of the launch decision.
- **Allocation when supply is short:** for scarce products (new consoles, high-end GPUs) the manufacturer splits limited units between retailers and countries. *We ask Sony for 10,000 PS5 Pro, get 4,000.* A credible, stock-out-corrected forecast is Purchasing's argument for a bigger share, and decides how to split the 4,000 across countries. This is the *Plan* number on Slide 2.
- **One line:** the same weekly forecast drives regular buying, launch buys, run-down and allocation, which is why it must be a range and corrected for stock-outs.

**Defend it**
- *Why assume category level, not product?* One working day = 28,800 seconds. Across 300,000 products that's 0.1 seconds each; across 450 series it's ~1 minute each. Today's process can only be at category level.
- *Why 8–12 weeks?* ~8 weeks supplier lead time + ~2 weeks until the next order review. Next week's stock is already on a ship.

*Ref: presentation.md Slides 0, 2, 3; Part B (A1–A4)*

---

## Slide 2 — Problem framing: the decision, not the prediction

**Headline:** We forecast what customers will want 8–12 weeks ahead, per category × country × week, as a range, so Purchasing can choose how much risk to buy at.

**Four numbers people mix up** — *Headsets DE, week 46:*

| Number | Value | Meaning | Owner |
|---|---|---|---|
| **Forecast** | 2,400 | What customers will probably want | Data science + planners |
| **Plan** | 2,100 | What we can actually get (supplier limit) | Purchasing |
| **Target** | 3,000 | What Sales would like to sell | Sales |
| **Order** | 2,100 (3 pallets of 700) | What we actually buy: within the plan, after stock on hand and pallet / minimum-order rounding | Purchasing |

Forecast set to the target → ~600 extra headsets × €60 cost ≈ **€36,000** of stock that ends up discounted. Keeping these numbers separate is a design decision.

**The forecast is never the order: round the order, not the forecast.** *(speaker notes)* *USB-C cables DE:* likely 2,000, 8 in 10 chance 1,600–2,500. Pallet = 600 → 3.33 pallets, so Purchasing orders 3 (1,800, ~2 in 3 chance of running short) or 4 (2,400, ~€2,000 extra stock that sells next cycle).
- **The range decides which way to round:** cheap, durable items → round up; expensive or quickly outdated items → round down unless the range shows a high chance of selling out.
- **Surplus carries forward:** next order = forecast − stock on hand and on the way, then round. Rounding corrects itself instead of building up.
- **Measured separately:** forecast error (forecast vs demand, data science) vs order effect (order vs forecast, Purchasing), so a pallet decision isn't blamed on the forecast.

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
- *Why not forecast in pallets?* Rounding is a packaging constraint, not demand. Rounding the forecast mixes it into the accuracy figures; keep units, round at order time. Matters most for small, cheap items where one pallet covers weeks of demand; for consoles it barely matters.
- *What if your assumptions are wrong?* If they forecast top products by hand, v1 becomes "category + top products", same architecture. If the horizon is longer, extend it. Only the settings change.

*Ref: Slides 1, 3, 4; Part B*

---

## Slide 3 — Data: what we use, and two considerations

**Headline:** Not all data is used the same way. Sort every input by what it is, correct history for out-of-stock periods, and never use what we didn't know on forecast day.

*Headline explained (speaker notes):*
- **Sort every input by what it is:** a column isn't automatically a feature. Its kind (table below) decides its role: signals are what we predict or early warnings; drivers are features only if decided before forecast day; constraints *correct* history and shape the plan, never enter as "more inputs"; context is a feature.
- **Correct history for out-of-stock periods:** when the shelf was empty, sales understate demand. Train on reconstructed demand, not raw sales (Consideration 1).
- **Never use what we didn't know on forecast day:** late information goes in as a planner override, not a model input, or the backtest flatters the model (Consideration 2).
- **Assumption:** competitor prices are not available, so they are not used anywhere in v1.

**Four kinds of input**

| Kind | Meaning | Examples | Used as |
|---|---|---|---|
| **Signal** | What customers did | Orders, searches, wishlists, pre-orders | Target and leading indicators |
| **Driver** | What *we* plan to do | Promotions, price, launches, streamer deals | Features (if known in time) |
| **Constraint** | What limited sales | Stock-outs, supplier allocations | Correct history; shape the *plan* |
| **Context** | The world around us | Holidays, Black Friday, product launch calendar | Features |

**Consideration 1 — Out-of-stock periods hide demand.**
*Consoles DE:* sold 2,000 in a week with stock only 40% of the time → ~**5,000** real demand. Learn from 2,000 and we re-order 2,000 and run out again: ~€180k lost margin a week.
- **What I've seen work in production** (inbound SKU forecast, where I was business stakeholder): models fed exponentially *smoothed* demand, not raw sales. Short stock-outs only dent the series; dead products fade to zero by themselves.
- **Where it breaks:** a long shortage. After 6 weeks out of stock it says 1,310 when customers want 5,000.
- **My extension:** *freeze* the smoothed value while out of stock; correct partly-in-stock weeks by sales ÷ in-stock rate; let lifecycle status, not zeros, decide when demand ends.

**Consideration 2 — If we didn't know it on forecast day, the model can't use it.**
Forecast made Sunday; Marketing hears on Wednesday that a streamer features our headsets Friday → **planner override** with a reason code ("+800, streamer tier A, week 47"), not a model input. Otherwise the backtest looks better than reality can ever be.
- **`[AI]` Override reasons:** planners type free text (*"big streamer push next Fri, headsets"*); AI maps it to a reason code and fields (streamer · tier A · week 47 · +800) for one-click confirmation. Keeps the override log structured without slowing planners down.

**Who knows what, and when** — each team's input gets a **contract**: owner, format, deadline, default if missing.
*Promotion calendar:* owner Marketing · structured fields (type, depth, who pays) · locked Thursday for Sunday's run · if missing → no promotion assumed, series flagged for review.

**`[AI]` Input contract checks: AI writes the checks, the checks run without AI.**
- A skill takes a contract written in plain language (*"Promotion calendar: owner Marketing; fields type, depth, who pays; locked Thursday; depth 5–70%; if missing, flag series"*) and generates the validation code (pandera / Great Expectations / dbt tests) plus a data-quality report template.
- A human reviews and approves the generated checks once; they are version-controlled.
- Every week the **deterministic** checks run: file arrived by Thursday? fields filled? depth in range? duplicates? Pass/fail is reproducible; no LLM judges the data at runtime.
- AI also summarises failures for the owning team: *"3 promotions in PL have no depth → defaulting to no promotion; 12 series flagged."*
- Why: AI speeds up building checks for 15 countries × 6 feeds without making the forecast less auditable.

**Diverse customers: the same promotion works differently depending on who the customers are.**
- *Headsets DE:* ~1,200 of 2,000 weekly buyers are repeat customers; most of Black Friday's extra comes from new buyers.
- **Repeat customers** would buy anyway: a 20% discount mostly makes them buy *earlier*, little extra demand. **New customers** often buy *because of* the discount or a streamer: real extra demand.
- *Same 20% headset promotion:* Germany, 60% repeat → lift **+15%**; Poland, 70% new → lift **+40%**. A model blind to the mix learns ~+27% and gets **both** wrong.
- **Model input:** share of new customers in the last 8 weeks per category × country (aggregate only, no personal data).
- **Drift check:** if that share suddenly shifts (e.g. a streamer partnership brings a wave of new buyers), past promotion lifts stop applying → alert the planner.

**EDA that scales:** an automated profile for every series, not 450 charts. *Consoles DE: 17% of weeks short of stock, erratic, "same week last year" error 35%.* Portfolio view: 300 steady, 90 erratic, 40 occasional, 20 lumpy. **25 high-value, very variable series get planner focus; 100 low-value predictable ones run untouched.** Every finding becomes a design decision; the same job runs weekly as data monitoring.

**`[AI]` Explaining volatile series.** The profile computes the numbers; AI explains them. For each of the ~25 high-value volatile series, AI reads the profile next to the promotion, launch, stock-out and streamer calendars and drafts a likely explanation.
- *Consoles DE, erratic:* "4 of 6 spikes match launches, 2 follow stock-out recovery → mostly explained; treat as launch-driven, not random."
- *Gaming chairs PL, erratic:* "3 spikes match nothing in our calendars → unexplained; ask Marketing (possible untracked streamer or competitor event)."
- Unexplained spikes become questions for the teams, and often a missing input contract. AI also drafts the weekly portfolio summary ("12 series changed pattern group this week; 3 high-value").
- Planner confirms or corrects each explanation; confirmed explanations feed the features (e.g. a launch flag).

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
| Price | Planned price vs last 8 weeks | −20% | Yes |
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
  - *Retro consoles AT* sells `0, 0, 3, 0, 0, 1, 0, 2, 0, 0`: over 8–12 weeks every model's error is mostly luck, so a per-series "winner" is noise.
  - Fix: pool the evidence. Group series by pattern (from the EDA): **steady** (Keyboards DE), **erratic** (Consoles DE), **occasional** (Retro consoles AT), **lumpy** (Server parts BE). Pick the best model **per group** (e.g. 40 occasional series × 12 weeks of evidence instead of 12 weeks), usually an intermittent-demand method such as Croston/TSB, which forecasts "how often it sells" and "how much when it does" separately.

**Events**
- **Promotions:** headset promo weeks sell 3,000 vs 2,000 normal → looks like +50%. But they fall on Black Friday, when sales would be ~2,600 anyway → real effect **~+15%**. Get this wrong and we over-buy for every promotion.
- **Launches:** borrow from similar past launches. Last two football editions: 40,000 and 46,000 in launch week; pre-orders +10% → ~47,000–50,000, wide range.
- **Streamers:** past events +5%, +120%, +10%. The +120% was a launch week → use a cautious ~+15% with a wide range; planners override the exceptional ones.

The model separates season from promotion because both are separate inputs in the regression.

**Output:** a **range**, not one number (*"likely 2,400; 8 in 10 chance 1,900–3,100"*, Purchasing picks the point by risk), and **numbers that add up** across category and country totals (reconciliation).
- **Why a range:** Purchasing chooses how much risk to buy at. High margin, low obsolescence (cables) → buy toward 3,100, because running out costs more than leftover stock. Low margin, quickly outdated (last year's GPU) → buy near 2,400 or below. One forecast serves both; the business picks the risk, not the model. The range also decides which way to round to pallets (Slide 2).
- **Why reconciliation:** each category × country is forecast separately and won't naturally match the country total. *Germany: 30 categories add to 52,000, Germany-total forecast says 50,000.* Finance budgets from the total, Purchasing buys by category → adjust so categories add up exactly, and everyone uses one consistent set of numbers.

**Next rungs (phase 2):** separate forecasts for repeat and new customers (*Black Friday: 1,300 narrow + 1,300 wide = 2,600*); product level with intermittent-demand methods for the long tail.

**`[AI]` Streamer emails:** an LLM turns streamer emails and agency decks into structured entries (date, product, creator, size) that a planner confirms in one click. It structures context; it doesn't forecast numbers.

**Defend it**
- *Why not deep learning?* 450 series × a few years is small data. If a foundation model wins the replay test with our drivers, it earns its rung.
- *Promotion effects are causal — isn't this Challenge 3?* Yes, partly. v1 controls for season in a regression; proper experiments come later.

*Ref: Slide 9; Part C; Part H*

---

## Slide 6 — Planners in control, and it's measured

**Headline:** Planners know things early that no system knows. Don't try to beat that: capture it, and measure whether it helps.

**Weekly routine**
1. **Sunday night (automated):** a scheduled batch job runs with no one involved and produces every forecast with a "why it moved" breakdown.
2. **Monday:** planners review the ~50 exceptions only; accept or override **with a reason code**.
3. **Planning meeting:** discuss big changes and big disagreements only.
4. **Stored and scored:** the model's forecast and the final (after-override) forecast, both kept with the **planning date**, so each can be scored when actuals arrive.

*Why Sunday?* The sales week closes Saturday; Sunday's run uses the complete week, and forecasts are ready Monday morning for review before the weekly order cut-off (e.g. Tuesday). Any day works if it follows the week's close and precedes the order review; Sunday is an assumption checked in week 1.

*Why the planning date, not who overrode?* We score the **process**, not individuals: model vs final forecast per segment (launch, streamer, normal weeks). No planner IDs, so planners aren't afraid to override, and the planning date is what lets us replay "what did we know, and decide, on that day?"

**"Why it moved"** — *Headsets DE, week 46:*

| Baseline | Pre-Black-Friday | 20% promotion | Stock-out correction | Older models fading | **Forecast** |
|---|---|---|---|---|---|
| 2,000 | +200 | +300 | +100 | −200 | **2,400** |

Without it, a planner who knows about the promotion adds +30% on top → 3,120. The promotion is already in. That double-count is ~700 surplus headsets ≈ **€42,000**.

**`[AI]` In the planning meeting:**
- Writes the breakdown as a sentence: *"Up 400 vs normal: Black Friday +200 and the 20% promotion +300 (both already included), stock-out correction +100, older models fading −200."*
- Briefs the ~50 exceptions on Monday: what moved, why, and what the planner overrode last time in a similar week.
- Numbers come from the model's breakdown; AI only phrases them, so the sentence always matches the table.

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

**Measure error the way money works: big categories count more**

| Series | Sold | Off by | % off |
|---|---|---|---|
| Headsets DE | 2,000 | 200 | 10% |
| Collector's AT | 50 | 50 | 100% |

- **Simple average says 55%:** looks terrible, because 50 collector's editions count as much as 2,000 headsets.
- **Total off ÷ total sold says 12%** (250 ÷ 2,050): matches reality. **Our main measure.**
- **Also check the direction:** always too low means repeated stock-outs, which costs more than random misses.

*(speaker notes)* The simple average is MAPE (mean absolute percentage error); total off ÷ total sold is WAPE (weighted absolute percentage error); the direction check is bias. In stock value, a miss of 50 collector's editions is ~€5,500 (50 × €110 cost); a miss of 200 headsets is ~€12,000 (200 × €60), so the measure should weigh headsets more, and WAPE does. Bias example: Consoles DE under-forecast by 10% every week → we run out every week, even if the error looks "only" 10%.

**Running out and having too much don't cost the same**

| | Consoles | Football game |
|---|---|---|
| One unit short costs | €60 | €12 |
| One unit extra costs | €5 | €15 |
| So buy to cover demand | **92%** of the time: high end of the range | **44%** of the time: just below "likely" |

- **Consoles:** running out costs 12× more than a leftover → buy high.
- **Football game:** a leftover costs more than a lost sale → buy cautiously.
- Same kind of forecast, different buy. **That's why we give a range, not one number.**

*(speaker notes)*
- *Why €60 short for a console:* €30 margin on the console + ~€30 on games bought with it, and the customer may go elsewhere. *Why €5 extra:* consoles keep their value; a leftover just waits a few weeks to sell (cash and storage).
- *Why €12 short for the game:* its margin. *Why €15 extra:* once next year's edition launches, a leftover copy is discounted below cost.
- *Rule:* cover demand short ÷ (short + extra) of the time. Consoles 60 ÷ 65 ≈ 92%; game 12 ÷ 27 ≈ 44%. (Known as the newsvendor rule.)
- *In units:* forecast likely 2,400, "8 in 10" range 1,900–3,100. Consoles-type item → buy at the top, ~3,150 (92% is just above the range's 90% end); game-type item → buy ~2,350, just below likely. The model gives the range; the cost of each mistake picks the point.

**What we report:** WAPE · bias · skill vs "same week last year" (MASE) · **FVA vs planners** · range coverage (*"8 in 10" should hold ~80% of actuals*) · all of it by country, category, promotion and launch weeks · business: stock-outs, leftover stock, planner hours.

**Go-live checks, agreed before the trial**
- Beats manual in at least **7 of 10** categories.
- **No country** gets worse (within 5%).
- Ranges are honest: "8 in 10" really holds **8 in 10 times**.
- **No more stock-outs** than before.
- **Doesn't jump** week to week more than manual (Slide 8).

*(speaker notes)* All checks use forecasts made 8–12 weeks ahead, over the trial period. "Categories" means category × country series (~450): the model's error must be ≤ manual in at least 315 of them. The country check adds up all categories per country, so a model can't pass by doing well in big countries while failing a small one (*Italy: model 16% vs manual 11% → fail*). Range tolerance: 75–85% of actuals inside the "8 in 10" range. Why agree them up front: the go-live decision is based on facts, not on who argues best.

**Defend it**
- *Overfitting the backtest?* Untouched final hold-out, limited tuning, simple models. Gains that appear only after heavy tuning aren't trusted.
- *How do you show business value?* Simulate the ordering rule on backtest forecasts: lost margin + leftover stock, model vs manual. And roll out by category, comparing with categories not yet switched, not before vs after.

*Ref: Slide 11; E5*

---

## Slide 8 — Backtesting honestly: what history can't tell us

**Headline:** Past sales were shaped by past orders and supplier limits; and a forecast that jumps every week is useless even when it's accurate.

**Past sales were shaped by past decisions.** In reality we only sell the stock we have, and that stock came from what Purchasing ordered (using the *manual* forecast) and what suppliers could deliver. The backtest forecasts demand without knowing those orders or supplier limits, so:
- **Don't score against raw sales in out-of-stock weeks.** *Consoles DE wk 48: sold 3,000 because only 3,000 were delivered; the model said 5,000.* That's not a 40% model error. Score against stock-out-corrected demand, or report in-stock weeks separately.
- **Supplier caps make the actual equal the cap, not demand.** Allocated weeks (*got 4,000 of 10,000 PS5 Pro*) are flagged and excluded from the accuracy score.
- **We can't replay "what if we had ordered by the model".** Actuals followed the manual forecast's orders, so a higher model forecast can't show the extra sales it would have made. This favours the manual forecast slightly; the live side-by-side trial and the ordering simulation (Slide 7, Defend it) close the gap.
- **Use inputs as known on the day:** promotion calendar, stock-out flags and orders on the way as they were on that Sunday, not as later corrected.

**Forecast stability: does it jump around week to week?** We forecast week 46 every Sunday from week 34 to 37 (12 down to 9 weeks ahead). Each run should move only when something real changed.

| Forecast for week 46, made in week | 34 | 35 | 36 | 37 |
|---|---|---|---|---|
| Stable | 2,400 | 2,450 | 2,400 | 2,600 *(promotion added)* |
| Unstable | 2,400 | 3,100 | 2,100 | 2,900 |

- Unstable forecasts mean features are too sensitive (one noisy week of searches swings the forecast) or the model keeps switching. Purchasing can't act on them, and planners stop trusting them even if the average error is fine.
- Measure: average change between runs for the same target week; changes without a "why it moved" reason (no new promotion, launch or event) are flagged.
- Fixes: smoothed inputs, the accuracy-weighted blend (Slide 5), switching models only on clear repeated wins.
- Also a go-live check (Slide 7): doesn't jump week to week more than manual.

**Defend it**
- *Doesn't excluding capped and out-of-stock weeks flatter the model?* They are excluded for both model and manual, and reported separately, so the comparison stays fair.
- *Isn't some week-to-week movement good?* Yes, when there's a reason: a new promotion, launch or event. We flag only moves that "why it moved" can't explain.

*Ref: Slide 11; E5*

---

## Slide 9 — Running it every week: production and monitoring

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

- **Business outcomes: balance out-of-stock against overstock.**
  - **Out of stock = lost sales.** Lost margin now, and the customer may buy elsewhere next time. *Consoles DE: 2,000 short × €60 margin ≈ €120k.*
  - **Overstock = inventory cost sitting idle.** Cash tied up, warehouse space, and markdowns when it goes out of date. *500 extra football games: discounted after the next edition launches.*
  - The goal is the balance, not zero of either: cutting stock-outs by doubling stock isn't a win. Track both together per category, priced in €: lost sales (corrected demand − sales) and holding + markdown cost. The target balance per category comes from the cost rule on Slide 7 (consoles buy to ~92% chance of not running out; football games ~44%).
  - Every error priced in euros. Stock-outs and leftover stock compared by error band: if they don't fall with error, the bottleneck is ordering or supply, not the forecast. Each stock-out traced: *Consoles DE wk 48: forecast 5,000, ordered 5,000, delivered 3,000* → a supply problem, not counted against the model. Likewise, **forecast error** (forecast vs demand) is tracked separately from the **order effect** (order vs forecast: pallet / minimum-order rounding, supplier caps), so a pallet decision isn't blamed on the forecast (Slide 2).
- **Adoption.** Override rate in Italy 20% → 0%: are planners still looking?
- **`[AI]` Triage.** For the top-cost series in the league table, AI drafts a root-cause note by checking data checks, overrides, stock and deliveries: *"Consoles DE wk 48: forecast 5,000, ordered 5,000, delivered 3,000 → supply shortfall, not forecast error."* An analyst decides the action.

**Retraining:** blend weights weekly · parameters monthly · features and ladder quarterly or after big changes. A new version goes live **only if it beats the current one** on the replay test and go-live checks; automatic rollback otherwise. Override reasons feed the improvement backlog: *if streamer overrides beat the model by 10 points for two quarters, that's the business case for the streamer register.*

**Governance:** aggregated data only, no personal customer data; the LLM helper is EU-hosted and every extracted event is human-confirmed; one page of documentation per model version.

**Defend it**
- *Why not real-time?* No decision needs it; more cost and failure points.
- *Pipeline fails on forecast day?* Last good forecast + simple fallback, with a visible warning. Never silently degraded numbers.
- *What if the AI is wrong?* It never touches a number. It only works from our own data and cites the rows it used; every explanation, extracted event or reason code is confirmed by a person; if the AI helper is down, the forecast still runs, and planners type entries manually.

*Ref: Slide 12; E7*

---

## Slide 10 — Risks and trade-offs

**Headline:** The biggest risk is adoption, not accuracy. A model 10% better that's ignored is worth zero.

| Risk | Example | Mitigation |
|---|---|---|
| Planners ignore it | Spreadsheet runs in parallel forever | Co-design, side-by-side first, "why it moved", scored overrides |
| Teams stop feeding inputs | Streamer register goes empty | Input contracts; `[AI]` one-click capture; each team gets its scorecard |
| Out-of-stock history | Shortage teaches "2,000/week" | Out-of-stock weeks treated as missing, not zero; frozen smoothing + in-stock correction |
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

**Stop rule:** if after a full side-by-side cycle the model can't beat the spreadsheet anywhere meaningful, re-scope.

*Ref: Slide 13; Part C*

---

## Slide 11 — The first 90 days

**Headline:** Side by side, then a trial, then scale, with value measured, not promised.

| Weeks | Phase | Move on when |
|---|---|---|
| 1–2 | Discovery: sit in a planning cycle, check assumptions, collect past forecasts | Assumptions confirmed, data checked |
| 3–6 | Side-by-side with the spreadsheet; nothing changes for the business | Planners can explain the model's numbers |
| 7–10 | Trial: Headsets & Consoles × DE & FR start from the model | Go-live checks (Slide 7) met |
| 11–13 | Scale to all categories and countries | Adoption and accuracy checks met |
| Next quarter | Product level, adding up to v1 | Usable product-level plans |

**Value** (illustrative, per €100m sales, measured before promised): fewer stock-outs ~€75k/year · less leftover stock ~€110k/year · planner time 8 → under 2 hours per cycle. Measured against categories not yet switched over.

**Team:** 2 data scientists, 2 data engineers, a PM, and the **planning lead as co-owner**. *"The model proposes, the planner decides."*

> **Success at 90 days: a forecast the planners defend in their own meeting.**

*Ref: Slides 14–15; Part C*
