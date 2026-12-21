"""Build the final presentation (HTML -> PDF) and slide_content.md from one source.

Citation numbers are assigned in order of first appearance, so on-slide tags and the reference list always match.
Run:  python presentation/build_deck.py   (needs Google Chrome for the PDF step)
"""
from __future__ import annotations

import html
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FIG = "../outputs/figures/slides"   # relative to presentation/slides.html (keeps the HTML portable; no machine paths)
ACCOUNT = "MAbdullahatif"
AI_URL = "https://chatgpt.com/share/6ad6235c-9aec-83ee-8885-89801cb9f9f0"   # must be replaced with the real chat URL before submission

# ---------------------------------------------------------------- references (all opened and checked; see research/references.md)
REFS = {
 "att2q": "AT&T Inc., “Second Quarter 2026 Earnings Release” (Form 8-K, Exhibit 99.1), 22 Jul 2026. https://www.sec.gov/Archives/edgar/data/0000732717/000073271726000294/t-2q2026exhibit991.htm (accessed 2026-10-10)",
 "vz2q": "Verizon Communications Inc., “Second Quarter 2026 Earnings Release” (Form 8-K, Exhibit 99), 24 Jul 2026. https://www.sec.gov/Archives/edgar/data/0000732712/000073271226000040/a2026q2exhibit99.htm (accessed 2026-10-10)",
 "tmus10k": "T-Mobile US, Inc., “Form 10-K for the fiscal year ended 31 Dec 2025”, filed 11 Feb 2026. https://www.sec.gov/Archives/edgar/data/1283699/000128369926000010/tmus-20251231.htm (accessed 2026-10-11)",
 "vz10k": "Verizon Communications Inc., “Form 10-K for the fiscal year ended 31 Dec 2025” (Consumer segment results), Feb 2026. https://www.verizon.com/about/sites/default/files/2025-Annual-Report-on-Form-10k.pdf (accessed 2026-10-11)",
 "att10k": "AT&T Inc., “Form 10-K for the fiscal year ended 31 Dec 2025”, filed 9 Feb 2026. https://www.sec.gov/Archives/edgar/data/732717/000073271726000120/t-20251231.htm (accessed 2026-10-11)",
 "fcc": "Federal Communications Commission, “2024 Communications Marketplace Report”, FCC 24-136, 31 Dec 2024. https://docs.fcc.gov/public/attachments/FCC-24-136A1.pdf (accessed 2026-10-11)",
 "att2qcall": "AT&T Inc., “Q2 2026 AT&T Inc Earnings Call” (LSEG StreetEvents transcript), 22 Jul 2026. https://investors.att.com/~/media/Files/A/ATT-IR-V2/financial-reports/quarterly-earnings/2026/2Q-2026/t-usq-transcript-2026-07-22.pdf (accessed 2026-10-10)",
 "overview": "GCI World 2026 course material, “Company A Dataset Overview” (column definitions; Omnicampus, provided file ENG_Company_A_Dataset Overview.docx).",
 "lemmens": "A. Lemmens and C. Croux, “Bagging and Boosting Classification Trees to Predict Churn”, Journal of Marketing Research 43(2), 276–286, May 2006. https://doi.org/10.1509/jmkr.43.2.276 (accessed 2026-10-10)",
 "tournament": "Teradata Center for Customer Relationship Management at Duke University, “Churn Modeling Tournament: Tournament Overview” (slides). https://www.slideshare.net/fulgie/tournament-overview (accessed 2026-10-10)",
 "nath": "S. V. Nath, “Customer Churn Analysis in the Wireless Industry: A Data Mining Approach”, Oracle conference paper, Daleen Technologies. https://download.oracle.com/owsf_2003/40332.pdf (accessed 2026-10-10)",
 "wilson": "E. B. Wilson, “Probable Inference, the Law of Succession, and Statistical Inference”, Journal of the American Statistical Association 22(158), 209–212, 1927. https://doi.org/10.1080/01621459.1927.10502953 (accessed 2026-10-11)",
 "friedman": "J. H. Friedman, “Greedy Function Approximation: A Gradient Boosting Machine”, Annals of Statistics 29(5), 1189–1232, Oct 2001. https://doi.org/10.1214/aos/1013203451 (accessed 2026-10-11)",
 "xgb": "T. Chen and C. Guestrin, “XGBoost: A Scalable Tree Boosting System”, Proc. KDD 2016, arXiv:1603.02754. https://arxiv.org/abs/1603.02754 (accessed 2026-10-11)",
 "sklearn": "F. Pedregosa et al., “Scikit-learn: Machine Learning in Python”, Journal of Machine Learning Research 12, 2825–2830, 2011. https://jmlr.org/papers/v12/pedregosa11a.html (accessed 2026-10-11)",
 "tutorial": "GCI World 2026 course material, “Final Assignment Tutorial — Telecom” (tutorial.ipynb; baseline XGBoost, accuracy 0.6368; Matsuo-Iwasawa Lab, University of Tokyo; Omnicampus).",
 "belgium": "T. Verhelst, J. Shrestha, D. Mercier, J.-C. Dewitte, G. Bontempi, “Predicting reach to find persuadable customers: improving uplift models for churn prevention”, Université Libre de Bruxelles (Orange Belgium campaigns, 2020). https://dipot.ulb.ac.be/dspace/bitstream/2013/335292/3/Theo_Verhelst_Reach_modeling.pdf (accessed 2026-10-11)",
 "ascarza16": "E. Ascarza, R. Iyengar, M. Schleicher, “The Perils of Proactive Churn Prevention Using Plan Recommendations: Evidence from a Field Experiment”, Journal of Marketing Research 53(1), 46–60, Feb 2016. https://doi.org/10.1509/jmr.13.0483 (accessed 2026-10-11)",
 "ascarza18": "E. Ascarza, “Retention Futility: Targeting High-Risk Customers Might Be Ineffective”, Journal of Marketing Research 55(1), 80–98, Feb 2018. https://doi.org/10.1509/jmr.16.0163 (accessed 2026-10-11)",
 "cfr": "47 CFR § 64.2005, “Use of customer proprietary network information without customer approval”, Cornell Legal Information Institute. https://www.law.cornell.edu/cfr/text/47/64.2005 (accessed 2026-10-11)",
}
ORDER: list[str] = []
def c(*keys: str) -> str:
    """Return a citation tag like [3][7]; numbers follow first appearance."""
    out = []
    for k in keys:
        if k not in REFS: raise KeyError(k)
        if k not in ORDER: ORDER.append(k)
        out.append(f"[{ORDER.index(k) + 1}]")
    return f'<span class="c">{"".join(out)}</span>'
