# Stage 7 — Quantified business impact

**Reproduce:** `analysis/05_impact_scenarios.ipynb` (≈ 1 minute; refits the Stage-6 ranking model). Tables `outputs/tables/impact_*.csv`; figures `I1`–`I4`.
**Tags on every input:** **[D]** observed in Company A's data · **[S]** sourced benchmark (`research/`) · **[A]** analyst assumption · **[M]** model-derived. Everything per **1,000,000 subscribers per year** (Company A's size, ARPU and churn rate are not in the data; the tutorial text mentions "roughly 100,000 customers" — see §6).

## 1. Bottom line

> **The ranking can find a thin slice of customers worth contacting, but at today's churn rates the programme only pays if the action costs about $1 per contact or less *and* cuts churn among contacted customers by more than ≈ 3 %. Nobody has measured that effect for a U.S. wireless retention action, so the honest recommendation is a controlled pilot with a stop/go rule — not a full roll-out.**

| Annual result per 1M subscribers | Conservative (**zero effect**) | Base | Optimistic | Stress (backfire) |
|---|---|---|---|---|
| Effect on contacted customers' churn | 0 % | +5 % | +15 % | −10 % |
| Cost per contact | $2.00 | $1.00 | $0.50 | $1.00 |
| Contacts per year (1.25 % of base per month) | 150,084 | 150,084 | 150,084 | 150,084 |
| Would-be churners among them | 5,088 | 5,088 | 5,088 | 5,088 |
| Customers saved | 0 | 254 | 763 | −509 |
| Value of customers saved | $0 | $227k | $1,144k | −$455k |
| Contact cost | −$300k | −$150k | −$75k | −$150k |
| **Net programme value** | **−$300k** | **+$77k** | **+$1,069k** | **−$605k** |
| After running cost ($150k / $100k / $80k / $100k) | −$450k | −$23k | +$989k | −$705k |
| 3-year NPV incl. one-off build ($600k / $400k / $250k / $400k), 10 % discount | −$1.72M | −$0.46M | **+$2.21M** | −$2.15M |
| Payback / break-even subscriber base | never | never at 1M; ≈ 3.0M subs | 3 months; ≈ 0.15M subs | never |

Uncertainty over all assumption ranges at once (20,000 draws, §4): **P(net > 0) = 48 %; median −$12k; 5th–95th percentile −$486k to +$727k**; P(net exceeds a $100k running cost) = 36 %. Within the draws, P(net > 0) is 30 % if monthly churn is 0.5 %, 50 % at 0.9 % and 64 % at 1.8 %.

## 2. How the numbers are built (and what is assumed)

**Model.** Net = 12 × [ s × (value of would-be churners in the list) − C × (customers contacted) ] − fixed costs; value of a saved customer = ARPU × contribution margin × present value of *H* months. *s* is the relative reduction in churn among contacted customers (a share of would-be churners saved; negative = backfire).

**Design (fixed on development data before scenarios were evaluated)** [M]: ranking = **risk × value** using the no-demographics model (approved); contact depth = **1.25 % of the base per month**, the depth that maximised base-case net on development out-of-fold predictions (development net $61k, then $77k on the locked test set). Rankings compared on the test set, each at its own development-chosen depth: risk × value $77k (1.25 %), risk only $21k, random −$26k (both at ≈ 0.25 %). **Revenue is capped at its 99th percentile** (a few accounts have > 15× the p99; capping changed the result only from $84k to $77k).

| Input | Value | Tag | Basis |
|---|---|---|---|
| Would-be churners in the list (monthly) | 3.4 % of contacted customers (5,088 of 108,000 annual churners = 4.7 % of all churners, in 1.25 % of the base) | [M] from locked test set re-weighted to π | `modeling_results.md` |
| Real monthly churn π | 0.9 % (sensitivity 0.5 / 1.8 / 3.5 %) | [S] | AT&T 0.86 % [7]; Verizon 0.92–0.97 % [3][5]; T-Mobile 0.93 % [10]; source population 1.8 % [23]; prepaid ≈ 3.5 % [3][5] |
| ARPU | $50 per line per month; customer differences from `rev_Mean` | [S] + [D] + [A] | T-Mobile $50.37 [10][57]; Verizon ≈ $49.9 [6]; the file's currency is undocumented, so it is rescaled to a $50 mean |
| Contribution margin | 35 / 41 / 48 % | [S] + [A] | EBITDA margins 41 % [6], 42 % [54], 45 % [5], 48 % of service revenue [57]; fully loaded, *not* incremental; conservative is below the range |
| Retained horizon *H* | 12 / 24 / 36 months, 10 % annual discount | [A] | Saved customers stay high-risk |
| Effect *s* | 0 % / +5 % / +15 % / −10 % | **[A]** | Base ≈ Orange Belgium point estimate −5.6 % (3.6 % → 3.4 %; ~1,000 controls per campaign, not significant) [63][64]; optimistic ≈ 3× that, *no benchmark exists*; stress scales down the +67 % relative increase seen in a South-American field experiment [24] |
| All-in cost per contact *C* | $2.00 / $1.00 / $0.50 | **[A]** | No U.S. figure is disclosed; reference only ≈ €7 per customer for a N. European proactive campaign [26] |
| One-off build + pilot, running cost | $600k / $400k / $250k; $150k / $100k / $80k per year | **[A]** | Illustrative; to be replaced by a delivery quote |

**No double counting.** A saved customer's margin is counted once (present value of *H* months from the save). Would-be churners are different customers in each monthly cycle; contact costs are counted for every contact in every cycle (repeat contacts are paid for, not credited again). Value is *gross margin*, not revenue.

## 3. What has to be true (break-even)

