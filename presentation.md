# Demand Forecasting for a European Digital-Entertainment Retailer
### HSE Data Science Technical Case — Challenge 2
Rajinder Singh · Text presentation + defence notes for a 90-minute panel

---

## How to use this document

| Part | What it is | When you use it |
|---|---|---|
| **A. The talk** (slides 0–15) | What you present. Each slide: plain words → worked example with numbers from this retailer → why → alternatives. Slide 0 introduces the example series reused throughout. | First ~20–25 min |
| **summary.md** (separate file) | 1–2 page version of the whole proposal — the "concise document" to send ahead. | Before the interview |
| **B. Assumption register** | Every assumption, why it is reasonable, what changes if it is wrong, how to validate it. | When asked "why did you assume X?" |
| **C. Decision log** | Each design choice vs. the alternatives, and what would change your mind. | When asked "why not Y?" |
| **D. What else I could have shown** | Deliberate omissions and why. | "What would you add with more time?" |
| **E. Counter-question bank** | ~50 likely questions with short answers. | The remaining ~60 min |
| **F. Numbers & formulas to carry** | Sizing, newsvendor, metric definitions. | When they push on specifics |
| **G. Methods cheat-sheet** | One-paragraph explanations of methods named in the talk. | When they ask you to go deep |
| **H. Lessons from forecasting competitions** | What Kaggle/M-competition winners did, what it means for this design, and where competitions mislead. Deep dives per competition in the `competitions/` folder. | "Why this model?", "What does the evidence say?" |

**Suggested 90-minute split:** 20–25 min talk → 60–65 min discussion → 5 min your questions to them.
**Answer pattern for every question:** headline (1 sentence) → reason (1–2 sentences) → what would change my mind (1 sentence) → stop.

---

# PART A — THE TALK

**Presenting rule: business example first → numbers → technical term last.**
The panel is technical, so they will ask for the method — but they'll remember the example. Every slide below has:
*In plain words* → *Example with numbers* → *Why this approach* → *Alternatives* → *Speaker note*.

---

## The lifecycle at a glance (agenda — show this right after the title)

The brief lists the stages it wants covered. Use that list as the agenda, so the panel can see every stage is covered.

| Brief's lifecycle stage | Slide | One-line answer |
|---|---|---|
| Why this challenge | 2 | Closest to what I've owned: a multi-country customer-demand forecast and the cross-team plan built on it |
| Problem framing | 3–5 | A buying decision: how much to commit 8–12 weeks ahead, per category × country |
| Assumptions under ambiguity | 3 (+ Part B) | Chosen so that being wrong changes settings, not the design |
| Data | 6–6b | Four kinds of input; empty shelves ≠ low demand; never use information we wouldn't have had; every team's input has an owner, a deadline and a score |
| Exploratory analysis | 7 | An automated profile of every series; people only review what's flagged |
| Features | 8 | ~15 features, each known on the day we forecast, each explainable |
| Modelling | 9–10 | A ladder from simple to advanced; blend per series; planners stay in control |
| Validation & metrics | 11 | Replay history at the buying horizon; beat the planners; count money, not just error |
| Production & monitoring | 12 | Weekly batch; every forecast reproducible; drift, error and business outcomes monitored, with errors ranked by euros; every alert has a defined response |
| Risks & trade-offs | 13 | The biggest risk is adoption, not accuracy |
| Rollout & business impact | 14 | Side-by-side → trial → scale; value measured, not promised |

**Timing for a ~20-minute talk** (everything else goes to Q&A):

| Slide | Minutes | | Slide | Minutes |
|---|---|---|---|---|
| 0 + 1 Example & thesis | 1.5 | | 9 Model | 2.5 |
| 2 Why this challenge | 1.5 | | 10 Planners in control | 1.5 |
| 3 Brief & assumptions | 1.5 | | 11 Validation & metrics | 2 |
| 4 The decision | 1.5 | | 12 Production & monitoring | 1 |
| 5 What makes it hard | 2 | | 13 Risks | skip → Q&A |
| 6 Data (skip smoothing detail) | 1.5 | | 14 Rollout | 1 |
| 6b Who knows what (table + point 3) | 1 | | 15 Close | 0.5 |
| 7 EDA | 1.5 | | **Total** | **~21** |
| 8 Features (table only) | 1 | | | |

---

## Slide 0 — Meet the example (used on every slide)

All numbers are **illustrative** (made up but realistic). Say so once, early: *"These numbers are invented to show the reasoning; the first two weeks of the project would replace them with real ones."*

**The retailer (assumed shape):**
- ~300,000 products (SKUs), ~15 countries, ~30 product categories
- → ~450 "category × country" combinations (e.g. *Gaming Headsets in Germany*)
- Planning team: ~1 full working day per weekly forecast cycle

**Four example series we keep coming back to:**

| Example | Normal weekly demand | Price | Margin per unit | What makes it interesting |
|---|---|---|---|---|
| **Gaming Headsets × Germany** | 2,000 units | €80 | €20 | Frequent promotions, streamer effects |
| **Consoles × Germany** | 5,000 units | €500 | €30 (thin) + ~€30 on games/accessories bought with it | Supply shortages, generation changes |
| **Annual football game** (one SKU, Europe) | 10,000 units/week before the new edition | €70 | €12 | Collapses when next year's edition launches |
| **Collector's Editions × Austria** | 50 units | €150 | €40 | Tiny volume — breaks some metrics |

---

## Slide 1 — The one-line thesis

**In plain words:**
> **Don't replace the planners. Replace the spreadsheet.**
> Let the computer do the repetitive number-crunching; let the planners spend their time on the few things only they know about.

**Example with numbers:**
Of the ~450 category × country series, in a typical week maybe ~400 are "business as usual" — no launch, no big promotion, no streamer event. A model can forecast those in minutes. That leaves ~50 that genuinely need a planner's judgement (a console bundle promotion, a streamer partnership, a delayed game launch).

| | Today | Proposed |
|---|---|---|
| Planner time on 400 "normal" series | most of the day | ~0 (auto-forecast, spot-check) |
| Planner time on 50 "special" series | squeezed into what's left | the whole review (< 2 hours) |
| Can we say how good the forecast was? | No | Yes, for every series, every week |

**Why this approach:** the brief asks for *faster, more scalable, easier to evaluate, trustworthy*. Three of those four are about process and measurement, not about a cleverer model.

**Speaker note:** Say the thesis in the first 60 seconds. Everything after is evidence for it.

---

## Slide 2 — Why I chose Challenge 2

**In plain words:** I chose the problem closest to what I've actually done, and where the hard part is people trusting the numbers — which is exactly what the brief stresses.

- **What I owned:** at Zooplus I primarily owned the **outbound demand forecast**: customer orders, delivered as parcels, for 25+ countries (country × day, 4 weeks to 2 years ahead). I turned it into a four-month plan with Sales, Marketing, Purchasing and Category Management.
- **Two vocabulary terms worth explaining in one line:** at Zooplus, *outbound* = what customers order from us (demand), and *inbound* = the SKU-level forecast used to order stock from suppliers (purchasing). My depth is outbound, i.e. customer demand.
- **The other side of the table:** for the **inbound SKU-level forecast** I was the **business stakeholder**. A technical team maintained the algorithms, backend and forecast storage. My role was to drive accuracy improvements: where the forecast was failing, why, and what to change. That's where I saw the stock-out smoothing and per-SKU model selection I'll come back to. I handed it over during a company restructuring.
- **Why that matters for this case:** the planning team in the brief are the business stakeholders of a forecast. I've been in their seat, so I know what makes a stakeholder trust a forecast, or quietly go back to the spreadsheet.
- **Why it transfers:** the v1 I'm proposing (category × country × week) is an aggregate, many-country forecast with country holidays, promotion peaks, Black Friday and a lead-time-driven decision. That's the shape of problem I owned. The SKU work tells me what phase 2 involves.
- **Where I'm less deep (say it before they ask):** product launches and lifecycle effects at item level. That's why I'd lean on the category managers and on analog methods there.
- The case describes a transition I have lived: a **good** manual process asked to scale without losing its context.

**Why not the others** (be fair — someone on the panel may own them):

| Challenge | What it's really about | Why not me, here |
|---|---|---|
| 1. Customer valuation | The model finds people who'd buy anyway; marketing needs people who buy *because of* the action. That's a different question ("who is persuadable?"). | Good problem; I'd be reasoning more from theory than ownership. |
| 3. Pricing | Discounts aren't random, so "discounted products sell more" doesn't prove discounts *cause* sales. | Needs willingness to run price experiments; less of my direct experience. |
| **2. Forecasting** | Half modelling, half getting a proud team to trust it. | **Chosen:** I've done both halves — the forecast and the cross-team plan built on it. |

**Bridge sentence:** "All three share one trap — the business's own actions (discounts, campaigns, stock) distort the data. I'll show where that trap appears in forecasting too."

---

## Slide 3 — Reading the brief: what's missing, and what I assume

**In plain words:** The brief leaves gaps on purpose. I fill each gap with a stated assumption and a reason, and I've tried to choose assumptions that only change *settings*, not the *design*.

**Example with numbers — why I assume the manual forecast is by category, not by product:**
- One working day ≈ 8 hours ≈ 28,800 seconds.
- 28,800 seconds ÷ 300,000 products ≈ **0.1 seconds per product.** Nobody forecasts that way.
- 28,800 seconds ÷ 450 category × country series ≈ **1 minute per series.** That's plausible.
→ So today's decision is almost certainly made at category level. I build v1 there.

**Example with numbers — why the horizon is 8–12 weeks:**
- A headset ordered from an Asian supplier today takes ~8 weeks (production + shipping) to arrive, plus ~2 weeks until we next review the order.
- So an order placed *this week* covers demand in *weeks 8–12*. Next week's stock is already on a ship.
→ Being accurate next week doesn't help the buying decision. Weeks 8–12 do.

**The full list of gaps:**

| Missing from brief | My assumption | Reason |
|---|---|---|
| Level of detail | Category × country × week | The 0.1-seconds-per-product arithmetic above |
| Who uses the forecast | Purchasing (how much stock to buy) | Brief mentions supplier constraints and stock — only matters if the forecast drives buying |
| How far ahead | 8–12 weeks | Supplier lead time + review period |
| How often | Weekly | Promotions and buying run weekly |
| How "performs well" is measured | It isn't, formally | No model in production → almost certainly no stored, scored forecasts |
| Stock-out records | Exist but imperfect | Every retailer has warehouse data; quality varies |

**Speaker note:** "If any of these is wrong, tell me — the design survives, only the settings change."

---

## Slide 4 — Start from the decision, not the prediction

**In plain words:** A forecast only has value if it changes a decision. Here the decision is: **how many units should we commit to buying, 8–12 weeks ahead, per category and country?**