def src(*keys: str) -> str: return "Sources: " + " ".join(c(*[k]) for k in keys)

CSS = """
@page { size: 1280px 720px; margin: 0 }
* { box-sizing: border-box }
html, body { margin: 0; padding: 0; background: #fff }
body { font-family: "Liberation Sans", "Helvetica Neue", Arial, "DejaVu Sans", sans-serif; color: #0b0b0b; font-size: 21px; line-height: 1.35 }
.slide { width: 1280px; height: 720px; position: relative; overflow: hidden; page-break-after: always; background: #fff; padding: 0 }
.bar { position: absolute; left: 0; top: 0; width: 10px; height: 720px; background: #2a78d6 }
h1 { position: absolute; left: 52px; top: 26px; width: 1176px; margin: 0; font-size: 30px; line-height: 1.18; font-weight: 700; color: #0b0b0b }
.body { position: absolute; left: 52px; top: 118px; width: 1176px; height: 548px }
.foot { position: absolute; left: 52px; bottom: 12px; width: 1120px; font-size: 13px; color: #52514e; line-height: 1.25 }
.pg { position: absolute; right: 40px; bottom: 14px; font-size: 12.5px; color: #52514e }
.c { color: #1c5cab; font-size: 0.78em; font-weight: 700; vertical-align: super; margin-left: 1px; white-space: nowrap }
.cols { display: flex; gap: 28px; height: 100% }
.col { flex: 1; min-width: 0 }
.card { border: 1px solid #e3e2de; border-radius: 10px; padding: 14px 18px; background: #fcfcfb }
.card h3 { margin: 0 0 6px 0; font-size: 21px; color: #1c5cab }
ul { margin: 6px 0 0 0; padding-left: 22px } li { margin: 0 0 7px 0 }
img { display: block; max-width: 100% }
.cap { font-size: 18px; color: #26261f; margin-top: 6px }
.big { font-size: 64px; font-weight: 800; color: #eb6834; line-height: 1 }
.tile { text-align: center; padding: 10px 8px }
.small { font-size: 17.5px } .tiny { font-size: 13.5px; color: #52514e }
table { border-collapse: collapse; width: 100%; font-size: 17.5px } th, td { padding: 5px 8px; text-align: left; border-bottom: 1px solid #e3e2de; vertical-align: top } th { color: #1c5cab; font-weight: 700 }
.o { color: #c4491b; font-weight: 700 } .b { color: #1c5cab; font-weight: 700 }
.refs { font-size: 12.8px; line-height: 1.22 } .refs li { margin: 0 0 4px 0 }
.pill { display: inline-block; padding: 2px 10px; border-radius: 12px; background: #eaf2fc; color: #1c5cab; font-weight: 700; font-size: 15px; margin-right: 6px }
.warn { background: #fdf0ea; border-color: #f2c5b0 }
"""

