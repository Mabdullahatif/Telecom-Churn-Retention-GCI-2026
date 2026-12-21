# Project Understanding — GCI World 2026 Final Assignment (Company A, telecom)

**Status (updated 2026-10-10):** Stages 1–3 complete (materials understood, dataset audited, EDA done — see `eda_findings.md`). Stage 5 market research is running in parallel (`research/references.md`). Stage 4 (problem selection), feature engineering and modeling have **not** been started. §§1–9 below are the original Phase-1 report; §7 and §10 were updated.
**Written:** 2026-10-10 · **Days to deadline:** 49 · **Tags used:** **[V]** verified in this session by running code or reading the file · **[H]** hypothesis, not verified · **[A]** my own proposal/assumption (not an official requirement).

---

## 1. Official requirements and submission constraints (source: README.docx, tutorial PDF, tutorial.ipynb)

Nothing in this section is my opinion; it is what the course documents state.

### 1.1 Task
- Role: new associate at an IT consulting firm; the client has a large dataset but little in-house expertise. Run EDA, build **at least one ML model**, define the client's core business problem from **evidence + market analysis**, and produce a **data-driven, ML-based business proposal with quantified impact** (revenue lift, cost savings, risk reduction, etc.). [README §1]
- Output: a presentation, **≤ 15 slides including title, references and section dividers**. Slides beyond 15 "may be disregarded". [README §1, §3]

### 1.2 The seven graded requirements [README §2]
1. Go beyond technical reporting: a clear business proposal driven by data insight.
2. Base the proposal on actual EDA, highlighting client-specific challenges.
3. Build and report ≥ 1 ML/statistical model — **name the model, evaluation metric and score, written explicitly on a slide** (screenshots/figures alone are not enough); explain how the quantitative insights inform the proposal. A clearly inappropriate model does not count. Be explicit about *why* the model was chosen, *how* it was built, and the insights gained.
4. Use external sources and conduct market analysis; cite clearly.
5. Understandable to executives with no ML background.
6. Multiple data visualizations, not just raw numbers.
7. Logical consistency from analysis through proposal.

Failing to meet requirements "may result in a non-passing grade". [README §2]

### 1.3 Citations [README §2-1]
Cite all external data, methods, figures, text (including borrowed methods/visualizations that are not verbatim copies). Aim for **< 40 % direct quotation**. Citations must appear **on the slides** (footnote/tag) **and** in the reference list; the two must match. Additional open data is allowed if cited and its use is explained.

### 1.4 Submission (Omnicampus) [README §3, PDF pp. 11–16]
| Item | Rule |
|---|---|
| Portal | https://edu.omnicamp.us/en/courses/170/reports/125/ |
| Deadline | **2026-11-28 11:30 UTC** (README) — PDF p.15 also says "Submissions open: October 8th 12:00 AM UTC". No late submissions. |
| Slides | PDF export, **≤ 10 MB**, named `[OmnicampusAccountName].pdf` |
| Notebook | `.ipynb`, `.py`, or `.zip`, "containing reproducible analysis", named `[OmnicampusAccountName].<ext>`; no size limit |
| References | Omnicampus "Reference URL" field, **one reference per row**; no size limit |
| Generative-AI use | Paste the **chat-history URL** into the references list |
| Resubmission | Allowed any time before the deadline; **must re-attach all files**; only the last submission is graded. No edits to references/notebook after the deadline. |
| Form fields (PDF p.13) | Report Title, Reference URL, Notebook, Submitted File |

### 1.5 FAQ rulings that affect design [README §6]
- Slide count is not graded, but all content needed to persuade the client must be present.
- Any target variable is allowed **if justified from EDA + market context**.
- ≥ 1 model required; **comparing several is preferable**.
- Generative AI is allowed, but copied output is not treated as your own work.

### 1.6 Suggested workflow and slide advice (hints, not rules) [README §7; PDF p.17]
Market analysis → EDA → problem definition (objective, ML task, target + rationale) → feature engineering → experiments (model selection, metric alignment) → business proposal (quantified, with assumptions) → optional next steps/risks/implementation. Slides: translate methods into plain language, use conceptual diagrams, descriptive titles, purposeful charts (careful with colors, units, outliers, binning), balanced number of figures. The PDF workflow diagram is iterative ("Repeat the process"): background → hypothesis → deepen hypothesis (EDA, bottleneck, existing solutions) → proposal → verification.

