# Lifecycle-Triggered Churn Retention: Analysis and Business Proposal for a Telecom Operator

*GCI World 2026 September Final Assignment: EDA, churn-risk model, impact scenarios and a gated, randomised-pilot proposal for an anonymous operator, "Company A".*

![Python 3.12](https://img.shields.io/badge/python-3.12-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
![Jupyter notebook](https://img.shields.io/badge/notebook-Jupyter-orange)
![scikit-learn 1.9.1](https://img.shields.io/badge/scikit--learn-1.9.1-f7931e)

---

## TL;DR

Company A (U.S. wireless operator, 100,000 customers, no dates in the data) wants to use its data to reduce customer churn. This project:

1. audits the data and finds where churn concentrates (a lifecycle step at tenure month 11, aged handsets, fading usage);
2. selects **lifecycle-triggered retention targeting** from six candidate problems with a weighted decision matrix;
3. builds a churn-risk **ranking** model (scikit-learn gradient boosting) and evaluates it once on a locked test set;
4. converts the ranking into a transparent scenario model with a break-even analysis, rather than assuming that predicting churn means preventing it;
5. recommends a **ten-month, gated programme built around a randomised pilot**, not a full roll-out.

| Headline | Result |
|---|---|
| Model | `HistGradientBoostingClassifier` (scikit-learn), seed 42 |
| Metric | ROC-AUC **0.700** (95% CI 0.693–0.707) on a locked test set of 20,000 customers |
| Ranking value | Contacting the top 10% by predicted risk reaches **29.5%** of churners (95% CI 28.3–30.8%), 2.9x a random list, versus 18.1% for a three-rule score |
| Deployable variant | Without demographic, area and credit fields: AUC 0.692, top 10% reaches **28.6%** of churners |
| Economics | At today's churn (about 0.9% a month, an external carrier benchmark) the programme pays only if the action costs about **$1 per contact or less** and cuts churn among contacted customers by more than about **3.3%** |
| Recommendation | Re-validate on current data, then run a randomised pilot on the top about 1.25% of customers each month; scale only if the measured effect clears break-even |
| Deck | 15 slides, [`submission/MAbdullahatif.pdf`](submission/MAbdullahatif.pdf); 8-slide summary: [`presentation/GCI_World_2026_Final_Assignment_Carousel.pdf`](presentation/GCI_World_2026_Final_Assignment_Carousel.pdf) |

The honest core of the result: churn is **moderately predictable** (AUC 0.70), but a retention action's real effect is **unmeasured** in the data and unbenchmarked for U.S. wireless. The base case earns about +$77k a year per million subscribers before fixed costs; a zero-effect action loses about $300k. That is why the proposal is a pilot with a stop rule.

---

## Contents

- [Business problem and why it was chosen](#business-problem-and-why-it-was-chosen)
- [Data and governance](#data-and-governance)
- [Data audit highlights](#data-audit-highlights)
- [EDA key findings](#eda-key-findings)
- [Modeling](#modeling)
- [Impact analysis and break-even](#impact-analysis-and-break-even)
- [Recommended programme](#recommended-programme-gated-randomised-pilot)
- [Deliverables](#deliverables)
- [Repository structure](#repository-structure)
- [How to reproduce](#how-to-reproduce)
- [Limitations and caveats](#limitations-and-honest-caveats)
- [Skills demonstrated](#skills-demonstrated)
- [License](#license) · [Acknowledgements](#acknowledgements)

---

## Business problem and why it was chosen

**Objective:** reduce avoidable voluntary churn within a fixed retention budget. **Unit:** one customer. **Target:** the documented `churn` flag (customer left 31–60 days after the observation date), an observed outcome, not a proxy. **Task:** binary classification used to *rank* customers.

Three candidates were screened out before scoring because the data cannot support them: usage forecasting (no timestamps), fraud/anomaly detection (no labels), and upsell/revenue uplift (no price, offer or response data). Six remaining candidates were scored on six weighted criteria (evidence in data, target quality, actionability, market evidence, quantifiability, feasibility); rationales are in [`decision_matrix_rationale.csv`](outputs/tables/decision_matrix_rationale.csv).

| Candidate | Weighted score (max 5) | P(rank 1) under random re-weighting |
|---|---|---|
| **C1 Lifecycle retention targeting (risk score + three levers)** | **3.85** | **91.5%** |
| C2 Handset-refresh programme only | 3.25 | 5.3% |
| C3 Plan right-sizing / bill shock | 2.85 | 1.1% |
| C4 Value-based budget allocation (stand-alone) | 2.65 | 0.5% |
| C5 Behavioural segmentation | 2.50 | 1.7% |
| C6 Network quality / care | 2.15 | 0.0% |

The scores are analyst judgement; the sensitivity test (10,000 random weight/score perturbations, C1 ranks first in 91.5%) shows the *ranking* is stable, not that each score is correct. C1 and C2 were scored down after the market-evidence review because evidence that a retention lever *works* is thinner than evidence that churn *matters*. Details: [`problem_selection.md`](problem_selection.md).

![Decision matrix](outputs/figures/S1_decision_matrix.png)

---

## Data and governance

> **The dataset is proprietary GCI World 2026 course data. It is not included in this repository, and no customer-level rows appear in any figure or table.**

- **Where to get it:** from the GCI World 2026 course materials (Omnicampus), under the course's terms.
- **Where to put it:** `telecom/Client.csv` and `telecom/Record.csv` (see [`telecom/README.md`](telecom/README.md)). The folder is git-ignored.
- **Schema, high level:** `Client.csv` (100,000 rows x 50 columns) holds customer attributes (handset, plan/credit class, household and demographic fields, geography). `Record.csv` (100,000 rows x 51 columns) holds usage, billing and call-quality averages, lifetime and trend fields, and the `churn` target. Both carry `Customer_ID` and join one-to-one into 100,000 rows x 100 columns. One row per customer; there are **no dates**.
- **Not tracked:** the official course documents and tutorial, the raw data, the pickle caches, and `outputs/tables/locked_test_ids.csv` (customer IDs of the test split; regenerated deterministically by notebook 03 with seed 42).
- **Provenance note (author's inference):** the file's class counts, sample size and churn definition match a published, oversampled calibration sample whose organisers place the customers in 2001 (source and verification log: [`research/references.md`](research/references.md) §F). This is not confirmed by the course and is treated as a material limitation: the model must be retrained on current data before any use.

---

## Data audit highlights

From [`analysis/01_data_audit.ipynb`](analysis/01_data_audit.ipynb) and [`data_quality_register.csv`](outputs/tables/data_quality_register.csv):

- Clean 1:1 join on `Customer_ID` (no duplicates or orphans); 100/100 columns documented, three with the literal description "NaN".
- **Class balance is a sample rate:** 49.6% of customers are churners. All between-group comparisons are valid; absolute rates and precision must be re-based to a real-world churn rate.
- 43 of 100 columns have missing values. Four column blocks are missing together for the same customers, and churn is 68.6% when the revenue/usage block is missing (357 rows). This is a **leakage suspect** and was tested by ablation (below).
- `Customer_ID` follows acquisition order (rank correlation with tenure -0.83) and the last 2,361 IDs are an appended block of long-tenure customers: the ID was never used as a feature or split key.
- Three columns are exact sums of others; 50 of 77 numeric columns fall into 15 near-duplicate clusters; `change_mou`/`change_rev` are documented as percentages but behave like absolute differences.
- No timestamps, no cost/offer/contact data: no temporal validation and no direct estimate of an intervention's effect are possible.

![Churn by tenure](outputs/figures/F1_churn_by_tenure.png)

---

## EDA key findings

All rates are between-group comparisons inside the 49.6%-churn sample and are observational. Full table with limits and alternative explanations: [`eda_findings.md`](eda_findings.md).

| # | Finding | Result |
|---|---|---|
| F1 | A lifecycle cliff | Churn 29% at tenure month 9, **65% at month 11**, about 50% from month 15 |
| F2 | Handset age | 54.8% churn at 270+ days vs 39.8% below; the gap grows with tenure (+19 points at 25+ months) |
| F3 | Usage fade stacks with handset age | Usage down 20%+ and handset 270+ days: **62.9%** vs **38.1%** for stable usage and a newer handset |
| F5 | Churn does not rise with revenue | Churners hold 49.1% of revenue vs 49.6% of customers; top 20% of customers = 42% of revenue, so rank by risk x value |
| F6 | Service quality is a weak lever | Adjusted odds ratios: care calls 0.97 (interval spans 1), failed calls 1.18 |
| F7 | Signal is diffuse | Best single-feature AUC is 0.574 (handset age): a model is needed to *rank* |
| F9 | Effects replicate | All seven headline contrasts keep sign and size in both random halves |

![Usage trend and risk stacking](outputs/figures/F3_usage_trend_and_stacking.png)

![Single-feature signal](outputs/figures/F7_feature_signal.png)

---

## Modeling

**Protocol (fixed before any test result was seen):** stratified 80% development / 20% locked test split (seed 42, shuffled because IDs encode tenure); 98 raw columns minus 3 exact-sum columns plus 13 engineered **row-local** features (usage ratios vs own baseline, handset-age-to-tenure, month 11–12 flag, overage share, failed-call and care rates, and so on); preprocessing inside the pipeline, fitted on training folds only; random-search tuning with 3-fold CV on development data; 5-fold CV for selection; every candidate scored once on the test set after selection.

**Selection rule:** highest 5-fold CV ROC-AUC; models within 0.002 resolve to the simpler one. Gradient boosting and XGBoost tie, so scikit-learn gradient boosting was chosen.

### Candidates compared ([`modeling_test_results.csv`](outputs/tables/modeling_test_results.csv))

| Model | 5-fold CV AUC (dev) | Test AUC (95% CI) |
|---|---|---|
| **Gradient boosting (scikit-learn), selected** | 0.7007 | **0.6997 (0.693–0.707)** |
| XGBoost | 0.7013 | 0.6997 (0.693–0.707) |
| Gradient boosting, raw 98 features | 0.6956 | 0.6959 (0.689–0.703) |
| Gradient boosting, no demographics/geography/credit | 0.6940 | 0.6921 (0.685–0.699) |
| Random forest | 0.6857 | 0.6863 (0.680–0.694) |
| Logistic regression | 0.6655 | 0.6665 (0.660–0.674) |
| Three-rule score (month 11–12, handset 270+ days, usage below 80% of baseline) | 0.5999 | 0.6041 (0.597–0.611) |
| Handset age alone | 0.5747 | 0.5712 (0.564–0.579) |

Development CV and test AUC agree to 0.001, so tuning did not overfit. Gradient boosting beats logistic regression by +0.033 AUC and the rule score by +0.096 (paired bootstrap).

![Model comparison on the test set](outputs/figures/M1_model_comparison_test.png)

![Gains curve](outputs/figures/M2_gains_curve.png)

### Leakage ablations and robustness ([`modeling_leakage_ablations.csv`](outputs/tables/modeling_leakage_ablations.csv))

Dropping each suspect block from the development 5-fold CV (reference 0.7007): equipment features -0.014; revenue/usage block -0.013; demographics/geography/credit -0.007; tenure features -0.006; change-vs-baseline -0.003; 6-month averages and billing-adjusted lifetime totals about 0. No single block carries the model, and the leakage-suspect items contribute at most 0.003 AUC. This **cannot prove** the absence of leakage, because the predictor observation window is undocumented; the randomised pilot is the real test. The weakest cohort is tenure 13–18 months (AUC 0.661).

### Calibration and prior shift

On the sample, scores are well calibrated (Brier 0.219 vs 0.250 for a constant prediction). Real-world probabilities need a prior-shift correction from 49.6% to a stated real churn rate (assumption: within-class feature distributions are unchanged, which this file cannot test). At about 1% monthly churn, about 3% of contacted customers in the top-10% list would actually leave.

![Calibration and prior shift](outputs/figures/M3_calibration_and_prior_shift.png)

### What drives the ranking (descriptive, not causal)

Permutation importance (drop in test AUC): usage trend vs 3-month baseline 0.019, handset age 0.017, tenure 0.014, minutes vs lifetime average 0.011, handset price 0.008. Four of the top eight are engineered features. Partial dependence reproduces the EDA steps (month 11, handset age near 300 days). Triggers say *why* (which action to offer); the model says *who* to contact first. Tables: [`modeling_permutation_importance.csv`](outputs/tables/modeling_permutation_importance.csv).

![Ablations and cohorts](outputs/figures/M6_ablations_and_cohorts.png)

**Fairness:** `area` and `ethnic` carry some weight; excluding all demographic, geographic and credit-class columns costs 0.008 test AUC (0.692). The proposal deploys that variant.

---

## Impact analysis and break-even

Because no treatment data exists, impact is a **scenario model**, not a forecast ([`impact_analysis.md`](impact_analysis.md)). Per 1,000,000 subscribers per year; real monthly churn 0.9% (external carrier benchmark); contact depth 1.25% of the base per month; ranking by risk x value with the no-demographics model; every input tagged observed / sourced / assumed / model-derived.

| Scenario | Relative churn reduction among contacted customers (assumed) | Cost per contact (assumed) | Net programme value per year |
|---|---|---|---|
| Conservative (zero effect) | 0% | $2.00 | -$300k |
| Base | 5% | $1.00 | +$77k |
| Optimistic | 15% | $0.50 | +$1,069k |
| Stress (backfire) | -10% (churn rises) | $1.00 | -$605k |

- **Break-even effect:** 3.3% at $1 per contact (base inputs). Even saving every would-be churner on the list is worth only about $30 per contact, so broad bill credits or device subsidies cannot pay back.
- **Uncertainty:** Monte-Carlo over all assumption ranges (20,000 draws): P(net > 0) = 48%, median -$12k, 5th–95th percentile -$486k to +$727k. The unmeasured effect is the dominant driver.
- **Scale:** after illustrative fixed costs, the base case does not pay at 1M subscribers (break-even about 3.0M subscribers); at 100,000 subscribers the base case yields only about $8k a year before fixed costs. The fixed costs are placeholders to be replaced by a delivery quote.

![Scenarios and uncertainty](outputs/figures/I1_scenarios_and_uncertainty.png)

![Break-even map](outputs/figures/I2_break_even_map.png)

---

## Recommended programme: gated, randomised pilot

The recommendation is a **ten-month (about 44 weeks) gated programme**, detailed in [`proposal.md`](proposal.md):

| Phase | Weeks | Gate |
|---|---|---|
| 0 Discovery: client's real churn, ARPU, margin, size; legal path | 0–4 | G0: break-even effect at most 10% with real inputs; base large enough for the pilot |
| 1 Proof of concept on current data (same protocol, locked test set) | 4–12 | G1: AUC at least 0.65 and top-10% capture at least 2x random |
| 2 Pilot design, approvals, then randomised pilot (three monthly cohorts, 90-day follow-up) | 12–42 | G2: power confirmed, cost at most $1 per contact, legal sign-off |
| G3 Decision | 44 | GO if the lower 95% bound of the measured effect clears break-even; STOP if effect is not positive or backfires |
| 3 Scale-up (only if GO), with a permanent holdout | 44–60 | |

Monthly cycle: refresh data, score everyone, rank by risk x value, take the top about 1.25%, remove ineligible customers (consent, frequency caps), **randomise** treated vs held-out, apply the trigger-specific low-cost action (renewal reminder, usage check-in, trade-in information only), measure churn at 90 days, decide. Pilot exposure is about $19–38k per million subscribers. Gate thresholds and costs are illustrative assumptions.

![Operating workflow](outputs/figures/P1_operating_workflow.png)

---

## Deliverables

| Deliverable | File |
|---|---|
| Presentation, 15 slides | [`submission/MAbdullahatif.pdf`](submission/MAbdullahatif.pdf) |
| Short 8-slide summary (carousel) | [`presentation/GCI_World_2026_Final_Assignment_Carousel.pdf`](presentation/GCI_World_2026_Final_Assignment_Carousel.pdf) |
| Self-contained, executed analysis notebook (158 cells) | [`submission/MAbdullahatif.ipynb`](submission/MAbdullahatif.ipynb) |
| Reference list for the submission form | [`submission/references_omnicampus.txt`](submission/references_omnicampus.txt) |
| Slide source, text and deck builder | [`presentation/`](presentation/) |
| Staged working notebooks 01–06 and shared helpers | [`analysis/`](analysis/) |
| Stage write-ups (reading order) | [`docs/README.md`](docs/README.md) |
| External evidence base | [`research/`](research/) |
| Selected model and configuration | [`outputs/models/`](outputs/models/) |

---

## Repository structure

```text
.
├── README.md
├── LICENSE
├── requirements.txt               # pinned environment (Python 3.12)
├── analysis/
│   ├── common.py                  # paths, loading (validated 1:1 join), stats, plot style
│   ├── 01_data_audit.ipynb
│   ├── 02_eda_and_business_problem.ipynb
│   ├── 03_problem_selection.ipynb # also writes the locked test split (seed 42)
│   ├── 04_modeling.ipynb          # slowest step; caches to outputs/cache/
│   ├── 05_impact_scenarios.ipynb
│   └── 06_proposal_figures.ipynb
├── submission/                    # what was submitted
│   ├── MAbdullahatif.pdf
│   ├── MAbdullahatif.ipynb        # single self-contained notebook
│   └── references_omnicampus.txt
├── presentation/                  # slides.html, build_deck.py, slide_content.md, PDF; carousel PDF + build_carousel.py
├── outputs/
│   ├── figures/                   # EDA, model, impact and proposal figures (+ slides/)
│   ├── tables/                    # aggregate result tables only
│   └── models/                    # selected_model.joblib, selected_model_config.json
├── docs/README.md                 # index of the stage documents
├── research/                      # references.md, stage5_supplement.md
├── telecom/README.md              # data placement note (CSV files git-ignored)
└── project_understanding.md · eda_findings.md · problem_selection.md ·
    modeling_results.md · impact_analysis.md · proposal.md · final_qa.md
```

Git-ignored locally: `.venv/`, `telecom/*.csv`, `outputs/cache/`, `outputs/tables/locked_test_ids.csv`, and the official course files.

---

## How to reproduce

**1. Environment** (Python 3.12):

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

`requirements.txt` pins the 12 direct dependencies. Their declared licenses (read from installed package metadata) are BSD-3-Clause, matplotlib's BSD-compatible license, and Apache-2.0 for `xgboost-cpu`, which provides the same `import xgboost`; none is GPL, AGPL, LGPL or SSPL. Transitive dependencies were not audited here.

**2. Data:** put `Client.csv` and `Record.csv` in `telecom/` (see [Data and governance](#data-and-governance)).

**3. Run the notebooks in order** from their own folder, for example `cd analysis && jupyter lab`:

| Order | Notebook | Purpose | Approx. time |
|---|---|---|---|
| 1 | `01_data_audit.ipynb` | keys, join, quality, missingness | short |
| 2 | `02_eda_and_business_problem.ipynb` | EDA findings F1–F10 | short |
| 3 | `03_problem_selection.ipynb` | decision matrix, feasibility probe, **writes the locked split** | short |
| 4 | `04_modeling.ipynb` | tuning, CV, ablations, test evaluation, saves the model | longest |
| 5 | `05_impact_scenarios.ipynb` | scenarios, break-even, Monte-Carlo, pilot sizing (about 1 min) | short |
| 6 | `06_proposal_figures.ipynb` | workflow and roadmap figures | short |

Notebooks 04 and 05 read `outputs/tables/locked_test_ids.csv`, which notebook 03 creates, so run 03 first.

**Alternative:** run only `submission/MAbdullahatif.ipynb`. It locates the folder containing `telecom/` (its own folder or a parent), so it works from `submission/` inside this repo. The project's own check recorded a from-scratch run in a fresh environment built from `requirements.txt`: 0 errors, about 31 minutes ([`final_qa.md`](final_qa.md)). Expect **about 30–60 minutes** in total on a multi-core machine.

**Cache behaviour:** heavy modeling results are cached as pickles in `outputs/cache/` (git-ignored, about 30 MB). If the folder is absent, everything is recomputed; delete it to force a recompute. Seed 42 throughout. Running notebooks rewrites files under `outputs/`; a recomputed logistic-regression baseline can differ in the last digit across machines (solver tolerance), with no effect on conclusions ([`modeling_results.md`](modeling_results.md) §8).

**Model artifact:** `outputs/models/selected_model.joblib` is a fitted scikit-learn pipeline (about 1.9 MB, no customer data). It is a pickle: load it only from a trusted source and with scikit-learn 1.9.1. `selected_model_config.json` lists the features and hyperparameters.

**Rebuilding the deck:** `python presentation/build_deck.py` (requires Google Chrome for headless PDF printing; paths inside `slides.html` are relative). The 8-slide carousel is rebuilt with `python3 presentation/build_carousel.py` (also needs Chrome; it reuses the images in `outputs/figures/slides/`).

---

## Limitations and honest caveats

- **Prediction is not intervention effect.** The data has no treatment, offer or contact information, so the effect of any retention action is an assumption (0%, 5%, 15%, -10% scenarios). No U.S. benchmark exists; the randomised telecom evidence found is non-U.S. and mixed, including outreach that raised churn.
- **No dates.** The observation date and aggregation windows are undocumented, so no temporal validation, seasonality or "how early" claim is possible, and residual leakage cannot be excluded.
- **Data vintage and sampling.** The file is an oversampled, apparently 2001-era, voice-centric sample. The month-11 cliff is a historical pattern; modern lock-in is device payoff. Retrain and revalidate on current data before any decision.
- **Prior-shift assumption** (49.6% to a realistic churn rate) is untestable with this file.
- **Modest discrimination.** AUC 0.70 supports prioritisation, not individual prediction; weakest for 13–18 months of tenure.
- **Economics use external inputs** (0.9% monthly churn, about $50 ARPU, 35–48% margin range; sources in [`research/`](research/)). Margins are EBITDA margins, not incremental; fixed costs and gate thresholds are illustrative. Company A's actual churn, ARPU, margin and subscriber count are not in the data.
- **Pilot power.** A pilot on a base of about 100,000 subscribers could only detect effects of about 26% (three monthly cohorts), far above break-even.
- **Fairness and law.** Value-weighted targeting favours high-spend customers; demographic fields are excluded. Consent, calling and credit-related rules need counsel. Nothing here is legal advice.
- **Judgement-based scores** in the decision matrix are analyst judgement.
- Generative-AI assistance was used for analysis, code and drafting and is disclosed in the submission's reference list; results were checked against the data.

---

## Skills demonstrated

Data auditing and leakage analysis · exploratory analysis with effect sizes, confidence intervals and replication · decision-matrix problem selection with sensitivity analysis · leakage-aware ML pipelines (scikit-learn, XGBoost) with locked test sets and bootstrap CIs · calibration and prior-shift correction · permutation importance and partial dependence · scenario modeling, break-even and Monte-Carlo analysis · experiment (A/B pilot) design and power analysis · reproducible Python (pinned environment, seeded, cached) · executive storytelling and an evidence-cited deck · data governance and responsible-AI awareness.

---

## License

Code, notebooks, figures, tables and written analysis authored here are released under the [MIT License](LICENSE) (copyright 2026 Muhammad Abdullah Atif).

**The MIT License does not cover** the GCI World 2026 dataset, the official assignment documents, the course tutorial, or third-party sources cited in `research/` and the deck. Those remain subject to their owners' terms and are not distributed in this repository.

## Acknowledgements

- GCI World 2026 course team for the assignment, tutorial and the anonymised "Company A" dataset (course-provided).
- Public filings, regulator reports and peer-reviewed studies cited in [`research/references.md`](research/references.md) and on the deck's reference slide.