slides: list[dict] = []
def slide(title: str, body: str, sources: str = "", notes: str = "", plain: str = "", scale: float = 1.16):
    body = re.sub(r"font-size:\s*([0-9.]+)px", lambda m: f"font-size:{float(m.group(1)) * scale:.1f}px", body)
    slides.append(dict(title=title, body=body, sources=sources, notes=notes, plain=plain))
def img(name: str, extra: str = "") -> str: return f'<img src="{FIG}/{name}.png" {extra}>'

# ============================================================ slides
slide("Keep the customers worth keeping — and prove it before scaling",
 f"""<div style="font-size:23px;color:#26261f;margin-top:-6px">Lifecycle-triggered retention for Company A, a U.S. wireless operator</div>
 <div class="cols" style="margin-top:22px">
 <div class="col" style="flex:1.55"><div class="card" style="padding:20px 26px"><h3 style="font-size:21px">Our recommendation</h3><ul style="font-size:20.5px">
 <li><b>Churn follows lifecycle moments, and a model can rank who is most at risk:</b> the top 10 % of customers by risk hold about <b>29 %</b> of all churners (ROC-AUC 0.70 on 20,000 unseen customers).</li>
 <li><b>Whether contacting them pays is unproven.</b> At today’s ≈ 0.9 % monthly churn the action must cost <b>≈ $1 per contact or less</b> and cut churn among contacted customers by <b>more than 3 %</b>.</li>
 <li><b>So we propose a 10-month gated programme with a randomised pilot</b> — about $19–38k at risk per million subscribers — and scale only if the pilot clears break-even.</li></ul></div></div>
 <div class="col" style="flex:.8"><div class="card tile" style="margin-bottom:12px"><div class="big">0.70</div><div class="small">ROC-AUC: how well the model ranks customers<br>(0.5 = coin flip)</div></div>
 <div class="card tile" style="margin-bottom:12px"><div class="big" style="color:#2a78d6">≈ 3 %</div><div class="small">break-even cut in churn among contacted customers</div></div>
 <div class="card tile"><div class="big" style="color:#2a78d6;font-size:54px">$19–38k</div><div class="small">pilot exposure per million subscribers</div></div></div></div>
 <div class="tiny" style="margin-top:16px">Prepared for the GCI World 2026 Final Assignment · {ACCOUNT}. Company A’s file is a historical, balanced sample (slide 3); all money figures are scenarios built on current carrier benchmarks.</div>""",
 "", "Executive summary: ranking works, profit is unproven, run a gated pilot.")

_s2 = f"Sources: AT&amp;T 2Q26 {c('att2q')}; Verizon 2Q26, incl. prepaid {c('vz2q')}; T-Mobile FY2025 {c('tmus10k')}; source population 1.8 % {c('lemmens')}."
slide("U.S. carriers lose about 0.9 % of postpaid phone customers each month, so each avoidable departure is worth hundreds of dollars",
 f"""<div class="cols"><div class="col" style="flex:1.25">{img("S01_market_churn")}<div class="cap">Monthly churn, latest reported (carrier filings) vs the source population of Company A’s data.</div></div>
 <div class="col" style="flex:1"><ul style="font-size:18.5px">
 <li>At 0.9 % a month, <b>about 10 % of customers leave each year</b> (computed).</li>
 <li>A phone line earns <b>≈ $50 a month</b>{c("tmus10k")}; carriers report EBITDA margins of <b>41–48 %</b>{c("vz10k","att10k","tmus10k")}.</li>
 <li>So a saved customer is worth roughly <b>$400–$1,500</b> of margin over 1–3 years (our scenarios, slide 11).</li>
 <li>The market is concentrated: three nationwide carriers hold ≈ <b>371 million</b> connections{c("fcc")}, and compete with device discounts of up to <b>$700–$830</b>{c("fcc")}.</li>
 <li>Retention is expensive when it relies on handsets; <b>AT&amp;T links part of its 2025 churn rise to customers reaching the end of device financing</b>{c("att10k")}.</li></ul></div></div>""",
 src("att2q","vz2q","tmus10k","vz10k","att10k","fcc") if False else "", "Market context.",
 plain="AT&T 0.86% 2Q26; Verizon 0.92% 2Q26; T-Mobile 0.93% FY2025; Verizon core prepaid 3.59%; source population 1.8%.")
