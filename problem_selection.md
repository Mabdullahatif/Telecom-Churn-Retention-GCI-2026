# Stage 4 — Business-problem selection

**Reproduce:** `analysis/03_problem_selection.ipynb` (decision matrix, sensitivity, feasibility probe). Tables: `outputs/tables/decision_matrix_*.csv`, `feasibility_probe_*.csv`, `locked_test_ids.csv`. Figures: `S1_decision_matrix`, `S2_feasibility_probe`.
**Tags:** **[V]** computed in the notebook · **[J]** analyst judgement (a 1–5 score with a written rationale) · **[S]** sourced in `research/references.md`.

## 1. Recommended problem (for your review)

> **Lifecycle-triggered retention targeting.** Rank Company A's customers by predicted risk of leaving in the next 31–60 days, and spend a limited retention budget on the highest-risk customers at the moments the EDA showed risk concentrating: the first-anniversary window (months 11–12), ageing handsets (≥ 270 days), and a fall in usage to < 80 % of the customer's own 6-month average. The proposal is a *ranked list plus three triggered actions*, validated by a randomised pilot before any scale-up.

| Element | Definition |
|---|---|
| Business objective | Reduce avoidable voluntary churn among existing customers within a fixed retention budget |
| Decision-maker / action | Retention & marketing team: (1) pre-anniversary renewal outreach, (2) handset-refresh offer, (3) usage-fade call; contact list = top-k % by risk |
| Unit of prediction | One customer (`Customer_ID`) |
| Target | `churn` (documented: left 31–60 days after the observation date). **Observed outcome, not a proxy** |
| ML task | Binary classification, used for *ranking* |
| Primary metric | **ROC-AUC** (does not depend on the 49.6 % sample prevalence). Business metric: **share of churners reached by contacting the top k %** (lift) |
| Secondary | PR-AUC and precision *only after* re-weighting to a realistic prevalence; calibration after prior correction; accuracy is not used as a headline |
| Validation | Locked 20 % stratified test set (IDs saved, untouched); 5-fold stratified CV on the other 80 % for model choice and tuning; shuffled splits only (IDs encode tenure) |
| Not claimed | That contacting a high-risk customer *prevents* churn. The data has no treatment information, so this needs a pilot |

## 2. Why this and not the alternatives

Screened out before scoring **[V]**: usage forecasting (no timestamps), anomaly/fraud detection (no labels), revenue uplift/upsell (no price, offer or response data).

Decision matrix **[J]** (weights E .20, T .15, A .20, M .15, Q .15, F .15; rationales in `decision_matrix_rationale.csv`):

| Candidate | E | T | A | M | Q | F | Score |
|---|---|---|---|---|---|---|---|
| **C1 Lifecycle retention targeting** | 4 | 5 | 4 | 4 | 3 | 3 | **3.85** |
| C2 Handset-refresh programme only | 4 | 4 | 4 | 3 | 2 | 2 | 3.25 |
| C3 Plan right-sizing / bill shock | 3 | 3 | 3 | 3 | 3 | 2 | 2.85 |
| C4 Value-based budget allocation (stand-alone) | 2 | 3 | 3 | 3 | 2 | 3 | 2.65 |
| C5 Behavioural segmentation | 2 | 2 | 3 | 2 | 2 | 4 | 2.50 |
| C6 Network quality / care | 2 | 3 | 2 | 3 | 1 | 2 | 2.15 |

**Revision.** C1 and C2 were first scored before the Stage 5 supplement and then **lowered** (C1: market evidence 5→4, quantifiability 4→3; C2: market 4→3, quantifiability 3→2, feasibility 3→2) because the market evidence for *lever effectiveness* is thinner than for churn itself (see §4). The ranking did not change; the margin narrowed (C1 4.15→3.85, C2 3.70→3.25).

**Robustness [V].** C1 ranks first under every leave-one-criterion-out run, and in 91.5 % of 10,000 random-weight / ±1-score perturbations (top-2 in 98.7 %). C2, which is a component of C1, is a top-2 candidate in 66.7 % of draws. **Limits:** the scores are my judgement, not measurements; the sensitivity test shows the *ranking* is stable, not that the scores are right. Please challenge any score you disagree with.

Main reasons the others lose: C2 gives up the ranking (works only inside one segment), its subsidy cost is unsourced and current carrier commentary says fewer upgrades can *reduce* churn [56][53]; C3 has a documented backfire risk (plan recommendations raised churn 6 %→10 % in a field experiment **[S: 24]**) and a small pool (4.6 % of customers); C4 adds little because churn does not vary with revenue (F5) and there is no margin data; C5 has no outcome to validate against; C6's effects are weak (failed-call OR 1.18, care calls OR 0.97).

## 3. Feasibility probe — is churn predictable enough? [V]

Default, untuned models; 5-fold stratified CV on the 80 % development set (80,000 customers); **the locked test set was not used.**

| Model / feature set | Out-of-fold ROC-AUC (mean ± SD over folds) |
|---|---|
| Gradient boosting (scikit-learn `HistGradientBoosting`), all 98 features | **0.692 ± 0.005** |
| … missingness signal removed (median/mode imputation) | 0.690 ± 0.006 |
| … without demographics / geography / credit | 0.686 ± 0.004 |
| … 19 lever features only (tenure, handset, usage, plan, service) | 0.675 ± 0.004 |
| Logistic regression, all features (quantile-transformed, with missing indicators) | 0.644 ± 0.003 |
| Hand rule score (anniversary + old handset + usage fade, 0–3) | 0.600 |
| Single feature `eqpdays` | 0.575 |

