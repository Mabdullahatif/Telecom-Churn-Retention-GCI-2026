# Stage 8 — Business proposal: lifecycle-triggered retention, proven by a controlled pilot

**Audience:** Company A's executive team (no ML background). This file is the content spine for the final deck; Stage 9 turns it into ≤ 15 slides.
**Artefacts:** `outputs/figures/P1_operating_workflow.png`, `P2_roadmap_and_gates.png`; `analysis/06_proposal_figures.ipynb`; table `outputs/tables/proposal_pilot_requirements.csv`.
**Tags:** **[D]** observed in Company A's data · **[S]** sourced (`research/`) · **[A]** assumption / design choice · **[M]** model-derived.

---

## 1. The recommendation in four sentences

1. Company A loses customers in predictable places — around lifecycle moments, when handsets age and when usage fades — and a model can rank who is most at risk: the **top 10 % of customers by predicted risk contain 29.5 % of churners** (2.9× a random list; AUC 0.70 on 20,000 unseen customers) [M]. The proposal deploys the variant **without demographic, area and credit fields**, which reaches **28.6 %** (AUC 0.692) [M].
2. Turning that ranking into profit is **not yet proven**: at today's churn (~0.9 % a month) only about 3 in 100 contacted customers would actually leave, so the action must cost about **$1 per contact or less** and cut churn among contacted customers by **more than ≈ 3.3 %** — an effect nobody has measured for a U.S. wireless retention action [S][A].
3. We therefore propose **not a roll-out but a ten-month, gated programme**: re-validate the model on Company A's *current* data, then run a **randomised pilot** on the top ≈ 1.25 % of customers each month, using low-cost automated actions, and scale only if the measured effect clears the break-even line.
4. The downside of this plan is small and bounded (pilot contact cost of roughly **$19–38k per million subscribers** [A]); the upside if the effect is real is on the order of **$1M a year per million subscribers** (optimistic case), against a worst-case full-scale loss of $0.3M a year if the action does nothing — which the pilot exists to prevent.

## 2. Evidence chain: every element of the proposal traces to a finding

| # | Verified finding (where) | What it means for the proposal | Proposal element |
|---|---|---|---|
| E1 | Risk concentrates by lifecycle stage: churn 29 % at tenure month 9 vs 65 % at month 11 (`eda_findings` F1) [D]. Historical pattern; modern lock-in is device payoff at 24–36 months [S: 54, 55] | Time the contact around contract / payoff / promotion-expiry windows; re-test the window on current data | Trigger 1; Phase 1 re-validation |
| E2 | Handsets ≥ 270 days: 55 % vs 40 % churn; the gap grows with tenure (+13 to +19 points at 19+ months) (F2) [D]; but carriers say fewer upgrades can *lower* churn [S: 56, 53] and device subsidies are costly [S: 6, 57] | Use handset age as a *risk signal*; do **not** assume a subsidy works; test information-only offers first | Trigger 2 = trade-in information only; subsidy only in a small tested arm |
| E3 | Usage below 80 % of a customer's own 6-month average: 59 % vs 47 % churn; with an old handset 63 % vs 38 % (F3) [D] | Early-warning signal that precedes leaving | Trigger 3 (usage-fade check-in) |
| E4 | Churn does not rise with revenue; revenue is concentrated (top 20 % = 42 %) (F5) [D]; ranking by risk × value gives +$77k versus +$21k for risk-only and −$26k for a random list (each at its own development-chosen depth; Stage 7) [M] | Prioritise by expected value, not risk alone | Step 3 of the workflow |
| E5 | Signal is real but modest: no single feature has AUC above 0.57; the model reaches 0.70 (F7; Stage 6) [M] | Use the model to *rank*, never to predict individuals; keep expectations modest | Contact only the top ≈ 1.25 % |
| E6 | Care calls and call failures are weak levers (F6) [D] | Do not build the programme around network or care fixes | Out of scope |
| E7 | Demographic / geographic variables add little (−0.008 AUC without them) and carry fairness risk (Stage 6) [M] | Exclude `area`, `ethnic`, credit class, household fields | Model design |
| E8 | Retention outreach can backfire: churn 6 % → 10 % in a field experiment [S: 24]; a call campaign to the riskiest customers showed no meaningful effect (3.6 % vs 3.4 %) [S: 63][S: 64] | Effect is unknown; treat as an experiment with a stop rule | Randomised holdout; Gate G3 |
| E9 | Break-even needs effect ≥ 3.3 % at ≤ $1 per contact; each contact is worth at most ≈ $30 even if every would-be churner were saved (Stage 7) [M] | Low-cost, automated actions only; broad bill credits / device offers are out | Action catalogue (§3.2) |
| E10 | The ranking was learned on a 2001 oversampled sample [S: 23, 45, 52] | Retrain and validate on current data before any decision | Phases 0–1, gate G1 |