### 1.7 Course context [PDF p.3]
Submitting the final assignment is required to complete the course (**Pass** for "Completed"). Honors additionally requires the final assignment in the **top 10 % AND** the (otherwise optional) competition in the top 20 %; Outstanding Students are selected on overall scores.

---

## 2. Project and dataset inventory

| Path | Size | Role | SHA-256 (first 16) |
|---|---:|---|---|
| `README.docx` | 791 KB | Official assignment instructions | `15328594161bb07c` |
| `ENG_Company _A_ Dataset Overview.docx` | 787 KB | Column dictionary (100 rows) | `9953e825565d5278` |
| `tutorial.ipynb` | 2.2 MB | Official worked example (Colab-oriented) | `d92161cee2524a95` |
| `final_assignment_tutorial.pdf` | 511 KB, 18 pp. | Course slides: grading context, submission steps, workflow | `407b77b36f98ca98` |
| `telecom/Client.csv` | 17.9 MB | Customer information | `264a58512dc857ff` |
| `telecom/Record.csv` | 30.2 MB | Usage history | `5bd563bb77b35792` |
| `CLAUDE.md` | 32 KB | Project instructions | — |
| `.venv/` | — | **Created by me** (see §7) | — |

- **[V]** The directory contains nothing else; `telecom/` has exactly two files. Source files were read-only throughout; hashes of the CSVs were re-checked after all processing and are unchanged. Neither `.docx` contains images, text boxes or footnotes (only embedded fonts).
- **[V]** Both CSVs: plain ASCII, comma-delimited, CRLF line endings, no BOM, header + 100,000 data rows.
- **[V]** A LibreOffice plain-text export of `README.docx` silently dropped the deadline and the whole "How to Submit" section (they sit in content controls/tables). All README content was therefore re-extracted directly from the XML and cross-checked against the tutorial PDF. The Overview docx table (100 rows × 2 cells) was likewise re-extracted from XML.
- **[V]** `tutorial.ipynb` contains its content **twice** (cells 2–45 are repeated verbatim as cells 47–91, plus an empty trailing cell). Nothing unique is in the second copy.

### 2.1 Documentation inconsistencies (cosmetic, but note them)
- Overview titled "GCI World 2026 **Winter**"; README/PDF say "**September**"; the tutorial notebook says "Winter" and its submission screenshot/path say "April". Treat README (Sept, deadline Nov 28) as authoritative and re-check Omnicampus before submitting.
- Overview says "Company **I**'s strict data protection" and "approximately 100,000 records × **-100** columns" (typos). Actual: 100,000 × 100 (**[V]**).

---

## 3. Dataset structure and relationships

### 3.1 Load procedure (from tutorial §2.3) — reproduced locally **[V]**
`Client.csv` + `Record.csv` read with `pd.read_csv` using `Path(os.getcwd())/"telecom"/<file>` (so the working directory must be `Final Assignment/`), then `record.merge(client, on="Customer_ID", how="inner")`. Results match the tutorial's printed output exactly: Client (100000, 50), Record (100000, 51), merged (100000, 100), dtypes float64 ×69 / int64 ×10 / str ×21.
The Colab-only cells (Drive mount, `%cd`, `google.colab`) are not needed locally.

### 3.2 Keys and join **[V]**
- `Customer_ID`: int64, 1,000,001–1,100,000, **contiguous, strictly increasing, no nulls, no duplicates** in both files; identical ID sets (0 orphans either side); same row order in both files.
- `merge(..., validate="one_to_one")` succeeds → **the join is a clean 1:1; no row inflation.**
- **Analytical unit = one row per `Customer_ID`** (subscriber/account level) in *both* tables. `Record` is **not event-level**: it is one summary row per customer (`*_Mean` columns).
- `uniqsubs`/`actvsubs` describe the household, but there is **no household ID**, so related accounts cannot be grouped (train/test leakage between household members cannot be controlled).

