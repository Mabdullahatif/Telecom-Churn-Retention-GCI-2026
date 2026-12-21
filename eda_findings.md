# Stage 3 — EDA findings (Company A telecom dataset)

**Reproduce:** `analysis/01_data_audit.ipynb` (data quality) and `analysis/02_eda_and_business_problem.ipynb` (business EDA). Both run top-to-bottom in `.venv` (versions pinned in `requirements.txt`) and write figures to `outputs/figures/` and tables to `outputs/tables/`. Every number below is computed in those notebooks.
**Scope:** no business problem has been selected and no predictive model has been built. Tags: **[V]** verified in the data · **[H]** hypothesis the data cannot confirm.

> **Read this first.** The 100,000-customer file is ≈ 50 % churners (49.6 %). That is a *sample* rate, not a market rate. All churn rates below are comparisons *between groups inside the sample*; percentage-point gaps are the meaningful quantity. Associations are observational: they show where churn concentrates, not what would change it.

## 1. Findings

| # | Business question | Method | Result **[V]** | Evidence | Business implication | Limits / alternative explanations |
|---|---|---|---|---|---|---|
| F1 | When are customers most at risk? | Churn by exact month of tenure, Wilson 95 % CI | Months 6–9: ≈ 32 % (n = 14,068); month 9: 29 %; **month 11: 65 %**, month 12: 62 %; ≈ 50 % from month 15. 14.1 % of customers are in months 11–12. | `F1_churn_by_tenure` | Risk timing is predictable from tenure alone; supports pre-anniversary outreach (≈ months 9–10) | **[H]** 12-month commitment cycle; no contract/promo fields to confirm. Sample is not a random draw of customers. |
| F2 | Is handset age a retention lever beyond tenure? | Churn by handset age (45-day bins); same contrast within tenure bands | < 270 days: 39.8 %; ≥ 270 days: 54.8 % (65 % of customers). Peak ≈ 63 % at 315–360 days. Gap by tenure band: 6–9 mo −3 pts; 10–12 +3; 13–18 +6; 19–24 **+13**; 25–36 **+19**; 37+ **+19** | `F2_equipment_age`, `equipment_age_within_tenure.csv` | Proactive device-upgrade offers for established customers (19+ months) | Selection: recently-upgraded customers may already have re-committed. Needs a controlled pilot. **Modern evidence is mixed (Stage 5 supplement):** AT&T's CEO says less upgrading oftentimes helps churn [56]; Verizon's upgrades fell while churn fell [53]. Treat as a hypothesis to pilot, not an established lever. Handset price correlated (r ≈ −0.48 with age). |
| F3 | Is falling usage an early warning? | Current minutes ÷ own 6-month average; × handset age | Usage < 80 % of own baseline: 58.6 % churn vs ≈ 47 % otherwise. Usage down ≥ 20 % **and** handset ≥ 270 d: **62.9 %** (14,531 customers, 14.5 % of base) vs **38.1 %** for stable usage + newer handset (**25-pt spread**). | `F3_usage_trend_and_stacking`, `risk_stacking_usage_equipment.csv` | A usage-decline flag can trigger outreach before the customer leaves; two observable signals stack | Decline may be a symptom of a customer already leaving (still a valid warning). Observation window unknown, so "how early" is unmeasurable. 3.9 % have no baseline. |
| F4 | Does plan mismatch / bill shock precede churn? | Churn by recurring charge × overage | < $35 plan **and** > $20 overage: **60.2 %** (n = 4,566; mean revenue ≈ $79/month) vs ≈ 45–46 % for $35+ plans with little overage. 57 % of customers pay some overage; overage ≈ 23 % of reported revenue. | `F4_plan_fit_overage` | Plan right-sizing before bill shock | After adjustment the two factors act mostly additively (interaction OR 1.09). Right-sizing gives up overage revenue. Currency/units undocumented. |
| F5 | Who is worth saving? | Churn by revenue quintile; revenue concentration | Churn ≈ 48–49 % in Q2–Q5 (Q1 53 %). Churners hold 49.1 % of revenue vs 49.6 % of customers. Top 10 % of customers = 26.9 % of revenue, top 20 % = 42.2 %. | `F5_value_concentration` | Churn is **not** concentrated in high spenders; prioritise by risk × value | `rev_Mean` is "mean monthly revenue" (documented); no margin data. |
| F6 | Is service quality the driver? | Churn by care-call volume; failed-call rate (drops+blocks ÷ attempts) | Care calls: none 51.8 % → > 8/month 43.3 % (unadjusted) but adjusted OR 0.97 (CI spans 1) → confounding, not protection. Failed-call top quintile 52.5 % vs 46.9–47.7 %; adjusted OR 1.18. | `F6_service_signals`, `F9_adjusted_odds_ratios` | Network-quality or care-triggered retention are weak levers on this evidence | Counts are confounded with usage volume. No network/location data. |
| F7 | Is churn predictable from single features? | Single-feature ROC-AUC (77 numeric), Cramér's V (21 categorical), redundancy clustering | Best AUC **0.574** (`eqpdays`); `hnd_price` 0.558 (inverse); `totmrc_Mean` 0.542 (inverse). 25 of 77 numeric columns |AUC−0.5| < 0.01. Cramér's V ≤ 0.091 (`hnd_webcap`, `crclscod`, `asl_flag`). **50 of 77 numeric columns sit in 15 near-duplicate clusters.** | `F7_feature_signal`, `single_feature_auc.csv`, `redundant_column_clusters.csv` | Signal is real but diffuse; a model should be used to **rank** customers; the case must rest on lift and decision economics | Consistent with the tutorial baseline (accuracy 0.637). |
| F8 | Do the effects survive mutual adjustment? | Logistic regression (HC1), 95,637 customers with complete trend data — an EDA check, **not** the final model | OR: tenure 11–12 mo **1.93**, 6–9 mo 0.61 (ref. 19–36 mo); handset ≥ 270 d **1.43**; usage down ≥ 20 % **1.60**; overage > $20 1.38; plan < $35 1.24; `asl_flag`=Y 0.74; failed-call top quintile 1.18. McFadden pseudo-R² 0.041. | `F9_adjusted_odds_ratios`, `adjusted_logistic_odds_ratios.csv` | Headline drivers are independent contributors | In-sample on the data used to find the patterns; thresholds were read off the curves. Confirm out-of-sample in Stage 6. |
| F9 | Are the effects stable? | Split-half replication (seed 42) | All seven headline contrasts keep sign and size in both halves (halves differ by ≤ 1.2 pts) | `split_half_replication.csv` | Not noise | Does not protect against threshold tuning. |
| F10 | Geography, credit class, handset capability? | Churn by `area`, `asl_flag`, `hnd_webcap`… | Area range 45.9 % (Midwest) – 56.9 % (Northwest/Rocky Mountain); `asl_flag`=Y 40.9 % vs 51.0 %; `hnd_webcap` missing 59.2 %, WC 56.3 %, WCMB 47.1 % | `F8_churn_by_area`, `churn_by_selected_categoricals.csv` | Second-order tailoring only. Demographic columns (kids, marital, ethnicity, income) show negligible signal and raise fairness/privacy concerns. | Descriptive only. |

