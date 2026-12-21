# Stage 6 — Modeling results (lifecycle-triggered churn-risk ranking)

**Reproduce:** `analysis/04_modeling.ipynb` (≈ 1 h to compute from scratch; results are cached in `outputs/cache/`, delete it to recompute). Tables `outputs/tables/modeling_*.csv`, figures `M1`–`M6`, model `outputs/models/selected_model.joblib` + `selected_model_config.json`. Environment pinned in `requirements.txt`; seed 42.
**Tags:** **[V]** computed in the notebook · **[S]** sourced in `research/` · **[H]** hypothesis / not verifiable with this data.

## 1. Headline (the line for the slide)

> **Model: gradient boosting (scikit-learn `HistGradientBoostingClassifier`). Metric: ROC-AUC. Score: 0.700 on the locked test set (20,000 customers; 95 % CI 0.693–0.707).**
> Contacting the 10 % of customers with the highest predicted risk reaches **29.5 %** of churners (95 % CI 28.3–30.8 %), 2.9× a random list, versus 18.1 % for a hand-written three-rule score.

The variant *without demographic, geographic and credit-class fields* (the one used in the proposal and in the Stage 7 economics) scores AUC 0.692 and its top 10 % reaches **28.6 %** of churners (top 5 %: 17.8 %; top 20 %: 43.9 %).

Test-set context: 49.6 % of the sample are churners, so ROC-AUC and capture shares are valid on it; precision and counts are re-weighted to a stated real-world churn rate (§5).

## 2. Protocol (fixed before any test result was seen) [V]

| Step | What was done |
|---|---|
| Problem | Binary classification of `churn` (left 31–60 days after the observation date), used to *rank* customers |
| Split | 80 % development / 20 % locked test, stratified, seed 42; test IDs saved in Stage 4 (`outputs/tables/locked_test_ids.csv`) and the split re-derived and asserted identical in the notebook; shuffled split only (IDs encode tenure) |
| Features | 98 raw columns minus 3 exact-sum columns (`attempt_Mean`, `complete_Mean`, `drop_blk_Mean`), plus 13 engineered **row-local** features (usage ratios vs 3-/6-month and lifetime averages, handset-age-to-tenure, month-11/12 flag, overage share, failed-call / unanswered / care rates, price per minute, plan share of bill, data-user flag). Nothing uses the target or statistics across customers, so no fitting step can leak |
| Preprocessing | Inside the pipeline, fitted on training folds only (median imputation + missing indicators, quantile transform and one-hot for the linear model; native NaN/categoricals for boosting) |
| Tuning | Random search (10 configurations per boosting family, 4 for logistic regression), 3-fold CV on the development set only; best configuration re-run with 5-fold CV |
| **Selection rule** | Highest 5-fold CV ROC-AUC; models within 0.002 → the simpler one (logistic < random forest < gradient boosting < XGBoost) |
| Test set | Every candidate and baseline scored once, together, after selection; the test set changed nothing |

Selected configuration: `learning_rate 0.03, max_leaf_nodes 31, min_samples_leaf 50, max_features 0.3, l2 0`, early stopping on an internal 10 % validation split, 98−3+13 = 108 input columns.

## 3. Model comparison [V]

| Model | 5-fold CV AUC (dev) | **Test AUC (95 % CI)** |
|---|---|---|
| **Gradient boosting (scikit-learn) — selected** | 0.7007 ± 0.0051 | **0.6997 (0.693–0.707)** |
| XGBoost | 0.7013 ± 0.0042 | 0.6997 (0.693–0.707) |
| Gradient boosting, raw 98 features (no engineering) | 0.6956 ± 0.0050 | 0.6959 (0.689–0.703) |
| Gradient boosting, no demographics/geography/credit (*post-hoc policy variant*) | 0.6940 ± 0.0039 | 0.6921 (0.685–0.699) |
| Random forest | 0.6857 ± 0.0044 | 0.6863 (0.680–0.694) |
| Logistic regression | 0.6655 ± 0.0025 | 0.6665 (0.660–0.674) |
| Three-rule score (month 11–12 + handset ≥ 270 d + usage < 80 % of baseline) | 0.5999 | 0.6041 (0.597–0.611) |
| Handset age alone | 0.5747 | 0.5712 (0.564–0.579) |
| No-skill prior | 0.5 | 0.5 |