# add chart-source citations to the footer after numbering
slides[-1]["sources"] = _s2

slide("We analysed 100,000 customers × 100 fields; the file is a balanced, historical sample, so we re-base every money figure",
 f"""<div class="cols"><div class="col" style="flex:1.2"><div class="card"><h3>What we checked</h3><ul class="small" style="font-size:17.5px">
 <li><b>Two tables join 1:1</b> on customer ID: 100,000 customers, no duplicates. Churn = left 31–60 days after the observation date{c("overview")}; <b>49.6 % churned in the file.</b></li>
 <li><b>Source:</b> the same customer-ID range, 100,000-customer size and 49,562 / 50,438 churn split as the published Duke/Teradata churn-tournament sample. Customers were sampled in <b>2001</b>; real monthly churn was ≈ <b>1.8 %</b>{c("lemmens","tournament","nath")}.</li>
 <li><b>Data quality:</b> 43 of 100 fields have gaps, in four blocks that go missing together. One block (357 customers) churns 69 % — treated as a leakage risk and tested.</li>
 <li>Customer IDs follow tenure order, so they are <b>never used as a feature</b>. Documented “percentage change” fields behave like absolute changes.</li>
 <li>Usage is voice-dominated: only 13–15 % of customers have any data calls.</li></ul></div></div>
 <div class="col" style="flex:.9"><div class="card" style="margin-bottom:12px"><h3>What stays valid</h3><div class="small">Ranking quality (ROC-AUC, share of churners reached) does not depend on how many churners the sample holds.</div></div>
 <div class="card warn" style="margin-bottom:12px"><h3 style="color:#c4491b">What we re-base</h3><div class="small">Precision, counts and all money figures — to today’s churn, revenue and margin benchmarks from carrier filings.</div></div>
 <div class="card"><h3>What it means for the plan</h3><div class="small">The model must be <b>retrained and validated on Company A’s current data</b> before any decision (gate G1).</div></div></div></div>""",
 f"Sources: column definitions {c('overview')}; data provenance {c('lemmens','tournament','nath')}.", "Provenance and limits.")

slide("Risk concentrates at lifecycle moments: a cliff at month 11 and a step once the handset is about 9 months old",
 f"""<div class="cols" style="height:auto"><div class="col">{img("S02_tenure_cliff")}<div class="cap"><b>Churn jumps from 29 % at month 9 to 65 % at month 11</b> — a first-anniversary effect in this historical data. Today’s analogue is device payoff at 24–36 months: AT&amp;T cites customers reaching the end of device financing{c("att10k")}.</div></div>
 <div class="col">{img("S03_handset_gap")}<div class="cap"><b>Handsets ≥ 9 months old: 55 % vs 40 % churn;</b> the gap grows with tenure (+3 to +19 points). Whether upgrade offers <i>cause</i> retention is unproven — AT&amp;T’s CEO says less upgrading often helps churn{c("att2qcall")}.</div></div></div>
 <div class="card" style="margin-top:14px;background:#eaf2fc;border-color:#bcd5f3"><b>So what:</b> time outreach to the lifecycle windows, and treat handset age as a <i>risk signal</i> — not as a proven lever.</div>""",
 f"Sources: analysis of Company A’s data (95 % Wilson intervals{c('wilson')}); carrier statements {c('att10k')} {c('att2qcall')}.", "EDA findings 1–2.", scale=1.05)