**Example with numbers — three numbers people mix up:**

*Gaming Headsets × Germany, week 46 (pre–Black Friday):*

| Number | Value | Meaning | Owner |
|---|---|---|---|
| **Forecast** | 2,400 units | What customers will probably want | Data science + planners |
| **Plan** | 2,100 units | What we can actually get (supplier can only deliver 2,100) | Purchasing |
| **Target** | 3,000 units | What Sales would *like* to sell | Sales leadership |

If someone quietly sets the forecast to the target (3,000), we buy ~600 extra headsets × €60 cost ≈ **€36,000 of stock** that will probably end up discounted. Keeping the three numbers separate and visible is a design decision.

**Scope:**
- **v1:** category × country × week, 8–12 weeks ahead, with a range (not just one number).
- **Phase 2:** individual products, connected to the v1 totals.
- **Not in v1:** setting prices (that's Challenge 3), automating purchase orders, replacing the planning meeting.

**The brief's four words, made measurable:**

| Brief says | Measured as | Example target |
|---|---|---|
| Faster | Planner hours per cycle | 8 hours → under 2 |
| More scalable | Planner hours as we add countries | Adding country #16 adds ~0 planner hours |
| Easier to evaluate | Share of forecasts stored and scored | 100% — model *and* human |
| Trustworthy | Can a planner explain every number? | Every number comes with "why it moved" |

**Alternatives considered:**
- *"Just maximise accuracy"* → no: a forecast 10% more accurate that nobody uses is worth €0.
- *"Optimise the whole inventory end to end"* → too big for v1; it's a natural phase 3.

---

## Slide 5 — What makes *this* retailer hard

**In plain words:** Selling consoles, games and PC parts is harder to forecast than selling groceries. Five reasons, each with an example.

**1. Products die when their successor arrives.**
*Annual football game:* sells 10,000/week in August. New edition launches late September. Within 3 weeks the old edition drops to ~1,500/week and its price halves.
A naive model that looks at the last 8 weeks would forecast ~9,000 for October → **~7,500 surplus units a week** of a product losing value fast.
→ The model needs to know *where each product is in its life* (weeks since launch, successor announced, successor released).

**2. The best-sellers keep changing.**
In March, the top 20 headsets make up ~60% of headset sales. By November, maybe 12 of those 20 have been replaced by new models.
→ Forecasting each product individually is fragile. Forecasting the *category* is stable, because the total "headset demand" doesn't change much when one model replaces another. That's another reason v1 is at category level.

**3. Events are different sizes and come at different times.**
- 20% off a console and 20% off a cable are completely different events.
- A new product has no history at all.
- A big streamer review can double a product's sales — or do nothing — and is often only announced a few days ahead.

**4. Sales are not demand (when we run out of stock).**
*Consoles × Germany, during a shortage:* customers want 5,000/week, but we only have 2,000. Sales show 2,000.
A model trained on this learns "consoles sell 2,000/week." When supply returns, we order 2,000 — and run out again.
Lost: 3,000 consoles × (€30 console margin + €30 on games/accessories) = **~€180,000 per week.**
→ The model must know when shelves were empty.

**5. Two kinds of customers sit inside every number.**
The brief says the customer base is very diverse: some loyal, frequent and engaged; others new or occasional. Even at category level, they make up different parts of demand and react differently to the same drivers.

*Headsets × Germany, 2,000 a normal week:*

| | Loyal / repeat | New / occasional |
|---|---|---|
| Share of a normal week | ~1,200 | ~800 |
| Behaviour | Steady; upgrade cycles; pre-order; buy at launch | Arrive on Black Friday, promotions, streamer spikes |
| Where Black Friday's +600 comes from | ~100 | **~500** |
| Price sensitivity | Low | High: deeper discounts matter |
| Early signals | Pre-orders, wishlists, logged-in browsing (weeks ahead) | Search, traffic (days ahead) |
| Share of forecast uncertainty | Small | Most of it |

**Why it matters:** the same 20% promotion lifts sales more in a category with more new customers. If Marketing runs an acquisition campaign, the mix shifts, the promotion effect shifts, and a model that ignores the mix drifts without anyone noticing.
→ The model needs a few **customer-mix features** (Slide 8), and the mix is **monitored for drift** (Slide 12).

**Speaker note:** "Most forecasting projects fail on these five things, not on the choice of algorithm."

---

## Slide 6 — The data, and two rules for using it

**In plain words:** Not every piece of data should be used the same way. I sort every input into four kinds:

| Kind | Plain meaning | Example |
|---|---|---|
| **Signal** | What customers did | Orders, website visits, searches, wishlists, pre-orders |
| **Driver** | What *we* plan to do that changes demand | Promotions, price changes, launches, streamer deals |
| **Constraint** | What limited sales | Empty shelves, supplier allocations, minimum order sizes |
| **Context** | The world around us | Public holidays, school holidays, Black Friday, competitor prices |

**Rule 1: Empty shelves explain low sales, not low demand.**
*Example (consoles):* sold 2,000 in a week where we were in stock only 40% of the time.
Simple correction: 2,000 ÷ 0.40 ≈ **5,000 estimated demand.** That's the number the model should learn from.
(Start with this simple correction; use more sophisticated ones later where it matters.)

**What I did in practice: forecast on *smoothed* demand, not raw sales.**
On the inbound SKU forecast, where I was the business stakeholder working with the technical team, the models weren't fed raw weekly sales. They were fed an exponentially smoothed demand series:
*smoothed this week = α × sales this week + (1 − α) × smoothed last week.*
- A short stock-out only **dents** the series instead of crashing it to zero, so the forecast after the stock-out is still roughly right.
- If a product is genuinely no longer sold, the smoothed value **fades to zero by itself**, with no manual clean-up.
- It costs nothing extra: no additional data, and it works across hundreds of thousands of SKUs.

*Example — Consoles × Germany, true demand 5,000/week, α = 0.2, completely out of stock:*

| Weeks out of stock | Raw sales | Smoothed demand | Smoothed, but **frozen** while out of stock | True demand |
|---|---|---|---|---|
| 0 | 5,000 | 5,000 | 5,000 | 5,000 |
| 1 | 0 | 4,000 | 5,000 | 5,000 |
| 2 | 0 | 3,200 | 5,000 | 5,000 |
| 4 | 0 | 2,050 | 5,000 | 5,000 |
| 6 | 0 | 1,310 | 5,000 | 5,000 |

**Why it worked:** most stock-outs at product level are short (1–2 weeks). A 20% dent for one week is a big improvement on feeding the model a zero.

**Where it breaks (say this before they do):**
1. **It can't tell "no stock" from "no demand".** In a long shortage (like consoles in 2020–22), after 6 weeks it says 1,310 when customers want 5,000. We'd order a quarter of what we need.
2. **Partial stock looks like falling demand.** If we sell 2,000 because that's all we have, the smoothed value drifts from 5,000 → 4,400 → 3,920 → 3,540 → … towards 2,000.
3. **It's slow to react to real changes.** A real jump (a streamer hit, a price cut) gets spread over several weeks.

**How I'd extend it here:**
- Use the stock-out flag to **freeze** the smoothed value while the product is unavailable (treat those weeks as *missing*, not *zero*) — the right-hand column above.
- For partly-in-stock weeks, use the sales ÷ in-stock-rate correction from Rule 1 before smoothing.
- Let the **product's lifecycle status** (discontinued, replaced by successor) decide when demand goes to zero — not the zeros themselves.
- Safety valve: if a product has been out of stock for, say, 8+ weeks with no lifecycle signal, start fading and flag it to a planner, so a frozen value doesn't keep a dead product alive forever.

**Rule 2: If we don't know it when we make the forecast, the model can't use it.**
*Example:* forecast is produced on Sunday. On Wednesday Marketing learns a big streamer will feature our headsets on Friday.
- The model couldn't have known on Sunday → it's **not a model input**.
- The planner adds it as an **override**: "+800 units, reason: streamer tier A, valid week 47 only".
- If we pretended the model knew in our historical tests, the tests would make the model look better than it can ever be in real life.

**Data we'd ask the data engineers for, in priority order:**
1. When were products out of stock? (without this, history is misleading)
2. The promotion calendar as structured fields — type, depth, length, channel, who pays — not free-text emails.
3. The launch calendar as a data feed, not a slide deck.
4. A register of streamer/influencer events.
5. Website traffic and search by category × country × day.
6. **A log of every planner override, with a reason** — this becomes both a model input and a way to score humans and model fairly.

**Alternative considered:** throw every column into the model → rejected: hard to explain, easy to accidentally use information we wouldn't really have.

---

## Slide 6b — Who knows what, and when

**In plain words:** Today's spreadsheet is really the place where four teams' knowledge meets. Sales, Marketing, Purchasing and Category Management each know something the others don't, often before it reaches any central system. If we only model the sales history, we lose exactly what makes the manual process good. So for every team I want to know: **what do they give, how early do they know it, which way do they tend to lean, and how does it get into the system?**

| Team | What they give | Known how early? | Typical lean | How it enters the system | What they get back |
|---|---|---|---|---|---|
| **Sales** | Targets, large/B2B orders, marketplace deals | Weeks | Optimistic: target 3,000 vs forecast 2,400 (Headsets DE) | Target kept **separate** from the forecast (Slide 4). Confirmed large orders → known-demand input | The forecast-vs-target gap, early enough to act on it |
| **Marketing** | Promotion calendar, campaigns, **streamer and influencer deals** | Promotions: weeks. Streamers: often days, and in someone's inbox | Overstates uplift: headset promotions look like +50%, really ~+15% | Promotions as structured fields (type, depth, who pays). Streamers in a register. Anything known after forecast day → **override with reason code** | Measured uplift for each promotion and streamer event |
| **Purchasing** | Supplier lead times, allocations, minimum order sizes, inbound arrival dates | Good, from supplier systems | Anchors to what's available | A **constraint**: shapes the *plan* (2,100), never the *forecast* (2,400) | A range, so they can choose how much risk to buy at |
| **Category Mgmt** | Launches, delistings, successor products, assortment changes | Months, but launch dates slip | Optimistic about their own launches | Launch calendar as a data feed. Lifecycle status (it also decides when smoothed demand fades to zero, Slide 6) | "Your launch vs similar past launches" |
| **Planning team** | Combines all of the above and adds judgement | — | — | Owns the exception review and the overrides (Slide 10) | 8 hours → under 2 per cycle |
| *Data engineers / PM* | Pipelines and feeds / access to and agreements with the business teams | — | — | Build the input feeds; the PM owns the input contracts below | — |

**Three design points that follow:**

**1. An input contract for each team.** Each input has an owner, a format, a deadline and a default if it's missing.

*Example — the promotion calendar:*

| | |
|---|---|
| Owner | Marketing (promotion manager per category) |
| Format | Structured form: product group, country, dates, type, depth, channel, supplier-funded? |
| Deadline | Locked by Thursday for Sunday's run |
| If missing | No promotion assumed; the series goes on Monday's exception list |

This turns "siloed information" from a complaint into a process. The PM negotiates these contracts; data engineering builds the feeds.

**2. Timing decides the path.** If a team knows it before forecast day, early enough for the 8–12-week horizon, it becomes a **feature**. If it arrives later, it becomes an **override**. This is Rule 2 from Slide 6, applied team by team. Over time the goal is to move inputs from the override path to the feature path, by getting them registered earlier.

**3. Measure every source, not only planners vs model.** Score each team's inputs the same way we score the forecast.

*Example — the streamer rule of thumb:* three past tier-A events gave +5%, +120% and +10%. The simple average, +45%, is the kind of number that ends up in a spreadsheet. But the +120% coincided with a game launch. Without it, streamers added ~+7%, which is why Slide 9 uses a cautious ~+15% with a wide range. This makes the conversation about the *input*, not the *person*. Each team also gets its own scorecard back, which gives them a reason to keep their data clean.

**Why this matters for adoption:** the planning team is the visible owner, but the forecast is only as good as what the other four teams feed it. If Marketing sees its streamer register used and scored, it keeps filling it in. If it only sees requests for more data, it stops.

**Alternatives considered:**
- *Plug every team straight into the model* → rejected: late and optimistic inputs would leak into the backtest and inflate uplift.
- *Ignore team inputs, use history only* → rejected: throws away the main strength of the manual process, which the brief says is good.
- *Planners keep collecting everything by email* → that's today's process. It works, but it doesn't scale and can't be measured.

---

## Slide 7 — First look at the data: EDA that scales

**In plain words:** Before building anything, look at the data. But with 450 series now and 300,000 products later, nobody can look at charts one by one. So EDA is built as an **automated profile**: the same checks are computed for every series and summarised in one table, and people only look closely at what gets flagged.
> **Profile every series, review the exceptions.**

**Step 1 — One row per series, computed automatically.**

| Check | What it tells us | Headsets DE | Consoles DE | Collector's Ed. AT |
|---|---|---|---|---|
| Length of history | Enough data to model? | 4 years | 4 years | 18 months |
| Weeks with poor stock (in-stock < 90%) | How much history hides real demand | 3% | **17%** | 8% |
| Share of volume sold on promotion | How much promotions matter | **35%** | 10% | 0% |
| Share of the year sold in Nov–Dec | How strong the peak is | 25% | 35% | 20% |
| Demand pattern (how often it sells, how much it varies) | Which kind of model fits | Steady | Erratic | Lumpy |
| Error of "same week last year" | How hard it is to forecast | 20% | 35% | 70% |
| Breaks and outliers | Where history needs care | none | 2020–22 shortage | category re-mapped 2024 |
| Data quality | Missing weeks, negative sales, duplicates | OK | 2 missing weeks | OK |

**Step 2 — Summarise the whole portfolio, not one series.**
*Demand pattern across 450 series:* 300 steady, 90 erratic, 40 occasional, 20 lumpy.
*Value × predictability grid* (tells planners where to spend their time):

| | Predictable | Variable | Very variable |
|---|---|---|---|
| **High value** | 60 → automate, spot-check | 40 → automate, review on events | **25 → planner focus** (e.g. Consoles DE) |
| **Medium value** | 70 → automate | 60 → automate, review on events | 35 → review monthly |
| **Low value** | 100 → simplest method, no review | 15 → simple method | 45 → forecast at a higher level |

This is where the "~50 series a week need a planner" from Slide 1 comes from: the 25 high-value, very variable series, plus whichever series have a launch, promotion or streamer event that week.

**Step 3 — Every finding becomes a design decision.** (This is the point of EDA.)

| Finding (example) | Decision |
|---|---|
| Consoles were short of stock in 17% of weeks, mostly 2020–22 | Stock-out correction is mandatory for hardware; treat 2020–22 as a separate period |
| 35% of headset volume is sold on promotion | Promotion type and depth are must-have features; test accuracy on promotion weeks separately |
| Games sell 35%+ of the year in Nov–Dec and launch weeks | Country-specific peak calendars; launch analogs |
| 60 series sell only occasionally or in lumps | Don't force one model: use intermittent-demand methods or forecast them at a higher level |
| "Gaming peripherals" was split into new categories in 2024 | Rebuild history under the new categories before modelling |
| Planners' past forecasts exist for only the last 6 months | Start capturing them from week 1 |

**Why it scales:**
- It's written once as code (a profiling job) and runs on every series: 450 now, 300,000 in phase 2, in minutes.
- The output is a table; charts are only produced for flagged series.
- After launch, the same checks run every week, so EDA becomes data monitoring (Slide 12). **Profile once, monitor forever.**
- It's a great discovery tool with planners: *"Consoles were short of stock 17% of the time. Does that match what you saw?"*
- It also supports doing category first: at category level ~13% of series are occasional or lumpy (60 of 450); at product level it's typically more than half.

**Alternatives:**
- *Manual notebook EDA per category.* Right for the first few deep dives (e.g. consoles), but it doesn't scale and can't be repeated each week.
- *Off-the-shelf profiling tools.* Good for basic column checks (missing values, types), but they don't understand time-series ideas like stock-outs, promotion share or demand patterns. Use them for the basic checks and build the time-series profile ourselves.

**Speaker note:** "EDA isn't a phase you finish. It's a job you schedule."

---

## Slide 8 — Features: what the model actually sees

**In plain words:** Each input from Slide 6 becomes a few concrete numbers per series per week. Every one has to pass one test: **would we have known it on the Sunday we make the forecast?**

**Example — Headsets × Germany: forecasting week 46, made on the Sunday of week 36 (10 weeks ahead):**

| Group | Feature | Example value | Known on that Sunday? |
|---|---|---|---|
| History | Same week last year | 2,250 | Yes |
| History | Average of last 4 weeks (smoothed, stock-out corrected) | 1,950 | Yes |
| History | Average of last 13 weeks | 2,000 | Yes |
| History | Growth vs last year, last 13 weeks | +4% | Yes |
| Calendar | Weeks until Black Friday | 2 | Yes |
| Calendar | Public/school holidays in that week (Germany) | 0 | Yes |
| Promotion | Planned? Type? Depth? | Yes / % off / 20% | Only if on the calendar 10+ weeks ahead; otherwise an override |
| Promotion | Paid for by the supplier? | Yes | Yes |
| Price | Planned price vs last 8 weeks | −20% | Yes |
| Price | Our price vs competitors | 5% higher | Last known value |
| Lifecycle | Share of category sales from products < 12 weeks old | 30% | Yes |
| Lifecycle | Major successor launch in the window? | No | Yes (launch calendar) |
| Events | Streamer events registered (count, size) | 1 large | Only if registered in time; otherwise an override |
| Leading signals | Searches / page views vs last year, last 4 weeks | +12% | Yes (with a lag) |
| Customer mix | Share of last 13 weeks' demand from repeat vs new customers | 60% / 40% | Yes |
| Customer mix | Active loyal customers in the category (bought in last 12 months) vs last year | +3% | Yes |
| Customer mix | Pre-orders and wishlist adds from loyal customers for the target week | 140 | Yes (as of that Sunday) |
| Customer mix | Planned loyalty actions (members-only pre-release, segment-targeted discount) | None | Only if on the CRM calendar in time; otherwise an override |
| Profile | Demand pattern, country, category | Steady / DE / Headsets | Yes |

**Customer-mix features are aggregates.** Data engineering computes them upstream from orders linked to customer IDs. The forecast only sees counts and shares per category × country × week, never individual customers. The mix share can also be combined with promotion depth, so the model learns that a promotion lifts more where there are more new customers. As with every feature, the replay test decides whether they stay.

Stock levels are deliberately **not** a feature for future demand. They're used to correct past sales (Slide 6, rule 1) and to make the plan feasible.

**Rules for features:**
1. **Known on the day** (Slide 6, rule 2). Every feature carries an "as-of" date, and the replay-history test enforces it.
2. **Few and meaningful over many.** ~15 feature groups, each one explainable in a planning meeting. They also power the "why it moved" breakdown (Slide 10).
3. **The same features for every series.** That's what makes it scale. The model learns category and country differences; we don't hand-craft features per series.
4. **The forecast distance matters.** Ten weeks ahead, "last 4 weeks" is already 10 weeks old. Either train with "weeks ahead" as an input, or train one model per forecast distance.
5. **Planners suggest features, the backtest decides.** Ask "what do you look at?" Each answer becomes a candidate, kept only if it improves the replay-history test. *Example:* weather sounds plausible, but if it improves error by less than 0.2 points, drop it — complexity without value.

**Alternative:** automatically generate hundreds of features (many lags and rolling windows). That can help machine learning at product level, but it's hard to explain and easy to leak. Keep it for phase 2, with leakage tests.

---

## Slide 9 — The model: start simple, earn complexity

**In plain words:** Build a ladder of models from very simple to more advanced. Each step must prove it beats the one below. And the most important comparison is against **the planners' own forecast**.

**Example with numbers — the ladder (illustrative error, lower is better):**

| Step | Model (plain words) | Typical error at 10 weeks ahead |
|---|---|---|
| 0 | "Same as the same week last year" | 22% |
| 1 | Smoothed trend + seasonality | 18% |
| 2 | Regression with promotions, price, holidays, lifecycle | 13% |
| 3 | Machine-learning model across all 450 series (gradient boosting) | 12% |
| ★ | **Today's manual forecast** | 14% |

How to read it: the model only replaces manual work where it is at least as good. And the overall average hides things:

| Week type | Manual error | Model error | Conclusion |
|---|---|---|---|
| Normal weeks | 13% | 10% | Let the model do these |
| Promotion weeks | 15% | 20% | **Planners know something the model doesn't** → find out what, and capture it as data |
| Launch weeks | 30% | 35% | Both struggle → wide ranges + mandatory planner review |

**A possible next rung (phase 2): forecast the two kinds of customers separately.**
Forecast repeat-customer demand and new-customer demand as two series, then add them up.
*Headsets DE, Black Friday week:* repeat customers 1,300 (narrow range) + new customers 1,300 (wide range) = 2,600.
- **Better "why it moved":** "loyal base +100, new customers on Black Friday +500" tells the planner where the risk sits.
- **Better ranges:** the uncertainty is put on the volatile part, not spread evenly.
- **Costs:** twice the series, and the split depends on how well customers are identified (guest checkouts). It's on the ladder like everything else: it has to beat step 3 in the replay test.
- **Rejected for v1:** customer-level repeat-purchase models (e.g. BG/NBD) summed up to demand. They're heavy, they belong to Challenge 1, and the buying decision is at category level.

**Why simple first:** ~450 series × a few years of weekly history is small data. Fancy deep-learning models need far more to shine. And a model you can explain in the planning meeting is a model that gets used.

**Choosing the model for each series — what I did, and how I'd improve it.**
On the inbound SKU forecast (where I was the business stakeholder), each SKU was forecast with several algorithms; the system then looked, for each SKU, at the **last 8–12 weeks of error** and used the forecast of the model that had done best. It's simple, automatic, adapts as products change behaviour, and it's easy to explain: *"this SKU uses smoothing because it was the most accurate recently."*

*Example — one headset SKU, error over the last 10 weeks:*

| Model | Error | Its forecast for week +10 |
|---|---|---|
| Exponential smoothing | 18% | 300 |
| Machine learning (GBM) | 19% | 360 |
| Intermittent-demand method (Croston) | 24% | 330 |

Winner-takes-all → use 300.

**What the panel will probe, and my improvements:**
1. **The winner may just be lucky.** 18% vs 19% over 10 weeks on one SKU is noise. → Only switch models when one is *clearly* better (e.g. > 10% relatively better); otherwise keep the current one or blend.
2. **Flip-flopping.** Week 1 smoothing wins → 300; week 2 GBM wins → 360; week 3 smoothing again → 305. Purchase orders jump around and planners lose trust. → Switch only if the challenger wins several weeks in a row.
3. **Score at the distance we buy at.** Judge each model on the forecasts it made 8–12 weeks ago, not last week's next-week forecast. Otherwise we pick the model that's best at a horizon we don't use.
4. **The last 10 weeks may not look like the next 10.** If the last 10 weeks were a quiet summer and the next 10 include Black Friday, the summer winner may be the peak loser. → Also check same-season-last-year accuracy, or choose by type of week.
5. **Blending usually beats picking.** Weight each model by its recent accuracy instead of winner-takes-all:
   weights ≈ 37% / 35% / 28% → 0.37 × 300 + 0.35 × 360 + 0.28 × 330 ≈ **330**.
   Forecasting competitions (M3, M4, M5) consistently find that combinations beat picking a single best model most of the time — different models' errors partly cancel out.
6. **For slow sellers, choose by group, not by SKU.** A product selling 3 units a week doesn't have enough history to pick a winner. Group SKUs by demand pattern (steady / erratic / occasional / lumpy) and choose the model per group.

**Where this fits in my proposal:** in v1 (450 category series) the same mechanism chooses between the ladder steps for each series, with the improvements above. In phase 2 (individual products), it becomes the core engine — an approach I've seen work in production, and whose weaknesses I saw first-hand as the stakeholder pushing for accuracy.

**How events are handled — with examples:**
- **Promotions.** *Headsets:* weeks with a discount sell 3,000 on average vs 2,000 without → looks like +50%. But most discount weeks were Black Friday and Christmas, when sales would have been ~2,600 anyway. Real effect of the discount: 3,000 vs 2,600 ≈ **+15%, not +50%.** Getting this wrong means over-buying for every future promotion. (The technical name is *endogeneity* — promotions are chosen when sales are expected to be high.)
- **Launches.** No history → borrow from similar past launches. *Example:* the last two editions of the football game sold 40,000 and 46,000 in launch week; pre-orders this year are 10% above last year → roughly 47,000–50,000, with a wide range.
- **Streamers.** Three past tier-A streamer events gave +5%, +120% and +10%. The average (+45%) is driven by one outlier that coincided with a launch. Use a cautious estimate (~+15%) with a wide range, and let the planner override for exceptional cases.

**Making the numbers add up:** *Germany:* headsets 2,400 + mice 3,000 + keyboards 1,600 = 7,000, but a separate total-Germany forecast says 7,600. Finance and purchasing can't use two different numbers. The system adjusts all of them so they add up (e.g. 2,500 + 3,100 + 1,650 = 7,250) — one number for everyone. *(Technical name: hierarchical reconciliation.)*

**A range, not a single number:** *Headsets week 46:* "likely 2,400; 8 in 10 chance between 1,900 and 3,100." Purchasing decides how much risk to take (Slide 11).

**Where "AI" genuinely helps:**
- Streamer emails, agency decks and supplier notes are unstructured text. An AI assistant (LLM) turns *"Streamer X will feature the new headset on 14 Nov, ~200k viewers"* into a structured entry (date, product, creator, size) — a planner confirms it in one click. This attacks the real bottleneck: context stuck in inboxes.
- At product level (phase 2), with hundreds of thousands of series, machine learning becomes genuinely necessary.

**What forecasting competitions say about this ladder** (one sentence for the talk, detail in Part H):
*"In M5 (42,840 Walmart product series) gradient boosting across all series won. But in the earlier Walmart competition, with weekly department-level data that looks much more like our v1, classical time-series methods won. So both are on my ladder, and our own backtest decides."*

**Alternatives rejected for v1:** deep learning (not enough data, hard to explain); Prophet as the main model (OK as a comparison only); asking an LLM to produce the forecast numbers (not reliable or testable).

---

## Slide 10 — The planners stay in control, and it's measured

**In plain words:** The planners know things early that no system knows. Don't try to beat that — **capture it.**

**The weekly routine:**
1. Sunday night: the model produces every forecast with a "why it moved" breakdown.
2. Monday: planners review the exception list (~50 series), accept or override — with a reason.
3. Planning meeting: discuss only the big changes and big disagreements.
4. Both numbers are kept: what the model said, and what the planner decided.

**Example — "why it moved" breakdown (Headsets × Germany, week 46):**

| Part | Units |
|---|---|
| Normal baseline | 2,000 |
| Pre-Black-Friday season | +200 |
| Planned 20% promotion | +300 |
| Last-year stock-out correction | +100 |
| Lower competitor prices | −200 |
| **Forecast** | **2,400** |

**Why this matters — the double-counting trap:** without this breakdown, a planner who knows about the promotion adds +30% on top → 3,120. But the model already included the promotion. With the breakdown, they see it's already there and don't add it twice. That alone avoids ~700 surplus headsets (≈ €42,000 of stock).

**Example — is the human touch adding value?**

| Segment | Model error | After planner override | Planner adds value? |
|---|---|---|---|
| Launch weeks | 35% | 22% | **Yes, a lot** → keep human review |
| Streamer weeks | 28% | 18% | **Yes** → capture streamer data earlier |
| Normal weeks | 10% | 11% | **No** → stop spending time here |

This turns "model vs planners" from a political argument into a factual one. *(Technical name: Forecast Value Added, FVA.)*

**Risks in this design:**
- Planners just copy the model number → track how often they override; if it drops to zero, check engagement.
- Planners override everything → measure whether it helps; often it means the screen isn't useful, not that people are stubborn.
- Forecast drifts towards sales targets → measure each team's tendency to over/under-forecast.

---

## Slide 11 — How we know it works

**In plain words:** Test the model the way it'll actually be used — forecasting 8–12 weeks ahead, using only information available at the time — and compare it with the planners.

**Example — replaying history:**
Pretend it's 1 March 2024. Give the model only data up to that date, forecast weeks 8–12, compare with what happened. Move forward one week and repeat — for two years. That's ~100 realistic test runs, each a decision the business actually faced.
*(Technical name: rolling-origin backtest. The opposite — randomly shuffling weeks — leaks the future and flatters the model.)*

**Example — test at the right distance:**

| | Error 1 week ahead | Error 10 weeks ahead |
|---|---|---|
| Model A | 8% | 25% |
| Model B | 12% | 15% |

Model A looks better on a typical dashboard. **Model B is better for purchasing**, because orders are placed 8–12 weeks out.

**Example — why the choice of error measure matters:**

| Series (one week) | Actual | Forecast | Error (units) | Error % |
|---|---|---|---|---|
| Headsets DE | 2,000 | 2,200 | 200 | 10% |
| Collector's Ed. AT | 50 | 100 | 50 | 100% |
| Consoles DE | 5,000 | 4,500 | 500 | 10% |

- Average of percentages (MAPE): (10 + 100 + 10) ÷ 3 = **40%** — dominated by a 50-unit series nobody cares about.
- Total units wrong ÷ total units sold (WAPE): 750 ÷ 7,050 = **~11%** — matches business reality.
- Direction (bias): +200 + 50 − 500 = −250 → we're **under-forecasting** by ~4%, mainly consoles. A consistent direction is more expensive than random error.

**Example — under- and over-buying don't cost the same:**

| | Consoles | Football game |
|---|---|---|
| Cost of one missing unit | €30 margin + €30 on games/accessories = **€60** | **€12** margin |
| Cost of one extra unit | ~€5 to hold until next month (doesn't go out of date quickly) | price drops ~€15 within weeks → **€15** |
| Should we buy above or below the likely number? | **Above** — aim for ~90% chance of not running out | **Around or just below** the likely number |

The rule: chance of not running out = cost of missing ÷ (cost of missing + cost of extra). Consoles: 60 ÷ 65 ≈ 92%. Game: 12 ÷ 27 ≈ 44%.
→ This is *why* the forecast must be a range, not one number: different categories need different points in the range.

**Example — checking the range is honest:** if we say "8 in 10 chance between 1,900 and 3,100", then over 100 weeks about 80 actuals should land inside. If only 60 do, the model is overconfident.

**What we report:**

| Question | Measure |
|---|---|
| How far off are we? | Total units wrong ÷ total units sold (WAPE) |
| Are we consistently high or low? | Bias |
| Are we better than "same week last year"? | Skill vs simple benchmark (MASE) |
| Are we better than the planners? | Forecast Value Added |
| Are our ranges honest? | Range coverage |
| Where do we fail? | All of the above per country, category, promo week, launch week |
| Does the business benefit? | Stock-outs on promoted/launch items, leftover stock, planner hours |

**Pass/fail gates (agree with the business before launch):**
- Model at least as good as manual in ≥ 70% of series.
- No country more than 5% worse than manual.
- "8 in 10" ranges contain 75–85% of actuals.
- No increase in stock-outs during the trial.

---

## Slide 12 — Production and monitoring: running it every week

**In plain words:** Once a week is enough — nobody buys stock 10 weeks ahead in real time. The hard parts are reproducibility, data quality, and knowing exactly what to do when something goes wrong.

**Flow:** warehouse data → checks → features → model → forecasts + "why it moved" → planner screen → overrides saved → weekly scoring → dashboards.

**Examples of what can go wrong, and the rule for each:**

| What happens | Rule |
|---|---|
| The stock-out feed is 3 days late on Sunday | The run **stops** and flags it; it doesn't silently forecast with bad data |
| The whole run fails | Publish last week's forecast + simple fallback, with a visible warning |
| "Gaming peripherals" is split into "headsets" and "mice" | Category changes are versioned; history is re-mapped, not broken |
| A new console generation launches | Retrain, widen ranges, mandatory planner review for those series |
| Someone asks "why did we buy 3,000 in March?" | Every forecast stored with its data, model version and overrides → can be replayed |

**Monitoring, four layers:**

| Layer | Example alert |
|---|---|
| Data | Promotion calendar has no entries for Spain next month |
| Model | Error in Consoles × France doubled for 3 weeks |
| Adoption | Override rate in Italy dropped from 20% to 0% |
| Business | Stock-outs on promoted items up vs last quarter |

*On the slide: the four-layer table and the league table below. The rest of this section is backup for Q&A.*

### Monitoring in detail

**1. Data drift: are the inputs still what the model learned from?**

Four checks, from cheapest to subtlest:

| Check | What it catches | Example | Response |
|---|---|---|---|
| **Input health** (blocking) | Late, missing, duplicated or malformed feeds | Stock-out feed 3 days late; sales for Spain are half of last week's with no holiday | Run stops (see table above) |
| **Input drift** | A feature's values move away from what the model was trained on | Average promotion depth in Spain jumps from 15% to 40% | Warn and investigate |
| **Demand drift** | The level or pattern of demand itself changes | Headsets DE steps up 30% for 6 weeks after a new streamer partnership | Widen ranges, check for a missing driver, consider early retrain |
| **Relationship drift** | Same inputs, different response | A 20% headset promotion used to add +15%; now it adds +5% (promotion fatigue) | Shows up as rising error on promotion weeks only → re-estimate promotion effects |
| **Customer-mix drift** | The share of new vs repeat customers moves | New-customer share in Consoles DE jumps from 30% to 50% after a console launch | Widen ranges on promotion weeks; check promotion effects; tell Marketing (it's often their acquisition campaign) |

- **Compare with the same week last year, not with last month.** Otherwise every Black Friday sets off an alarm. A 40% average promotion depth in Black Friday week is normal; in March it's either a new pricing strategy or a units bug (0.4 entered instead of 40).
- **Measure for input drift:** how far the current distribution has moved from the training one, per feature, per country. (Technical name: Population Stability Index (PSI). Below 0.1 is fine, 0.1–0.25 is worth watching, above 0.25 needs a look.)
- **Demand drift:** flag a break when demand stays above or below the forecast range for several weeks in a row. (Technical name: change-point detection, e.g. CUSUM.)

> **Drift is a question; error is the answer.** Drift on its own triggers a look, not a retrain. Drift *plus* rising error triggers action.

**2. Error: two clocks, each series against its own normal**

**The problem:** the score that matters is error at 10 weeks ahead, but it arrives 10 weeks late. By the time it shows a problem, we've already placed 10 weeks of orders.

**So we watch two clocks:**

| Clock | What it is | Arrives | Used for |
|---|---|---|---|
| **Early warning** | Error of the 1-week-ahead forecast | Next week | Spot trouble fast |
| **True score** | Error at the buying distance (8–12 weeks ahead) | 10 weeks later | Judge the model, compare with planners, decide releases |

*Example:* Consoles FR 1-week error jumps from 8% to 20% in week 40. We investigate now (a competitor's price cut, as it turns out) and the planner adjusts the orders placed in weeks 41–43. We don't wait for the 10-week score in week 50.

**Each series is compared with its own normal, not a global threshold.** Collector's Editions AT normally runs at ~60% error; Headsets DE at ~12%. A single "alert above 30%" rule would ring for AT every week and never for Headsets.
- Normal = the series' error in the history replay (Slide 11), updated quarterly.
- Alert when error is **above 1.5× its normal for 3 weeks running**.
- Alert when **bias is beyond ±5% for 4 weeks running**. A consistent lean is more expensive than random error, because it builds up in stock or in lost sales.

What's tracked, for every series and segment, over rolling 4 and 13 weeks: WAPE, bias, range coverage, FVA (model vs planner).

**Cut by segment:** country, category, promotion vs normal weeks, launch weeks, value × predictability cell (Slide 7), and forecast distance. *Example:* overall WAPE is stable at 13%, but promotion weeks in Italy went from 15% to 24%. The total hides it; the cut finds it.

**3. Best and worst: a weekly league table, ranked by money, not by %**

| | Series | Units/week | Error (10 wks ahead) | Bias | Cost of the error / week | Action |
|---|---|---|---|---|---|---|
| Worst | **Consoles DE** | 5,000 | 18% | −12% | 600 short × €60 = **€36,000** | Root-cause check (forecast or supply?); stays on exception list |
| | **Football game** (launch window) | 10,000 | 20% | +15% | 1,500 extra × €15 = **€22,500** | Launch analogues; review fade-out timing |
| | **Headsets DE** (streamer weeks) | 2,000 | 15% | −10% | 200 short × €20 = **€4,000** | Push streamer register (Slide 6b) |
| | **Collector's Ed. AT** | 50 | 60% | +40% | 20 extra × ~€40 = **€800** | Worst %, but lowest priority |
| Best | Keyboards & Mice DE | 3,000 | 6% | +1% | ~€1,000 | Candidate for auto-approve |
| | Controllers FR | 1,200 | 8% | −1% | ~€500 | Candidate for auto-approve |

- **Ranked by %, Collector's AT would top the list.** Ranked by money, it's last. Same argument as WAPE vs MAPE on Slide 11.
- **Worst list → where the work goes.** It feeds Monday's exception list and the monthly improvement backlog (top 3 by cost).
- **Best list → where planners can stop looking.** Series that stay accurate and unbiased for a quarter move to "auto-approve", with no review. This is how planner time goes from 8 hours to under 2.
- **Biggest movers.** A separate short list of series whose error changed most since last week catches new problems before they reach the top.

**4. From error to business outcome**

**a) Price every error.** Under-forecasting and over-forecasting cost different amounts (Slide 11), so the error is converted to euros each week:
- Under-forecast → missed sales × lost margin (consoles €60, game €12, headsets €20)
- Over-forecast → extra units × holding or markdown cost (consoles €5, game €15)

The headline number for leadership is the weekly euros lost to forecast error, model vs manual, not WAPE.

**b) Check that lower error really means better outcomes.** Group series by their error band last quarter and look at what happened in the warehouse:

| Error band (10 wks ahead) | Series | Weeks with a stock-out | Extra stock (weeks of cover above target) |
|---|---|---|---|
| Under 10% | 180 | 2% | 0.5 |
| 10–20% | 170 | 4% | 1.2 |
| 20–30% | 70 | 8% | 2.0 |
| Over 30% | 30 | 14% | 3.5 |

- If the pattern holds, it proves forecast accuracy matters here and gives a price per point of error. That's the business case for the next improvement.
- If it's **flat**, the forecast isn't the bottleneck: ordering rules, supplier reliability or safety stock are. That's worth knowing before spending more on models.
- Split by direction: under-forecasting should show up in stock-outs, over-forecasting in extra stock. If not, the problem is downstream.

**c) Don't blame the forecast for supply problems.** For every stock-out, compare four numbers:

*Consoles DE, week 48:*

| Forecast | Planner's decision | Ordered | Delivered | Actual demand |
|---|---|---|---|---|
| 5,000 | 5,000 | 5,000 | **3,000** | 5,200 |

The forecast was 4% off; the supplier delivered 60% of the order. This stock-out counts against **supply**, not the model. Only forecast-caused stock-outs go into the model's score. This also protects trust: planners and Purchasing see the same breakdown.

**When an alert fires — who does what:**

| Alert | Automatic response | Human response |
|---|---|---|
| A data check fails (feed late or missing) | Run stops; last good forecast published with a warning | Data engineer fixes it; re-run |
| One series' error is up 3+ weeks in a row | Series goes on the planner exception list; switches to the blended/fallback model | Planner + data scientist: missed event? a break? |
| Error is up across many series | No automatic change | Data scientist investigates; retrain or roll back |
| A new model version does worse than the old one | Automatic rollback to the previous version | Data scientist reviews |
| Ranges too narrow (fewer than 70% of actuals inside the "8 in 10" range) | Ranges recalibrated using recent errors | Data scientist reviews |
| Input drift above threshold, error normal | Warning on the dashboard; no change to the forecast | Data scientist checks: real change, or a data bug? |
| Input drift **and** error rising | Affected series go on the exception list with wider ranges | Data scientist: re-estimate effects or retrain early |
| Demand stays outside the range for several weeks (a break) | Ranges widened; series flagged | Planner confirms the cause; data scientist decides on retraining |
| Bias beyond ±5% for 4 weeks | Series flagged with direction and € cost | Planner + data scientist: missing driver, or a lean in the overrides? |

**Retraining:**
- Model choice and blend weights per series: updated **weekly** (cheap).
- Model parameters: retrained **monthly** on the latest data.
- Features and model ladder: reviewed **quarterly**, and immediately after big changes (new console generation, new country, category restructure).
- A new version only goes live if it beats the current one on the replay-history test and the gates on Slide 11. Never just because it's newer.

**The improvement loop (how it gets better every quarter):**
1. Weekly scoring shows where the error is (e.g. streamer weeks in Spain).
2. The override log shows where planners beat the model, and why (reason codes).
3. The most common reasons become data requests or new features.
4. Re-test, and release only if it's better.
*Example:* if "streamer" overrides beat the model by 10 points for two quarters running, that's the business case for building the streamer registry.

**Governance:**
- v1 uses aggregated data only. Customer-mix features are computed upstream as counts and shares per category × country × week, so the forecast never handles personal customer data.
- The AI helper that reads emails is EU-hosted and access-restricted, nothing is used to train external models, and planners confirm every event it extracts.
- One page of documentation per model version: data, features, test results, known weaknesses.

**Alternatives:** daily/real-time forecasting (no decision needs it; more cost and failure points); buying a forecasting tool (fine for scheduling or the planner screen, but the event data and evaluation are what differentiate us).

---

## Slide 13 — Risks and trade-offs

| Risk | Example | What we do |
|---|---|---|
| Planners ignore it | Model runs, spreadsheet carries on in parallel forever | Co-design, trial side-by-side first, show "why it moved", score overrides |
| Late information | Streamer announced 2 days ahead | Structured override; AI helper to capture emails |
| Empty-shelf history | Console shortage teaches the model "2,000/week" | Correct with in-stock rate |
| Promotion effects overstated | +50% "uplift" that is really +15% | Control for season; proper experiments later (Challenge 3) |
| Big market shifts | New console generation, chip shortage | Learn from similar past launches, wider ranges, human review |
| Self-fulfilling forecast | Low forecast → low stock → low sales → lower forecast | Empty-shelf correction breaks the loop |
| Forecast bent to targets | Region always forecasts its target | Separate forecast/plan/target; measure bias per team |
| Over-engineering | 6 months building a deep model nobody needs | Ladder: only add complexity that beats the step below |

**Trade-offs I'm making on purpose:**
- **Explainable over the last 1% of accuracy** in v1 — accuracy comes from better data, not a black box.
- **Automate the routine, not the judgement.**
- **Category first, products later.**
- **Weekly, not real-time.**
- **A range, not one number** — so the business picks its own risk level.

---

## Slide 14 — Rollout: the first 90 days

| Phase | Weeks | What happens | We move on when… |
|---|---|---|---|
| 0. Discovery | 1–2 | Sit in a planning cycle; check assumptions; collect past forecasts | Assumptions confirmed; data checked |
| 1. Side-by-side | 3–6 | Model runs next to the spreadsheet; nothing changes for the business | Planners can explain the model's numbers |
| 2. Trial | 7–10 | 2 categories × 2 countries (e.g. Headsets & Consoles in Germany & France) use the model as the starting point | Pass/fail gates on Slide 11 met |
| 3. Scale | 11–13 | Roll out to all categories/countries; train planners | Adoption and accuracy gates met |
| 4. Product level | next quarter | Individual products for purchasing, adding up to v1 | Usable product-level plans |

**Example — what success might look like in money (illustrative, per €100m of sales):**

| Lever | Assumption | Value per year |
|---|---|---|
| Fewer stock-outs | 2% of sales lost to avoidable stock-outs; reduce by a quarter → €0.5m more sales at ~15% margin | ~€75k |
| Less leftover stock | €15m average stock, 5% written down per year; reduce by 15% | ~€110k |
| Planner time | 4 planners × 1 day/week → < 2 hours | ~0.6 of a full-time role freed |

→ For a retailer with several hundred million in sales, that's a meaningful number — but I'd **measure the real baseline before promising anything.** And to measure the effect honestly: roll out to some categories/countries first and compare them with those not yet switched over, rather than just "before vs after" (which would mix in seasonality and market changes).

**Team:** 2 data scientists, 2 data engineers, a product manager, and the **planning lead as co-owner** — a design partner, not a stakeholder to manage.

**Golden rule:** "The model proposes, the planner decides." Never surprise a planner in a meeting with a number they haven't seen.

**Stop rule:** if after a full side-by-side cycle the model can't beat the spreadsheet anywhere meaningful, re-scope rather than force it.

---

## Slide 15 — Close: three things to remember

1. **The current process is good — the design respects that.** Automate the routine 400 series; free planners for the 50 that need them.
2. **Three traps decide success:** empty shelves hide real demand (consoles: 2,000 sold ≠ 5,000 wanted); late information must be an override, not a model input (the Wednesday streamer); promotions look more powerful than they are (+50% vs +15%).
3. **Success is measured, not claimed:** better than the planners where it counts, fewer stock-outs and less leftover stock, and planners spending 2 hours instead of 8.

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
| A13 | **Most orders are linked to a customer ID**, so repeat vs new can be told apart | Online retailer with accounts and a loyalty base | If guest checkout is high: use mix features only where identification is good; drop the customer split | Share of orders with a customer ID, by country |

**Line to use:** "I tried to make assumptions that change *parameters*, not *architecture*. That's deliberate — it means being wrong about them is cheap."

---

# PART C — DECISION LOG (choice vs alternatives)

| Decision | Chosen | Alternatives | Why chosen | What would change my mind |
|---|---|---|---|---|
| Challenge | 2 Forecasting | 1 Valuation, 3 Pricing | Closest to what I owned (25+ country customer-demand forecast + cross-team plan) and to my business-stakeholder role on the SKU forecast; adoption is the crux | — |
| Grain | Category × country × week | SKU × store/day; country only | Matches today's decision; tractable; shifting head averages out; cannibalisation internalised | Purchasing needs SKU now and manual process is top-N SKU |
| Horizon | 8–12 wks | 1–4 wks; 12 months | Commitment window | Real lead times |
| Time bucket | Week | Day; month | Decision cadence; daily adds noise | Daily replenishment use-case |
| Model class | Dynamic regression + global GBM, chosen by backtest | Deep learning; Prophet; pure ARIMA; foundation models | Few series; explainability; strong in practice (M5 winners were GBM) | SKU scale; foundation models clearly win in backtest with covariates |
| Local vs global | Both, compete | Only one | Global shares strength on thin series; local is more explainable | Backtest result |
| Stock-out handling | Smoothed demand, **frozen** during stock-outs, + in-stock-rate correction; lifecycle status decides fade-to-zero | Raw sales; plain exponential smoothing (what was used in the SKU forecast I was stakeholder for); censored-likelihood models | Keeps what worked (cheap, scalable, handles short stock-outs) and fixes long shortages | Stock-out flags too unreliable to freeze on → fall back to plain smoothing + planner flags |
| Picking the model per series | Accuracy-weighted blend; switch to a single model only when it clearly and consistently wins; scored at 8–12 weeks ahead | Winner-takes-all on last 8–12 weeks (what the SKU forecast used, as I ran before); one global model for all | Less noise, less flip-flopping, matches the buying horizon | If backtests show the blend no better than selection, keep selection — simpler to explain |
| EDA | Automated per-series profile + portfolio summary; humans review flagged series | Manual notebooks per category; generic profiling tools only | Scales to 300k products; repeatable; becomes monitoring | Very few series → manual EDA is fine |
| Output | Quantiles | Point forecast | Service-level decisions need tails | — |
| Interval method | Model-based + conformal calibration | Bootstrap only | Calibrated coverage is measurable | — |
| Reconciliation | MinT / bottom-up / top-down by level | No reconciliation | One number for planning and finance | — |
| Human role | Override with reason, scored | Full automation; model as advisory only | Tacit context; accountability; adoption | Override FVA consistently negative in a segment → reduce touches there |
| Promo effect | Controlled regression + causal later | Naive uplift; full causal model in v1 | Pragmatic; causal is Challenge 3 territory | Large discount spend at stake early |
| Late events | Latency rule → override | Force as feature | Honest backtests | Event registry becomes timely |
| Rollout | Shadow → champion–challenger → scale | Big-bang | Trust earned by comparison | Low-risk subset could go live faster |
| Build/buy | Build forecast + context layer; buy commodity | Buy suite | Differentiator is schema + evaluation | Suite already encodes promo/launch logic |
| Customer diversity | Aggregated mix features in v1; repeat/new split as a phase-2 ladder step | Ignore it; customer-level repeat-purchase models summed up | Mix changes promotion and streamer response; aggregates keep the grain and privacy simple | Split doesn't beat step 3 in the replay test → keep features only |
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
9. **Explicit link to Challenges 1 & 3:** Challenge 3's elasticities feed promo uplift here. Customer mix is now covered (Slides 5, 8, 9, 12); a deeper link would use Challenge 1's customer scores (e.g. expected repeat buyers next quarter) as a demand driver.
10. **Governance & privacy:** aggregate demand has little personal data; LLM extraction of emails needs EU-hosted models, access controls, and no training on internal data without approval.
11. **Scenario planning:** "what if we run this promo / the launch slips 2 weeks?" — the driver-based model supports this cheaply and is a big trust win with planners.

---

# PART E — COUNTER-QUESTION BANK

## E1. Choice & framing

**Q: Why Challenge 2 and not 1 or 3?**
It's closest to what I've owned — a 25+ country outbound (customer) demand forecast turned into a cross-team plan, plus being the business stakeholder for the inbound SKU forecast used for purchasing. 1 is really an uplift/targeting problem; 3 is causal inference with confounded discounts. Both good; here I can speak from experience, and the brief's hardest requirement — trust from a team with a good process — is something I've done.

**Q: Your experience is outbound forecasting. This case feeds purchasing, which sounds like inbound. Isn't that a gap?**
Partly, and I'd say so. But the case asks for a **demand** forecast, and that's outbound: what customers will want. My v1 is exactly that, at category × country × week. It's the bridge between the two worlds. It forecasts customer demand (my core experience) and is used to steer purchasing (where I was the business stakeholder, not the builder). The same drivers apply as in my outbound work: country holidays, promotions, Black Friday and Christmas peaks, and a plan agreed with the same four teams. Turning demand into purchase orders (lead times, MOQ, supplier allocation) comes in phase 2. There I'd partner closely with purchasing and the inbound forecasters.

**Q: Parcels aren't units. Doesn't that change things?**
Different unit, same shape of problem. Going from orders to units means adding basket size and product mix. That's the category layer in this design. What's genuinely new for me is item-level lifecycle and launches, where I'd lean on category managers and on comparisons with similar past launches.

**Q: What did you do on the SKU forecast, and why did you hand it over?**
I was the business stakeholder. A technical team maintained the algorithms, the backend and the forecast storage. My job was improving the forecast: finding where accuracy was poor, working out why (stock-outs, model choice, events) and prioritising changes with the technical team. I handed it over when the company restructured.
*[Add one concrete example: a specific accuracy problem you raised, what was changed, and what happened. That's the story that makes this real.]*

**Q: So did you build the SKU models yourself?**
No, and I wouldn't claim to. I built and owned the outbound forecast end to end; on the SKU forecast I set the direction for improvements and judged the results. That's why this proposal puts so much weight on the stakeholder side (explanations, overrides, measured value added): I've seen what a stakeholder needs before they trust a forecast.

**Q: What did being the stakeholder teach you that a builder might miss?**
Three things. A stakeholder judges a forecast by its worst misses, not its average. If they can't see why a number changed, they assume it's wrong. And a forecast that jumps around week to week loses trust even when it's accurate on average. Those three shaped the "why it moved" breakdown, the segment-level reporting, and the rule against flip-flopping between models.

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

**Q: You handled stock-outs with exponential smoothing. What are its weaknesses?**
It can't tell "no stock" from "no demand": in a 6-week console shortage it drops from 5,000 to ~1,300 while customers still want 5,000. Partial stock looks like falling demand, and it reacts slowly to genuine jumps. It worked because most product-level stock-outs are short. Here I'd freeze the smoothed value while out of stock, correct partial weeks by in-stock rate, and let lifecycle status, not zeros, decide when demand ends.

**Q: Why not just remove the stock-out weeks?**
At category level that's fine. At product level, removing weeks leaves holes that many models can't handle, and for long shortages you'd remove most of the recent history. Freezing the smoothed value is the same idea, in a form every model can use.

**Q: How do you do EDA on 300,000 products?**
You don't look at 300,000 charts. You compute the same profile for every series (history length, stock-out weeks, promotion share, peak share, demand pattern, difficulty, breaks, data quality) as one table, summarise the portfolio, and look closely only at flagged series and the high-value, hard-to-forecast group. The same job then runs weekly as monitoring.

**Q: What do you expect EDA to find first?**
Censored history in hardware, a large share of volume sold on promotion, strong Nov–Dec and launch peaks, category re-mappings that break history, and a long tail of occasional sellers. Each one maps to a design decision. If EDA finds something different, the design changes, and I'd say so.

**Q: How do you classify demand patterns?**
Two numbers per series: how often it sells (average gap between sales) and how much the amount varies when it does. Cut-offs (1.32 and 0.49, from Syntetos–Boylan) split series into steady, erratic, occasional and lumpy, and each group gets a suitable model family. Combine that with value (ABC) and predictability (XYZ) to decide where planners spend time.

**Q: How do you avoid leakage?**
Feature-availability log with as-of timestamps; backtests use features *as known at the decision date*; future promo plans that were added later are excluded. Leakage is the #1 reason backtests look great and production disappoints.

**Q: What leading indicators would you use?**
Pre-orders, wishlists, search volume, product-page views, traffic. Cheap and timely. Validate that their lead time is long enough to help at 8–12 weeks — many only help at 1–4 weeks.

**Q: Competitor prices?**
Useful context, especially for hardware. If scraping exists, use a price-index feature; if not, it's a data request, not a blocker.

**Q: The brief says the customer base is very diverse. How does that affect a category-level forecast?**
Loyal and new customers make up different parts of each number and react differently. *Headsets DE: ~1,200 of 2,000 a week are repeat customers and steady; most of Black Friday's +600 comes from new customers.* So promotion and streamer effects depend on the mix. v1 adds aggregated mix features and monitors mix drift. Phase 2 can forecast the two parts separately if the replay test says it helps.

**Q: Why not model each customer and add them up?**
Customer-level repeat-purchase models answer "will this person buy again?", which is Challenge 1's question. Summed to category level they're heavy and noisy, and the buying decision is at category level. I'd use their output as a feature later (expected repeat buyers next quarter), not as the forecast.

**Q: What if many orders are guest checkouts?**
Then repeat vs new can't be told apart reliably. Check the share of orders with a customer ID by country in week 1. Use mix features only where identification is good, and skip the split elsewhere. The design doesn't depend on it.

**Q: Isn't using customer data a privacy problem?**
The forecast only sees aggregates: counts and shares per category × country × week, computed upstream by data engineering. No personal data enters the model or the planner screen.

## E4. Modelling

**Q: Why not just copy what the M5 winners did?**
The M5 winner's recipe (many LightGBM models across all series, averaged) is a strong template for phase 2 at product level. But M5 was ~43k daily product-store series with clean, given data, one metric, and no humans in the loop. Our v1 is ~450 weekly category series that must be explained in a planning meeting. Even in M5, ML's advantage over the benchmarks shrank at the lowest, most detailed level. So I take the lessons (global models, price and calendar features, per-horizon training, ensembles) rather than the recipe.

**Q: What do competitions get wrong about real forecasting?**
They hand you clean data, fix one metric and one horizon, ignore explainability and adoption, reward 50-model ensembles that are too costly to maintain, and never face drift or retraining. Here, the data work, the human loop and the cost of decisions are most of the job. That's why my design spends its effort there.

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

**Q: Isn't picking the best model per SKU on 8–12 weeks of error just overfitting to noise?**
Partly, yes — on one SKU, 18% vs 19% over 10 weeks is luck. That's why I'd require a clear margin before switching, avoid weekly flip-flopping, score at the 8–12-week horizon, choose by group for slow sellers, and prefer an accuracy-weighted blend. From the stakeholder side, the simple version still worked reasonably well because the gap between a sensible model and a wrong one (e.g. smoothing vs intermittent-demand on an occasional seller) is much bigger than the noise.

**Q: Why not always average all the models?**
Usually a good default — competitions show combinations are hard to beat. Two exceptions: a model that's structurally wrong for a series (e.g. an intermittent-demand method on a new launch) only drags the blend down, so drop it; and a blend is slightly harder to explain, so the "why it moved" breakdown must still come from an interpretable component.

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

**Q: What if Marketing doesn't fill in the streamer register?**
First make it cheap: an AI assistant drafts the entry from the email or agency deck, and Marketing confirms it in one click (Slide 9). Then make it worth their while: they get measured uplift for each event back. If it's still empty, the planner's override with reason code is the fallback, so the information isn't lost, only late. Track the share of streamer events that were registered before forecast day, by category.

**Q: Purchasing wants the forecast capped at what the supplier can deliver. Do you agree?**
No. That's the plan, not the forecast. *Headsets DE: forecast 2,400, supplier can deliver 2,100.* Capping the forecast at 2,100 hides 300 units of lost demand, so nobody pushes for a second supplier or more allocation, and next year's history looks lower than real demand. Show both numbers side by side.

**Q: Sales and Marketing give conflicting inputs. Who wins?**
Neither, automatically. Both are logged, and the planner decides with a reason code. Over a few cycles each source's bias is measured, so the next disagreement starts from evidence. *Example: if Sales' large-order estimates have come in 20% high on average, the planner discounts them, and Sales can see why.*

**Q: Who owns the forecast in the end?**
The planning team owns the number. Data science owns the model and its scoring. Each business team owns its inputs, under an input contract (owner, format, deadline, default if missing). The PM owns the contracts. Clear ownership is what lets a weekly process run without one person chasing everyone by email.

**Q: Isn't scoring each team's inputs politically risky?**
It can be, so it's framed as feedback, not a league table. Each team first sees its own scorecard privately, and the first use is to improve the model (e.g. "streamer events with a launch behave differently"), not to blame anyone. *(Add your own example here: how the four-month plan with Sales, Marketing, Purchasing and Category Management handled each team's assumptions.)*

## E7. Production & scale

**Q: How does this scale to hundreds of thousands of SKUs?**
Phase 2: aggregate sets the envelope; SKU forecasts allocate within it. GBM for the head, intermittent-demand methods (Croston/TSB) for the tail, analogs for new products; reconcile to the aggregate. Compute is not the constraint — data quality and taxonomy are.

**Q: Build or buy?**
Build the forecast, context and evaluation layer on the warehouse — that's the differentiator. Buy commodity pieces (orchestration, maybe the planning UI).

**Q: How do you monitor?**
Four layers: data, model, adoption, business. Retrain monthly or on regime change. Blocking data-quality checks before each run, and a visible fallback.

**Q: How do you detect drift without false alarms every Black Friday?**
Compare inputs with the same week last year, not with last month, and treat drift as a question, not an action. Drift alone puts a warning on the dashboard. Drift plus rising error puts series on the exception list.

**Q: Your true error arrives 10 weeks late. How do you catch problems in time?**
Two clocks. The 1-week-ahead error is the early warning, available next week. The 8–12-week error is the true score, used to judge the model and decide releases. If the early warning jumps, we investigate and planners adjust the next orders straight away.

**Q: How do you know a stock-out was the forecast's fault?**
Compare forecast, planner decision, order, delivery and actual demand for every stock-out. If the supplier delivered 60% of the order, it's a supply problem, and it doesn't count against the model.

**Q: What if lower error doesn't lead to fewer stock-outs?**
Then the forecast isn't the bottleneck: ordering rules, supplier reliability or safety stock are. Grouping series by error band and comparing their stock-outs and extra stock shows this. It's worth knowing before spending more on models.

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
Consoles: Cu = €30 margin + €30 attach = €60, Co ≈ €5 holding ⇒ 60/65 ≈ 0.92 ⇒ buy at ~P90.
Football game: Cu = €12 margin, Co ≈ €15 markdown ⇒ 12/27 ≈ 0.44 ⇒ buy at ~P45 (around the median).

**Acceptance gates:** FVA ≥ 0 in ≥ 70% of series; no country > 5% worse; P80 coverage 75–85%; no stock-out increase.

---

# PART G — METHODS CHEAT-SHEET

## Jargon → plain words (use the plain version on slides, the technical term in Q&A)

| Technical term | Say this instead | Example from the talk |
|---|---|---|
| Censored demand | Empty shelves hide real demand | Consoles: sold 2,000, wanted 5,000 |
| Feature leakage / latency rule | Don't let the model use information it wouldn't have had | The Wednesday streamer announcement |
| Promotion endogeneity | Promotions happen when sales are already expected to be high | Headsets: +50% looks like +15% really |
| Rolling-origin backtest | Replaying history week by week as if it were live | "Pretend it's 1 March 2024" |
| Hierarchical reconciliation (MinT) | Making all the numbers add up | Germany 7,000 vs 7,600 → 7,250 |
| Quantile / probabilistic forecast | A range, not a single number | "Likely 2,400; 8 in 10 chance 1,900–3,100" |
| Newsvendor critical ratio | How much to over-buy depends on what running out costs vs leftovers | Consoles ~90%, game ~44% |
| Interval coverage / calibration | Are our ranges honest? | 80 of 100 weeks should land inside |
| WAPE vs MAPE | Total units wrong vs average of percentages | 11% vs 40% on the same three series |
| FVA | Does each step (model, planner) make the forecast better? | Planners help on launches, not normal weeks |
| Analog forecasting | Borrow from similar past launches | Last two football game editions |
| Shrinkage | Be cautious when you have few examples | Streamer +45% average → use ~+15% |
| Exponentially smoothed demand | A running average that leans on recent weeks, so one bad week only dents it | Consoles: one week out of stock → 4,000 not 0 |
| Model selection vs combination | Pick the recent winner, or blend models weighted by how good they've been | 300 (winner) vs 330 (blend) |
| Demand classification (ADI / CV², Syntetos–Boylan) | Sorting series by how often and how evenly they sell | 300 steady, 90 erratic, 40 occasional, 20 lumpy |
| ABC–XYZ | Value × predictability grid | 25 high-value, very variable series → planner focus |
| Diff-in-diff / staggered rollout | Compare switched-over vs not-yet-switched groups over time | Rollout ROI measurement |

## Methods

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
- **Exponentially smoothed demand (as a pre-processing step):** feed models a smoothed version of sales, so short stock-outs dent rather than zero the history; fades to zero if sales stop. Improve by freezing during flagged stock-outs.
- **Model selection / combination:** run several models per series; either pick the one with lowest recent error (selection) or weight them by inverse recent error (combination). Combination is usually more stable and accurate; selection is simpler to explain. Add a switching margin to avoid flip-flopping.
- **ADI / CV² (Syntetos–Boylan):** ADI = average number of periods between non-zero sales; CV² = squared coefficient of variation of non-zero sale sizes. ADI < 1.32 & CV² < 0.49 → smooth; ADI < 1.32 & CV² ≥ 0.49 → erratic; ADI ≥ 1.32 & CV² < 0.49 → intermittent; both high → lumpy.
- **ABC–XYZ:** ABC ranks series by value (e.g. top 80% of revenue = A); XYZ by predictability (e.g. coefficient of variation or naive-forecast error). Used to route effort: automate AX, focus planners on AZ.
- **FVA (forecast value added):** accuracy improvement each step of the process contributes; used to decide where human touches help.

---

# PART H — LESSONS FROM FORECASTING COMPETITIONS

**How to use this in the interview:** don't lecture. Use one competition as *evidence* when defending a decision ("this isn't just my preference: in M5…"). Then add one sentence on where competitions differ from real life. That second sentence is what shows seniority.

*Facts marked ✓ were checked against published sources (listed at the end). Unmarked details come from common knowledge of the competitions and public notebooks. Check them before quoting exact numbers.*

**Deep dives:** one file per competition in `competitions/` (M5, Walmart 2014, Rossmann, Favorita, Predict Future Sales/1C), plus `competitions/README.md` with the cross-cutting lessons.

## H1. The competitions worth knowing

| Competition | Data | Why it's relevant to us |
|---|---|---|
| **M5 Forecasting – Accuracy & Uncertainty** (Kaggle, 2020) ✓ | Walmart: 42,840 hierarchical series (products × stores × states, plus aggregates), daily, 28 days ahead; prices and events calendar given. 5,507 teams in the Accuracy track. | Large retail, hierarchy, promotions/prices, many zero-sales days, and a separate track for *ranges* (quantiles) |
| **Walmart Recruiting – Store Sales** (Kaggle, 2014) | Weekly sales by store × department, with holiday weeks weighted more | **Closest to our v1:** weekly, department-level, a few years of history, holiday peaks |
| **Rossmann Store Sales** (Kaggle, 2015) ✓ | ~1,100 drugstores, daily, ~6 weeks ahead; promotions, holidays, competitors | Feature engineering; promotions; first strong neural network (entity embeddings) |
| **Corporación Favorita** (Kaggle, 2017–18) | Ecuador grocery, item × store, daily, 16 days ahead; *future promotions given* | Known-future information; one model per forecast distance |
| **Predict Future Sales / 1C** (Kaggle playground) | Russian software & **video game** retailer, item × shop, monthly | **Same product world** as our retailer: game launches, many new items each month |
| **Rohlik Orders Forecasting** (Kaggle, 2024) ✓ | Online grocer: daily **orders per warehouse** across Czech Republic, Germany, Austria, Hungary, Romania; 60 days ahead | Mirrors **outbound** forecasting (your Zooplus experience): orders by country/warehouse |
| **VN2 Inventory Planning** (2025, not Kaggle) ✓ | 599 store × product pairs, weekly, 2-week lead time; scored on **cost** (lost sales + holding), not error | Forecast → order decision, judged in money: exactly our purchasing framing |
| **M4** (2018, not Kaggle) | 100,000 general time series | Combinations of methods beat single methods; pure ML did poorly then |

## H2. Ten insights, and what each means for our design

**1. Gradient boosting across all series wins at scale.** ✓
*Competitions:* M5's winning entry was 220 LightGBM models (per store, store × category, store × department; recursive and non-recursive), averaged 6 per series ✓, **22.4% better** than the best benchmark ✓. Top teams generally trained one model across many series (cross-learning). Reported improvement over the statistical benchmarks: up to ~20%. M5 was the first M-competition where pure machine learning won.
*For us:* global GBM is the main challenger in v1 and the core engine in phase 2 (product level).
*Caveat to say out loud:* the advantage **shrank at the most detailed level** ✓: on average ~40% better than the benchmark at total level, ~23% at mid levels, but **only ~3% at product, product-state and product-store level** ✓, where noise dominates. That supports forecasting categories first and putting product level in phase 2.

**2. In weekly, aggregated data, simple methods are very hard to beat.**
*Competitions:* the 2014 Walmart competition (weekly, store × department) was won with classical time-series methods (STL + exponential smoothing, ARIMA, simple models), plus a trick that **shares information across stores**: smoothing the store × week sales matrix with a low-rank approximation (SVD) ✓. That single model would have won on its own ✓. All of the top 8 **lined up holidays year to year** ✓, and the 3rd place ("same week last year, adjusted for growth") was only **~4% behind** ✓. In M5, **only 7.5% of 5,507 teams beat exponential smoothing** ✓.
*For us:* our v1 (450 weekly category series) looks more like Walmart 2014 than M5. That's why rungs 0–2 of the ladder are serious candidates, not strawmen, and why the backtest decides.
*Good line:* "The right model depends on the shape of the data, not on what's fashionable. Competitions show both outcomes."

**3. Features matter more than the algorithm.** ✓
*Competitions:* the Rossmann winner stood out by adapting XGBoost to time series with features built from recent data, time and store information ✓. In M5, **price features** were significantly important ✓.
*For us:* Slide 8. The effort goes into features (history, calendar, promotion, price, lifecycle), not model tuning.

**4. Information known about the future is gold.**
*Competitions:* Favorita supplied promotions for the forecast period; M5 supplied future prices and event calendars. Top solutions leaned on them heavily.
*For us:* the promotion calendar, launch calendar and streamer registry, as *structured data available in time*, are worth more than a better model. That's the latency rule and the data asks on Slide 6.

**5. Train for the forecast distance you'll be judged on.** ✓
*Competitions:* a key idea in Favorita solutions was **one model per forecast horizon** ✓, so each model learns which information matters at that distance. The M5 winner mixed direct (per-horizon) and recursive models ✓.
*For us:* feature rule 4 on Slide 8. We train for, and score at, 8–12 weeks ahead.

**6. Blends beat single models.**
*Competitions:* the M5 winner averaged several LightGBM variants ✓. In M4, combinations of methods dominated.
*For us:* the accuracy-weighted blend per series (Slide 9), which also fixes the flip-flopping of "pick last month's winner".

**7. Zeros are often stock-outs in disguise.**
*Competitions:* M5 has long runs of zero sales without availability data. Participants had to infer whether a product was out of stock or not yet launched (e.g. dropping zeros before a product's first sale). The VN2 winner explicitly used **stock-out-aware features** ✓.
*For us:* Slide 6, rule 1: correct history for stock-outs, freeze the smoothed demand, and ask data engineering for real availability flags so we don't have to guess.

**8. Judge the forecast by the decision it drives.** ✓
*Competitions:* VN2 scored teams on **inventory cost**, not forecast error. The winner used a two-stage *predict-then-optimise* pipeline: a global multi-horizon CatBoost forecast, then a cost-aware ordering policy that accounts for stock in transit ✓. It was reported as ~13% cheaper than the benchmark (secondary source).
*For us:* the newsvendor logic on Slide 11 (consoles ~P90, the annual game ~P45), and the proposal to simulate the ordering policy on backtests and compare costs, manual vs model.

**9. The metric shapes what people build.**
*Competitions:* M5 weighted series by revenue, so high-revenue products mattered more. Rossmann used a percentage error. Teams optimised exactly what was measured, including its quirks.
*For us:* choose metrics that mirror the business (WAPE, bias, cost), agree them *before* the trial, and report by segment so no average hides failures.

**10. Validation discipline separates winners from the leaderboard.**
*Competitions:* "shake-ups" are common, where teams near the top of the public leaderboard drop sharply on the hidden test because they over-fitted to the visible part. Winners validate on time periods that look like the test period.
*For us:* replaying history (rolling origin), an untouched final hold-out, and limited tuning (Slide 11).

**Bonus — for phase 2 and new products:**
- *Entity embeddings* (Rossmann 3rd place ✓): a neural network learns a numeric "profile" for each store, product or category. Similar items end up with similar profiles, which helps new products and thin series.
- *Predict Future Sales* (games/software retailer): a large share of items in each new month have no history. Common approaches build features from category and item name, and from an item's age since first sale. That's analog forecasting for launches (Slide 9) in a games context.

## H3. Where competitions mislead (say this; it's the senior point)

| In a competition | In this retailer |
|---|---|
| Clean data handed to you | Most of the work is getting stock-out flags, the promo calendar and the launch calendar into usable shape |
| One metric, one horizon | Several horizons, several users, and the real score is money (stock-outs, leftovers, planner hours) |
| Nobody needs to understand the model | Planners must be able to explain the number in their meeting, or it isn't used |
| A 50-model ensemble wins by 0.5% | Every model is a maintenance cost. Netflix famously didn't put its Netflix Prize-winning blend into production because the engineering cost outweighed the gain |
| Static data, scored once | Drift, new console generations, category restructures, retraining, monitoring |
| Tricks that exploit the leaderboard | Nothing like that survives production |
| Promotions and prices are "just features" | Fine for forecasting, but useless for "should we run this discount?". That needs causal methods (Challenge 3) |
| No humans in the loop | The planners' early context is the most valuable input we have |

**One-line summary for the panel:**
*"Competitions tell me which model families to put on the ladder and which features matter: global boosting, price and calendar information, per-horizon training, blends, stock-out awareness. They don't tell me how to get clean data, earn the planners' trust or measure value in money. That's where most of my design effort goes."*

## H4. Sources

- Makridakis, Spiliotis, Assimakopoulos — *M5 accuracy competition: Results, findings, and conclusions*, International Journal of Forecasting (2022): https://statmodeling.stat.columbia.edu/wp-content/uploads/2021/10/M5_accuracy_competition.pdf · summary: https://pure.unic.ac.cy/en/publications/m5-accuracy-competition-results-findings-and-conclusions/
- Wellens et al. — on M5 ML gains and their shrinkage at low levels: https://arxiv.org/pdf/2103.08250
- Bojer & Meldgaard — *Kaggle forecasting competitions: An overlooked learning opportunity*, IJF 37(2), 2021: https://arxiv.org/pdf/2009.07701
- Bojer — *Learnings from Kaggle Forecasting Competitions: The Walmart Competition* (SVD approach): https://cbojer.github.io/post/kaggle-part-2
- KU Leuven — on Favorita top solutions and LightGBM: https://lirias.kuleuven.be/retrieve/636194
- Guo & Berkhahn — *Entity Embeddings of Categorical Variables* (Rossmann 3rd place): https://arxiv.org/pdf/1604.06737
- Rohlik Orders Forecasting — task description: https://github.com/litleWY/Rohlik-Orders-Forecasting/blob/main/README.md
- Szabłowski — *One Global Model, Many Behaviors* (VN2 winner report): https://arxiv.org/abs/2601.18919

---

## Open items to fill before the interview

- [ ] Slide 2 / Part E: pick the 2–3 failure modes of manual forecasting you **personally witnessed** at Zooplus, with one short story each (concrete beats generic).
- [ ] One concrete story about a forecast override that turned out right (or wrong) — panels love this.
- [ ] Rehearse the 20-minute cut (see "Timing" at the start of Part A) and time yourself.