### 3.3 Columns
- **[V]** 100 columns in the merged table = Client 49 features + key; Record 48 usage/billing/quality features + `months` + `churn` + key. **98 candidate predictors** after excluding key and target (pending leakage review). Documentation covers 100/100 column names; no name mismatches in either direction.
- **[V]** Three documented columns have the literal description "NaN": `recv_sms_Mean`, `iwylis_vce_Mean`, `Customer_ID`. (`recv_sms_Mean` is 99.1 % zeros; `iwylis_vce_Mean` is inbound wireless-to-wireless voice calls by name, **[H]**.)
- **Functional grouping** (my reading of names + documented descriptions): revenue/billing (`rev_Mean`, `totmrc_Mean`, `ovrrev_Mean`, `vceovr_Mean`, `datovr_Mean`, `totrev`, `adjrev`, `avg*rev`); voice usage; data usage (`*_dat_*`); call quality (drop/block/unanswered); customer care (`custcare_Mean`, `ccrndmou_Mean`, `cc_mou_Mean`); peak/off-peak; trend (`change_mou`, `change_rev`, `avg3*`, `avg6*`); lifetime totals/averages; tenure (`months`); handset/equipment (`eqpdays`, `hnd_price`, `refurb_new`, `hnd_webcap`, `phones`, `models`, `dualband`); household/demographic/credit (`marital`, `income`, `kid*`, `creditcd`, `crclscod`, `prizm_social_one`, ethnicity, dwelling…); geography (`area`).
- **Time:** **[V]** there is **no date/timestamp column**. The observation date, the aggregation window of the `*_Mean` columns, and the age of the data are not given. `avg3*`/`avg6*` and `change_*` imply ≥ 3/6-month history. **Consequence:** no time series, no seasonality, no chronological split is possible.
- **Absent from the data [V]:** costs, margin, campaign/offer/contact history, treatment flags, complaint text, satisfaction, network-location data, churn *reason*. This means the data can support **predicting** churn risk but **cannot** measure whether an intervention changes it.

### 3.4 Target availability **[V]**
`churn` is documented as "Instance of churn between 31–60 days after observation date": binary int64, no nulls, **0 = 50,438 (50.44 %), 1 = 49,562 (49.56 %)**.

---

## 4. Relevant tutorial concepts and techniques (source: tutorial.ipynb; outputs are the notebook's saved results, **I did not re-run the notebook**)

| Technique in tutorial | Detail | Comment |
|---|---|---|
| Merge 1:1 on `Customer_ID` | `inner` join | Confirmed valid (§3.2) |
| `df.info`, top-20 missing-value bar plot | tutorial EDA §3.1–3.2 | Minimal; slides must be polished |
| Target balance check | explains accuracy is meaningful only because classes ≈ 50/50 | See §5 risk R1 |
| Worked feature example | `eqpdays`: stayers 363.3 d vs churners 421.1 d (histogram overlay) | Candidate lever (equipment age) |
| Pairplot, 5,000-row sample, `random_state=42`, log1p on skewed vars | `months`, `rev_Mean`, `mou_Mean`, `totmrc_Mean`, `eqpdays` | Showed no clean separation |
| `LabelEncoder` on all 21 text columns, drop `Customer_ID` | tutorial itself flags its compromises (arbitrary order; NaN → "nan" string) | Better: keep NaN as a level, or native categorical support |
| **Baseline model** | `XGBClassifier(n_estimators=300, learning_rate=0.05, max_depth=6, eval_metric='logloss', random_state=42)`; stratified 70/30 split, `random_state=42` | Reference only |
| **Baseline result** | **Accuracy 0.6368** on 30,000 test rows; confusion matrix [[9513, 5618], [5279, 9590]] (I checked the arithmetic: 19,103/30,000 = 0.6368) | Modest signal; majority-class baseline ≈ 0.50 |
| Importance by `gain` | top: `eqpdays` 46.0, `months` 32.0, `refurb_new` 25.7, `hnd_price` 20.1, `mou_Mean` 18.8, `uniqsubs` 15.7, `infobase` 15.3, `totmrc_Mean` 14.5, `change_mou` 14.3, `vceovr_Mean` 14.3 | Association, not causation |

**Explicit guidance in the tutorial:** churn is only a *worked example*; "originality is rewarded" (different target, segment or lever); the model is evidence for a proposal, not the proposal; suggest AUC/precision/recall/F1, a cut-off analysis (top-10 %/20 % lift), and a transparent value calculation (customers targeted × success rate × value retained − campaign cost). Questions it poses: near-duplicate columns, columns "too good to be true" (leakage), segment differences, outliers, intervenability of top features, voluntary vs involuntary churn.
Tutorial environment (from notebook metadata/outputs): Python 3.12.13 kernel `uv-env`; pandas 3.x (inferred from the `str` dtype in its outputs); seaborn, scikit-learn, xgboost imported.

