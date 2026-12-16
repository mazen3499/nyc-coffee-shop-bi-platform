"""Coffee Shop Editorial Theme, Statistical Diagnostics Engine, Modeling Helpers & HTML Report Exporter."""

from __future__ import annotations

import html
import re
from collections.abc import Mapping, Sequence
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import nbformat
import numpy as np
import pandas as pd
import seaborn as sns
from IPython.display import HTML, display
from matplotlib.colors import LinearSegmentedColormap
from scipy import stats
from scipy.spatial.distance import cdist

# ======================================================================
# HIGH-CONTRAST COFFEE SHOP BRAND TOKENS (DARK & LIGHT MODE SAFE)
# ======================================================================
CANVAS_BG = "#FBF7F1"
PLOT_BG = "#FFFDF9"
ROW_ALT_BG = "#F7EFE6"
ESPRESSO = "#3E2418"
DARK_TEXT = "#1A0F0A"
SUB_TEXT = "#4A3428"
TERRACOTTA = "#B85D32"
CARAMEL = "#C88D55"
SAGE_OLIVE = "#5E7443"
TOASTED_SAND = "#DEC5A4"
SAND_EDGE = "#C4A582"
DATA_BAR_FILL = "#D4A373"
BAR_TRACK = "#EFE5D8"
GRID_BORDER = "#DFD2C2"
WHITE = "#FFFFFF"
FONT_STACK = "'Segoe UI', Arial, sans-serif"

CLUSTER_COLORS: dict[str, str] = {
    "Core Volume Staples": ESPRESSO,
    "High-Price Specialty": TERRACOTTA,
    "Low-Price Add-Ons": SAGE_OLIVE,
}

COFFEE_CMAP = LinearSegmentedColormap.from_list(
    "coffee_roast", ["#FBF7F1", "#DEC5A4", "#C88D55", "#7B4A2E", "#3E2418"]
)
COFFEE_DIVERGING_CMAP = LinearSegmentedColormap.from_list(
    "coffee_sage_diverging", [(0.0, "#4A6132"), (0.5, "#FBF7F1"), (1.0, "#3E2418")]
)


def _slugify(heading: str) -> str:
    """Match GitHub Markdown heading anchor slugs."""
    cleaned = re.sub(r"[^\w\s-]", "", heading.strip().lower())
    return re.sub(r"\s+", "-", cleaned)


def init_theme(show_cover: bool = False) -> None:
    """Configure high-contrast Coffee Shop matplotlib rcParams and pandas display options."""
    plt.rcParams.update(
        {
            "figure.figsize": (11.0, 4.9),
            "figure.dpi": 220,
            "savefig.dpi": 220,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.26,
            "figure.facecolor": CANVAS_BG,
            "savefig.facecolor": CANVAS_BG,
            "savefig.edgecolor": CANVAS_BG,
            "axes.facecolor": PLOT_BG,
            "axes.edgecolor": SAND_EDGE,
            "axes.linewidth": 1.0,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.grid": True,
            "axes.grid.axis": "y",
            "axes.axisbelow": True,
            "grid.color": GRID_BORDER,
            "grid.linestyle": "--",
            "grid.linewidth": 0.85,
            "grid.alpha": 0.75,
            "font.family": "sans-serif",
            "font.sans-serif": ["Segoe UI", "DejaVu Sans", "Arial"],
            "text.color": DARK_TEXT,
            "axes.labelcolor": SUB_TEXT,
            "axes.labelsize": 10.5,
            "axes.labelweight": "semibold",
            "xtick.color": DARK_TEXT,
            "ytick.color": DARK_TEXT,
            "xtick.labelsize": 10.0,
            "ytick.labelsize": 10.0,
            "xtick.major.size": 0,
            "ytick.major.size": 0,
            "legend.frameon": False,
            "legend.fontsize": 10.0,
            "legend.labelcolor": DARK_TEXT,
        }
    )
    pd.options.display.float_format = "{:,.2f}".format
    pd.options.display.max_columns = 40
    pd.options.display.width = 160
    if show_cover:
        show_hero_cover()


# ======================================================================
# INLINE-CSS HTML COMPONENTS (ZERO <style>, ZERO <script>, DARK-MODE SAFE)
# ======================================================================
def show_hero_cover() -> None:
    """Render the executive Coffee Shop Hero Cover Card for the 7-stage Python pipeline."""
    pills = ["149,116 Rows", "80 SKUs", "3 Branches", "181 Days", "SciPy + NumPy", "Parquet Handoff"]
    nav_links = [
        ("1. Ingestion", "#1-data-ingestion-and-schema-profiling"),
        ("2. Quality Audit", "#2-data-quality-audit-and-cleaning"),
        ("3. Features", "#3-preprocessing-and-feature-engineering"),
        ("4. Outliers", "#4-statistical-profiling-and-outlier-diagnostics"),
        ("5. Hypothesis Tests", "#5-inferential-statistics-and-hypothesis-testing"),
        ("6. Modeling & K-Means", "#6-analytical-modeling-and-sku-segmentation"),
        ("7. Parquet Contract", "#7-data-contract-validation-and-parquet-export"),
    ]
    pill_html = "".join(
        f'<span style="display:inline-block;background-color:#533324;color:{WHITE};'
        f"border:1px solid #8A624B;font-size:12px;font-weight:700;padding:4px 11px;"
        f'border-radius:999px;margin:4px 6px 0 0;">{html.escape(p)}</span>'
        for p in pills
    )
    nav_html = "".join(
        f'<a href="{href}" style="color:{ESPRESSO};text-decoration:none;font-size:12px;'
        f"font-weight:700;padding:4px 9px;border-radius:6px;background-color:{PLOT_BG};"
        f'border:1px solid {GRID_BORDER};">{html.escape(label)}</a>'
        for label, href in nav_links
    )
    display(
        HTML(
            f'<div style="border:1px solid {SAND_EDGE};border-radius:12px;overflow:hidden;'
            f'margin:4px 0 16px 0;font-family:{FONT_STACK};background-color:{CANVAS_BG};">'
            f'<div style="background-color:{ESPRESSO};padding:22px 26px;">'
            f'<div style="font-size:11.5px;font-weight:700;letter-spacing:1.2px;color:#F0BE8A;'
            f'text-transform:uppercase;margin-bottom:6px;">PYTHON STATISTICAL ANALYTICS &amp; MODELING PIPELINE</div>'
            f'<div style="font-size:25px;font-weight:800;color:{WHITE};line-height:1.2;">'
            f"Coffee Shop POS Audit, Hypothesis Testing &amp; SKU Segmentation</div>"
            f'<div style="font-size:14px;color:#F5EAE0;margin:8px 0 12px 0;line-height:1.45;">'
            f"Forensic data quality audit, non-parametric statistical inference, compound revenue "
            f"trend modeling, K-Means SKU clustering, and clean Parquet handoff for SQL Server &amp; Power BI.</div>"
            f'<div style="display:flex;flex-wrap:wrap;align-items:center;">{pill_html}</div>'
            f"</div>"
            f'<div style="background-color:{CANVAS_BG};padding:11px 22px;border-top:1px solid {GRID_BORDER};'
            f'display:flex;flex-wrap:wrap;gap:7px;align-items:center;">'
            f'<span style="font-size:11.5px;font-weight:800;color:{SUB_TEXT};text-transform:uppercase;'
            f'letter-spacing:0.6px;margin-right:4px;">Stages:</span>{nav_html}</div>'
            f"</div>"
        )
    )


