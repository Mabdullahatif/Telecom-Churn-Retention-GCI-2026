# Stage 9–10 — Deliverables and final quality assurance

**Date:** 2026-10-11 · **Deadline:** 2026-11-28 11:30 UTC (README; PDF slide 15 agrees) · **Omnicampus account name:** MAbdullahatif

## 1. Submission package (`submission/`)

| File | What | Check (run on 2026-10-11) |
|---|---|---|
| `MAbdullahatif.pdf` | The presentation, 15 slides | **15 pages** (limit 15); **1.24 MB** (limit 10 MB); text-extractable; every on-slide citation tag resolves to the reference list and every listed source is cited |
| `MAbdullahatif.ipynb` | One self-contained, executed notebook (158 cells) | Ran **from scratch** in a fresh virtual environment built from `requirements.txt`, with only `telecom/` beside it: **0 errors, ≈ 31 minutes**; no machine paths or secrets in the saved outputs; its tables equal the project's tables (43 of 43 compared; two expected differences: the optional Word-document column, and the ordering of tied logistic-regression settings in the tuning log) |
| `references_omnicampus.txt` | The 21 references, **one per row**, for the Omnicampus "Reference URL" field | Generated from the same source as the slide list, so the two match by construction |

Not for submission but produced alongside: `presentation/slide_content.md` (text of the slides), `presentation/build_deck.py` (rebuilds the deck and reference list), `project_understanding.md`, `eda_findings.md`, `problem_selection.md`, `modeling_results.md`, `impact_analysis.md`, `proposal.md`, `research/references.md` + `research/stage5_supplement.md`, `analysis/*.ipynb` (working notebooks), `outputs/` (figures, tables, model).

## 2. Open items that need you before submitting (blocking)

1. **The generative-AI conversation URL (reference [21]).** The README requires the chat-history URL in the list of references. The slide and `references_omnicampus.txt` currently contain the placeholder `https://claude.ai/PLACEHOLDER-REPLACE-WITH-REAL-SHARE-LINK`. Replace `AI_URL` in `presentation/build_deck.py`, rerun `python presentation/build_deck.py`, and copy the new PDF and reference file into `submission/`. I did not invent a URL. (If you also used another AI tool, add it as a separate row.)
2. **Check the live Omnicampus page** for the current deadline and rules before uploading (README and tutorial PDF agree on 2026-11-28 11:30 UTC; some course documents label the cohort differently).
3. **Read the deck once yourself.** The assignment grades your own understanding; every claim is traceable (below), but you should be able to explain each slide.
4. **Optional:** if you have Company A's real churn rate, ARPU, margin or subscriber count, tell me and I will re-run Stage 7 and the affected slides.

## 3. Checklist (CLAUDE.md §16)

### Data and analysis
- [x] Every official document and tutorial reviewed (Stage 1; `project_understanding.md`). The README text export had silently dropped the submission section; it was recovered from the XML.
- [x] Dimensions and schemas verified (100,000 × 100; 1:1 join; 100/100 columns documented, 3 with the description "NaN").
- [x] Data-quality issues and ambiguous variables documented (missing blocks, ID ordering, `change_*` semantics, redundancy, vintage): notebook section 1; `outputs/tables/data_quality_register.csv`.
- [x] EDA based on actual data; effect sizes, intervals, adjustment and split-half replication (section 2).
- [x] Visualisations labelled and interpretable; slide figures use large fonts, direct labels and no dual axes.
- [x] Selected problem supported by the findings: decision matrix with sensitivity (91.5 % rank-1 in 10,000 re-weightings).