---

## 5. Initial data-quality findings (all **[V]** unless tagged)

### 5.1 Summary table
| Check | Result |
|---|---|
| Duplicate `Customer_ID` / fully duplicated rows | 0 / 0 |
| Customers with identical *Record* values (excluding ID) | 746 customers in 223 groups; 78 % have `mou_Mean = 0` → inactive accounts, **not** true duplicates; keep |
| Columns with ≥ 1 missing value | **43 of 100**; rows with ≥ 1 missing: **73,295 (73.3 %)**; fully complete rows: 26,705 |
| Highest missingness | `numbcars` 49.4 %, `dwllsize` 38.3 %, `HHstatin` 37.9 %, `ownrent` 33.7 %, `dwlltype` 31.9 %, `lor` 30.2 %, `income` 25.4 %, `adults` 23.0 %, `infobase` 22.1 %, `hnd_webcap` 10.2 %, `prizm_social_one` 7.4 % |
| Constant columns / infinities | none / none |
| Negative values where implausible | `rev_Mean` (5 rows, min −6.17), `totmrc_Mean` (23, min −26.9), `avg6rev` (3, min −2), **`eqpdays` (133 rows, min −5 days)** |
| Extreme right tails | `rev_Mean` max 3,843 vs p99 228 (3 rows > 1,000); `uniqsubs` max 196 vs p99 5 (22 rows ≥ 10); `change_mou` max 31,220 |
| Near-constant / sparse | `recv_sms_Mean` 99.1 % zeros, `callfwdv_Mean` 99.6 % zeros; data-call columns 85–99 % zeros |
| Categorical oddities | `U` appears as a level in many columns (e.g., `new_cell` 66.9 %, `marital` 37.3 %) — meaning undocumented **[H: "unknown"]**; `crclscod` has 54 levels; `dualband` has levels Y/N/T/U; `hnd_price` takes only 17 discrete price points (a tier, not a continuous price) |

### 5.2 Findings that change how the analysis must be done
**F1 — Missingness is structural, grouped, and correlated with churn.** The same rows go missing together in four blocks:

| Block | Rows | Columns | Churn rate if missing vs present |
|---|---:|---|---|
| Revenue/usage means | 357 | `rev_Mean`, `mou_Mean`, `totmrc_Mean`, `da_Mean`, `ovrmou_Mean`, `ovrrev_Mean`, `vceovr_Mean`, `datovr_Mean`, `roam_Mean` | **68.6 %** vs 49.5 % |
| Change vs baseline | 891 | `change_mou`, `change_rev` | **76.1 %** vs 49.3 % |
| 6-month averages | 2,839 | `avg6mou`, `avg6qty`, `avg6rev` | **40.2 %** vs 49.8 % |
| Demographic/credit match | 1,732 | 11 columns (`marital`, `kid*`, `creditcd`, `ethnic`, `truck`, `rv`, `forgntvl`) | 47.9 % vs 49.6 % |

Missingness is therefore informative, and it is **[H]** possibly produced by the churn process itself (e.g., no billing in the window for departing accounts), which would be leakage. Do not blindly impute; test with and without missing-indicator features.

**F2 — Class balance is not the real-world base rate.** 49.6 % churn in a 31–60-day window is far above any plausible monthly rate (the tutorial itself says real telecom datasets run about 5–10 %). **[H]** The extract is a balanced/oversampled sample; the sampling design is undocumented. Consequences: AUC/lift are interpretable; **precision, expected churner counts and all financial projections must be re-based to a sourced real-world churn prevalence**, otherwise impact will be overstated.

**F3 — `Customer_ID` is not arbitrary.** Rank correlation with `months` is **−0.83** (low ID = long tenure), with `eqpdays` −0.39, with `hnd_price` +0.30. Churn rate by ID decile (low → high): 49.2, 51.7, 49.1, 50.3, 52.5, 55.1, 53.7, 50.8, 45.6, **37.6 %**; the top two deciles also have 11.8 % and 14.3 % missing `avg6*` (≤ 0.2 % in deciles 0–6, 1.0 % in decile 7). **[H]** IDs follow acquisition order and the file may be stitched from several cohorts/samples. Rules: never use `Customer_ID` as a feature; never split by ID order; shuffle (stratified) or cohort-aware splits only.

