# Project documentation index

The analysis was run in stages, each ending in a short written record. The documents sit at the repository
root (unchanged, so every cross-reference between them still resolves); this page is the reading order.
Statements in them are tagged by evidence type: observed in the data, sourced from `research/`, analyst
assumption, or model-derived.

| Stage | Document | What it contains |
|---|---|---|
| 1 | [project_understanding.md](../project_understanding.md) | Assignment requirements, dataset inventory, column documentation and its gaps, workflow plan |
| 2–3 | [eda_findings.md](../eda_findings.md) | Ten EDA findings (F1–F10), opportunity register, data-quality constraints |
| 4 | [problem_selection.md](../problem_selection.md) | Candidate problems, weighted decision matrix with sensitivity analysis, feasibility probe |
| 5 | [research/references.md](../research/references.md), [research/stage5_supplement.md](../research/stage5_supplement.md) | External evidence base (market, churn economics, retention-action evidence, regulation) and the supplement on lever effectiveness |
| 6 | [modeling_results.md](../modeling_results.md) | Protocol, model comparison, leakage ablations, calibration and prior shift, drivers, limitations |
| 7 | [impact_analysis.md](../impact_analysis.md) | Scenario model per 1M subscribers, break-even, Monte-Carlo, pilot sizing |
| 8 | [proposal.md](../proposal.md) | Gated pilot programme: workflow, actions, KPIs, roadmap, risks |
| 9–10 | [final_qa.md](../final_qa.md) | Deliverable checks and claim-to-evidence trace |

Related: [slide text](../presentation/slide_content.md) and the [deck builder](../presentation/build_deck.py).

Notes for readers:

- The stage documents refer to an internal assistant instruction file (`CLAUDE.md`, "gate" checks) and to the
  official course files (`README.docx`, dataset overview, tutorial). These are not part of this repository.
- `final_qa.md` and `research/references.md` were written before the submission was finalised; where they
  mention a placeholder for the generative-AI conversation link, the submitted deck and reference file
  contain the supplied link.
- Money figures are scenario outputs built on sourced benchmarks and stated assumptions, not forecasts
  for any real company.