## 3. The solution

### 3.1 How it works (figure P1)
A **monthly cycle**: (1) refresh billing, usage, handset and tenure data → (2) score every customer with the risk model → (3) rank by risk × value and take the top ≈ 1.25 % of the base → (4) remove customers who may not be contacted (consent, do-not-contact, frequency cap, service-category rules) → (5) **randomise** treated vs held-out → (6) apply the trigger-specific action → (7) measure churn at 90 days, cost and guardrails → (8) decide (stop / extend / scale) and retrain.
Two control points make it safe: **randomisation** (so the effect is measured, not assumed) and the **decision rule** (so it can be stopped).
*The model says who to contact first; the trigger says which action to offer.* Triggers alone are too broad (70 % of customers meet at least one), but 97 % of the top-10 % list carries one, so each listed customer gets a sensible action [M].

### 3.2 Action catalogue and cost discipline

| Trigger | Action in the pilot | All-in cost target | Note |
|---|---|---|---|
| T1 Lifecycle window (historically months 11–12; today: approaching device payoff, price-lock or promo expiry) | Automated renewal / loyalty reminder (SMS, email, app) with at most a small credit | ≤ $1 per contact | AT&T links part of its 2025 churn rise to customers reaching the end of device financing [S: 54, 55] |
| T3 Usage fade (< 80 % of own 6-month average) | Automated check-in with plan-review link; call only if the measured value per contact exceeds its cost | ≤ $1 per contact | Usage decline as a churn precursor is supported by the literature [S: 23, 65]; no direct evidence that outreach works [S: stage5_supplement §E] |
| T2 Old handset (≥ 270 days, tenure ≥ 13 months) | **Information only**: trade-in eligibility and options, no subsidy | ≤ $1 per contact | A device offer enters only as a separate, small arm for the highest-value, highest-risk customers |
| *Excluded in the first pilot* | Broad bill credits; broad device subsidies; "move to a cheaper plan" recommendations | — | Value ceiling ≈ $30 per contact [M]; device credits advertised at $700–$830 [S: 1]; plan recommendations raised churn 6 % → 10 % in one experiment [S: 24] |

### 3.3 Who does what

| Role | Responsibility | Time in pilot [A] |
|---|---|---|
| Product owner (retention head) | Owns objective, budget, decision rule; chairs steering group | 0.2 FTE |
| Data scientist | Retrain/validate model, rank list, randomise, analyse results | 1.0 FTE |
| Data / ML engineer | Monthly data feed, batch scoring, dashboard | 0.5 FTE |
| Retention / campaign manager | Messages, offers, channel choice, cost tracking | 0.5 FTE |
| CRM operations | Executes contact, frequency caps, logs outcomes | 0.5 FTE |
| Legal / compliance | CPNI, consent and calling rules, fairness review, sign-off at G0 and G2 | 0.1–0.2 FTE |
| Finance analyst | Margin, cost per contact, incremental value, G3 readout | 0.2 FTE |