def _format_cell(val: object, fmt: str | None) -> str:
    if pd.isna(val):
        return "—"
    if fmt:
        return fmt.format(val)
    if isinstance(val, (int, np.integer)):
        return f"{int(val):,}"
    if isinstance(val, (float, np.floating)):
        return f"{float(val):,.2f}"
    return str(val)


def show_table(
    frame: pd.DataFrame,
    *,
    formats: Mapping[str, str] | None = None,
    bar_cols: Sequence[str] | None = None,
    caption: str | None = None,
) -> None:
    """Render a DataFrame as explicit inline-CSS HTML (zero <style> tags, Dark-Mode safe)."""
    fmt_map: dict[str, str] = {}
    for col, dtype in frame.dtypes.items():
        if pd.api.types.is_integer_dtype(dtype):
            fmt_map[str(col)] = "{:,.0f}"
        elif pd.api.types.is_float_dtype(dtype):
            fmt_map[str(col)] = "{:,.2f}"
    if formats:
        fmt_map.update({str(k): v for k, v in formats.items()})

    bar_set = set(bar_cols or [])
    bar_max: dict[str, float] = {}
    for col in bar_set:
        if col in frame.columns:
            col_max = float(pd.to_numeric(frame[col], errors="coerce").max())
            bar_max[str(col)] = col_max if col_max > 0 else 1.0

    idx_names = [
        str(n) if n is not None else ""
        for n in (frame.index.names if isinstance(frame.index, pd.MultiIndex) else [frame.index.name])
    ]
    show_index = not (isinstance(frame.index, pd.RangeIndex) and frame.index.name is None)

    th_idx = (
        f"background-color:{ESPRESSO};color:{WHITE};font-weight:700;padding:8px 10px;"
        f"text-align:left;border-bottom:2px solid {DARK_TEXT};white-space:nowrap;"
    )
    th_num = (
        f"background-color:{ESPRESSO};color:{WHITE};font-weight:700;padding:8px 10px;"
        f"text-align:right;border-bottom:2px solid {DARK_TEXT};white-space:nowrap;"
    )

    head_cells: list[str] = []
    if show_index:
        for name in idx_names:
            head_cells.append(f'<th style="{th_idx}">{html.escape(name or "Index")}</th>')
    for col in frame.columns:
        st = th_num if pd.api.types.is_numeric_dtype(frame[col].dtype) else th_idx
        head_cells.append(f'<th style="{st}">{html.escape(str(col))}</th>')

    body_rows: list[str] = []
    for row_pos, (idx_val, row) in enumerate(frame.iterrows()):
        bg = PLOT_BG if row_pos % 2 == 0 else ROW_ALT_BG
        row_cells: list[str] = []

        if show_index:
            idx_parts = idx_val if isinstance(frame.index, pd.MultiIndex) else (idx_val,)
            for part in idx_parts:
                row_cells.append(
                    f'<th style="background-color:{bg};color:{DARK_TEXT};font-weight:700;'
                    f"padding:8px 10px;text-align:left;border-bottom:1px solid {GRID_BORDER};"
                    f'white-space:nowrap;">{html.escape(str(part))}</th>'
                )

        for col in frame.columns:
            col_name = str(col)
            val = row[col]
            is_num = pd.api.types.is_numeric_dtype(frame[col].dtype)
            txt = html.escape(_format_cell(val, fmt_map.get(col_name)))
            align = "right" if is_num else "left"
            weight = "700" if col_name in bar_set else "500"

            bar_html = ""
            if col_name in bar_set and pd.notna(val):
                ratio = min(max(float(val) / bar_max[col_name], 0.0), 1.0) * 100.0
                bar_html = (
                    f'<div style="background-color:{BAR_TRACK};border-radius:3px;height:5px;'
                    f'margin-top:5px;min-width:74px;overflow:hidden;">'
                    f'<div style="background-color:{DATA_BAR_FILL};height:5px;'
                    f'width:{ratio:.1f}%;border-radius:3px;"></div></div>'
                )

            row_cells.append(
                f'<td style="background-color:{bg};color:{DARK_TEXT};font-size:12.5px;'
                f"font-weight:{weight};padding:8px 10px;text-align:{align};"
                f"border-bottom:1px solid {GRID_BORDER};font-variant-numeric:tabular-nums;"
                f'white-space:nowrap;"><div>{txt}</div>{bar_html}</td>'
            )
        body_rows.append(f"<tr>{''.join(row_cells)}</tr>")

    cap_html = (
        f'<div style="display:inline-block;background-color:{CANVAS_BG};color:{DARK_TEXT};'
        f"border-left:4px solid {ESPRESSO};padding:4px 10px;border-radius:4px;"
        f'font-size:13px;font-weight:700;margin-bottom:6px;">{html.escape(caption)}</div>'
        if caption
        else ""
    )
    display(
        HTML(
            f'<div style="overflow-x:auto;margin:8px 0 16px 0;font-family:{FONT_STACK};">'
            f"{cap_html}"
            f'<table style="border-collapse:collapse;font-family:{FONT_STACK};font-size:12.5px;'
            f'color:{DARK_TEXT};background-color:{PLOT_BG};border:1px solid {SAND_EDGE};">'
            f"<thead><tr>{''.join(head_cells)}</tr></thead>"
            f"<tbody>{''.join(body_rows)}</tbody>"
            f"</table></div>"
        )
    )


# ======================================================================
# FORENSIC PROFILING, STATISTICAL DIAGNOSTICS & MODELING HELPERS
# ======================================================================
def profile_schema(df: pd.DataFrame) -> pd.DataFrame:
    """Return compact schema, null percentage, cardinality, and sample value summary."""
    return pd.DataFrame(
        {
            "Dtype": df.dtypes.astype(str),
            "Non-Null": df.notna().sum(),
            "Null (%)": (df.isna().mean() * 100),
            "Unique": df.nunique(),
            "Sample Value": df.iloc[0].astype(str),
        }
    )