- **Why gradient boosting:** tabular data with mixed types, missing values and threshold-type effects (month-11 step, handset-age step). It beats logistic regression by **+0.033** on the same test customers (paired bootstrap 95 % CI +0.029 to +0.038) and the rule score by **+0.096** (+0.088 to +0.103). XGBoost ties it (development difference 0.0006, identical test AUC), so the pre-registered rule chose the simpler model.
- Development CV and test agree to 0.001, so tuning did not overfit. Feature engineering adds ≈ +0.004–0.005.
- Compared with the tutorial: its XGBoost baseline reported accuracy 0.6368 on a 30 % split (no AUC), so it is not directly comparable.

## 4. Leakage, robustness and fairness checks [V]

| Check (development set, 5-fold) | AUC | Change |
|---|---|---|
| Reference (all engineered features) | 0.7007 | — |
| Drop equipment features | 0.6867 | −0.014 |
| Drop revenue/usage block (informative columns, not only missingness) | 0.6880 | −0.013 |
| Drop demographics / geography / credit | 0.6940 | −0.007 |
| Drop tenure features | 0.6949 | −0.006 |
| Drop change-vs-baseline (leakage-suspect) | 0.6976 | −0.003 |
| Drop 6-month averages (leakage-suspect) | 0.7003 | −0.000 |
| Drop billing-adjusted lifetime totals (leakage-suspect) | 0.7004 | −0.000 |

- No single block carries the model; the leakage-suspect items contribute ≤ 0.003. Customers with a missing block (3.7 %) are easier to rank (AUC 0.760) but the model's AUC on complete rows (0.698) equals its overall AUC. **This cannot prove absence of leakage**: the predictor observation window is undocumented (Stage 8 pilot with a randomised holdout is the real test).
- By cohort (out-of-fold): tenure 6–9 mo 0.693; 10–12 mo 0.701; **13–18 mo 0.661 (weakest)**; 19–24 mo 0.675; 25–36 mo 0.681; 37+ mo 0.719; appended long-tenure ID block 0.703; everyone else 0.701.
- **Fairness:** `area` (importance rank 9) and `ethnic` (rank 11) carry some weight. Excluding all demographic, geographic and credit-class columns costs 0.007 AUC in development and **0.008 on test (0.692)**. Recommendation: deploy the variant without demographic/ethnic/geographic columns unless counsel approves otherwise; the cost is small. Legal position (Reg B, FTC) is for counsel [S: stage5_supplement 66–69].

## 5. What the ranking delivers at realistic churn rates [V; re-weighted]

Capture shares do not depend on the assumed prevalence; precision does. The test sample is re-weighted to a stated real-world monthly churn rate π.

| Contact the top… | Churners reached (95 % CI) | Lift | Three-rule score reaches | Contacted customers who churn: π = 1.8 % / 1.0 % / 0.5 % |
|---|---|---|---|---|
| 5 % | 18.7 % (17.2–19.9) | 3.7× | 10.4 % | 6.7 % / 3.8 % / 1.9 % |
| **10 %** | **29.5 % (28.3–30.8)** | **2.9×** | 18.1 % | 5.3 % / 3.0 % / 1.5 % |
| 20 % | 44.6 % (43.2–46.1) | 2.2× | 32.3 % | 4.0 % / 2.2 % / 1.1 % |