slide("Falling usage warns of churn; high spend does not — so we rank customers by risk × value",
 f"""<div class="cols" style="height:auto"><div class="col" style="flex:1.05">{img("S04_usage_stack")}<div class="cap"><b>Usage down ≥ 20 % plus an older handset: 63 % churn vs 38 %</b> for stable usage and a newer handset (≈ 15 % of customers).</div></div>
 <div class="col" style="flex:1"><ul style="font-size:18px">
 <li><b>Churners are not the big spenders:</b> churn is 48–49 % in every revenue group except the lowest (53 %); churners hold 49 % of revenue.</li>
 <li><b>Revenue is concentrated:</b> the top 20 % of customers earn 42 % of revenue — so priority should combine risk <i>and</i> value.</li>
 <li><b>Service signals are weak:</b> care calls have no independent effect; a high dropped-call rate adds ≈ 5 points.</li>
 <li><b>No single field separates churners well:</b> the best, handset age, scores AUC 0.57. The signal is real but spread across many fields.</li>
 <li>The patterns hold in two random halves of the data and after adjusting the effects for each other.</li></ul></div></div>
 <div class="card" style="margin-top:14px;background:#eaf2fc;border-color:#bcd5f3"><b>So what:</b> use usage fade as an early-warning trigger, and rank by <i>expected value</i> (risk × value) rather than risk alone.</div>""",
 "Source: analysis of Company A’s data (notebook sections 2.3–2.9).", "EDA findings 3–5.")

slide("Our problem: rank customers by churn risk so a small retention budget reaches the right people at the right moment",
 f"""<div class="cols" style="height:auto"><div class="col" style="flex:1.25">{img("S05_decision_matrix")}<div class="cap">Six candidate problems scored 1–5 on six criteria (our judgement, each with a written rationale). The ranking holds in <b>91.5 %</b> of 10,000 random re-weightings.</div></div>
 <div class="col" style="flex:.95"><div class="card"><h3>The chosen problem</h3><div class="small" style="font-size:16.5px">
 <b>Objective:</b> cut avoidable churn within a fixed budget.<br><b>Target:</b> <i>churn</i> — an observed outcome (left 31–60 days after the observation date), not a proxy.<br><b>Task:</b> rank customers by risk (classification).<br><b>Headline metric:</b> ROC-AUC (valid on a 50/50 file); business metric: share of churners reached by the top <i>k</i> %.<br>
 <b>Not chosen:</b> demand forecasting (no dates), fraud (no labels), segmentation (no outcome), network fixes (weak signal).</div></div></div></div>
 <div class="card" style="margin-top:14px;background:#eaf2fc;border-color:#bcd5f3"><b>Why this is defensible:</b> the target is observed, one team can act on the output, and the value can be sized with sourced benchmarks — the alternatives fail on evidence, labels or quantifiability.</div>""",
 "Source: Company A’s data; decision matrix in notebook section 3.", "Problem selection.")

slide("Model design: row-by-row features, a locked test set and pre-agreed rules for choosing the model",
 f"""<div class="cols"><div class="col"><div class="card" style="margin-bottom:12px"><h3>Data and features</h3><ul class="small" style="font-size:16.5px"><li><b>80 % development / 20 % locked test</b> (20,000 customers), stratified, fixed seed; the test set is used once.</li>
 <li>Raw fields plus <b>13 engineered features</b> built only from each customer’s own row — usage vs own 3-/6-month average, handset age vs tenure, overage share, failed-call rate.</li>
 <li>The proposal model <b>excludes demographic, ethnic, area and credit-class fields</b> (fairness; costs only 0.008 AUC).</li></ul></div>
 <div class="card"><h3>Leakage controls</h3><ul class="small" style="font-size:16.5px"><li>Dropping each suspect block of fields (missing-value groups, 6-month averages, billing-adjusted totals) costs ≤ 0.003 AUC.</li><li>Performance checked in every tenure cohort (AUC 0.66–0.72).</li></ul></div></div>
 <div class="col"><div class="card" style="margin-bottom:12px"><h3>Models and baselines</h3><ul class="small" style="font-size:16.5px"><li><b>Compared:</b> logistic regression, random forest, gradient boosting{c("friedman","sklearn")} and XGBoost{c("xgb")}.</li>
 <li><b>Baselines:</b> three simple rules; handset age alone; the course tutorial’s XGBoost (accuracy 0.637){c("tutorial")}.</li>
 <li>Hyper-parameters tuned on development data only (random search, 5-fold cross-validation).</li></ul></div>
 <div class="card"><h3>Rule fixed before testing</h3><div class="small" style="font-size:16.5px">Choose the highest cross-validated ROC-AUC; if models are within 0.002, take the <b>simpler</b> one. <b>Metric:</b> ROC-AUC, not accuracy — the file is 50/50 while real churn is ≈ 1 %, so accuracy would mislead; precision is re-weighted to realistic churn{c("lemmens")}.</div></div></div></div>""",
 f"Sources: methods {c('friedman','xgb','sklearn')}; weighting for oversampled calibration data {c('lemmens')}; baseline {c('tutorial')}.", "Experimental design.")