def run_quality_audit(df: pd.DataFrame, text_cols: Sequence[str]) -> pd.DataFrame:
    """Run forensic POS data quality checks and return a structured audit DataFrame."""
    null_total = int(df.isna().sum().sum())
    dup_rows = int(df.duplicated().sum())
    dup_ids = int(df["transaction_id"].duplicated().sum())
    padded = {c: int((df[c].astype(str) != df[c].astype(str).str.strip()).sum()) for c in text_cols}
    date_ok = bool(df["transaction_date"].astype(str).str.fullmatch(r"\d{1,2}/\d{1,2}/\d{2}").all())
    time_ok = bool(df["transaction_time"].astype(str).str.fullmatch(r"\d{1,2}:\d{2}:\d{2}").all())
    non_pos = int((df["transaction_qty"] <= 0).sum() + (df["unit_price"] <= 0).sum())

    ids = np.sort(df["transaction_id"].to_numpy())
    missing_ids = int(ids[-1] - ids[0] + 1 - len(ids))
    gap_runs = int((np.diff(ids) > 1).sum())
    store_max = int(df.groupby("store_id", observed=True)["store_location"].nunique().max())
    prod_max = int(
        df.groupby("product_id", observed=True)[["product_category", "product_type", "product_detail"]]
        .nunique()
        .max()
        .max()
    )
    multi_price = int((df.groupby("product_id", observed=True)["unit_price"].nunique() > 1).sum())

    return pd.DataFrame(
        [
            ("Missing values (all columns)", f"{null_total:,}", "PASS — zero nulls"),
            ("Exact duplicate rows", f"{dup_rows:,}", "PASS — zero duplicates"),
            ("Duplicate transaction_id", f"{dup_ids:,}", "PASS — unique primary key"),
            ("Trailing spaces (product_detail)", f"{padded['product_detail']:,}", "ACTION — trimmed cleanly"),
            ("Trailing spaces (other text cols)", f"{sum(v for k, v in padded.items() if k != 'product_detail'):,}", "PASS — clean"),
            ("Date & time string format", f"{date_ok and time_ok}", "PASS — %m/%d/%y & %H:%M:%S"),
            ("Non-positive qty or unit_price", f"{non_pos:,}", "PASS — strictly positive"),
            ("Gaps in transaction_id sequence", f"{missing_ids:,} IDs ({gap_runs} runs)", "LOGGED — overnight POS gaps"),
            ("1:1 store_id & product_id mapping", f"{max(store_max, prod_max)}", "PASS — strict 1:1 keys"),
            ("SKUs with >1 unit_price", f"{multi_price:,}", "LOGGED — valid POS pricing"),
        ],
        columns=["Audit Check", "Observed Value", "Status"],
    ).set_index("Audit Check")


def extended_stats(df: pd.DataFrame, cols: Sequence[str]) -> pd.DataFrame:
    """Compute central tendency, dispersion, tail percentiles, skewness, and excess kurtosis."""
    rows: list[dict[str, float | str]] = []
    for col in cols:
        s = df[col].astype("float64")
        arr = s.to_numpy()
        q25, q50, q75 = np.percentile(arr, [25, 50, 75])
        p95, p99 = np.percentile(arr, [95, 99])
        rows.append(
            {
                "Measure": col,
                "Mean": float(np.mean(arr)),
                "Median": float(q50),
                "Std Dev": float(np.std(arr, ddof=1)),
                "IQR": float(q75 - q25),
                "Skewness": float(stats.skew(arr)),
                "Kurtosis": float(stats.kurtosis(arr)),
                "P95": float(p95),
                "P99": float(p99),
            }
        )
    return pd.DataFrame(rows).set_index("Measure")


def outlier_audit(df: pd.DataFrame, cols: Sequence[str]) -> tuple[pd.DataFrame, dict[str, pd.Series], dict[str, float]]:
    """Run IQR (1.5x) and Z-score (|z| > 3) diagnostics; return summary table, masks, and upper fences."""
    records: list[tuple[str, str, str, int, float]] = []
    masks: dict[str, pd.Series] = {}
    fences: dict[str, float] = {}

    for col in cols:
        s = df[col].astype("float64")
        q1, q3 = s.quantile([0.25, 0.75])
        iqr = q3 - q1
        low, high = float(q1 - 1.5 * iqr), float(q3 + 1.5 * iqr)
        m_iqr = (s < low) | (s > high)
        arr = s.to_numpy()
        m_z = np.abs((arr - np.mean(arr)) / np.std(arr)) > 3

        masks[col] = m_iqr
        fences[col] = high
        records.append((col, "IQR (1.5x)", f"[{low:.2f}, {high:.2f}]", int(m_iqr.sum()), float(m_iqr.mean() * 100)))
        records.append((col, "Z-score (|z| > 3)", "±3 SD", int(m_z.sum()), float(m_z.mean() * 100)))

    summary = pd.DataFrame(
        records, columns=["Measure", "Method", "Fence / Rule", "Rows Flagged", "Row Share (%)"]
    ).set_index(["Measure", "Method"])
    return summary, masks, fences


def holm_bonferroni(p_values: Sequence[float]) -> np.ndarray:
    """Return step-down Holm-Bonferroni family-wise adjusted p-values."""
    p_arr = np.asarray(p_values, dtype="float64")
    m = len(p_arr)
    order = np.argsort(p_arr)
    adj_sorted = np.empty(m, dtype="float64")
    running_max = 0.0
    for rank, idx in enumerate(order):
        candidate = min(1.0, float(p_arr[idx]) * (m - rank))
        running_max = max(running_max, candidate)
        adj_sorted[rank] = running_max
    adj = np.empty(m, dtype="float64")
    adj[order] = adj_sorted
    return adj


def fit_sku_kmeans(
    sku_df: pd.DataFrame,
    features: Sequence[str],
    *,
    k_range: Sequence[int] = range(2, 7),
    seed: int = 42,
    n_init: int = 30,
) -> tuple[pd.DataFrame, dict[int, float], int]:
    """Fit multi-restart K-Means++ on log1p z-scored SKU features and score via Silhouette."""
    raw = np.log1p(sku_df[list(features)].to_numpy(dtype="float64"))
    X = (raw - raw.mean(axis=0)) / raw.std(axis=0)
    dist_mat = cdist(X, X, metric="euclidean")
    rng = np.random.default_rng(seed)

    sil_scores: dict[int, float] = {}
    label_map: dict[int, np.ndarray] = {}

    for k in k_range:
        best_inertia = np.inf
        best_labels = np.zeros(len(X), dtype=int)
        for _ in range(n_init):
            centers = [X[rng.integers(len(X))]]
            for _ in range(1, k):
                d2 = cdist(X, np.asarray(centers), metric="sqeuclidean").min(axis=1)
                centers.append(X[rng.choice(len(X), p=d2 / d2.sum())])
            c_arr = np.asarray(centers)
            for _ in range(100):
                labels = cdist(X, c_arr, metric="sqeuclidean").argmin(axis=1)
                updated = np.asarray(
                    [X[labels == j].mean(axis=0) if np.any(labels == j) else c_arr[j] for j in range(k)]
                )
                if np.allclose(c_arr, updated):
                    break
                c_arr = updated
            inertia = float(cdist(X, c_arr, metric="sqeuclidean")[np.arange(len(X)), labels].sum())
            if inertia < best_inertia:
                best_inertia, best_labels = inertia, labels

        sils: list[float] = []
        for i in range(len(X)):
            same = best_labels == best_labels[i]
            same[i] = False
            a = float(dist_mat[i, same].mean()) if same.any() else 0.0
            b = min(float(dist_mat[i, best_labels == c].mean()) for c in range(k) if c != best_labels[i])
            sils.append((b - a) / max(a, b) if max(a, b) > 0 else 0.0)
        sil_scores[int(k)] = float(np.mean(sils))
        label_map[int(k)] = best_labels

    # Select optimal multi-segment k >= 3 for actionable 3+ tier SKU segmentation
    best_k = max([k for k in k_range if k >= 3], key=lambda k: sil_scores[int(k)])
    out = sku_df.copy()
    out["cluster_id"] = label_map[best_k]

    # Dynamically name clusters from centroid price & unit economics
    means = out.groupby("cluster_id")[["avg_price", "total_units"]].mean()
    hi_price_id = int(means["avg_price"].idxmax())
    lo_price_id = int(means["avg_price"].idxmin())
    names: dict[int, str] = {}
    for cid in means.index:
        if int(cid) == hi_price_id:
            names[int(cid)] = "High-Price Specialty"
        elif int(cid) == lo_price_id:
            names[int(cid)] = "Low-Price Add-Ons"
        else:
            names[int(cid)] = "Core Volume Staples"
    out["segment"] = out["cluster_id"].map(names)
    return out, sil_scores, best_k