### 3.4 Compliance and fairness by design
- Keep offers within the customer's existing wireless service category; do not use data identifying customers who contact competitors (47 CFR 64.2005) [S: stage5_supplement 66].
- Outbound texts/calls only with consent / outside do-not-call and calling-hour rules (47 CFR 64.1200) [S: references 38]; California ADMT rules and other state laws to be reviewed by counsel [S: references 42, 43].
- No demographic, ethnic, geographic or credit-class fields in the model; if credit-linked instalment offers are ever used, Reg B / FTC advice is required (the sources conflict on the "effects test") [S: stage5_supplement 68, 69].
- Value-weighting favours high-spend customers (average ARPU of listed churners ≈ $100, about twice the base) [M]: document the rationale, monitor contact and effect rates across segments, and have counsel review before scale-up.
- Not legal advice; counsel must confirm.

## 4. The pilot (the centre of the proposal)

**Design.** Each month, for three months, the top ≈ 1.25 % of customers by risk × value are randomised 50/50 into *treated* (trigger-specific action) and *held-out* (normal service). Each customer enters once. The primary outcome is **churn within 90 days**. Optional extra arms if the base allows: risk-only ranking (does value-weighting really help?), and a small device-offer arm.
**Pre-registered before launch:** the analysis, the outcome, the sample size and the decision rule; no interim looks at the effect (guardrails only).

**How big must Company A be?** (3-month outcome window; baseline churn among listed customers ≈ 3.4 % a month, ≈ 10 % over three months [M]; α 5 %, power 80 %.)

| Effect to detect (relative reduction in churn) | Customers per arm | Subscribers needed (3 monthly cohorts) | (6 monthly cohorts) |
|---|---|---|---|
| 5 % (≈ break-even) | 54,223 | 2.9 million | 1.4 million |
| 10 % | 13,245 | 706,000 | 353,000 |
| 15 % | 5,748 | 307,000 | 153,000 |
| 20 % | 3,155 | 168,000 | 84,000 |
| 30 % | 1,332 | 71,000 | 36,000 |

A **100,000-subscriber operator** (the size the course material hints at) could detect only effects of about **26 %** (three cohorts) or **18 %** (six cohorts); at 0.5 million subscribers about 12 % / 8 %; at 1 million about 8 % / 6 %. **If Company A is small, the pilot can only confirm a large effect — and a small effect would not pay for the programme anyway** (break-even size in the base case ≈ 3 million subscribers).
**Exposure:** a pilot on a 1-million-subscriber base contacts ≈ 18,800 customers in the treated arm; at $1–$2 per contact that is **$19–38k** [A].