slide("Result: gradient boosting reaches ROC-AUC 0.700 on 20,000 unseen customers — far above simple rules (0.604)",
 f"""<div class="cols"><div class="col" style="flex:1.35">{img("S06_model_scores")}</div>
 <div class="col" style="flex:1"><div class="card" style="margin-bottom:12px"><div class="small"><b>Model:</b> gradient boosting (scikit-learn)<br><b>Metric:</b> ROC-AUC<br><b>Score:</b> <span class="o" style="font-size:24px">0.700</span> (95 % CI 0.693–0.707)<br><b>Evaluated on:</b> 20,000 held-out customers, once</div></div>
 <ul style="font-size:16.5px"><li><b>What AUC means:</b> the chance that a randomly chosen churner is ranked above a randomly chosen stayer; 0.5 is a coin flip.</li>
 <li>Beats logistic regression by <b>+0.033</b> and the three rules by <b>+0.096</b> on the same customers.</li>
 <li>Development score 0.701 vs test 0.700: <b>no overfitting.</b></li>
 <li>The proposal’s model without demographic fields: <b>0.692</b>.</li>
 <li>Good for <i>ranking</i>, not for predicting individuals.</li></ul></div></div>""",
 f"Source: notebook section 4 (locked test set, 1,000 bootstrap resamples); baseline definitions {c('tutorial')}.", "Model result.")

slide("What the ranking delivers: the top 10 % of customers by risk contain about 29 % of all churners",
 f"""<div class="cols" style="height:auto"><div class="col">{img("S07_gains", "style=\"width:84%\"")}<div class="cap"><b>Top 10 % → ≈ 29 % of churners</b> (28.6 % for the no-demographics model), 2.9× a random list; three simple rules reach only 18 %. Re-based to real churn (0.9 %/month), only ≈ 3 % of those contacted would actually leave — the economics hinge on a <i>cheap</i> action.</div></div>
 <div class="col">{img("S08_drivers")}<div class="cap">Strongest drivers (association, not cause): the usage trend, handset age and tenure; orange = fields we built.</div></div></div>
 <div class="card" style="margin-top:12px;background:#eaf2fc;border-color:#bcd5f3"><b>So what:</b> the ranking is a prioritisation tool — the programme must be cheap per contact and tested, because most contacted customers would have stayed anyway.</div>""",
 "Source: notebook sections 4.7–4.8 (locked test set; shares re-weighted to realistic churn).", "Business reading of the model.", scale=1.05)

slide("Proposed solution: a monthly cycle that ranks, filters, randomises, acts and measures",
 f"""{img("S11_workflow", "style=\"width:1090px;margin:0 auto\"")}
 <div class="cols" style="margin-top:8px;height:auto"><div class="col"><div class="small" style="font-size:16px"><span class="pill">Reminder</span> approaching device payoff or promotion expiry &nbsp; <span class="pill">Check-in</span> usage fade &nbsp; <span class="pill">Trade-in info</span> older handset — all automated, ≤ $1 per contact.</div></div>
 <div class="col"><div class="small" style="font-size:16px"><b>Not in the pilot:</b> broad bill credits and device subsidies (each contact is worth at most ≈ $30). Offers stay within the customer’s wireless service{c("cfr")}; no demographic fields.</div></div></div>""",
 f"Source: design from slides 4–9; compliance rule {c('cfr')} (counsel to confirm; not legal advice).", "Operating workflow and actions.", scale=1.12)

slide("Quantified impact: zero effect loses money, the base case roughly breaks even, the optimistic case earns about $1.1M a year per million subscribers",
 f"""<div class="cols"><div class="col" style="flex:1.05">{img("S09_scenarios")}</div>
 <div class="col" style="flex:1"><table><tr><th></th><th>Cons.</th><th>Base</th><th>Opt.</th></tr>
 <tr><td>Churn cut among contacted</td><td>0 %</td><td>5 %</td><td>15 %</td></tr><tr><td>Cost per contact</td><td>$2.00</td><td>$1.00</td><td>$0.50</td></tr>
 <tr><td>Margin / horizon</td><td>35 % / 12 mo</td><td>41 % / 24 mo</td><td>48 % / 36 mo</td></tr><tr><td>Customers saved a year</td><td>0</td><td>254</td><td>763</td></tr></table>
 <ul style="font-size:15.5px;margin-top:8px"><li>List: <b>1.25 % of the base a month</b> = 150,084 contacts a year, holding 5,088 would-be churners (ranked by risk × value).</li>
 <li><b>After $100k running cost the base case is −$23k</b>; 3-year value incl. build: base −$0.46M, optimistic +$2.2M.</li>
 <li>Across 20,000 random draws of all assumptions: <b>net &gt; 0 in 48 %</b> (median −$12k).</li>
 <li>Margins are carrier EBITDA margins{c("vz10k","att10k","tmus10k")}; base effect ≈ the Orange Belgium result (churn 3.6 % vs 3.4 %){c("belgium")}; stress case reflects a field experiment where outreach <i>raised</i> churn from 6 % to 10 %{c("ascarza16")}.</li></ul></div></div>""",
 f"Sources: margins {c('vz10k','att10k','tmus10k')}; effect evidence {c('belgium')} {c('ascarza16')}; all other inputs are assumptions labelled in the notebook (section 5).", "Impact scenarios.", scale=1.08)