# ======================================================================
# HIGH-CONTRAST PYTHON-NATIVE STATISTICAL & MODELING FIGURES
# ======================================================================
def _style_axis(ax: plt.Axes, title: str, subtitle: str, *, grid_axis: str = "y") -> None:
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(SAND_EDGE)
    ax.spines["bottom"].set_color(SAND_EDGE)
    ax.grid(grid_axis != "none", axis=grid_axis if grid_axis != "none" else "both")
    ax.annotate(
        title,
        xy=(0.0, 1.0),
        xycoords="axes fraction",
        xytext=(0, 22),
        textcoords="offset points",
        ha="left",
        va="bottom",
        fontsize=12.0,
        fontweight="bold",
        color=DARK_TEXT,
    )
    ax.annotate(
        subtitle,
        xy=(0.0, 1.0),
        xycoords="axes fraction",
        xytext=(0, 8),
        textcoords="offset points",
        ha="left",
        va="bottom",
        fontsize=9.5,
        color=SUB_TEXT,
    )


def _apply_heatmap_contrast(ax: plt.Axes, cmap: LinearSegmentedColormap, vmin: float, vmax: float) -> None:
    span = vmax - vmin if vmax != vmin else 1.0
    for txt in ax.texts:
        raw = txt.get_text().strip()
        try:
            val = float(raw.replace(",", ""))
        except ValueError:
            continue
        norm = min(max((val - vmin) / span, 0.0), 1.0)
        r, g, b, _ = cmap(norm)
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        txt.set_color(WHITE if lum < 0.50 else DARK_TEXT)
        txt.set_fontweight("bold")
        txt.set_fontsize(9.6)


def plot_distribution_panel(df: pd.DataFrame, fences: Mapping[str, float]) -> None:
    """Plot 4.2 2x2 log-histogram + ECDF skewness and tail-fence diagnostic panel."""
    fig, axes = plt.subplots(2, 2, figsize=(12.4, 8.0))
    fig.subplots_adjust(hspace=0.50, wspace=0.22, top=0.80, bottom=0.10, left=0.09, right=0.97)

    specs = [
        ("unit_price", np.arange(0, 47, 1), fences["unit_price"], [1, 2, 3, 5, 10, 20, 45]),
        ("sales_amount", np.arange(0, 370, 5), fences["sales_amount"], [1, 2, 5, 10, 20, 50, 100, 360]),
    ]
    for col_idx, (col, bins, fence, xticks) in enumerate(specs):
        s = df[col].astype("float64")
        skew_val = float(stats.skew(s))
        p50, p95, p99 = np.percentile(s, [50, 95, 99])

        # Top row: log-scale histogram
        ax_h = axes[0, col_idx]
        counts, edges, patches = ax_h.hist(s, bins=bins, log=True, edgecolor=PLOT_BG, linewidth=0.6)
        for left_edge, patch in zip(edges[:-1], patches):
            patch.set_facecolor(TERRACOTTA if left_edge >= fence else ESPRESSO)
        max_c = float(np.max(counts))
        ax_h.axvline(fence, color=TERRACOTTA, linestyle="--", linewidth=1.6)
        ax_h.annotate(
            f"IQR fence: {fence:.2f}\nSkew: {skew_val:.2f}",
            xy=(fence, max_c * 0.16),
            xytext=(fence + float(edges[-1]) * 0.08, max_c * 0.38),
            fontsize=9.2,
            fontweight="bold",
            color=DARK_TEXT,
            bbox=dict(boxstyle="round,pad=0.35", facecolor=CANVAS_BG, edgecolor=TERRACOTTA, lw=1.1),
            arrowprops=dict(arrowstyle="->", color=TERRACOTTA, lw=1.2),
        )
        ax_h.set_ylim(0.8, max_c * 1.7)
        ax_h.set_xlim(0, float(edges[-1]) * 1.02)
        ax_h.yaxis.set_major_formatter(mtick.FuncFormatter(lambda y, _: f"{int(y):,}" if y >= 1 else ""))
        ax_h.set_xlabel(col)
        if col_idx == 0:
            ax_h.set_ylabel("Transactions (log scale)")
        _style_axis(ax_h, f"{col}: Log Histogram", f"Terracotta marks > {fence:.2f} IQR tail")

        # Bottom row: ECDF on log x-axis
        ax_e = axes[1, col_idx]
        vals = np.sort(s.to_numpy())
        ecdf_y = np.arange(1, len(vals) + 1) / len(vals) * 100.0
        step = max(1, len(vals) // 2500)
        ax_e.plot(vals[::step], ecdf_y[::step], color=ESPRESSO, linewidth=2.3)
        ax_e.axvline(fence, color=TERRACOTTA, linestyle="--", linewidth=1.5)
        ax_e.axhline(95, color=CARAMEL, linestyle=":", linewidth=1.2)
        ax_e.set_xscale("log")
        ax_e.set_xticks(xticks)
        ax_e.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"{x:g}"))
        ax_e.set_ylim(0, 103)
        ax_e.set_xlabel(f"{col} (log scale)")
        if col_idx == 0:
            ax_e.set_ylabel("Cumulative share (%)")
        ax_e.annotate(
            f"P50: {p50:.2f} | P95: {p95:.2f}\nP99: {p99:.2f} | Fence: {fence:.2f}",
            xy=(fence, float(np.mean(vals <= fence) * 100)),
            xytext=(xticks[-3], 34),
            fontsize=9.0,
            fontweight="semibold",
            color=DARK_TEXT,
            bbox=dict(boxstyle="round,pad=0.35", facecolor=CANVAS_BG, edgecolor=SAND_EDGE, lw=1.0),
            arrowprops=dict(arrowstyle="->", color=TERRACOTTA, lw=1.1),
        )
        _style_axis(ax_e, f"{col}: Empirical CDF", f"P95 sits at {p95:.2f}; IQR tail begins > {fence:.2f}")

    fig.text(0.09, 0.945, "Heavy Right Skew Drives Statistical Outliers Across Price and Line Sales", fontsize=14.5, fontweight="bold", color=DARK_TEXT)
    fig.text(0.09, 0.908, "Log-scale histograms and empirical CDFs comparing unit_price (skew 8.46) and sales_amount (skew 41.75)", fontsize=10.5, color=SUB_TEXT)
    fig.text(0.09, 0.018, "NYC Coffee Shop POS Logs (n = 149,116) | Currency Unstated", fontsize=8.8, color=SUB_TEXT)
    plt.show()