**Decision rule at gate G3** (to be agreed with the client; thresholds recomputed with Company A's real churn, ARPU and margin):

| Outcome | Condition | Action |
|---|---|---|
| **GO** | Lower 95 % confidence bound of the measured relative churn reduction ≥ break-even effect at the *measured* cost per contact (3.3 % at $1 in our base inputs); realised cost per contact ≤ $1; no guardrail breach; legal sign-off | Scale (Phase 3) with a permanent 5–10 % holdout |
| **EXTEND once** | Point estimate above break-even but confidence interval spans it | Add up to three cohorts / 3 months; then decide |
| **STOP** | Point estimate ≤ 0, a statistically significant *increase* in treated churn, realised cost above the ceiling, or a guardrail breach | Stop; document learnings |

## 5. KPIs and thresholds

| Level | KPI | Definition | Threshold / expectation | Basis |
|---|---|---|---|---|
| **Decision** | Relative churn reduction | (churn_control − churn_treated) / churn_control at 90 days | ≥ break-even (3.3 % base inputs) with confidence bound | Stage 7 [M] |
| Decision | Incremental saves per 1,000 contacts | extra customers retained vs control | Base case 1.7; break-even ≈ 1.1 | Stage 7 [M] |
| Decision | Net incremental margin per contact | saved-customer margin − contact cost | Base +$0.51 (+$515 per 1,000 contacts) | Stage 7 [M] |
| Operations | All-in cost per contact | messaging + handling + credits redeemed | ≤ $1.00 | Stage 7 ceiling [A] |
| Operations | Reach / response | share of listed customers actually reached; acceptance | tracked; reach ≈ 44 % in one European call campaign [S: 64] | reference only |
| Model | AUC on newly matured outcomes; capture in the top 10 % | monthly | Gate G1 floor: AUC ≥ 0.65 and capture ≥ 2× random (PoC reached 0.69 and 2.9×) | [A] |
| Model | Drift | population stability of inputs; calibration of real-world probabilities | investigate if the stability index exceeds 0.25 (common rule of thumb) | [A] |
| Guardrail | Opt-outs and complaints | rate treated vs control | opt-out ≤ 1 %; complaints not higher than control | [A] |
| Guardrail | Compliance breaches | contacts outside consent / calling rules | zero | legal |
| Guardrail | Fairness | contact and effect rates by segment (non-protected proxies available); protected classes by counsel | ratio within 0.8–1.25 across segments | [A] |

## 6. Roadmap and gates (figure P2)

| Phase | Weeks | Deliverables | Gate (pass criteria) |
|---|---|---|---|
| 0 Discovery & validation | 0–4 | Company A's own churn rate, ARPU, margin, subscriber count, channel costs; data dictionary incl. predictor observation windows; legal review plan; break-even recomputed with real inputs | **G0:** break-even effect ≤ 10 % with real inputs [A]; subscriber base large enough for the pilot (§4 table); legal path clear |
| 1 Proof of concept on current data | 4–12 | Retrain with the Stage-6 protocol (locked test set, row-local features, no demographic fields), leakage and cohort checks, calibration to the real churn rate | **G1:** AUC ≥ 0.65 and top-10 % capture ≥ 2× random on a locked test set [A] |
| 2a Pilot design & approvals | 12–16 | Pre-registered protocol, randomisation, message creative, dashboard, consent logic | **G2:** power confirmed, cost ≤ $1 per contact, legal sign-off |
| 2b Randomised pilot | 16–42 | Three monthly cohorts + 90-day follow-up; guardrail monitoring only | — |
| G3 Decision | 44 | Readout and stop / extend / scale decision (§4) | See decision rule |
| 3 Scale-up (only if GO) | 44–60 | Monthly batch scoring in the CRM; permanent 5–10 % holdout; monitoring | — |
| 4 Continuous improvement | 52–68 | Retraining schedule; uplift (responsiveness) model [S: 25]; new actions tested the same way | — |

**Budget (illustrative, replace with a delivery quote) [A]:** about **$400k one-off** in the base case (≈ $150k discovery + proof of concept, ≈ $150k pilot design and run, ≈ $100k integration) and **≈ $100k a year** to run; ranges $250–600k and $80–150k (Stage 7). In the base case the programme earns ≈ $77k a year per million subscribers before these fixed costs, so it does not pay for itself at one million subscribers; the optimistic case pays back in about three months. **Whether to proceed beyond the pilot is therefore a size-and-effect question that the pilot answers.**

## 7. Risks and safeguards

| # | Risk | Likelihood / impact [A] | Safeguard | Trigger to act |
|---|---|---|---|---|
| 1 | Action has no effect, or backfires [S: 24, 63] | High / High | Randomised holdout; stop rule; pilot exposure $19–38k per million subscribers | Point estimate ≤ 0 |
| 2 | Model trained on a 2001 sample does not describe today's customers | High / High | Retrain and validate on current data (G1); never deploy the 2001 model | AUC below 0.65 |
| 3 | Residual leakage (predictor window undocumented) | Medium / High | Confirm windows in Phase 0; leakage ablations; pilot measures real outcomes | Pilot capture far below test capture |
| 4 | Real-world churn rate differs from assumptions; prior-shift assumption fails | Medium / Medium | Recompute break-even with real inputs (G0); calibrate on a real-rate holdout | Break-even effect > 10 % |
| 5 | Pay-out to customers who would have stayed ("deadweight") | High / Medium | Low-cost actions; credits only on acceptance; counted in the cost per contact | Cost above $1 |
| 6 | Legal: consent, calling rules, CPNI use, credit-linked offers | Medium / High | Legal sign-off at G0 and G2; no demographic fields; offers within service category | Any breach |
| 7 | Unequal treatment from value-weighted targeting | Medium / Medium | Segment monitoring; documented rationale; counsel review | Ratio outside 0.8–1.25 |
| 8 | Contamination: contacted customers influence others (social effects [S: 65]) | Low / Medium | Randomise individuals; note possible spillover in the analysis | — |
| 9 | Company A too small to measure the effect | Medium / High | Check at G0 using the table in §4; extend cohorts | Subscribers below the §4 requirement |
| 10 | Scope creep into costly device subsidies | Medium / High | Value ceiling ≈ $30 per contact; subsidy only in a separate small arm | Proposal to widen offers |
| 11 | Peeking or metric gaming | Medium / Medium | Pre-registration; no interim effect looks; independent analysis | — |

## 8. What we need from Company A (Phase 0 data request)
1. Current monthly churn rate by segment (postpaid / prepaid), ARPU, contribution margin per line, subscriber count.
2. Monthly customer snapshots with the same field types as the course dataset, plus outcome labels; documentation of the observation date and the window behind each field.
3. Contract and device-financing structure (term, payoff dates, promotion expiries).
4. Channel costs (SMS, email, app, call) and historical retention-offer costs and take-up.
5. Consent / do-not-contact status and contact history.
6. Legal and compliance contact; decision-makers for the steering group.

## 9. Next steps with measurable targets

| By | Action | Measure of done |
|---|---|---|
| Week 2 | Client provides items 1–4 above | Break-even effect recomputed with real inputs |
| Week 4 | Gate G0 | Written go/no-go for Phase 1 |
| Week 12 | Gate G1 | Locked-test AUC and capture on current data reported |
| Week 16 | Gate G2 | Pre-registered protocol signed off; cost per contact ≤ $1 |
| Week 44 | Gate G3 | Stop / extend / scale decision against the rule |

## 10. Mapping to the final deck (draft, for Stage 9; ≤ 15 slides)
1 Title and executive recommendation · 2 Market context (churn 0.9 % a month, retention economics) · 3 Dataset and approach (incl. data vintage) · 4 Key EDA findings (F1–F3, F5) · 5 Problem definition and target · 6 Features and experimental design · 7 Models and baseline · **8 Model result: gradient boosting, ROC-AUC 0.700 (95 % CI 0.693–0.707), top-10 % reaches 29.5 % of churners** · 9 What drives the ranking · 10 Proposed solution and workflow (P1) · 11 Quantified impact and scenarios (I1, I2) · 12 Pilot design and decision rule · 13 Roadmap, KPIs and risks (P2) · 14 Recommendation and next steps · 15 References.

## 11. Stage 8 gate check

| Gate (CLAUDE.md §15) | Status |
|---|---|
| Recommendation directly follows from the analytical findings | Yes: traceability table §2 links each element to a verified finding; the recommendation (pilot, not roll-out) is the one the break-even and effect-uncertainty analysis supports |
| Actionable solution, users, workflow, KPIs, roadmap, risk controls | §3–§7 |
| Consistent with earlier stages | Numbers reconcile with `modeling_results.md` (0.700; 29.5 %) and `impact_analysis.md` (3.3 % break-even; $1 per contact; $77k; $19–38k pilot exposure; 1.25 % depth) |
| Distinguishes facts, sources, assumptions | Tags throughout; all thresholds that are not data-derived are marked [A] |
