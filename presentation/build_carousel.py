"""Build the Final Assignment LinkedIn carousel (HTML -> PDF) in the same style as the 15-slide deck.

All numbers come from the stage documents (eda_findings.md, problem_selection.md, modeling_results.md, impact_analysis.md,
proposal.md). Figures are the deck's own slide images in outputs/figures/slides/. Run:
    python3 presentation/build_carousel.py        (needs Google Chrome for the PDF step)
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE: Path = Path(__file__).resolve().parent
FIG: str = "../outputs/figures/slides"  # relative to carousel.html
HTML_PATH: Path = HERE / "carousel.html"
PDF_PATH: Path = HERE / "GCI_World_2026_Final_Assignment_Carousel.pdf"
REPO = "github.com/Mabdullahatif/Telecom-Churn-Retention-GCI-2026"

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
.cols { display: flex; gap: 28px }
.col { flex: 1; min-width: 0 }
.col > .card, .step > .card { height: 100% }
.card { border: 1px solid #e3e2de; border-radius: 10px; padding: 14px 18px; background: #fcfcfb }
.card h3 { margin: 0 0 6px 0; font-size: 21px; color: #1c5cab }
ul { margin: 6px 0 0 0; padding-left: 22px } li { margin: 0 0 7px 0 }
img { display: block; max-width: 100% }
.cap { font-size: 18px; color: #26261f; margin-top: 6px }
.big { font-size: 74px; font-weight: 800; color: #eb6834; line-height: 1 }
.tile { text-align: center; padding: 46px 10px }
.small { font-size: 17.5px } .tiny { font-size: 13.5px; color: #52514e }
table { border-collapse: collapse; width: 100%; font-size: 17.5px } th, td { padding: 6px 8px; text-align: left; border-bottom: 1px solid #e3e2de; vertical-align: top } th { color: #1c5cab; font-weight: 700 }
.o { color: #c4491b; font-weight: 700 } .b { color: #1c5cab; font-weight: 700 }
.pill { display: inline-block; padding: 2px 10px; border-radius: 12px; background: #eaf2fc; color: #1c5cab; font-weight: 700; font-size: 15px; margin-right: 6px }
.warn { background: #fdf0ea; border-color: #f2c5b0 }
"""

SLIDES: list[tuple[str, str, str]] = []  # (title, body html, footer)


def add(title: str, body: str, foot: str = "") -> None:
    SLIDES.append((title, body, foot))


add(
    "Keep the customers worth keeping, and prove it before scaling",
    """<div style="font-size:26.7px;color:#26261f;margin-top:-6px">Lifecycle-triggered retention for an anonymous U.S. wireless operator · GCI World 2026 Final Assignment</div>
 <div class="cols" style="margin-top:44px">
  <div class="col"><div class="card tile"><div class="big">0.70</div><div style="margin-top:16px;font-size:22px"><b>ROC-AUC</b> on 20,000 unseen customers</div></div></div>
  <div class="col"><div class="card tile"><div class="big">29.5%</div><div style="margin-top:16px;font-size:22px"><b>of churners</b> in the top 10% by risk (2.9x a random list)</div></div></div>
  <div class="col"><div class="card tile"><div class="big" style="color:#2a78d6">≈ $1</div><div style="margin-top:16px;font-size:22px"><b>per contact</b> and a churn cut above 3.3% to break even</div></div></div>
 </div>
 <div class="card" style="margin-top:44px;padding:22px 30px"><span style="font-size:23px">A model can rank who is likely to leave. Whether contacting them pays is a separate question that the data cannot answer. So the recommendation is a gated, randomised pilot, not a roll-out.</span></div>""",
    "Muhammad Abdullah Atif · GCI World 2026 · Matsuo-Iwasawa Lab, University of Tokyo",
)

add(
    "The data: 100,000 customers, and what it cannot tell us",
    """<div class="cols">
 <div class="col"><div class="card" style="padding:20px 26px"><h3 style="font-size:24px">What we had</h3><ul style="font-size:23px">
  <li><b>100,000 customers</b>, about 100 columns, one row per customer (Client and Record files joined 1:1).</li>
  <li>Billing, usage, handset, tenure and household fields.</li>
  <li><b>Target:</b> <code>churn</code>, meaning the customer left 31 to 60 days after the observation date. An observed outcome, not a proxy.</li>
  <li>Evaluation: a locked 20% test set, plus 5-fold CV for model choice.</li></ul></div></div>
 <div class="col"><div class="card warn" style="padding:20px 26px"><h3 style="font-size:24px;color:#c4491b">What shaped the proposal</h3><ul style="font-size:23px">
  <li><b>No dates, and no cost, offer or contact history.</b> So no way to say what a retention action would actually cause.</li>
  <li>The file is <b>49.6% churners</b>. That is a sample rate, not a market rate. Real monthly churn is about <b>0.9%</b>.</li>
  <li>The sample is oversampled and likely dated, so any model must be re-validated on current data before use.</li></ul></div></div>
</div>""",
    "Source: analysis/01_data_audit.ipynb and the project's data-audit write-up. Market churn: AT&T, Verizon and T-Mobile filings cited in the deck's reference list.",
)