**F4 — Tenure shows a sharp step.** Churn rate by `months` (min 6, max 61): 6–9 → 31.8 %, 10–12 → 58.2 %, 13–18 → 52.7 %, 19–24 → 50.6 %, 25–36 → 50.0 %, 37+ → 47.3 %. This is a data observation to be investigated in EDA (contract-cycle effect vs sampling artifact is unknown **[H]**), not an interpretation.

**F5 — Documentation does not match the data for `change_mou` / `change_rev`.** Documented as "percentage change … vs previous three month average", but they correlate **0.90 / 0.94** with the *absolute difference* (current mean − `avg3*`) and (for `change_mou`) only **0.11** with a percentage change; the first sample row (`mou_Mean` 219.25, `change_mou` −157.25) is an absolute difference. They are *approximately* absolute differences (exact window not reproduced: only 1.9 % of rows match `mou_Mean − avg3mou` within 0.5). Treat as absolute change of unknown exact baseline; document the discrepancy.

**F6 — Exact and near-exact redundancy.** `attempt_Mean` = `plcd_vce`+`plcd_dat`, `complete_Mean` = `comp_vce`+`comp_dat`, `drop_blk_Mean` = drop+block (voice+data): **100 % match** (|diff| < 1e-6). `ovrrev_Mean` = `vceovr`+`datovr` in 99.46 % of rows (357 of the 540 non-matches are NaN rows). `mou_Mean`↔`avg3mou` r = 0.98, `rev_Mean`↔`avg3rev` r = 0.93, `avgrev`↔`totrev/months` r = 0.97, `avgmou`≈`totmou/months` (median ratio 1.08). Expect severe multicollinearity; matters for linear models/coefficients, less for trees.

**F7 — The usage profile is voice-dominated.** Only 15.0 % of customers have any placed data calls, 13.4 % any completed data calls, 0.9 % any received SMS. No data-volume (GB) fields exist. **[H]** This looks like an earlier-generation (voice-centric) network, which limits how directly modern-market benchmarks (5G, data-plan ARPU) apply and must be acknowledged on slides.

**F8 — Signal strength is modest.** Largest single-feature |Pearson r| with churn is only 0.113 (`eqpdays`), then `hnd_price` 0.103, `totmrc_Mean` 0.069, `mou_Mean` 0.057. Most categorical levels have churn within roughly 0.46–0.53; the larger exceptions are `asl_flag`=Y (40.9 %, n = 13,936), `hnd_webcap` missing (59.2 %, n = 10,189) and `WC` (56.3 %, n = 13,843), and the NORTHWEST/ROCKY MOUNTAIN area (56.9 %, n = 4,328); several small-n levels (e.g., some `ethnic` codes) deviate more. These are unadjusted, single-variable observations. Consistent with the tutorial's 0.637 accuracy. **Do not build the proposal's credibility on a high model score**; it should rest on lift/segmentation, decision economics and a pilot design.

**F9 — Geography is U.S.-style.** `area` has 19 levels, all U.S. metro/regional names (e.g., NEW YORK CITY AREA, LOS ANGELES AREA, CHICAGO AREA, HOUSTON AREA, SOUTH FLORIDA AREA); `prizm_social_one`, `infobase`, `truck`/`rv` indicators are also U.S.-marketing-data conventions **[H]**. Dataset context therefore points to the **United States** (currency unspecified, presumably USD **[H]**), not Pakistan. CLAUDE.md allows another geography only if supported by dataset context or a stated scenario assumption.

**F10 — Dataset provenance: highly likely the Duke/Teradata churn-tournament calibration sample (2001) [updated 2026-10-10 with sources].** Published sources describe a 100,000-customer *oversampled* calibration set with **49,562 churners and 50,438 non-churners** (identical to this file), churn defined as leaving 31–60 days after the sampling date, and a true average monthly churn of ≈ 1.8 % ([23] Lemmens & Croux 2006, full text read; [45] organizer slides; see `research/references.md` §F). Variable descriptions in [23] match 25 of 97 documented descriptions word-for-word. **Not certain:** the original data dictionary and licence terms could not be opened and the exact file cannot be matched to a public copy. Implications: the file is a balanced sample (F2/R1 now sourced, not just suspected), the data are from 2001 and voice-centric (F7), and published benchmark scores on this data used a real-rate holdout (not comparable to a balanced test set); an oversampled calibration set needs an explicit bias correction ([23]).