## 2. Opportunity register (overlapping segments; `outputs/tables/opportunity_register.csv`, figure `F10_opportunity_register`)

| Segment | Customers | Churn rate (95 % CI) | Lift vs sample | Excess churners* | Mean monthly revenue | Candidate lever |
|---|---:|---|---:|---:|---:|---|
| Tenure months 11–12 | 14,062 | 63.7 % (62.9–64.5) | 1.29× | 2,317 | $58.0 | Pre-expiry renewal / loyalty outreach |
| Usage down ≥ 20 % **and** handset ≥ 270 d | 14,531 | 62.9 % (62.1–63.7) | 1.27× | 2,269 | $40.8 | Priority tier: combined offer |
| Plan < $35 **and** overage > $20 | 4,566 | 60.2 % (58.8–61.6) | 1.22× | 509 | $78.8 | Plan right-sizing |
| Usage down ≥ 20 % | 20,225 | 58.6 % (58.0–59.3) | 1.18× | 2,298 | $44.0 | Usage-decline early warning |
| Handset ≥ 270 d and tenure ≥ 13 mo | 49,515 | 54.3 % (53.9–54.8) | 1.10× | **4,671** | $51.5 | Device upgrade / refresh |
| Area = Northwest/Rocky Mountain | 4,328 | 56.9 % (55.4–58.4) | 1.15× | 332 | $56.4 | Regional offer (second-order) |
| Revenue/usage block missing | 357 | 68.6 % (63.6–73.2) | 1.39× | 68 | n/a | **Not a lever**: data-quality group, leakage-suspect |