### Machine learning
- [x] Suitable models and meaningful baselines (three rules, handset age alone, logistic regression, random forest, XGBoost, gradient boosting; the course tutorial's baseline is cited).
- [x] Leakage assessed and prevented: row-local features only; ablations of every suspect block (≤ 0.003 AUC); cohort checks; ID never used.
- [x] Train / test separation: locked 20 % test set (20,000), stratified, seed 42; tuning on development data only; one evaluation.
- [x] **Model name, metric and score are on the slides in text:** *gradient boosting (scikit-learn), ROC-AUC 0.700 (95 % CI 0.693–0.707) on 20,000 held-out customers* (slide 8); proposal model without demographic fields 0.692.
- [x] Selection rule fixed before testing and explained (slides 7–8).
- [x] Business interpretation: top 10 % reaches ≈ 29 % of churners (28.6 % for the proposal model); re-based to real churn only ≈ 3 % of contacted customers would leave (slide 9).

### Business case
- [x] External market analysis with verified citations (70 sources screened in `research/`; all 18 external sources cited on slides were re-opened at primary text, the other two cited entries are course materials, and the 21st is the AI-use entry — `research/references.md` §I).
- [x] Proposed solution addresses the defined problem (workflow, actions, owners, KPIs, roadmap, risks: `proposal.md`, slides 10–14).
- [x] Financial impact quantified transparently: per 1M subscribers per year, conservative (zero effect) −$300k, base +$77k, optimistic +$1,069k, stress −$605k; break-even effect 3.3 % at $1 per contact; Monte-Carlo P(net > 0) = 48 %; every input tagged observed / sourced / assumed.
- [x] Assumptions and uncertainties disclosed on the slides (slides 3, 11, 12, 14).
- [x] Implementation cost, feasibility and risk considered (illustrative fixed costs, pilot exposure $19–38k per million subscribers, pilot-size requirements, 11-item risk register).

### Submission
- [x] ≤ 15 slides (15). [x] PDF ≤ 10 MB (1.24 MB). [x] Citations on the relevant slides. [x] Reference list matches the citations (automated check).
- [x] Notebook reproducible (clean-environment, from-scratch run). [x] File names follow the Omnicampus account-name rule.
- [ ] **AI-use reference supplied in the required field** — placeholder, see §2.1.

## 4. Claims-to-evidence trace for the numbers on the slides

| Slide | Number | Where it is computed / sourced |
|---|---|---|
| 2 | 0.86 / 0.92 / 0.93 % monthly churn; $50.37 ARPU; 41 / 42 / 48 % margins; 371M connections | Filings and FCC report, re-checked in primary text (refs 1–7) |
| 3 | 100,000 × 100; 43 of 100 fields with gaps; 357 customers at 69 % churn; 49,562 / 50,438; 2001 | notebook §1; refs 4, 9, 10 |
| 4 | 29 % → 65 %; 55 % vs 40 %; +3 … +19 points | notebook §2.1–2.2 (`F1`, `F2`) |
| 5 | 63 % vs 38 %; 48–49 %; top 20 % = 42 % of revenue; AUC 0.57 | notebook §2.3–2.6 |
| 6 | decision matrix scores; 91.5 % | notebook §3 |
| 7–8 | 80 / 20 split; 13 engineered features; 0.700 [0.693–0.707]; 0.692; +0.033; +0.096; 0.701 development | notebook §4 (`modeling_*.csv`) |
| 9 | 19 / 29 / 45 %; 18 % for the rules; 28.6 %; ≈ 3 % | notebook §4 and §7 (`modeling_test_lift.csv`, `slide_policy_model_capture.csv`) |
| 11 | −$300k / +$77k / +$1,069k / −$605k; 150,084 contacts; 5,088; 254 / 763 saves; −$23k; −$0.46M / +$2.2M; 48 %; −$12k | notebook §5 (`impact_*.csv`) |
| 12 | 3.3 %; 13,245 / 3,155 / 54,223 per arm; 706k / 168k / 2.9M subscribers; ≈ 26 % for 100k subscribers | notebook §5–6 (`impact_*`, `proposal_pilot_requirements.csv`) |
| 13–14 | gates G0–G3, KPI thresholds, $19–38k, ≈ $150k | design choices and illustrative assumptions marked [A] in `proposal.md` (not data-derived) |

## 5. Known limitations (all stated in the deck or its notes)

- The data are a **2001-era, oversampled** sample (provenance near-certain, not licence-confirmed); money figures use current external benchmarks; the model must be retrained on Company A's current data.
- The **retention effect is an assumption**; no U.S. benchmark exists. The proposal is therefore a gated pilot, not a forecast of profit.
- Fixed costs, thresholds for the gates and KPI floors are illustrative assumptions.
- Value-weighted targeting and any use of credit or demographic fields need legal review; nothing here is legal advice.
- Two research-agent entries (the Duke "data dictionary" columns, and licence terms) could not be opened and are not used.