add(
    "Churn is not random: it clusters around lifecycle moments",
    f"""<div class="cols">
 <div class="col" style="flex:1.3"><div class="card" style="padding:10px"><img src="{FIG}/S02_tenure_cliff.png" alt="Churn by tenure"/></div></div>
 <div class="col"><div class="card"><h3>Where risk concentrates</h3><ul style="font-size:20px">
  <li><b>Tenure:</b> churn jumps from 29% at month 9 to <b class="o">65% at month 11</b>.</li>
  <li><b>Handset age:</b> 54.8% churn at 270+ days vs 39.8% below.</li>
  <li><b>Fading usage + old handset:</b> 62.9% vs 38.1% for stable usage and a newer handset.</li>
  <li><b>Small plan + heavy overage:</b> 60.2% churn.</li></ul></div></div>
</div>""",
    "Churn rates are comparisons inside the 49.6% sample and are observational: they show where churn concentrates, not what would change it. Source: eda_findings.md.",
)

add(
    "Choosing the problem: lifecycle retention scored highest, and stayed first",
    """<div class="cols">
 <div class="col" style="flex:1.5"><table style="font-size:19.5px">
  <tr><th>Candidate problem</th><th>Score (of 5)</th></tr>
  <tr><td class="o"><b>Lifecycle retention targeting</b></td><td class="o"><b>3.85</b></td></tr>
  <tr><td>Handset-refresh programme only</td><td>3.25</td></tr>
  <tr><td>Plan right-sizing / bill shock</td><td>2.85</td></tr>
  <tr><td>Value-based budget allocation alone</td><td>2.65</td></tr>
  <tr><td>Behavioural segmentation</td><td>2.50</td></tr>
  <tr><td>Network quality / care</td><td>2.15</td></tr></table></div>
 <div class="col"><div class="card"><h3>Why it held up</h3><ul style="font-size:20px">
  <li>First under every leave-one-criterion-out run.</li>
  <li>First in <b>91.5%</b> of 10,000 random-weight perturbations.</li>
  <li>Usage forecasting, fraud detection and upsell were <b>screened out</b>: no timestamps, no fraud labels, no price or offer data.</li></ul></div></div>
</div>
<div class="card warn" style="margin-top:24px;padding:16px 24px"><span style="font-size:20px"><b>Honest caveat:</b> the scores are my judgement with written rationales. The sensitivity test shows the ranking is stable, not that the scores are right.</span></div>""",
    "Weights: market evidence .20, target .15, actionability .20, measurability .15, quantifiability .15, feasibility .15. Source: problem_selection.md.",
)

add(
    "The model finds a thin slice of customers worth contacting",
    f"""<div class="cols">
 <div class="col" style="flex:1.05"><div class="card" style="padding:10px"><img src="{FIG}/S07_gains.png" alt="Share of churners reached"/></div></div>
 <div class="col"><div class="card"><h3>Test-set ROC-AUC (20,000 customers)</h3>
  <table style="font-size:19px">
   <tr><td><b>Gradient boosting (selected)</b></td><td class="o"><b>0.700</b></td></tr>
   <tr><td>XGBoost</td><td>0.700</td></tr>
   <tr><td>Logistic regression</td><td>0.667</td></tr>
   <tr><td>Three-rule score</td><td>0.604</td></tr>
   <tr><td>Handset age alone</td><td>0.571</td></tr></table>
  <div style="margin-top:12px;font-size:19px">Top 10% by risk reaches <b>29.5%</b> of churners, against 18.1% for a hand-written three-rule score. The version proposed for deployment <b>drops demographic, area and credit fields</b>: AUC 0.692, 28.6%.</div></div></div>
</div>""",
    "Gradient boosting = scikit-learn HistGradientBoostingClassifier, 95% CI 0.693 to 0.707. Seed 42. Selection rule fixed before the test set was scored. Source: modeling_results.md.",
)