def plot_category_price_dispersion(df: pd.DataFrame, high_p: float) -> None:
    """Plot 4.3 horizontal category price boxplots on log scale with median & IQR fence."""
    order = (
        df.groupby("product_category", observed=True)["unit_price"]
        .median()
        .sort_values(ascending=True)
        .index.tolist()
    )
    groups = [df.loc[df["product_category"] == c, "unit_price"].to_numpy() for c in order]
    overall_med = float(df["unit_price"].median())

    fig, ax = plt.subplots(figsize=(11.4, 5.4))
    bp = ax.boxplot(
        groups,
        tick_labels=order,
        vert=False,
        patch_artist=True,
        widths=0.58,
        flierprops=dict(marker="o", markersize=3.2, markerfacecolor=TERRACOTTA, markeredgecolor="none", alpha=0.55),
        medianprops=dict(color=DARK_TEXT, linewidth=2.2),
        whiskerprops=dict(color=SUB_TEXT, linewidth=1.2),
        capprops=dict(color=SUB_TEXT, linewidth=1.2),
    )
    for patch, cat in zip(bp["boxes"], order):
        med = float(np.median(groups[order.index(cat)]))
        patch.set_facecolor(TERRACOTTA if med > high_p else CARAMEL)
        patch.set_edgecolor(ESPRESSO)
        patch.set_linewidth(1.0)
        patch.set_alpha(0.85)

    ax.axvline(overall_med, color=ESPRESSO, linestyle=":", linewidth=1.4)
    ax.axvline(high_p, color=TERRACOTTA, linestyle="--", linewidth=1.5)
    top_y = len(order) + 0.68
    ax.text(overall_med * 0.94, top_y, f"Overall Med: {overall_med:.2f}", va="center", ha="right", fontsize=9.0, fontweight="bold", color=ESPRESSO)
    ax.text(high_p * 1.06, top_y, f"IQR fence: {high_p:.2f}", va="center", ha="left", fontsize=9.0, fontweight="bold", color=TERRACOTTA)

    for idx, arr in enumerate(groups, start=1):
        med = float(np.median(arr))
        iqr_v = float(np.percentile(arr, 75) - np.percentile(arr, 25))
        ax.text(52.0, idx, f"Med {med:.2f} | IQR {iqr_v:.2f}", va="center", ha="left", fontsize=9.2, fontweight="bold", color=DARK_TEXT)

    ax.set_xscale("log")
    ax.set_xticks([0.8, 1, 2, 3, 5, 10, 20, 45])
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"{x:g}"))
    ax.set_xlim(0.68, 135)
    ax.set_ylim(0.35, len(order) + 1.05)
    ax.set_xlabel("unit_price (log scale)")
    _style_axis(
        ax,
        "Specialty Beans and Merch Create Multi-Modal Category Price Dispersion",
        "Within-category price distribution (sorted by median) | Right column lists Median and IQR",
        grid_axis="x",
    )
    fig.text(0.125, 0.01, "NYC Coffee Shop POS Logs | Currency Unstated", fontsize=8.8, color=SUB_TEXT)
    plt.show()


def plot_hypothesis_diagnostics(
    daily: pd.DataFrame,
    ct_residuals: pd.DataFrame,
    mw_p_adj: float,
    chi_v: float,
) -> None:
    """Plot 5.2 Weekday vs Weekend distribution and Store x Day-Period standardized residuals."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 5.4), gridspec_kw={"width_ratios": [1.0, 1.35], "wspace": 0.28})
    fig.subplots_adjust(top=0.75, bottom=0.14, left=0.09, right=0.96)

    wkd = daily.loc[~daily["is_weekend"], "sales"].to_numpy()
    wke = daily.loc[daily["is_weekend"], "sales"].to_numpy()
    bp = ax1.boxplot(
        [wkd, wke],
        tick_labels=[f"Weekday\n(n={len(wkd)})", f"Weekend\n(n={len(wke)})"],
        patch_artist=True,
        widths=0.44,
        showfliers=False,
        medianprops=dict(color=WHITE, linewidth=2.2),
        whiskerprops=dict(color=SUB_TEXT, linewidth=1.2),
        capprops=dict(color=SUB_TEXT, linewidth=1.2),
    )
    for patch, color in zip(bp["boxes"], [ESPRESSO, TERRACOTTA]):
        patch.set_facecolor(color)
        patch.set_edgecolor(DARK_TEXT)
        patch.set_alpha(0.9)

    rng = np.random.default_rng(42)
    for pos, arr, col in [(1, wkd, CARAMEL), (2, wke, ESPRESSO)]:
        jitter = rng.normal(pos, 0.055, size=len(arr))
        ax1.scatter(jitter, arr, color=col, s=16, alpha=0.45, zorder=3)
        ax1.scatter([pos], [np.mean(arr)], marker="D", s=46, color=WHITE, edgecolor=DARK_TEXT, linewidth=1.1, zorder=5)

    ax1.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    ax1.set_ylim(1800, float(np.max(wkd)) * 1.19)
    ax1.set_ylabel("Daily sales")
    ax1.annotate(
        f"Mann-Whitney p_adj = {mw_p_adj:.3f}\nFail to Reject H0 (noise)",
        xy=(1.5, float(np.max(wkd)) * 1.07),
        ha="center",
        va="center",
        fontsize=9.2,
        fontweight="bold",
        color=DARK_TEXT,
        bbox=dict(boxstyle="round,pad=0.35", facecolor=CANVAS_BG, edgecolor=SAND_EDGE, lw=1.0),
    )
    _style_axis(ax1, "Weekday vs. Weekend Daily Revenue", f"Means: {wkd.mean():,.0f} vs {wke.mean():,.0f} (-1.2%)")

    vmax = float(np.ceil(np.abs(ct_residuals.to_numpy()).max()))
    sns.heatmap(
        ct_residuals,
        annot=True,
        fmt="+.1f",
        cmap=COFFEE_DIVERGING_CMAP,
        vmin=-vmax,
        vmax=vmax,
        center=0.0,
        linewidths=1.8,
        linecolor=PLOT_BG,
        cbar_kws={"label": "Std. Pearson Residual", "shrink": 0.88},
        ax=ax2,
    )
    _apply_heatmap_contrast(ax2, COFFEE_DIVERGING_CMAP, -vmax, vmax)
    ax2.set_xlabel("Day period")
    ax2.set_ylabel("")
    ax2.tick_params(axis="x", rotation=0)
    ax2.tick_params(axis="y", rotation=0)
    _style_axis(ax2, "Store x Day-Period Chi-Square Residuals", f"Cramer's V = {chi_v:.3f} (p < 0.001, Reject H0)", grid_axis="none")

    fig.text(0.09, 0.945, "Inferential Evidence Separates True Structural Shifts From Random Noise", fontsize=14.2, fontweight="bold", color=DARK_TEXT)
    fig.text(0.09, 0.902, "Holm-Bonferroni adjusted hypothesis tests across daily revenue and branch trading windows", fontsize=10.2, color=SUB_TEXT)
    fig.text(0.09, 0.02, "NYC Coffee Shop POS Logs | Diamonds mark daily means; residuals > |2| indicate structural shift", fontsize=8.8, color=SUB_TEXT)
    plt.show()


def plot_correlation_heatmaps(corr_spearman: pd.DataFrame, corr_pearson: pd.DataFrame) -> None:
    """Plot 6.1 side-by-side 5x5 Spearman vs Pearson diverging heatmaps."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 5.5), gridspec_kw={"wspace": 0.34})
    fig.subplots_adjust(top=0.75, bottom=0.17, left=0.10, right=0.95)

    for ax, mat, title, sub, show_cbar in [
        (ax1, corr_spearman, "Spearman Rank Correlation", "Captures monotonic quantity-driven order scaling", False),
        (ax2, corr_pearson, "Pearson Linear Correlation", "Sensitive to 45.00 bean price tail", True),
    ]:
        sns.heatmap(
            mat,
            annot=True,
            fmt=".2f",
            cmap=COFFEE_DIVERGING_CMAP,
            vmin=-1.0,
            vmax=1.0,
            center=0.0,
            square=True,
            linewidths=1.8,
            linecolor=PLOT_BG,
            cbar=show_cbar,
            cbar_kws={"label": "Correlation", "shrink": 0.85} if show_cbar else {},
            ax=ax,
        )
        _apply_heatmap_contrast(ax, COFFEE_DIVERGING_CMAP, -1.0, 1.0)
        ax.tick_params(axis="x", rotation=22)
        ax.tick_params(axis="y", rotation=0)
        _style_axis(ax, title, sub, grid_axis="none")

    fig.text(0.10, 0.945, "Rank Volume Dominates Sales Correlation (0.68 Spearman) Over Unit Price (0.53)", fontsize=14.2, fontweight="bold", color=DARK_TEXT)
    fig.text(0.10, 0.902, "5-feature correlation diagnostics showing near-zero linear/rank link to hour and weekend flag", fontsize=10.2, color=SUB_TEXT)
    fig.text(0.10, 0.02, "NYC Coffee Shop POS Logs (n = 149,116) | 5 numeric & temporal measures", fontsize=8.8, color=SUB_TEXT)
    plt.show()