slide("What must be true — and how a randomised pilot finds out",
 f"""<div class="cols"><div class="col" style="flex:1">{img("S10_break_even")}<div class="cap">Break-even: churn must fall by <b>≥ 3.3 %</b> at $1 per contact (base margin and horizon; ≈ 15 % at $2 with the conservative inputs). Targeting by risk alone may not find the people who respond{c("ascarza18")}.</div></div>
 <div class="col" style="flex:1"><div class="card" style="margin-bottom:10px"><h3>Pilot</h3><div class="small" style="font-size:16px">Top 1.25 % each month for 3 months, randomised 50/50 (treated vs held-out); outcome = churn within 90 days; protocol and rule fixed in advance.</div></div>
 <table style="font-size:14.5px"><tr><th>Effect to detect</th><th>Per arm</th><th>Subscribers needed</th></tr><tr><td>10 %</td><td>13,245</td><td>≈ 706,000</td></tr><tr><td>20 %</td><td>3,155</td><td>≈ 168,000</td></tr><tr><td>5 % (≈ break-even)</td><td>54,223</td><td>≈ 2.9 million</td></tr></table>
 <div class="small" style="font-size:15.5px;margin-top:8px"><span class="b">GO</span> if the lower confidence bound of the effect ≥ break-even and cost ≤ $1 · <span class="b">EXTEND</span> once if it spans break-even · <span class="o">STOP</span> if the effect is ≤ 0 or churn rises significantly. A 100,000-subscriber operator could only detect effects above ≈ 26 %.</div></div></div>""",
 f"Sources: pilot sizing — notebook section 5 (α 5 %, power 80 %); uplift targeting {c('ascarza18')}.", "Break-even and pilot.", scale=1.08)

slide("Roadmap, KPIs and risks: four gates over about 10 months, with the downside capped",
 f"""{img("S12_roadmap", "style=\"width:840px;margin:0 auto\"")}
 <div class="cols" style="margin-top:6px;height:auto"><div class="col"><div class="card" style="padding:10px 14px"><h3 style="font-size:16px">KPIs and thresholds</h3><ul style="font-size:13.8px;margin-top:2px"><li><b>Churn cut at 90 days ≥ 3.3 %</b> (lower bound); saves per 1,000 contacts ≥ 1.1 (base 1.7)</li>
 <li><b>Cost per contact ≤ $1</b>; opt-outs ≤ 1 %; zero consent breaches</li><li>Model on current data: <b>AUC ≥ 0.65</b>, top-10 % reach ≥ 2× random (today 0.69 / 2.9×)</li><li>Fairness: contact and effect ratios 0.8–1.25 across segments</li></ul></div></div>
 <div class="col"><div class="card" style="padding:10px 14px"><h3 style="font-size:16px">Main risks → safeguard</h3><ul style="font-size:13.8px;margin-top:2px"><li>Zero or negative effect{c("belgium","ascarza16")} → randomised holdout, stop rule</li><li>2001-era model → retrain on current data (G1)</li><li>Base too small → size check at G0</li><li>Legal / fairness → no demographic fields, counsel sign-off at G0, G2</li><li>Cost creep → ≈ $30 per-contact value ceiling</li></ul></div></div></div>""",
 f"Sources: plan and thresholds are our design (assumptions marked in proposal.md); effect evidence {c('belgium')} {c('ascarza16')}.", "Roadmap, KPIs, risks.", scale=1.0)