add(
    "A good ranking is not yet a business case",
    f"""<div class="cols">
 <div class="col" style="flex:1"><div class="card" style="padding:10px"><img src="{FIG}/S10_break_even.png" alt="Break-even map"/></div></div>
 <div class="col" style="flex:1"><div class="card"><h3>Annual net value per 1M subscribers</h3>
  <table style="font-size:18.5px">
   <tr><th></th><th>Churn cut</th><th>Cost / contact</th><th>Net</th></tr>
   <tr><td>Conservative</td><td>0%</td><td>$2.00</td><td class="o">-$300k</td></tr>
   <tr><td>Base</td><td>5%</td><td>$1.00</td><td class="b">+$77k</td></tr>
   <tr><td>Optimistic</td><td>15%</td><td>$0.50</td><td class="b">+$1,069k</td></tr>
   <tr><td>Backfire</td><td>-10%</td><td>$1.00</td><td class="o">-$605k</td></tr></table>
  <div style="margin-top:12px;font-size:19px">At about 0.9% monthly churn only roughly <b>3 in 100</b> contacted customers would have left. Break-even needs a cost of <b>$1 or less</b> and a churn cut above <b>3.3%</b>. Across all assumptions at once, <b>P(net &gt; 0) = 48%</b>.</div></div></div>
</div>""",
    "The effect size is an assumption: no benchmark exists for a U.S. wireless retention action. Net is before running costs; the base case is about -$23k after them. Source: impact_analysis.md.",
)

add(
    "The proposal: a gated pilot that measures the effect before anything scales",
    f"""<div class="card" style="padding:10px;width:1000px;margin:0 auto"><img src="{FIG}/S12_roadmap.png" alt="Roadmap and gates"/></div>
<div class="cols" style="margin-top:16px">
 <div class="col"><div class="card"><h3>The pilot</h3><div style="font-size:18.5px">Each month for three months, the top ≈ 1.25% of customers by risk × value are randomised 50/50 into treated and held-out. Outcome: churn within 90 days.</div></div></div>
 <div class="col"><div class="card"><h3>Cheap, automated actions</h3><div style="font-size:18.5px">Renewal reminder, usage-fade check-in, trade-in information. Target ≤ $1 per contact; no broad credits or device subsidies.</div></div></div>
 <div class="col"><div class="card"><h3>Scale only if</h3><div style="font-size:18.5px">The lower 95% bound of the measured effect beats break-even. Stop if the effect is zero or churn rises.</div></div></div>
</div>""",
    "Decision (G3) at week 44, about 10 months. Illustrative budget about $400k one-off and $100k a year to run; replace with a delivery quote. Source: proposal.md.",
)

add(
    "What I'm taking away",
    f"""<div class="cols">
 <div class="col"><div class="card"><h3>Say what the data cannot say</h3><div style="font-size:23px">No dates and no offer history meant no causal claim. Naming that limit early shaped a more honest proposal.</div></div></div>
 <div class="col"><div class="card"><h3>A ranking is not a decision</h3><div style="font-size:23px">An AUC of 0.70 is useful. Whether it pays depends on cost per contact and an effect nobody has measured.</div></div></div>
 <div class="col"><div class="card"><h3>Design the test first</h3><div style="font-size:23px">When the key number is unknown, the best recommendation can be a small experiment with a stop rule.</div></div></div>
</div>
<div class="card" style="margin-top:30px;padding:20px 28px"><span style="font-size:24px"><b>Notebooks, deck and write-ups:</b> <span class="b">{REPO}</span></span></div>""",
    "Thank you to the GCI World team, Matsuo-Iwasawa Lab, instructors and TAs. The dataset is course-provided and not redistributed.",
)


def render_html() -> str:
    n = len(SLIDES)
    parts: list[str] = []
    for i, (title, body, foot) in enumerate(SLIDES, start=1):
        parts.append(
            f'<section class="slide"><div class="bar"></div><h1>{title}</h1><div class="body">{body}</div>'
            f'<div class="foot">{foot}</div><div class="pg">{i} / {n}</div></section>'
        )
    return f'<!doctype html><html><head><meta charset="utf-8"><title>GCI World 2026 Final Assignment</title><style>{CSS}</style></head><body>{"".join(parts)}</body></html>'


def main() -> int:
    try:
        HTML_PATH.write_text(render_html(), encoding="utf-8")
        subprocess.run(
            ["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--allow-file-access-from-files",
             "--no-pdf-header-footer", f"--print-to-pdf={PDF_PATH}", f"file://{HTML_PATH}"],
            check=True, capture_output=True, timeout=120,
        )
    except FileNotFoundError as exc:
        print(f"ERROR: required tool or file not found: {exc}", file=sys.stderr)
        return 1
    except subprocess.CalledProcessError as exc:
        print(f"ERROR: Chrome failed to render the PDF: {exc.stderr.decode(errors='replace')[:500]}", file=sys.stderr)
        return 1
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(f"ERROR: build failed: {exc}", file=sys.stderr)
        return 1
    print(f"Wrote {PDF_PATH} ({PDF_PATH.stat().st_size / 1e6:.2f} MB, {len(SLIDES)} slides)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