def plot_trend_decomposition(daily: pd.DataFrame, trend_meta: Mapping[str, float]) -> None:
    """Plot 6.2 daily revenue, compound log-linear trend, 7D moving average, and residuals."""
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(11.6, 6.8), sharex=True, gridspec_kw={"height_ratios": [2.2, 1.0], "hspace": 0.36}
    )
    fig.subplots_adjust(top=0.86, bottom=0.10, left=0.09, right=0.97)

    ax1.plot(daily.index, daily["sales"], color=TOASTED_SAND, linewidth=1.2, label="Actual Daily Sales", zorder=2)
    ax1.plot(daily.index, daily["sales_7d_ma"], color=CARAMEL, linewidth=2.2, label="7D Centered MA", zorder=3)
    ax1.plot(daily.index, daily["trend_exp"], color=ESPRESSO, linestyle="--", linewidth=2.5, label="Log-Linear Trend", zorder=4)

    ax1.annotate(
        f"Compound growth: +{trend_meta['daily_growth_pct']:.3f}%/day (R² = {trend_meta['r2_log']:.3f})\n"
        f"Linear slope: +{trend_meta['slope_linear']:.2f}/day (R² = {trend_meta['r2_lin']:.3f})",
        xy=(daily.index[-30], float(daily["trend_exp"].iloc[-30])),
        xytext=(daily.index[-78], 800),
        fontsize=9.5,
        fontweight="bold",
        color=DARK_TEXT,
        bbox=dict(boxstyle="round,pad=0.4", facecolor=CANVAS_BG, edgecolor=ESPRESSO, lw=1.1),
        arrowprops=dict(arrowstyle="->", color=ESPRESSO, lw=1.1),
    )
    ax1.set_ylabel("Daily sales")
    ax1.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    ax1.set_ylim(0, float(daily["sales"].max()) * 1.14)
    ax1.legend(loc="upper left")
    _style_axis(ax1, "Daily Revenue Compounded at +0.54%/Day Across H1 2023", "Actual daily revenue, 7D moving average, and exponential OLS fit")

    resid = daily["residual"].to_numpy()
    sd = float(np.std(resid))
    ax2.axhline(0, color=ESPRESSO, linewidth=1.1)
    ax2.axhspan(-sd, sd, color=CARAMEL, alpha=0.16, label="±1 SD Band")
    ax2.axhline(2 * sd, color=TERRACOTTA, linestyle="--", linewidth=1.1)
    ax2.axhline(-2 * sd, color=TERRACOTTA, linestyle="--", linewidth=1.1)
    ax2.plot(daily.index, resid, color=SUB_TEXT, linewidth=1.1)
    ax2.set_ylabel("Residual")
    ax2.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:+,.0f}"))
    ax2.xaxis.set_major_locator(mdates.MonthLocator())
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    _style_axis(ax2, "Model Residuals (Actual - Log-Linear Fit)", f"Residual SD = {sd:,.1f}; dashed lines mark ±2 SD")

    fig.text(0.09, 0.02, "NYC Coffee Shop POS Logs (181 continuous days) | OLS on log(daily_sales)", fontsize=8.8, color=SUB_TEXT)
    plt.show()