What this says:
- Churn is **moderately predictable** (AUC ≈ 0.69), far above the best single feature (0.575) and the hand rules (0.60): combining many weak signals pays off, so a model is justified over a rule.
- The leakage-suspect missingness blocks contribute almost nothing (−0.002 AUC when removed), so the result does **not** depend on them. This is only a first look; the full leakage ablation is a Stage 6 task.
- The 19 lever features keep 0.675 of the 0.692, so the proposed actions act on variables that carry most of the signal.
- Capture rate (re-weighted to a realistic prevalence; it does not depend on which prevalence): contacting the top **5 %** of customers by risk reaches **≈ 17 %** of churners, the top **10 % ≈ 27 %**, the top **20 % ≈ 43 %**. Precision *does* depend on prevalence: ≈ 4.9 % in the top-10 % list at 1.8 % monthly churn and ≈ 2.7 % at 1.0 %.
- **Context only [S: 23][47]:** published results on this data's source population used a different split and predictors (46 variables) and a real-rate holdout: logit top-decile lift 1.77, tournament winners ≈ 3.0. Our top-decile lift is 2.7 (an estimate re-weighted from a balanced file). If those papers' Gini is the usual 2·AUC − 1 (not checked), their logit corresponds to AUC ≈ 0.62 and the winners ≈ 0.70, which brackets our 0.69. This is a plausibility check, not a benchmark to match.
- The tutorial's baseline (XGBoost, accuracy 0.6368) reports accuracy, not AUC, so it is not directly comparable.

**Reading honestly.** A top-10 % list that reaches ≈ 27 % of churners is useful for prioritisation but far from "predict who will leave". The business case therefore depends on (a) the retention action working on the contacted customers, which is unknown, and (b) the cost per contact. Both belong in a scenario model and a pilot.

## 4. What Stage 4 changes in earlier stages

**Stage 5 (market research) — supplement done, not a redo.** The general evidence still holds. The supplement (`research/stage5_supplement.md`, refs [53]–[70]; I re-checked the AT&T CEO remark [56] and the Orange Belgium table [63] against the primary PDFs) changes how the proposal must be framed:
- **No U.S. benchmark exists for offer cost or save rate.** Carriers disclose neither; the randomised telecom evidence is non-U.S. and mixed (Belgium: churn 3.6 % control vs 3.4 % treated; South America: 6 % vs 10 %; Australian prepaid credit text: large reduction in suspension) [63][24][65]. Conservative and base scenarios must allow zero or negative uplift, and the randomised pilot is a core deliverable, not an add-on.
- **The handset-refresh lever is now a hypothesis, not a finding.** AT&T's CEO: less device upgrading "oftentimes" helps churn [56]; Verizon's upgrades fell while churn fell [53]; equipment is sold below cost at scale (Verizon Consumer ≈ $2.2B, T-Mobile ≈ $5.3B in FY2025, computed) [6][57]. In the data the old-handset gap is large, but it may reflect an era of subsidised contracts. The pilot should test it against a cheaper alternative.
- **The month-11/12 cliff is a historical pattern.** Today's lock-in boundary is device payoff at 24–36 months, not a 12-month contract; AT&T attributes part of its 2025 churn rise to customers reaching the end of device financing [54][55]. The deck should present the cliff as "a lifecycle pattern in historical data to re-test", and the scoring features should include tenure generically.
- **Economics inputs are now sourced as ranges:** carrier EBITDA margins ≈ 41–48 % (fully loaded, not incremental) [5][6][54][57]; phone ARPU ≈ $50/month [57]; modern postpaid phone churn 0.86–0.93 % [3][5][7][10]. Contribution margin, offer cost and uplift stay **assumptions** with sensitivity ranges.
- **Usage-decline outreach and win-back:** no direct evidence found; keep as pilot hypotheses.
- **Legal:** keep offers inside the customer's wireless service category (47 CFR 64.2005) and keep credit class/protected-class proxies out of the score if instalment financing is involved; Reg B/FTC interplay needs counsel [66][67][68][69].

**Stage 3 (EDA).** No rework. Two checks that Stage 4 adds to the modelling plan: ablation of the leakage-suspect blocks and of the three lever thresholds (270 days, 80 % of baseline, months 11–12) on a held-out set.

**Data vintage on the deck (your question, now verified).** Provenance is established beyond reasonable doubt: the file's `Customer_ID` range (1,000,001–1,100,000), class counts (49,562 / 50,438), sample size (100,000), churn window (31–60 days), 6-month minimum tenure and many variable descriptions match the published Duke/Teradata calibration sample, whose organisers state customers were sampled in July–December **2001** and that true monthly churn was ≈ 1.8 % ([23][45][52]; verification log in `research/references.md` §F). What is *not* verifiable from the file: the year itself (it rests on the organisers' description) and licence terms. **I am revising my earlier suggestion:** rather than the vaguer "historical balanced sample from a U.S. carrier", the deck should state the vintage plainly with its citation ("data description places the source sample in 2001; 49.6 % churn is an oversampled calibration set"), because omitting it would hide a material limitation from the client, the model scores are not comparable to modern conditions, and the assignment requires citing external provenance anyway. The wording stays a limitation, not an apology.

## 5. Open items before Stage 5/6

1. **Your call:** approve C1 as the problem, or choose another candidate/adjust the scores.
2. The supplement is complete and partly re-checked; remaining `PS`-tagged numbers must be re-opened before any slide uses them. It will be merged into the single reference list at Stage 9.
3. Stage 6 plan if approved: baselines (majority, `eqpdays`, rule score, logistic), gradient boosting (scikit-learn and XGBoost), tuning on development folds only, leakage ablations, calibration with prior-shift correction, one evaluation on the locked test set, with ROC-AUC as the headline metric plus lift@k.