slide("Recommendation: approve discovery and a proof of concept now; scale only if a randomised pilot clears break-even",
 f"""<div class="cols"><div class="col" style="flex:1.1"><div class="card" style="margin-bottom:12px"><h3>Decisions we ask for</h3><ul style="font-size:17.5px"><li><b>Approve Phases 0–1</b> (≈ 12 weeks; illustrative ≈ $150k): confirm Company A’s churn, ARPU, margin and subscriber count; retrain the model on current data.</li>
 <li><b>Pre-approve the pilot design</b> (gate G2) — launch only if G0 and G1 pass.</li><li><b>Agree the stop / extend / scale rule now</b>, before any result is seen (gate G3, week 44).</li></ul></div>
 <div class="card warn"><h3 style="color:#c4491b">What we do not claim</h3><ul class="small" style="font-size:15.5px"><li>That contacting at-risk customers prevents churn — no U.S. benchmark exists; the pilot measures it.</li><li>That the 2001-era patterns still hold — hence retraining on current data.</li></ul></div></div>
 <div class="col" style="flex:1"><table><tr><th>When</th><th>Next step</th><th>Done when</th></tr><tr><td>Week 2</td><td>Company A supplies churn, ARPU, margin, subscribers, channel costs</td><td>Break-even recomputed</td></tr>
 <tr><td>Week 4</td><td>G0</td><td>Go / no-go for Phase 1</td></tr><tr><td>Week 12</td><td>G1</td><td>AUC ≥ 0.65 on current data</td></tr><tr><td>Week 16</td><td>G2</td><td>Protocol and legal sign-off</td></tr><tr><td>Week 44</td><td>G3</td><td>Stop / extend / scale</td></tr></table>
 <div class="card" style="margin-top:12px"><div class="small" style="font-size:15.5px"><b>Expected value per million subscribers a year:</b> base +$77k, optimistic +$1.07M; zero effect −$0.3M if scaled blindly — <b>pilot exposure only $19–38k.</b></div></div></div></div>""",
 "Sources: proposal.md, impact_analysis.md (all figures traceable to the notebook).", "Recommendation and next steps.", scale=1.2)

# ----------------------------------------------------------------------------------------------- references slide
def refs_slide():
    items = "".join(f"<li>[{i + 1}] {html.escape(REFS[k], quote=False)}</li>" for i, k in enumerate(ORDER))
    items += f"<li>[{len(ORDER) + 1}] Generative-AI use: Chat GPT (OpenAI) assisted with analysis, code and drafting; all results were checked against the data. Conversation: {html.escape(AI_URL)}</li>"
    return f'<div class="refs"><ul style="list-style:none;padding-left:0;columns:2;column-gap:28px">{items}</ul></div>'
slide_refs_marker = len(slides)

def render() -> tuple[str, str]:
    refs_html = refs_slide()
    all_slides = slides + [dict(title="References", body=refs_html, sources="", notes="Matches the Omnicampus reference field.")]
    parts, md = [], ["# Slide content (generated by presentation/build_deck.py)\n"]
    for i, s in enumerate(all_slides, 1):
        parts.append(f'<section class="slide"><div class="bar"></div><h1>{s["title"]}</h1><div class="body">{s["body"]}</div><div class="foot">{s["sources"]}</div><div class="pg">{i} / {len(all_slides)}</div></section>')
        plain = lambda h: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()
        md += [f"## Slide {i}: {plain(s['title'])}\n", f"{plain(s['body'])[:2500]}\n", f"*Sources:* {plain(s['sources'])}\n" if s["sources"] else "", f"*Notes:* {s['notes']}\n"]
    doc_body = None
    doc = f'<!doctype html><html><head><meta charset="utf-8"><title>{ACCOUNT}</title><style>{CSS}</style></head><body>{"".join(parts)}</body></html>'
    doc = doc.replace(" %", "&nbsp;%")
    return doc, "\n".join(md)

if __name__ == "__main__":
    doc, md = render()
    (HERE / "slides.html").write_text(doc, encoding="utf8"); (HERE / "slide_content.md").write_text(md, encoding="utf8")
    refs = [REFS[k] for k in ORDER] + [f"Generative-AI use: Chat GPT (OpenAI). Conversation: {AI_URL}"]
    (HERE / "references_omnicampus.txt").write_text("\n".join(refs), encoding="utf8")
    pdf = HERE / f"{ACCOUNT}.pdf"
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files", "--no-pdf-header-footer", f"--print-to-pdf={pdf}", f"file://{HERE / 'slides.html'}"], check=True, capture_output=True, timeout=180)
    print("slides:", len(slides) + 1, "| references:", len(ORDER) + 1, "| pdf:", pdf, f"{pdf.stat().st_size/1e6:.2f} MB")