- **Break-even effect s\*** (net programme value = 0): **3.3 % at $1 per contact** (base margin/horizon); 14.8 % at $2 in the conservative setting; 1.0 % at $0.50 in the optimistic one. At other churn rates (base inputs): π = 0.5 % → s\* 5.9 % (net −$23k); 0.9 % → 3.3 % (+$77k); 1.8 % → 1.7 % (+$299k); 3.5 % (prepaid-like) → 0.9 % (+$701k).
- **Ceiling on action cost.** Even if *every* would-be churner in the list were saved, the value is only **$30 per contact** (base; $14 conservative, $51 optimistic). An action costing more than that cannot pay back at any effect size — which is why a broad **handset-refresh offer** (device credits advertised at $700–$830 over 24–36 months [1]) **cannot be sent to the list**: it would need to reach only customers who are both very high-value and very likely to leave, and its effect is contested [56][53]. The proposal should rely on low-cost, automated actions (reminder / right-sizing / loyalty messages with modest credits) and reserve device offers for a small, tested segment.
- **One-at-a-time sensitivity around the base ($77k)**, in $k per year: effect 0–15 % → −150 to +532; churn 0.5–1.8 % → −23 to +299; cost $2–$0.50 → −73 to +152; horizon 12–36 months → −31 to +176; contact depth 0.5–5 % → +74 to −56; margin 35–48 % → +44 to +116. **The unmeasured effect is the dominant driver.**
- **Why shallow depth and value-weighting matter** (`I3`): net falls roughly linearly with depth beyond ≈ 4 % of the base; at 10 % depth the base case loses ≈ −$400k; risk-only ranking is far worse than risk × value because churn does not vary with revenue (EDA F5) while the value of a save does.

## 4. Uncertainty

Monte-Carlo (`I1`, right): independent triangular draws — effect −10/+5/+20 %, cost $0.25/$1/$3, margin 30/41/48 %, horizon 12/24/36 months, π ∈ {0.5, 0.9, 1.8 %} with probabilities 0.25/0.5/0.25. Result above. The distribution is roughly symmetric around zero: the programme is, on current evidence, **a coin flip with a capped downside and a large upside** — the situation in which a pilot has option value.

## 5. Pilot design implied by the numbers (`I4`)

- Randomise **inside** the contact list (treated vs held-out), outcome = churn in the measurement window. Baseline churn among list customers ≈ **3.4 % per month** (≈ 10 % over three months, approximated as 3×). List size ≈ **12,500 customers per month per million subscribers**.
- Customers needed **per arm** (α 5 %, power 80 %):

| Relative reduction to detect | 1-month window | 3-month window |
|---|---|---|
| 5 % (≈ break-even) | 174,606 | 54,223 |
| 10 % | 42,569 | 13,245 |
| 15 % | 18,438 | 5,748 |
| 20 % | 10,100 | 3,155 |
| 30 % | 4,247 | 1,332 |

- With 20,000 per arm the smallest effect that can be detected is ≈ 14 % (1-month) or 8 % (3-month); with 50,000 per arm ≈ 9 % / 5 %. **A pilot can confirm a large effect quickly; confirming an effect near break-even (3–5 %) needs a base of several million subscribers or a longer window.** If the true effect is that small the programme is marginal anyway.
- **Suggested decision rule (to be agreed with the client):** scale only if the *lower* 95 % confidence bound of the measured effect exceeds the break-even effect at the measured cost per contact; stop if the point estimate is ≤ 0 or if the churn of treated customers is significantly *higher* (backfire). Include a risk-only vs risk × value arm and, later, an uplift-targeted arm [S: 25].

## 6. Limitations and what would change the answer

1. **The effect is an assumption.** No treatment data; only mixed non-U.S. experiments [24][63][64][65]. Replace with pilot results.
2. **Company A's own numbers are missing**: churn rate, ARPU, margin, offer cost, subscriber count. The tutorial text says "roughly 100,000 customers"; at that size the base case yields only ≈ $8k a year and even the optimistic case ($107k) barely covers a $80k running cost, so a custom-built programme needs either a larger base or a much cheaper build (break-even ≈ 3.0M subscribers in the base case, 0.15M optimistic).
3. **Data vintage.** The ranking was learned on a 2001 sample [23][45][52]; patterns such as the month-11 step are historical (modern lock-in is device payoff at 24–36 months [54][55]). The model must be retrained and revalidated on current data before any deployment; the scenario economics use *today's* churn, ARPU and margins as external inputs.
4. **Prior-shift assumption** (balanced → real churn) cannot be tested with this file.
5. **Margins are EBITDA margins**, not incremental margins; contribution could be lower.
6. **Value-weighting concentrates offers on high-spend customers** (the listed would-be churners have an average ARPU ≈ $100, about twice the base); this raises fairness and customer-treatment questions and requires legal review, in addition to the CPNI/TCPA/Reg B constraints already noted [S: stage5_supplement 66–69; references 36–38].
7. **Fixed costs are illustrative**; the 3-year NPV is dominated by them in the base case.
8. Cost and effect were chosen *independently* in the Monte-Carlo; in reality a more expensive action may work better (positive correlation), which would narrow the spread.

## 7. Stage 7 gate check

| Gate (CLAUDE.md §15) | Status |
|---|---|
| Transparent impact calculations with scenarios from verified inputs and stated assumptions | Done: conservative (zero effect) / base / optimistic / stress; every input tagged [D][S][A][M] |
| Mathematically consistent and commercially plausible | Checked: contact counts, churners and savings reconcile (150,084 contacts; 5,088 would-be churners; saves = churners × s); design chosen on development data and evaluated on test (net $61k dev vs $77k test); result stable to revenue capping ($84k → $77k) |
| Do not claim predictive performance automatically becomes financial gains | Done: the headline is a break-even effect and a pilot, not a forecast of gain |