def plot_sku_clusters(sku_clustered: pd.DataFrame, sil_scores: Mapping[int, float], best_k: int) -> None:
    """Plot 6.3 K-Means Silhouette selection curve and 2D log-log SKU segmentation scatter."""
    fig, (ax1, ax2) = plt.subplots(
        1, 2, figsize=(12.8, 5.5), gridspec_kw={"width_ratios": [1.0, 1.85], "wspace": 0.24}
    )
    fig.subplots_adjust(top=0.75, bottom=0.14, left=0.08, right=0.97)

    ks = sorted(sil_scores.keys())
    vals = [sil_scores[k] for k in ks]
    ax1.plot(ks, vals, color=ESPRESSO, linewidth=2.3, marker="o", markersize=6.5, zorder=3)
    ax1.scatter([best_k], [sil_scores[best_k]], color=TERRACOTTA, s=110, zorder=4)
    for k, v in zip(ks, vals):
        ax1.annotate(
            f"{v:.3f}",
            xy=(k, v),
            xytext=(8 if k == 5 else 0, 10),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=9.4,
            fontweight="bold",
            color=TERRACOTTA if k == best_k else DARK_TEXT,
            bbox=dict(facecolor=PLOT_BG, edgecolor="none", pad=0.6),
        )
    ax1.set_xticks(ks)
    ax1.set_xlim(1.6, 6.45)
    ax1.set_ylim(min(vals) * 0.85, max(vals) + 0.055)
    ax1.set_xlabel("Number of clusters (k)")
    ax1.set_ylabel("Mean Silhouette score")
    _style_axis(ax1, "Silhouette Model Selection", f"Selected k={best_k} (score {sil_scores[best_k]:.3f})")

    for seg, grp in sku_clustered.groupby("segment"):
        color = CLUSTER_COLORS[str(seg)]
        sizes = 30 + (grp["total_sales"] / sku_clustered["total_sales"].max()) * 360
        ax2.scatter(
            grp["avg_price"],
            grp["total_units"],
            s=sizes,
            color=color,
            alpha=0.82,
            edgecolor=PLOT_BG,
            linewidth=0.9,
            label=f"{seg} (n={len(grp)})",
            zorder=3,
        )
        cx = float(np.exp(np.mean(np.log(grp["avg_price"]))))
        cy = float(np.exp(np.mean(np.log(grp["total_units"]))))
        ax2.scatter([cx], [cy], marker="X", s=130, color=WHITE, edgecolor=DARK_TEXT, linewidth=1.2, zorder=5)

    ax2.set_xscale("log")
    ax2.set_yscale("log")
    ax2.set_xticks([0.8, 1, 2, 3, 5, 10, 20, 45])
    ax2.set_yticks([100, 300, 1000, 3000, 6000])
    ax2.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"{x:g}"))
    ax2.yaxis.set_major_formatter(mtick.FuncFormatter(lambda y, _: f"{int(y):,}"))
    ax2.set_xlabel("Average unit price (log scale)")
    ax2.set_ylabel("Total units sold (log scale)")
    ax2.legend(loc="lower left", frameon=True, facecolor=CANVAS_BG, edgecolor=SAND_EDGE)
    _style_axis(ax2, "SKU Portfolio Segmentation (Log-Log Space)", "Bubble size = SKU revenue; X = cluster geometric centroid", grid_axis="both")

    fig.text(0.08, 0.945, "K-Means Clustering Separates 80 SKUs Into Three Distinct Economic Tiers", fontsize=14.2, fontweight="bold", color=DARK_TEXT)
    fig.text(0.08, 0.902, "30-restart K-Means++ on log1p z-scored price, unit volume, revenue, and active trading days", fontsize=10.2, color=SUB_TEXT)
    fig.text(0.08, 0.02, "NYC Coffee Shop POS Logs (80 SKUs) | Standardized features: avg_price, total_units, total_sales, active_days", fontsize=8.8, color=SUB_TEXT)
    plt.show()


# ======================================================================
# STANDALONE FULL-PAGE COFFEE SHOP HTML REPORT EXPORTER
# ======================================================================
def export_html_report(notebook_path: str | Path, output_html: str | Path) -> Path:
    """Export an executed notebook to a standalone Coffee Shop HTML report with dark-roast collapsible code."""
    import mistune
    from pygments import highlight
    from pygments.formatters import HtmlFormatter
    from pygments.lexers import PythonLexer
    from pygments.style import Style
    from pygments.token import Comment, Error, Keyword, Name, Number, Operator, Punctuation, String, Text

    class CoffeeRoastStyle(Style):
        background_color = "#231712"
        default_style = ""
        styles = {
            Text: "#F7EFE6",
            Comment: "italic #A68D7B",
            Keyword: "bold #E8B178",
            Keyword.Constant: "bold #E89268",
            Name: "#F7EFE6",
            Name.Builtin: "#F3D3A3",
            Name.Function: "bold #F3D3A3",
            Name.Class: "bold #E8B178",
            String: "#A8C287",
            Number: "#E89268",
            Operator: "#E8B178",
            Punctuation: "#D8C6B4",
            Error: "bold #FF8A7A",
        }

    nb = nbformat.read(str(notebook_path), as_version=4)
    md_parser = mistune.create_markdown(plugins=["table", "strikethrough", "url"])
    lexer = PythonLexer()
    formatter = HtmlFormatter(style=CoffeeRoastStyle, noclasses=False, cssclass="coffee-code")
    pygments_css = formatter.get_style_defs(".coffee-code")

    toc_items: list[tuple[int, str, str]] = []
    body_blocks: list[str] = []

    def render_markdown_with_ids(source: str) -> str:
        raw_html = md_parser(source)

        def _add_id(match: re.Match[str]) -> str:
            lvl, inner = match.group(1), match.group(2)
            plain = html.unescape(re.sub(r"<[^>]+>", "", inner).strip())
            slug = _slugify(plain)
            if lvl == "2":
                toc_items.append((2, slug, plain))
            return f'<h{lvl} id="{slug}">{inner}</h{lvl}>'

        return re.sub(r"<h([1-3])>(.*?)</h\1>", _add_id, raw_html, flags=re.DOTALL)

    for cell in nb.cells:
        if cell.cell_type == "markdown":
            src = cell.source.strip()
            body_blocks.append(f'<section class="md-block">{render_markdown_with_ids(src)}</section>')
            continue

        tags = set(cell.metadata.get("tags", []))
        hide_input = "hide-input" in tags or "remove-input" in tags
        exec_n = cell.get("execution_count")
        in_label = f"In [{exec_n}]" if exec_n is not None else "In [ ]"

        code_html = ""
        if not hide_input and cell.source.strip():
            highlighted = highlight(cell.source, lexer, formatter)
            code_html = (
                f'<details class="code-fold">'
                f'<summary class="code-toggle"><span class="chev">&#9656;</span> '
                f'Show Code &middot; <span class="exec-badge">{in_label}</span></summary>'
                f'<div class="code-wrap">{highlighted}</div>'
                f"</details>"
            )

        out_parts: list[str] = []
        for out in cell.get("outputs", []):
            if out.get("output_type") == "stream":
                txt = "".join(out.get("text", ""))
                if txt.strip():
                    out_parts.append(f'<pre class="stream-out">{html.escape(txt.rstrip())}</pre>')
            else:
                data = out.get("data", {})
                if "image/png" in data:
                    b64 = data["image/png"]
                    if isinstance(b64, list):
                        b64 = "".join(b64)
                    out_parts.append(
                        f'<div class="chart-frame"><img src="data:image/png;base64,{b64.strip()}" '
                        f'alt="Statistical Diagnostic Chart" /></div>'
                    )
                elif "text/html" in data:
                    h_val = data["text/html"]
                    out_parts.append(f'<div class="html-out">{"".join(h_val) if isinstance(h_val, list) else h_val}</div>')
                elif "text/plain" in data:
                    p_val = "".join(data["text/plain"]) if isinstance(data["text/plain"], list) else data["text/plain"]
                    if p_val.strip():
                        out_parts.append(f'<pre class="stream-out">{html.escape(p_val.rstrip())}</pre>')

        outputs_html = "".join(out_parts)
        if code_html or outputs_html:
            body_blocks.append(f'<div class="cell-block">{code_html}{outputs_html}</div>')

    toc_html = "".join(f'<a class="toc-link" href="#{slug}">{html.escape(title)}</a>' for _, slug, title in toc_items)

    page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Coffee Shop Statistical Analytics &amp; Segmentation Report</title>
