"""Shared helpers for the Company A analysis notebooks.

All paths are relative to the project root (``Final Assignment/``); the root is located
from this file's position, so notebooks run regardless of the working directory.
Source data are read-only: nothing in this module writes to ``telecom/``.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "telecom"
FIG_DIR = ROOT / "outputs" / "figures"
TAB_DIR = ROOT / "outputs" / "tables"
SEED = 42

# Palette validated with the dataviz skill's validate_palette (blue/orange/aqua: all gates pass).
STAYED = "#2a78d6"    # categorical slot 1
CHURNED = "#eb6834"   # categorical slot 2
ACCENT = "#1baf7a"    # categorical slot 3 (below 3:1 contrast on light: always direct-labelled)
INK, INK2, GRID, SURFACE = "#0b0b0b", "#52514e", "#e3e2de", "#fcfcfb"
BLUE_SEQ = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]
DIV_NEG, DIV_MID, DIV_POS = "#2a78d6", "#f0efec", "#e34948"


def load_merged() -> pd.DataFrame:
    """Load Client + Record exactly as in the official tutorial and join 1:1 on Customer_ID.

    Raises if the key is not unique/complete, so a silent many-to-many join can never occur.
    """
    client_path, record_path = DATA_DIR / "Client.csv", DATA_DIR / "Record.csv"
    for p in (client_path, record_path):
        if not p.exists():
            raise FileNotFoundError(f"Missing source file: {p}")
    client, record = pd.read_csv(client_path), pd.read_csv(record_path)
    df = record.merge(client, on="Customer_ID", how="inner", validate="one_to_one")
    if len(df) != len(client) or len(df) != len(record):
        raise ValueError(f"Join changed row count: client={len(client)} record={len(record)} merged={len(df)}")
    return df


def wilson_ci(successes: np.ndarray | pd.Series, n: np.ndarray | pd.Series, z: float = 1.96):
    """Wilson score interval for a binomial proportion (vectorised). Returns (low, high)."""
    s, n = np.asarray(successes, dtype=float), np.asarray(n, dtype=float)
    p = np.divide(s, n, out=np.full_like(s, np.nan), where=n > 0)
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return centre - half, centre + half


def churn_by(df: pd.DataFrame, by, target: str = "churn", min_n: int = 1) -> pd.DataFrame:
    """Churn rate with Wilson 95 % CI per group of ``by`` (a column name, Series or list)."""
    g = df.groupby(by, observed=True, dropna=False)[target].agg(n="size", churned="sum")
    g = g[g.n >= min_n].copy()
    g["rate"] = g.churned / g.n
    g["lo"], g["hi"] = wilson_ci(g.churned, g.n)
    return g


def cramers_v(x: pd.Series, y: pd.Series) -> tuple[float, float, int]:
    """Cramér's V (bias-corrected), chi-square p-value and dof for two categorical Series (NaN is a level)."""
    from scipy.stats import chi2_contingency

    tab = pd.crosstab(x.fillna("<NaN>"), y)
    chi2, p, dof, _ = chi2_contingency(tab, correction=False)
    n = tab.to_numpy().sum()
    phi2 = chi2 / n
    r, k = tab.shape
    phi2c = max(0.0, phi2 - (k - 1) * (r - 1) / (n - 1))
    rc, kc = r - (r - 1) ** 2 / (n - 1), k - (k - 1) ** 2 / (n - 1)
    return float(np.sqrt(phi2c / max(1e-12, min(kc - 1, rc - 1)))), float(p), int(dof)