---

## 6. Candidate analytical directions (for later evaluation — **none selected**)

| Candidate | Target / unit | Supported by data? | Key concern |
|---|---|---|---|
| Churn risk scoring | `churn` (documented), customer | Yes — only observed outcome; known definition | F2 (sampled prevalence), F1/F3 leakage tests, no treatment data |
| Churn *drivers/lever* analysis (equipment age, call quality, care contacts, plan/overage) | `churn` + intervenable features | Partly | Association ≠ causal uplift |
| Customer value / revenue | `avg3rev`, `rev_Mean` (documented as monthly revenue) | Yes as a *value* input; no cost/margin data | Using it as the target while it is also a feature → leakage |
| Segmentation | unsupervised, customer | Yes | No ground truth; must prove business usefulness |
| Service-quality risk (drops/blocks/unanswered, care calls) | quality metrics | Partly | Operational lever only; no network/location data |
| Anomaly/outlier accounts | outliers (e.g., `uniqsubs` ≥ 10) | Weak | No labels |
| Usage forecasting | — | **No** — no timestamps | Not feasible |

Leakage-prone items to test explicitly (ablation): the four missingness blocks, `change_*`, `adjrev`/`adjmou`/`adjqty` (billing-adjusted lifetime totals, timing unknown), negative `eqpdays`, `months`, `Customer_ID`.

---

## 7. Environment

- **[V]** System Python 3.12.3 has **no** pandas/numpy/scipy/sklearn/matplotlib/seaborn/xgboost/jupyter. No suitable environment existed in this project. One unrelated project's venv does contain the stack; I deliberately did **not** reuse it (cross-project dependency, not reproducible for this submission).
- **[V] Environment as of 2026-10-10 (updated after your approval):** project-local `.venv/` (Python 3.12.3) with the stack pinned in `requirements.txt`: pandas 3.0.6, numpy 2.5.3, scipy 1.18.1, scikit-learn 1.9.1, statsmodels 0.15.0, matplotlib 3.11.2, seaborn 0.13.2, xgboost-cpu 3.4.1, ipykernel 7.4.0, nbformat 5.11.1, nbclient 0.11.0, nbconvert 7.17.1 (+ their dependencies, 71 distributions in total).
- **[V] Dependency review:** licenses read from installed package metadata — no GPL/AGPL/LGPL/SSPL. One flag: plain `xgboost` pulled in `nvidia-nccl-cu13` (**proprietary NVIDIA license**, GPU-only); I replaced it with `xgboost-cpu` (Apache-2.0, same `import xgboost`) and removed the NVIDIA package. `pip-audit` initially reported 12 vulnerabilities, all in the venv's bundled `pip 24.0`; after upgrading pip to 26.2.1 the audit reports **no known vulnerabilities**.
- **[V]** Other tools present: LibreOffice (`soffice`), `pdftotext`/`pdftoppm`, `pipx`, Node 20. Hardware: 8 cores, 15 GB RAM; the merged table is ~167 MB in memory.
- **Not yet installed (only if justified):** `lightgbm`, `shap`, slide tooling (`python-pptx` or an HTML→PDF route via LibreOffice).
- **Reproducibility note for submission:** the working notebooks import `analysis/common.py`; the final submitted notebook must be self-contained (inline the helpers) or be submitted as a `.zip`.

---

## 8. Risks, ambiguities and assumptions