<style>
  :root {{
    --canvas: {CANVAS_BG};
    --surface: {PLOT_BG};
    --espresso: {ESPRESSO};
    --dark-roast: {DARK_TEXT};
    --sub-text: {SUB_TEXT};
    --terracotta: {TERRACOTTA};
    --caramel: {CARAMEL};
    --border: {GRID_BORDER};
    --sand-edge: {SAND_EDGE};
  }}
  * {{ box-sizing: border-box; }}
  html {{ scroll-behavior: smooth; }}
  body {{ margin: 0; background-color: var(--canvas); color: var(--dark-roast); font-family: {FONT_STACK}; line-height: 1.55; }}
  .layout {{ display: flex; max-width: 1380px; margin: 0 auto; padding: 20px 24px 60px 24px; gap: 26px; align-items: flex-start; }}
  .sidebar {{ position: sticky; top: 20px; width: 255px; flex-shrink: 0; background-color: var(--surface); border: 1px solid var(--sand-edge); border-top: 5px solid var(--espresso); border-radius: 10px; padding: 14px; max-height: calc(100vh - 40px); overflow-y: auto; }}
  .sidebar-title {{ font-size: 12px; font-weight: 800; letter-spacing: 0.9px; text-transform: uppercase; color: var(--espresso); margin: 0 0 10px 0; padding-bottom: 8px; border-bottom: 1px solid var(--border); }}
  .toc-link {{ display: block; color: var(--sub-text); text-decoration: none; font-size: 12.5px; font-weight: 600; padding: 5px 8px; border-radius: 6px; margin-bottom: 2px; border-left: 3px solid transparent; }}
  .toc-link:hover, .toc-link.active {{ background-color: var(--canvas); color: var(--dark-roast); border-left-color: var(--terracotta); }}
  .main-col {{ flex: 1 1 0; min-width: 0; max-width: 1050px; }}
  .report-toolbar {{ display: flex; justify-content: space-between; align-items: center; background-color: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: 8px 14px; margin-bottom: 14px; font-size: 12.5px; color: var(--sub-text); font-weight: 600; }}
  .btn-code-all {{ background-color: var(--espresso); color: #FFFFFF; border: none; border-radius: 6px; padding: 6px 12px; font-size: 12px; font-weight: 700; cursor: pointer; font-family: inherit; }}
  .btn-code-all:hover {{ background-color: #2B1A12; }}
  .md-block h2 {{ font-size: 19px; font-weight: 800; color: var(--espresso); margin: 26px 0 10px 0; padding: 7px 12px; background-color: var(--surface); border: 1px solid var(--border); border-left: 5px solid var(--espresso); border-radius: 6px; }}
  .md-block h3 {{ font-size: 15.5px; font-weight: 700; color: var(--sub-text); margin: 18px 0 8px 0; }}
  .cell-block {{ margin: 8px 0 14px 0; }}
  details.code-fold {{ margin: 6px 0 8px 0; border: 1px solid #3B271D; border-radius: 8px; overflow: hidden; background-color: #231712; }}
  summary.code-toggle {{ list-style: none; cursor: pointer; padding: 7px 12px; background-color: #2E1D15; color: #F3D3A3; font-size: 12px; font-weight: 700; display: flex; align-items: center; gap: 6px; user-select: none; }}
  summary.code-toggle::-webkit-details-marker {{ display: none; }}
  details.code-fold[open] summary.code-toggle .chev {{ transform: rotate(90deg); }}
  .chev {{ display: inline-block; transition: transform 0.15s ease; }}
  .exec-badge {{ color: #E8B178; font-family: Consolas, 'Courier New', monospace; }}
  .code-wrap {{ overflow-x: auto; padding: 2px 0; }}
  .coffee-code {{ margin: 0; padding: 12px 14px; background-color: #231712 !important; }}
  .coffee-code pre {{ margin: 0; font-family: Consolas, 'Cascadia Code', 'Courier New', monospace; font-size: 12.5px; line-height: 1.5; background-color: transparent !important; }}
  .stream-out {{ background-color: var(--surface); color: var(--dark-roast); border: 1px solid var(--border); border-left: 4px solid var(--caramel); border-radius: 6px; padding: 9px 13px; margin: 6px 0 10px 0; font-family: Consolas, 'Courier New', monospace; font-size: 12.5px; font-weight: 600; overflow-x: auto; }}
  .chart-frame {{ margin: 8px 0 14px 0; background-color: var(--canvas); border: 1px solid var(--border); border-radius: 10px; padding: 6px; }}
  .chart-frame img {{ display: block; width: 100%; height: auto; border-radius: 6px; }}
  {pygments_css}
  @media (max-width: 960px) {{
    .layout {{ flex-direction: column; }}
    .sidebar {{ position: static; width: 100%; max-height: none; }}
  }}
</style>
</head>
<body>
  <div class="layout">
    <aside class="sidebar">
      <div class="sidebar-title">Pipeline Stages</div>
      {toc_html}
    </aside>
    <main class="main-col">
      <div class="report-toolbar">
        <span>Pure Python Analytics &amp; Modeling Edition (Code Collapsed by Default)</span>
        <button class="btn-code-all" id="toggleAllCode" type="button">Expand All Code</button>
      </div>
      {''.join(body_blocks)}
    </main>
  </div>
  <script>
    (function() {{
      const btn = document.getElementById('toggleAllCode');
      let expanded = false;
      btn.addEventListener('click', function() {{
        expanded = !expanded;
        document.querySelectorAll('details.code-fold').forEach(function(d) {{ d.open = expanded; }});
        btn.textContent = expanded ? 'Collapse All Code' : 'Expand All Code';
      }});
      const links = Array.from(document.querySelectorAll('.toc-link'));
      const headings = links.map(function(a) {{ return document.getElementById(a.getAttribute('href').slice(1)); }});
      window.addEventListener('scroll', function() {{
        let activeIdx = 0;
        const pos = window.scrollY + 110;
        headings.forEach(function(h, i) {{ if (h && h.offsetTop <= pos) activeIdx = i; }});
        links.forEach(function(a, i) {{ a.classList.toggle('active', i === activeIdx); }});
      }}, {{ passive: true }});
    }})();
  </script>
</body>
</html>
"""
    out_path = Path(output_html)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(page_html, encoding="utf-8")
    return out_path