\*Excess churners = n × (segment churn − churn of the rest of the base), in sample terms. Segments overlap and sum to more than the base.

## 3. Data-quality issues that constrain later stages (details: `01_data_audit.ipynb`, `outputs/tables/data_quality_register.csv`)

- **[V]** No timestamps, no cost/offer/contact data, no household ID → no temporal validation, no uplift estimate, no household grouping.
- **[V]** Four column blocks are missing for identical customers; churn is 68.6 % when the revenue/usage block is missing (357 rows) and 76.1 % when `change_*` is missing (891 rows). **[H]** produced by the churn process → leakage. Must be tested by ablation.
- **[V]** `Customer_ID` follows acquisition order (rank corr. with tenure −0.83); the last 2,361 IDs (> 1,097,639) are an appended block of customers with ≥ 25 months tenure. Never use ID as a feature or split key.
- **[V]** `change_mou`/`change_rev` are documented as % change but behave like absolute differences.
- **[V]** `attempt_Mean`, `complete_Mean`, `drop_blk_Mean` are exact sums of other columns.
- **[V]** Usage is voice-dominated (13–15 % of customers have any data calls; 0.9 % any SMS received).
- **[V]** Geography is U.S. (19 U.S. metro areas in `area`).
- **Provenance (sourced, 2026-10-10):** class counts, churn definition and sample size match the published Duke/Teradata churn-tournament oversampled calibration sample (100,000 customers; 49,562 churners / 50,438 non-churners; true monthly churn ≈ 1.8 %; customers sampled in 2001) — `research/references.md` [23][45] and §F. Highly likely, not certain. Consequences: balanced sample (re-base all impact figures; apply a prior/bias correction when evaluating), 2001 voice-centric data (state data vintage on the slides), published benchmarks used a real-rate holdout and are not comparable to scores on a balanced test set.

## 4. Stage 3 gate check

| Gate (CLAUDE.md §15) | Status |
|---|---|
| Useful descriptive statistics, visualisations, segment comparisons, hypotheses | Done: 14 figures, 21 tables |
| Multiple evidence-backed business opportunities | Done: four actionable levers with distinct evidence (tenure window, handset age, usage decline, plan fit) plus value-weighting |
| Hypotheses recorded separately from facts | Done (tags above; notebook §11) |

## 5. Carried forward to Stage 4 (not decided)

Candidate problems for the decision matrix, after your review: **(A)** retention targeting via a ranked churn-risk score with the levers above; **(B)** plan right-sizing against overage bill shock; **(C)** value-based allocation of a fixed retention budget (risk × value). Open modelling questions: leakage ablations for the missing-value blocks; how to handle the 49.6 % sample prevalence when sizing impact; whether thresholds (270 days, 80 % of baseline) hold out-of-sample.