| # | Item | Type | Impact | Handling |
|---|---|---|---|---|
| R1 | 49.6 % churn is a sample prevalence (sourced: oversampled calibration set, true base ≈ 1.8 %/month in 2001 [23][45]) | [V] fact / sourced cause | Inflates precision and all $ projections | Re-base to sourced prevalence; report AUC/lift; scenario table |
| R2 | No timestamps; observation date and window unknown | [V] | No temporal validation, no seasonality, data age unknown | Random stratified split + repeated CV; disclose; avoid temporal claims |
| R3 | No cost/margin/offer/treatment data | [V] | Cannot measure intervention uplift or margin | Scenario model with sourced benchmarks; propose a controlled pilot |
| R4 | `Customer_ID` order encodes tenure/cohort | [V] | Leakage/shift if misused | Exclude; shuffled splits; check performance by cohort |
| R5 | Informative structural missingness, possibly process-generated | [V]/[H] | Possible leakage, inflated scores | Ablation with/without indicators |
| R6 | `change_*` documentation mismatch; 3 columns undocumented | [V] | Mis-stated business meaning | Report as "absolute change (approx.)"; avoid relying on undocumented columns for claims |
| R7 | Voice-centric, possibly dated data; U.S.-style geography | [V]/[H] | Weakens modern-market claims | Choose market scenario explicitly; state data-vintage limitation |
| R8 | Modest signal (r ≤ 0.11 per feature; tutorial accuracy 0.637) | [V] | Weak model could undermine the pitch | Emphasize ranking/lift and decision economics; compare models; calibrate |
| R9 | Household members indistinguishable | [V] | Train/test leakage between related accounts | Disclose as limitation |
| R10 | AI-use disclosure requires a chat URL; this session is Claude Code (no shareable chat URL was provided) | [V] | Compliance with README §6/§3 | **You must supply the real URL or decide the disclosure method; I will not invent one** |
| R11 | Dataset is a course dataset but VF policy forbids sending data to external services | rule | Web research must use only non-data queries | Search by topic only; never upload CSV content |

---

## 9. Proposed workflow **[A]** (my proposal; kept separate from §1)

Aligned to the CLAUDE.md stage gates; dates are suggestions that leave a ≥ 3-day buffer before 2026-11-28.

| Stage | Window | Content | Gate to pass |
|---|---|---|---|
| 1–2 Understand + audit | **done (Oct 10)** | This report | Your review |
| 3 EDA | Oct 12–19 | Univariate/segment analysis; missing-block and ID/tenure artifacts explained; ≥ 3 evidence-backed opportunities; hypotheses recorded separately from facts | Multiple opportunities identified |
| 4 Problem selection | Oct 19–23 | Candidate decision matrix (§6), target definition, actionable intervention | Measurable target + actionable lever |
| 5 Market research | from Oct 19, in parallel | U.S. market (per F9) unless you decide otherwise: market size/churn/retention economics, regulation (privacy/CPNI-type), benchmark for retention-campaign effectiveness; verify F10; full citation log | Sources verified (title, publisher, date, URL, claim) |
| 6 Modeling | Oct 24–Nov 4 | Baselines (majority, logistic regression), tree-based models (e.g., gradient boosting), stratified split + CV, tuning on train/val only, untouched test set, leakage ablations, calibration, lift | Reproducible, leak-free results |
| 7 Impact | Nov 4–9 | Transparent scenario model (conservative/base/optimistic) re-based to real prevalence; sensitivity | Math consistent, plausible |
| 8–9 Proposal + deliverables | Nov 9–19 | ≤ 15-slide deck (model name, metric, score explicit), notebook, references, PDF ≤ 10 MB | Claims/citations/size verified |
| 10 QA + submit | Nov 19–25 | Clean-environment rerun, requirements checklist, filename check, Omnicampus upload | All checklist items |

Notebook plan: keep it a single, clean, top-to-bottom reproducible notebook in `analysis/`, plus `outputs/` and `research/references.md` as in CLAUDE.md §12. The original `tutorial.ipynb` is never edited.

---

## 10. Decisions (resolved 2026-10-10)

1. **Modeling/visualization stack:** approved and installed (§7).
2. **Market geography:** **United States**, as recommended (dataset `area` values are U.S. metro areas).
3. **AI-use disclosure (README: paste the chat-history URL):** you will provide the real shareable URL; a clearly marked placeholder is reserved in `research/references.md`. I will not fabricate or approximate a URL — the field must contain an actual, working link.
4. **Omnicampus account name:** `MAbdullahatif` → final files `submission/MAbdullahatif.pdf` and `submission/MAbdullahatif.ipynb` (or `.zip`).
5. **Still open:** check the live Omnicampus page for the deadline/rules before submitting (README and PDF agree on 2026-11-28 11:30 UTC).