def single_feature_auc(x: pd.Series, y: pd.Series) -> float:
    """Rank-based ROC-AUC of one numeric feature for y (NaN rows dropped). 0.5 = no signal.

    Reported as max(AUC, 1-AUC) is *not* applied: the sign tells the direction (>0.5 = higher value, more churn).
    """
    from scipy.stats import rankdata

    m = x.notna()
    xr, yy = rankdata(x[m]), y[m].to_numpy()
    n1, n0 = yy.sum(), (1 - yy).sum()
    if n1 == 0 or n0 == 0:
        return float("nan")
    return float((xr[yy == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def style_axes() -> None:
    """Apply the project's plotting style (recessive grid, thin marks, text in ink tokens)."""
    import matplotlib as mpl

    mpl.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
        "text.color": INK, "axes.titlecolor": INK, "axes.titleweight": "bold", "axes.titlesize": 12,
        "axes.titlelocation": "left", "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
        "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
        "font.size": 10, "legend.frameon": False, "text.parse_math": False, "lines.linewidth": 2.0, "figure.dpi": 110, "savefig.dpi": 150,
    })


def save_fig(fig, name: str) -> Path:
    """Save a figure to outputs/figures/<name>.png (tight bbox) and return the path."""
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    path = FIG_DIR / f"{name}.png"
    fig.savefig(path, bbox_inches="tight")
    return path


def save_table(df: pd.DataFrame, name: str, index: bool = True) -> Path:
    """Save a table to outputs/tables/<name>.csv and return the path."""
    TAB_DIR.mkdir(parents=True, exist_ok=True)
    path = TAB_DIR / f"{name}.csv"
    df.to_csv(path, index=index)
    return path


def rate_bars(ax, g: pd.DataFrame, labels=None, colors=None, base: float | None = None, label_fmt="{:.0%}",
              annotate_n: bool = True, ylim=(0, 0.8)):
    """Draw churn-rate bars (thin, baseline-anchored) with Wilson CI whiskers and direct value labels.

    ``g`` is the output of :func:`churn_by`. ``base`` draws a dashed reference line (e.g. the overall rate).
    """
    x = np.arange(len(g))
    labels = labels if labels is not None else [str(i) for i in g.index]
    colors = colors if colors is not None else [STAYED] * len(g)
    ax.bar(x, g.rate, width=0.62, color=colors, zorder=3)
    ax.errorbar(x, g.rate, yerr=[g.rate - g.lo, g.hi - g.rate], fmt="none", ecolor=INK2, elinewidth=1, capsize=2.5, zorder=4)
    for xi, (r, n, hi) in enumerate(zip(g.rate, g.n, g.hi)):
        ax.text(xi, hi + 0.012, label_fmt.format(r), ha="center", va="bottom", fontsize=9, color=INK, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels([f"{l}\nn={int(n):,}" if annotate_n else l for l, n in zip(labels, g.n)], fontsize=8.5)
    ax.set_ylim(*ylim)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    ax.grid(axis="x", visible=False)
    if base is not None:
        ax.axhline(base, color=INK2, lw=1, ls=(0, (4, 3)), zorder=2, label=f"sample average {base:.1%}")
        ax.legend(loc="upper right", fontsize=8.5, handlelength=2.2)
    return ax


def title_block(fig, title: str, subtitle: str, y: float | None = None):
    """Takeaway title (bold, left) and a grey subtitle line, anchored just above the top-left axes.

    ``y`` is accepted for backward compatibility and ignored.
    """
    ax = min(fig.axes, key=lambda a: (-a.get_position().y1, a.get_position().x0))
    ax.annotate(subtitle, xy=(0, 1), xycoords="axes fraction", xytext=(0, 7), textcoords="offset points",
                ha="left", va="bottom", fontsize=9, color=INK2, annotation_clip=False)
    ax.annotate(title, xy=(0, 1), xycoords="axes fraction", xytext=(0, 24), textcoords="offset points",
                ha="left", va="bottom", fontsize=13, fontweight="bold", color=INK, annotation_clip=False)


def load_column_dictionary() -> pd.DataFrame:
    """Parse the official column dictionary table from the Dataset Overview .docx (stdlib only, read-only).

    Returns a DataFrame with columns ``column`` and ``description``. Three rows carry the literal text "NaN"
    in the source document (undocumented columns); they are kept as-is.
    """
    import html
    import re
    import zipfile

    path = ROOT / "ENG_Company _A_ Dataset Overview.docx"
    if not path.exists():
        raise FileNotFoundError(f"Missing source document: {path}")
    xml = zipfile.ZipFile(path).read("word/document.xml").decode("utf8")
    rows = re.findall(r"<w:tr[ >].*?</w:tr>", xml, flags=re.S)
    parsed = []
    for r in rows:
        cells = re.findall(r"<w:tc>.*?</w:tc>", r, flags=re.S)
        parsed.append([html.unescape("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", c))).strip() for c in cells])
    if not parsed or any(len(r) != 2 for r in parsed):
        raise ValueError("Unexpected structure in the column-dictionary table")
    return pd.DataFrame(parsed[1:], columns=["column", "description"])


COLUMN_GROUPS = {
    "key": ["Customer_ID"], "target": ["churn"],
    "revenue_billing": ["rev_Mean", "totmrc_Mean", "ovrrev_Mean", "vceovr_Mean", "datovr_Mean", "totrev", "adjrev",
                        "avgrev", "avg3rev", "avg6rev", "change_rev"],
    "voice_usage": ["mou_Mean", "ovrmou_Mean", "plcd_vce_Mean", "recv_vce_Mean", "comp_vce_Mean", "mou_cvce_Mean",
                    "mou_rvce_Mean", "owylis_vce_Mean", "mouowylisv_Mean", "iwylis_vce_Mean", "mouiwylisv_Mean",
                    "peak_vce_Mean", "mou_peav_Mean", "opk_vce_Mean", "mou_opkv_Mean", "attempt_Mean", "complete_Mean",
                    "inonemin_Mean", "threeway_Mean", "callfwdv_Mean", "callwait_Mean", "da_Mean", "roam_Mean",
                    "change_mou"],
    "data_sms_usage": ["plcd_dat_Mean", "comp_dat_Mean", "mou_cdat_Mean", "peak_dat_Mean", "mou_pead_Mean",
                       "opk_dat_Mean", "mou_opkd_Mean", "recv_sms_Mean"],
    "call_quality": ["drop_vce_Mean", "drop_dat_Mean", "blck_vce_Mean", "blck_dat_Mean", "unan_vce_Mean",
                     "unan_dat_Mean", "drop_blk_Mean"],
    "customer_care": ["custcare_Mean", "ccrndmou_Mean", "cc_mou_Mean"],
    "lifetime_and_trend": ["totcalls", "totmou", "adjmou", "adjqty", "avgmou", "avgqty", "avg3mou", "avg3qty",
                           "avg6mou", "avg6qty"],
    "tenure_account": ["months", "uniqsubs", "actvsubs", "new_cell", "crclscod", "asl_flag"],
    "handset": ["eqpdays", "hnd_price", "phones", "models", "hnd_webcap", "dualband", "refurb_new"],
    "demographic_household": ["prizm_social_one", "truck", "rv", "ownrent", "lor", "dwlltype", "marital", "adults",
                              "infobase", "income", "numbcars", "HHstatin", "dwllsize", "forgntvl", "ethnic", "kid0_2",
                              "kid3_5", "kid6_10", "kid11_15", "kid16_17", "creditcd"],
    "geography": ["area"],
}
GROUP_OF = {c: g for g, cols in COLUMN_GROUPS.items() for c in cols}