(π = 1.8 % is the source population's monthly churn [S: 23]; ≈ 0.9–1.0 % is what U.S. carriers report today [S: 3, 5, 7, 10].)

**Honest reading:** the list concentrates churners about 3×, but at realistic base rates most contacted customers would have stayed anyway. Value therefore depends on (a) a cheap action, (b) an action that works on at-risk customers (uplift is **unknown**; no U.S. benchmark exists and the randomised telecom evidence is mixed, including outreach that raised churn [S: 24, 63, 65]), and (c) selection by expected benefit, not only by risk [S: 25].

**Calibration [V].** On the sample the scores are well calibrated (Brier 0.2191 vs 0.2500 for a constant prediction; Platt recalibration no change). Real-world probabilities need the prior-shift correction p′ = (p·π/p̂₁)/(p·π/p̂₁ + (1−p)(1−π)/(1−p̂₁)); it is valid only if within-class feature distributions are the same in the real population, which this file cannot test **[H]**.

## 6. What drives the ranking (descriptive, not causal) [V]

- Permutation importance (drop in test AUC): usage trend `usage_ratio3` 0.019 · handset age 0.017 · tenure 0.014 · minutes vs lifetime average 0.011 · handset price 0.008 · credit class 0.007 · recurring charge 0.006 · month-11/12 flag 0.006 · area 0.005. Four of the top eight are engineered features.
- Partial dependence (sample-scale score): step from ≈ 47 % to ≈ 61 % at tenure month 11; step from ≈ 46 % to ≈ 53.5 % at handset age ≈ 300–330 days; higher scores when usage falls below ≈ 70 % of the customer's 6-month baseline; higher scores for recurring charges below ≈ $35. The model reproduces the EDA patterns in its own terms.
- **Link to the three triggers [V].** The top-10 % list (churn 80.2 % in the sample vs 49.6 %) is enriched in each trigger (month 11–12: 32.6 % of the list vs 14.1 % of customers; old handset 58.6 % vs 50.0 %; usage fade 57.0 % vs 20.3 %), and 96.8 % of it carries at least one trigger (70 % of all customers do). Within the list, churn is ≈ 79–83 % with or without a trigger. **Triggers say *why* (which action to offer); the model says *who* to contact first.** Triggers alone are too broad to prioritise.

## 7. Limitations that must appear in the proposal

1. **Prediction ≠ intervention effect.** No treatment data; uplift unknown. The business case is a scenario model and the proposal must include a randomised pilot (Stage 7/8).
2. **Sample prevalence ≈ 50 %**; precision and all counts are re-based (§5); the prior-shift assumption is untestable.
3. **Data vintage.** Provenance is near-certain to be the Duke/Teradata calibration sample whose customers were sampled in 2001 [S: 23, 45, 52]; the model describes that population's lifecycle (voice-centric, contract-era). The month-11/12 step is a *historical* pattern; modern lock-in is device payoff at 24–36 months [S: 54, 55]. The model must be re-trained and re-validated on Company A's current data before use.
4. Modest discrimination (AUC 0.70): useful for prioritisation, not for individual certainty; weakest for tenure 13–18 months.
5. Possible residual leakage via undocumented observation windows (§4).
6. Demographic/ethnic features: recommend excluding (§4); legal review needed.
7. Reproducibility: the submitted notebook must be self-contained (the working notebooks import `analysis/common.py`) and takes ≈ 1 h to run from scratch.

## 8. Stage 6 gate check

| Gate (CLAUDE.md §15) | Status |
|---|---|
| Baseline, appropriate models, valid hold-out | Done: 7 comparators, locked test set evaluated once |
| Leakage assessed and prevented | Assessed by row-local features, ablations and cohort checks; residual risk disclosed |
| Reproducible | Verified: full recompute from scratch in a fresh virtual environment built from `requirements.txt` (28 min, 0 errors) reproduces the selected model, hyper-parameters, CV and test AUC with CI exactly (see below) |
| Model name, metric, score explicit for the slide | **Gradient boosting (scikit-learn); ROC-AUC; 0.700 (95 % CI 0.693–0.707) on 20,000 held-out customers** |

**Reproducibility check (clean environment) [V].** The project was copied (without `.venv` or caches) to a scratch directory, a new virtual environment was built from `requirements.txt` (identical library versions), and `04_modeling` was recomputed from scratch (28 min, 0 errors). Result: the selected model, its hyper-parameters, development CV AUC, test AUC and bootstrap CI, ablations, cohort AUCs, permutation importance, partial dependence, lift tables, calibration deciles and trigger coverage are **identical** to the project run. The only differences are in the **logistic-regression baseline** (test AUC 0.6665 vs 0.6658, i.e. ≤ 0.0008; its tuning picked C = 0.5 vs 0.1, whose cross-validated AUCs differ by < 0.0002): the solver tolerance (`tol = 1e-3`, chosen for speed) makes the last digit machine-dependent. It does not affect any conclusion; the table above uses the project run.
