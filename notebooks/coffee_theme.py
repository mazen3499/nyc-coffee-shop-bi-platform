"""Coffee Shop Editorial Design System, High-Contrast Chart Engine & HTML Report Exporter."""

from __future__ import annotations

import html
import re
import sys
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
from matplotlib.patches import Patch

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

STORE_COLORS: dict[str, str] = {
    "Hell's Kitchen": ESPRESSO,
    "Astoria": CARAMEL,
    "Lower Manhattan": SAGE_OLIVE,
}

DAY_PERIOD_COLORS: dict[str, str] = {
    "Morning": ESPRESSO,
    "Midday": CARAMEL,
    "Afternoon": TERRACOTTA,
    "Evening": TOASTED_SAND,
}

COFFEE_CMAP = LinearSegmentedColormap.from_list(
    "coffee_roast", ["#FBF7F1", "#DEC5A4", "#C88D55", "#7B4A2E", "#3E2418"]
)
COFFEE_DIVERGING_CMAP = LinearSegmentedColormap.from_list(
    "coffee_sage_diverging", [(0.0, "#4A6132"), (0.5, "#FBF7F1"), (1.0, "#3E2418")]
)


def _slugify(heading: str) -> str:
    """Match GitHub's Markdown heading anchor generation."""
    cleaned = re.sub(r"[^\w\s-]", "", heading.strip().lower())
    return re.sub(r"\s+", "-", cleaned)


def init_theme(show_cover: bool = False) -> None:
    """Apply high-contrast Coffee Shop matplotlib rcParams and pandas display settings."""
    plt.rcParams.update(
        {
            "figure.figsize": (10.6, 4.9),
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
    """Render an executive Coffee Shop Hero Cover Card with compact section links."""
    pills = [
        "149,116 Rows",
        "3 NYC Branches",
        "80 SKUs",
        "Jan–Jun 2023",
        "181 Trading Days",
        "698,812.33 Sales",
    ]
    nav_links = [
        ("Audit & Cleaning", "#5-data-quality-checks"),
        ("KPI Scorecards", "#11-key-performance-indicators"),
        ("Distributions", "#12-distribution-charts"),
        ("Time Trends", "#13-sales-over-time"),
        ("Stores", "#14-store-performance"),
        ("Products & Pareto", "#15-product-and-category-performance"),
        ("Peak Hours", "#16-time-and-day-patterns"),
        ("Price & Correlation", "#17-price-quantity-and-sales-relationships"),
        ("Validation", "#21-final-validation"),
    ]
    pill_html = "".join(
        f'<span style="display:inline-block;background-color:#533324;color:{WHITE};'
        f"border:1px solid #8A624B;font-size:12px;font-weight:700;padding:4px 11px;"
        f'border-radius:999px;margin:4px 6px 0 0;">{html.escape(p)}</span>'
        for p in pills
    )
    nav_html = "".join(
        f'<a href="{href}" style="color:{ESPRESSO};text-decoration:none;font-size:12.5px;'
        f"font-weight:700;padding:4px 10px;border-radius:6px;background-color:{PLOT_BG};"
        f'border:1px solid {GRID_BORDER};">{html.escape(label)}</a>'
        for label, href in nav_links
    )
    display(
        HTML(
            f'<div style="border:1px solid {SAND_EDGE};border-radius:12px;overflow:hidden;'
            f'margin:4px 0 16px 0;font-family:{FONT_STACK};background-color:{CANVAS_BG};">'
            f'<div style="background-color:{ESPRESSO};padding:22px 26px;">'
            f'<div style="font-size:11.5px;font-weight:700;letter-spacing:1.2px;color:#F0BE8A;'
            f'text-transform:uppercase;margin-bottom:6px;">NYC COFFEE SHOP ANALYTICS SUITE</div>'
            f'<div style="font-size:26px;font-weight:800;color:{WHITE};line-height:1.2;">'
            f"Retail Sales Audit, Feature Engineering &amp; Executive Visuals</div>"
            f'<div style="font-size:14px;color:#F5EAE0;margin:8px 0 12px 0;line-height:1.45;">'
            f"Reproducible Python EDA, forensic POS audit, and high-contrast visual diagnostics "
            f"reconciled to exact cent precision with SQL Server and Power BI.</div>"
            f'<div style="display:flex;flex-wrap:wrap;align-items:center;">{pill_html}</div>'
            f"</div>"
            f'<div style="background-color:{CANVAS_BG};padding:11px 22px;border-top:1px solid {GRID_BORDER};'
            f'display:flex;flex-wrap:wrap;gap:8px;align-items:center;">'
            f'<span style="font-size:11.5px;font-weight:800;color:{SUB_TEXT};text-transform:uppercase;'
            f'letter-spacing:0.6px;margin-right:4px;">Jump to:</span>{nav_html}</div>'
            f"</div>"
        )
    )


def show_runtime() -> None:
    """Display active Python and library versions inside a high-contrast pill bar."""
    env_text = (
        f"Python {sys.version.split()[0]}  |  pandas {pd.__version__}  |  "
        f"matplotlib {plt.matplotlib.__version__}  |  seaborn {sns.__version__}  |  "
        f"numpy {np.__version__}"
    )
    display(
        HTML(
            f'<div style="background-color:{CANVAS_BG};color:{DARK_TEXT};'
            f"border:1px solid {GRID_BORDER};border-left:4px solid {ESPRESSO};"
            f"border-radius:6px;padding:8px 14px;margin:4px 0 10px 0;"
            f'font-family:{FONT_STACK};font-size:12.5px;font-weight:600;">'
            f"{html.escape(env_text)}</div>"
        )
    )


def show_kpis(items: Sequence[tuple[str, str] | tuple[str, str, str]]) -> None:
    """Render an inline-CSS strip of high-contrast KPI cards."""
    cards: list[str] = []
    for item in items:
        label, value = item[0], item[1]
        note = item[2] if len(item) > 2 else ""
        note_html = (
            f'<div style="font-size:12px;font-weight:600;color:{SUB_TEXT};margin-top:4px;">'
            f"{html.escape(note)}</div>"
            if note
            else ""
        )
        cards.append(
            f'<div style="flex:1 1 132px;min-width:126px;background-color:{CANVAS_BG};'
            f"border:1px solid {SAND_EDGE};border-left:5px solid {ESPRESSO};"
            f'border-radius:8px;padding:11px 13px;">'
            f'<div style="font-size:11.5px;font-weight:700;letter-spacing:0.6px;'
            f'text-transform:uppercase;color:{SUB_TEXT};margin-bottom:4px;">'
            f"{html.escape(label)}</div>"
            f'<div style="font-size:22px;font-weight:800;color:{DARK_TEXT};'
            f'font-variant-numeric:tabular-nums;line-height:1.15;">{html.escape(value)}</div>'
            f"{note_html}</div>"
        )
    display(
        HTML(
            f'<div style="display:flex;flex-wrap:wrap;gap:10px;margin:8px 0 14px 0;'
            f'font-family:{FONT_STACK};">{"".join(cards)}</div>'
        )
    )


def show_takeaway(text: str) -> None:
    """Render a high-contrast inline-CSS factual takeaway note safe in Dark and Light modes."""
    display(
        HTML(
            f'<div style="background-color:{CANVAS_BG};color:{DARK_TEXT};'
            f"border:1px solid {GRID_BORDER};border-left:4px solid {TERRACOTTA};"
            f"border-radius:6px;padding:9px 14px;margin:8px 0 14px 0;"
            f'font-family:{FONT_STACK};font-size:13.5px;line-height:1.45;">'
            f'<strong style="color:{ESPRESSO};">Key Finding:</strong> '
            f"{html.escape(text)}</div>"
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
    show_index = not (
        isinstance(frame.index, pd.RangeIndex) and frame.index.name is None
    )

    th_idx_style = (
        f"background-color:{ESPRESSO};color:{WHITE};font-weight:700;padding:8px 10px;"
        f"text-align:left;border-bottom:2px solid {DARK_TEXT};white-space:nowrap;"
    )
    th_col_style = (
        f"background-color:{ESPRESSO};color:{WHITE};font-weight:700;padding:8px 10px;"
        f"text-align:right;border-bottom:2px solid {DARK_TEXT};white-space:nowrap;"
    )

    head_cells: list[str] = []
    if show_index:
        for name in idx_names:
            head_cells.append(f'<th style="{th_idx_style}">{html.escape(name or "Index")}</th>')
    for col in frame.columns:
        is_num = pd.api.types.is_numeric_dtype(frame[col].dtype)
        st = th_col_style if is_num else th_idx_style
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
                    f'margin-top:5px;min-width:76px;overflow:hidden;">'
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

    table_html = (
        f'<div style="overflow-x:auto;margin:8px 0 16px 0;font-family:{FONT_STACK};">'
        f"{cap_html}"
        f'<table style="border-collapse:collapse;font-family:{FONT_STACK};font-size:13px;'
        f'color:{DARK_TEXT};background-color:{PLOT_BG};border:1px solid {SAND_EDGE};">'
        f"<thead><tr>{''.join(head_cells)}</tr></thead>"
        f"<tbody>{''.join(body_rows)}</tbody>"
        f"</table></div>"
    )
    display(HTML(table_html))


# ======================================================================
# EDITORIAL CHART PRIMITIVES & HIGH-CONTRAST PLOTTERS
# ======================================================================
def finalize_editorial_chart(
    ax: plt.Axes,
    title: str,
    subtitle: str,
    *,
    footnote: str = "NYC Coffee Shop POS Logs | Jan–Jun 2023 | Currency Unstated",
    hide_y_axis: bool = False,
    hide_x_axis: bool = False,
    grid_axis: str = "y",
    title_pad: int = 30,
    subtitle_pad: int = 11,
    footnote_pad: int | None = None,
) -> plt.Axes:
    """Apply bold high-contrast action title, readable subtitle, spine cleanup, and footnote."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    if hide_y_axis:
        ax.spines["left"].set_visible(False)
        ax.set_yticks([])
        ax.set_ylabel("")
        ax.grid(False, axis="y")
    else:
        ax.spines["left"].set_color(SAND_EDGE)

    if hide_x_axis:
        ax.spines["bottom"].set_visible(False)
        ax.set_xticks([])
        ax.set_xlabel("")
        ax.grid(False, axis="x")
    else:
        ax.spines["bottom"].set_color(SAND_EDGE)

    if not hide_y_axis and not hide_x_axis:
        ax.grid(grid_axis != "none", axis=grid_axis if grid_axis != "none" else "both")
    elif hide_y_axis and not hide_x_axis:
        ax.grid(grid_axis in ("x", "both"), axis="x")
    elif hide_x_axis and not hide_y_axis:
        ax.grid(grid_axis in ("y", "both"), axis="y")

    ax.annotate(
        title,
        xy=(0.0, 1.0),
        xycoords="axes fraction",
        xytext=(0, title_pad),
        textcoords="offset points",
        ha="left",
        va="bottom",
        fontsize=14,
        fontweight="bold",
        color=DARK_TEXT,
    )
    ax.annotate(
        subtitle,
        xy=(0.0, 1.0),
        xycoords="axes fraction",
        xytext=(0, subtitle_pad),
        textcoords="offset points",
        ha="left",
        va="bottom",
        fontsize=10.5,
        color=SUB_TEXT,
    )

    if footnote:
        if footnote_pad is None:
            if hide_x_axis:
                footnote_pad = -18
            elif ax.get_xlabel():
                footnote_pad = -48
            else:
                footnote_pad = -36
        ax.annotate(
            footnote,
            xy=(0.0, 0.0),
            xycoords="axes fraction",
            xytext=(0, footnote_pad),
            textcoords="offset points",
            ha="left",
            va="top",
            fontsize=8.8,
            color=SUB_TEXT,
        )
    return ax


def _apply_heatmap_contrast(
    ax: plt.Axes,
    cmap: LinearSegmentedColormap,
    vmin: float,
    vmax: float,
    suffix: str = "",
) -> None:
    """Switch heatmap annotation text between crisp white and near-black by luminance."""
    span = vmax - vmin if vmax != vmin else 1.0
    for txt in ax.texts:
        raw = txt.get_text().strip()
        try:
            val = float(raw.replace(",", "").replace("%", ""))
        except ValueError:
            continue
        norm = min(max((val - vmin) / span, 0.0), 1.0)
        r, g, b, _ = cmap(norm)
        lum = 0.299 * r + 0.587 * g + 0.114 * b
        txt.set_color(WHITE if lum < 0.50 else DARK_TEXT)
        txt.set_fontweight("bold")
        txt.set_fontsize(9.8)
        if suffix and not raw.endswith(suffix):
            txt.set_text(f"{raw}{suffix}")


def _place_right_labels(
    ax: plt.Axes,
    x_pos: float,
    items: Sequence[tuple[float, str, str]],
    min_gap_frac: float = 0.09,
) -> None:
    """Place non-overlapping end-of-line labels on the right margin with thin connectors."""
    ymin, ymax = ax.get_ylim()
    yrange = ymax - ymin if ymax != ymin else 1.0
    min_gap = yrange * min_gap_frac

    sorted_items = sorted(items, key=lambda t: t[0])
    placed_y: list[float] = []
    for y_val, _, _ in sorted_items:
        target = y_val
        if placed_y and target - placed_y[-1] < min_gap:
            target = placed_y[-1] + min_gap
        placed_y.append(target)

    if placed_y and placed_y[-1] > ymax - yrange * 0.04:
        shift = placed_y[-1] - (ymax - yrange * 0.04)
        placed_y = [p - shift for p in placed_y]

    x0, x1 = ax.get_xlim()
    x_span = x1 - x0 if x1 != x0 else 1.0
    text_x = x_pos + x_span * 0.028

    for (y_val, label, color), y_text in zip(sorted_items, placed_y):
        if abs(y_text - y_val) > yrange * 0.012:
            ax.plot(
                [x_pos + x_span * 0.004, text_x - x_span * 0.006],
                [y_val, y_text],
                color=color,
                linewidth=1.0,
                alpha=0.8,
                clip_on=False,
            )
        ax.text(
            text_x,
            y_text,
            label,
            color=color,
            fontsize=10.0,
            fontweight="bold",
            va="center",
            ha="left",
            clip_on=False,
        )


def _bar_edge(color: str) -> str:
    return SAND_EDGE if color == TOASTED_SAND else color


def plot_qty_distribution(df: pd.DataFrame) -> None:
    """Plot 12.1 transaction quantity bar chart with bulk-order callout."""
    qty_counts = df["transaction_qty"].value_counts().sort_index()
    share_le3 = qty_counts.loc[qty_counts.index <= 3].sum() / len(df) * 100
    bulk_n = int(qty_counts.loc[qty_counts.index >= 4].sum())

    fig, ax = plt.subplots(figsize=(10.4, 4.7))
    colors = [
        ESPRESSO if q in (1, 2) else (TOASTED_SAND if q == 3 else TERRACOTTA)
        for q in qty_counts.index
    ]
    bars = ax.bar(
        qty_counts.index.astype(str),
        qty_counts.values,
        color=colors,
        edgecolor=[_bar_edge(c) for c in colors],
        linewidth=0.8,
        width=0.58,
    )
    for bar, val in zip(bars, qty_counts.values):
        pct = val / len(df) * 100
        lbl = f"{val:,}\n({pct:.1f}%)" if pct >= 0.5 else f"{val:,}\n({pct:.2f}%)"
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + qty_counts.max() * 0.02,
            lbl,
            ha="center",
            va="bottom",
            fontsize=9.6,
            fontweight="bold",
            color=DARK_TEXT,
        )

    ax.set_ylim(0, qty_counts.max() * 1.24)
    ax.set_xlabel("Units per transaction (transaction_qty)")
    ax.annotate(
        f"Bulk tail (Qty >= 4): {bulk_n} rows\nOrders <= 3 units: {share_le3:.2f}%",
        xy=(4.0, qty_counts.max() * 0.125),
        xytext=(3.1, qty_counts.max() * 0.58),
        fontsize=9.6,
        fontweight="semibold",
        color=DARK_TEXT,
        bbox=dict(boxstyle="round,pad=0.4", facecolor=CANVAS_BG, edgecolor=TERRACOTTA, lw=1.2),
        arrowprops=dict(arrowstyle="->", color=TERRACOTTA, lw=1.3, connectionstyle="arc3,rad=0.15"),
    )
    finalize_editorial_chart(
        ax,
        title=f"{share_le3:.2f}% of Transactions Contain 1–3 Units",
        subtitle=f"Transaction count by unit quantity | Highlights core 1–2 unit orders vs {bulk_n} bulk orders",
        hide_y_axis=True,
    )
    plt.show()


def plot_log_histogram(
    series: pd.Series,
    *,
    bins: np.ndarray,
    fence: float,
    title: str,
    subtitle: str,
    xlabel: str,
    fence_note: str,
    highlight_tail: bool = False,
) -> None:
    """Plot log-scale histogram highlighting IQR-flagged tail in Burnt Terracotta."""
    fig, ax = plt.subplots(figsize=(10.6, 4.7))
    counts, edges, patches = ax.hist(series, bins=bins, log=True, edgecolor=PLOT_BG, linewidth=0.7)
    for left_edge, patch in zip(edges[:-1], patches):
        patch.set_facecolor(TERRACOTTA if left_edge >= fence else ESPRESSO)

    max_count = float(np.max(counts))
    x_max = float(edges[-1])
    y_top = max_count * 1.65
    ax.axvline(fence, color=TERRACOTTA, linestyle="--", linewidth=1.6)
    ax.annotate(
        fence_note,
        xy=(fence, max_count * 0.14),
        xytext=(fence + x_max * 0.065, max_count * 0.36),
        fontsize=9.5,
        fontweight="semibold",
        color=DARK_TEXT,
        bbox=dict(boxstyle="round,pad=0.38", facecolor=CANVAS_BG, edgecolor=TERRACOTTA, lw=1.2),
        arrowprops=dict(arrowstyle="->", color=TERRACOTTA, lw=1.2),
    )

    if highlight_tail:
        tail_val = float(series.max())
        tail_n = int((series == tail_val).sum())
        ax.annotate(
            f"{tail_n} Civet Cat bulk orders\n(8 x 45.00 = {tail_val:.2f})",
            xy=(tail_val, max(tail_n, 1)),
            xytext=(tail_val * 0.66, max_count * 0.003),
            fontsize=9.5,
            fontweight="semibold",
            color=DARK_TEXT,
            bbox=dict(boxstyle="round,pad=0.38", facecolor=CANVAS_BG, edgecolor=ESPRESSO, lw=1.1),
            arrowprops=dict(arrowstyle="->", color=ESPRESSO, lw=1.2),
        )

    ax.set_xlabel(xlabel)
    ax.set_ylabel("Transactions (log scale)")
    ax.set_xlim(0, x_max * 1.02)
    ax.set_ylim(0.8, y_top)
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda y, _: f"{int(y):,}" if y >= 1 else ""))
    finalize_editorial_chart(ax, title=title, subtitle=subtitle)
    plt.show()


def plot_ranked_barh(
    series: pd.Series,
    *,
    title: str,
    subtitle: str,
    colors: Sequence[str],
    total: float | None = None,
    ref_line: float | None = None,
    ref_label: str | None = None,
    val_fmt: str = "{:,.0f}",
    xlim_mult: float = 1.28,
    figsize: tuple[float, float] = (10.6, 4.9),
) -> None:
    """Plot directly labeled horizontal bar chart with high-contrast text."""
    s_asc = series.sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=figsize)
    bars = ax.barh(
        s_asc.index.astype(str),
        s_asc.values,
        color=list(colors),
        edgecolor=[_bar_edge(c) for c in colors],
        linewidth=0.8,
        height=0.64,
    )
    if ref_line is not None:
        ax.axvline(ref_line, color=SUB_TEXT, linestyle="--", linewidth=1.3, zorder=2)
        if ref_label:
            ax.text(
                ref_line + float(s_asc.max()) * 0.018,
                0.15,
                ref_label,
                ha="left",
                va="bottom",
                fontsize=9.5,
                fontweight="bold",
                color=SUB_TEXT,
                bbox=dict(facecolor=PLOT_BG, edgecolor="none", pad=0.8),
            )

    for bar, val in zip(bars, s_asc.values):
        txt = val_fmt.format(val)
        if total:
            txt = f"{txt} ({val / total * 100:.1f}%)"
        ax.text(
            val + float(s_asc.max()) * 0.015,
            bar.get_y() + bar.get_height() / 2,
            txt,
            va="center",
            ha="left",
            fontsize=10.0,
            fontweight="bold",
            color=DARK_TEXT,
            bbox=dict(facecolor=PLOT_BG, edgecolor="none", pad=0.8),
            zorder=4,
        )

    ax.set_xlim(0, float(s_asc.max()) * xlim_mult)
    finalize_editorial_chart(ax, title=title, subtitle=subtitle, hide_x_axis=True)
    plt.show()


def plot_store_bars(
    series: pd.Series,
    *,
    title: str,
    subtitle: str,
    total: float | None = None,
    ref_line: float | None = None,
    ref_label: str | None = None,
    val_fmt: str = "{:,.0f}",
) -> None:
    """Plot branch comparison bars using the locked Power BI store color map."""
    s_desc = series.sort_values(ascending=False)
    colors = [STORE_COLORS[str(s)] for s in s_desc.index]

    fig, ax = plt.subplots(figsize=(9.8, 4.5))
    bars = ax.bar(s_desc.index.astype(str), s_desc.values, color=colors, width=0.50)

    if ref_line is not None:
        ax.axhline(ref_line, color=SUB_TEXT, linestyle="--", linewidth=1.3, zorder=2)
        if ref_label:
            ax.annotate(
                ref_label,
                xy=(1.5, ref_line),
                xytext=(1.5, float(s_desc.max()) * 1.13),
                ha="center",
                va="bottom",
                fontsize=9.5,
                fontweight="bold",
                color=SUB_TEXT,
                bbox=dict(boxstyle="round,pad=0.3", facecolor=CANVAS_BG, edgecolor=SAND_EDGE, lw=0.9),
                arrowprops=dict(arrowstyle="->", color=SUB_TEXT, lw=1.1),
            )

    for bar, val in zip(bars, s_desc.values):
        txt = val_fmt.format(val)
        if total:
            txt = f"{txt} ({val / total * 100:.1f}%)"
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + float(s_desc.max()) * 0.02,
            txt,
            ha="center",
            va="bottom",
            fontsize=10.2,
            fontweight="bold",
            color=DARK_TEXT,
            bbox=dict(facecolor=PLOT_BG, edgecolor="none", pad=1.0),
            zorder=4,
        )

    ax.set_ylim(0, float(s_desc.max()) * (1.23 if ref_line else 1.18))
    finalize_editorial_chart(ax, title=title, subtitle=subtitle, hide_y_axis=True)
    plt.show()


def plot_daily_tx_hist(daily: pd.DataFrame) -> None:
    """Plot 12.6 daily transaction distribution with mean callout."""
    mean_tx = float(daily["transactions"].mean())
    min_tx = int(daily["transactions"].min())
    max_tx = int(daily["transactions"].max())

    fig, ax = plt.subplots(figsize=(10.6, 4.6))
    ax.hist(daily["transactions"], bins=20, color=CARAMEL, edgecolor=PLOT_BG, linewidth=1.0)
    ax.axvline(mean_tx, color=ESPRESSO, linestyle="--", linewidth=1.7)
    ax.annotate(
        f"Daily mean: {mean_tx:,.0f} tx/day\nRange: {min_tx:,} to {max_tx:,}",
        xy=(mean_tx, ax.get_ylim()[1] * 0.78),
        xytext=(mean_tx + 72, ax.get_ylim()[1] * 0.76),
        fontsize=9.6,
        fontweight="semibold",
        color=DARK_TEXT,
        bbox=dict(boxstyle="round,pad=0.38", facecolor=CANVAS_BG, edgecolor=ESPRESSO, lw=1.1),
        arrowprops=dict(arrowstyle="->", color=ESPRESSO, lw=1.2),
    )
    ax.set_xlabel("Transactions in a single trading day")
    ax.set_ylabel("Number of trading days")
    finalize_editorial_chart(
        ax,
        title=f"Daily Store Network Volume Averages {mean_tx:,.0f} Transactions Across {len(daily)} Days",
        subtitle="Distribution of daily transaction counts (Jan–Jun 2023) | Right shift reflects spring growth",
    )
    plt.show()


def plot_hourly_bars(
    series: pd.Series,
    *,
    title: str,
    subtitle: str,
    mode: str = "tx",
    annotate_drop: bool = False,
) -> None:
    """Plot 12.7 / 16.1 hourly profile highlighting peak hour and 07:00–09:00 rush."""
    peak_hr = int(series.idxmax())
    peak_val = float(series.max())
    colors = [
        ESPRESSO if h == peak_hr else (TERRACOTTA if h in (7, 8, 9) else (CARAMEL if h == 6 else TOASTED_SAND))
        for h in series.index
    ]

    fig, ax = plt.subplots(figsize=(11.2, 4.7))
    bars = ax.bar(
        series.index.astype(str),
        series.values,
        color=colors,
        edgecolor=[_bar_edge(c) for c in colors],
        linewidth=0.7,
        width=0.68,
    )
    for bar, val in zip(bars, series.values):
        if mode == "sales":
            lbl = f"{val / 1000:.0f}K" if val >= 10000 else f"{val / 1000:.1f}K"
        else:
            lbl = f"{val / 1000:.1f}K" if val >= 1000 else f"{val:,.0f}"
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + peak_val * 0.018,
            lbl,
            ha="center",
            va="bottom",
            fontsize=9.4,
            fontweight="bold",
            color=DARK_TEXT,
        )

    ax.set_ylim(0, peak_val * 1.21)
    ax.set_xlabel("Hour of day (24-hour clock)")
    if annotate_drop:
        hr11_val = float(series.loc[11])
        drop_pct = (hr11_val - peak_val) / peak_val * 100
        ax.annotate(
            f"Peak: {peak_hr:02d}:00 ({peak_val:,.0f})\nDrop at 11:00: {drop_pct:.1f}%",
            xy=(list(series.index).index(11) + 0.24, hr11_val),
            xytext=(list(series.index).index(11) + 1.4, peak_val * 0.86),
            fontsize=9.5,
            fontweight="semibold",
            color=DARK_TEXT,
            bbox=dict(boxstyle="round,pad=0.38", facecolor=CANVAS_BG, edgecolor=TERRACOTTA, lw=1.1),
            arrowprops=dict(arrowstyle="->", color=TERRACOTTA, lw=1.2),
        )
    else:
        ax.annotate(
            f"Peak: {peak_hr:02d}:00 ({int(peak_val):,} tx)",
            xy=(list(series.index).index(peak_hr), peak_val),
            xytext=(list(series.index).index(peak_hr) + 1.5, peak_val * 0.96),
            fontsize=9.6,
            fontweight="bold",
            color=ESPRESSO,
            arrowprops=dict(arrowstyle="->", color=ESPRESSO, lw=1.2),
        )

    finalize_editorial_chart(ax, title=title, subtitle=subtitle, hide_y_axis=True)
    plt.show()


def plot_monthly_bars(monthly: pd.DataFrame) -> None:
    """Plot 13.1 monthly revenue bars with daily-rate MoM growth labels."""
    labels = [pd.to_datetime(m).strftime("%b") for m in monthly.index]
    peak_idx = monthly["sales"].idxmax()
    colors = [
        ESPRESSO
        if m == peak_idx
        else (TERRACOTTA if m == "2023-05" else (CARAMEL if m in ("2023-03", "2023-04") else TOASTED_SAND))
        for m in monthly.index
    ]
    ratio = monthly["sales"].iloc[-1] / monthly["sales"].iloc[0]

    fig, ax = plt.subplots(figsize=(10.2, 4.7))
    bars = ax.bar(
        labels,
        monthly["sales"],
        color=colors,
        edgecolor=[_bar_edge(c) for c in colors],
        linewidth=0.8,
        width=0.56,
    )
    for bar, (_, row) in zip(bars, monthly.iterrows()):
        g = row["sales_per_day_growth_pct"]
        g_txt = f"\n({g:+.1f}%/d)" if pd.notna(g) else ""
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            row["sales"] + monthly["sales"].max() * 0.02,
            f"{row['sales']:,.0f}{g_txt}",
            ha="center",
            va="bottom",
            fontsize=9.6,
            fontweight="bold",
            color=DARK_TEXT,
        )

    ax.set_ylim(0, monthly["sales"].max() * 1.2)
    finalize_editorial_chart(
        ax,
        title=f"Monthly Sales More Than Doubled From January to June ({ratio:.2f}x Total)",
        subtitle=f"Monthly calculated sales with MoM daily-rate growth | Peak in June ({monthly.loc[peak_idx, 'sales']:,.0f})",
        hide_y_axis=True,
    )
    plt.show()


def plot_monthly_velocity_area(monthly: pd.DataFrame) -> None:
    """Plot 13.2 daily average sales area trajectory."""
    labels = [pd.to_datetime(m).strftime("%b") for m in monthly.index]
    y_m = monthly["sales_per_day"].to_numpy()
    x_m = np.arange(len(labels))
    jan_avg, jun_avg = float(y_m[0]), float(y_m[-1])
    scale_x = jun_avg / jan_avg
    pct_gain = (scale_x - 1) * 100

    fig, ax = plt.subplots(figsize=(10.4, 4.7))
    ax.fill_between(x_m, y_m, color=CARAMEL, alpha=0.25)
    ax.plot(x_m, y_m, color=ESPRESSO, marker="o", markersize=7.0, linewidth=2.6)
    for xi, yi in zip(x_m, y_m):
        ax.text(
            xi,
            yi + y_m.max() * 0.032,
            f"{yi:,.0f}",
            ha="center",
            va="bottom",
            fontsize=10.2,
            fontweight="bold",
            color=DARK_TEXT,
        )

    ax.annotate(
        f"Jan {jan_avg:,.0f} -> Jun {jun_avg:,.0f}\n(+{pct_gain:.1f}% | {scale_x:.2f}x scaling)",
        xy=(x_m[-1], y_m[-1] - y_m.max() * 0.025),
        xytext=(3.15, y_m.max() * 0.34),
        fontsize=9.6,
        fontweight="bold",
        color=DARK_TEXT,
        bbox=dict(boxstyle="round,pad=0.4", facecolor=CANVAS_BG, edgecolor=TERRACOTTA, lw=1.2),
        arrowprops=dict(arrowstyle="->", color=TERRACOTTA, lw=1.3, connectionstyle="arc3,rad=0.12"),
    )
    ax.set_xticks(x_m)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, y_m.max() * 1.18)
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    ax.set_ylabel("Sales per trading day")
    finalize_editorial_chart(
        ax,
        title=f"Daily Sales Scaled {scale_x:.2f}x From January to June",
        subtitle="Average sales per trading day by month | Normalizes 28-day February (+3.2%/day vs Jan)",
    )
    plt.show()


def plot_daily_trend(daily: pd.DataFrame) -> None:
    """Plot 13.3 daily revenue and 7-day centered moving average."""
    best_day = daily["sales"].idxmax()
    best_val = float(daily.loc[best_day, "sales"])
    low_day = daily["sales"].idxmin()
    low_val = float(daily.loc[low_day, "sales"])

    fig, ax = plt.subplots(figsize=(11.0, 4.8))
    ax.plot(daily.index, daily["sales"], color=TOASTED_SAND, linewidth=1.2, label="Daily Sales", zorder=2)
    ax.plot(daily.index, daily["sales_7d_mean"], color=ESPRESSO, linewidth=2.7, label="7D Centered Moving Avg", zorder=3)
    ax.scatter([best_day, low_day], [best_val, low_val], color=TERRACOTTA, s=42, zorder=4)
    ax.annotate(
        f"Best day: {best_day.strftime('%b %d')} ({best_val:,.0f})",
        xy=(best_day, best_val),
        xytext=(best_day - pd.Timedelta(days=50), best_val * 0.98),
        fontsize=9.5,
        fontweight="bold",
        color=DARK_TEXT,
        arrowprops=dict(arrowstyle="->", color=TERRACOTTA, lw=1.2),
    )
    ax.annotate(
        f"Lowest: {low_day.strftime('%b %d')} ({low_val:,.0f})",
        xy=(low_day, low_val),
        xytext=(low_day + pd.Timedelta(days=8), low_val * 0.62),
        fontsize=9.5,
        fontweight="semibold",
        color=SUB_TEXT,
        arrowprops=dict(arrowstyle="->", color=SUB_TEXT, lw=1.1),
    )
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    ax.set_ylim(0, best_val * 1.12)
    ax.set_ylabel("Daily sales")
    ax.legend(loc="upper left")
    finalize_editorial_chart(
        ax,
        title=f"Steady Spring Acceleration Lifts Daily Revenue to {best_val:,.0f} in {best_day.strftime('%B')}",
        subtitle=f"Daily calculated sales with 7-day centered moving average across {len(daily)} continuous trading days",
    )
    plt.show()


def plot_weekly_bars(full_weeks: pd.DataFrame) -> None:
    """Plot 13.4 complete Monday–Sunday weekly sales bars."""
    best_wk = full_weeks["sales"].idxmax()
    best_val = float(full_weeks.loc[best_wk, "sales"])
    first_wk = full_weeks.index[0]
    first_val = float(full_weeks.iloc[0]["sales"])
    colors = [
        ESPRESSO if v >= 36000 else (CARAMEL if v >= 24000 else TOASTED_SAND)
        for v in full_weeks["sales"]
    ]

    fig, ax = plt.subplots(figsize=(11.0, 4.7))
    ax.bar(
        full_weeks.index,
        full_weeks["sales"],
        width=5.3,
        color=colors,
        edgecolor=[_bar_edge(c) for c in colors],
        linewidth=0.7,
    )
    ax.text(
        first_wk,
        first_val + best_val * 0.02,
        f"{first_val / 1000:.1f}K",
        ha="center",
        va="bottom",
        fontsize=9.5,
        fontweight="bold",
        color=SUB_TEXT,
    )
    ax.text(
        best_wk,
        best_val + best_val * 0.02,
        f"Peak: {best_val / 1000:.1f}K\n({best_wk.strftime('%b %d')})",
        ha="center",
        va="bottom",
        fontsize=9.6,
        fontweight="bold",
        color=ESPRESSO,
    )
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    ax.set_ylim(0, best_val * 1.19)
    ax.set_ylabel("Weekly sales")
    finalize_editorial_chart(
        ax,
        title=f"Full-Week Sales Climbed From {first_val:,.0f} in January to {best_val:,.0f} in Mid-June",
        subtitle=f"Calculated sales across {len(full_weeks)} complete Monday–Sunday weeks (2 partial boundary weeks excluded)",
    )
    plt.show()


def plot_store_lines(
    frame: pd.DataFrame,
    *,
    title: str,
    subtitle: str,
    ylabel: str,
    xlabel: str = "",
    x_labels: Sequence[str] | None = None,
    ylim_bottom: float | None = None,
    end_fmt: str = "{:,.0f}",
    callout: tuple[str, tuple[float, float], tuple[float, float]] | None = None,
) -> None:
    """Plot multi-line store trajectories with collision-free right-margin labels."""
    fig, ax = plt.subplots(figsize=(11.0, 4.8))
    x_vals = np.arange(len(frame.index)) if x_labels is not None else frame.index.to_numpy()
    end_items: list[tuple[float, str, str]] = []

    for store in frame.columns:
        y_vals = frame[store].to_numpy()
        color = STORE_COLORS[str(store)]
        ax.plot(x_vals, y_vals, marker="o", markersize=5.5, linewidth=2.4, color=color)
        end_items.append((float(y_vals[-1]), f"{store} ({end_fmt.format(y_vals[-1])})", color))

    if callout:
        txt, xy_pt, text_pt = callout
        ax.annotate(
            txt,
            xy=xy_pt,
            xytext=text_pt,
            fontsize=9.4,
            fontweight="semibold",
            color=DARK_TEXT,
            bbox=dict(boxstyle="round,pad=0.38", facecolor=CANVAS_BG, edgecolor=CARAMEL, lw=1.1),
            arrowprops=dict(arrowstyle="->", color=CARAMEL, lw=1.2),
        )

    if x_labels is not None:
        ax.set_xticks(x_vals)
        ax.set_xticklabels(list(x_labels))
        ax.set_xlim(-0.15, len(x_labels) - 0.1)
    else:
        ax.set_xticks(x_vals)
        ax.set_xlim(float(x_vals[0]) - 0.4, float(x_vals[-1]) + 0.5)

    y_low = ylim_bottom if ylim_bottom is not None else -1.5
    ax.set_ylim(y_low, float(frame.to_numpy().max()) * 1.12)
    ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
    if xlabel:
        ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    _place_right_labels(ax, float(x_vals[-1]), end_items)
    finalize_editorial_chart(ax, title=title, subtitle=subtitle)
    plt.show()


def plot_coffee_heatmap(
    frame: pd.DataFrame,
    *,
    title: str,
    subtitle: str,
    cbar_label: str,
    fmt: str = ".1f",
    suffix: str = "",
    xlabel: str = "",
    diverging: bool = False,
    figsize: tuple[float, float] = (10.2, 5.2),
) -> None:
    """Plot Coffee Roast or Diverging heatmap with luminance-switched cell contrast."""
    cmap = COFFEE_DIVERGING_CMAP if diverging else COFFEE_CMAP
    vmin = -1.0 if diverging else 0.0
    vmax = 1.0 if diverging else float(frame.to_numpy().max())

    fig, ax = plt.subplots(figsize=figsize)
    sns.heatmap(
        frame,
        annot=True,
        fmt=fmt,
        cmap=cmap,
        vmin=vmin,
        vmax=vmax,
        center=0.0 if diverging else None,
        square=diverging,
        linewidths=1.6,
        linecolor=PLOT_BG,
        cbar_kws={"label": cbar_label, "shrink": 0.88},
        ax=ax,
    )
    _apply_heatmap_contrast(ax, cmap, vmin, vmax, suffix=suffix)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("")
    ax.tick_params(axis="x", rotation=0)
    ax.tick_params(axis="y", rotation=0)
    finalize_editorial_chart(ax, title=title, subtitle=subtitle, grid_axis="none")
    plt.show()


def plot_pareto_curve(by_product: pd.DataFrame, products_for_80: int) -> None:
    """Plot 15.5 SKU Pareto combo chart (bars + cumulative revenue curve)."""
    ranks = np.arange(1, len(by_product) + 1)
    sku_sales = by_product["sales"].to_numpy()
    cum_share = by_product["cumulative_share_pct"].to_numpy()

    fig, ax = plt.subplots(figsize=(10.8, 5.0))
    ax.bar(
        ranks,
        sku_sales,
        color=TOASTED_SAND,
        edgecolor=SAND_EDGE,
        linewidth=0.4,
        width=0.72,
        zorder=2,
    )
    ax.set_ylabel("Individual SKU sales")
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda y, _: f"{y / 1000:.0f}K" if y > 0 else "0"))
    ax.set_ylim(0, sku_sales.max() * 1.15)
    ax.set_xlabel("Products ranked by calculated sales (1 to 80)")
    ax.set_xlim(0, len(by_product) + 2)

    ax2 = ax.twinx()
    ax2.spines["top"].set_visible(False)
    ax2.spines["left"].set_visible(False)
    ax2.spines["right"].set_color(SAND_EDGE)
    ax2.grid(False)
    ax2.plot(ranks, cum_share, color=ESPRESSO, linewidth=2.7, zorder=4)
    ax2.axhline(80, color=TERRACOTTA, linestyle="--", linewidth=1.3, zorder=3)
    ax2.axvline(products_for_80, color=TERRACOTTA, linestyle="--", linewidth=1.3, zorder=3)
    ax2.scatter([products_for_80], [cum_share[products_for_80 - 1]], color=TERRACOTTA, s=55, zorder=5)
    ax2.set_ylim(0, 108)
    ax2.set_ylabel("Cumulative share of sales (%)", color=ESPRESSO)
    ax2.tick_params(axis="y", colors=ESPRESSO, length=0)
    ax2.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:.0f}%"))

    ax2.annotate(
        f"80% Pareto threshold\n{products_for_80} of {len(by_product)} SKUs ({products_for_80 / len(by_product) * 100:.1f}%)",
        xy=(products_for_80, cum_share[products_for_80 - 1]),
        xytext=(products_for_80 + 7, 63),
        fontsize=9.6,
        fontweight="bold",
        color=DARK_TEXT,
        bbox=dict(boxstyle="round,pad=0.4", facecolor=CANVAS_BG, edgecolor=TERRACOTTA, lw=1.2),
        arrowprops=dict(arrowstyle="->", color=TERRACOTTA, lw=1.2),
    )

    finalize_editorial_chart(
        ax,
        title=f"{products_for_80} of {len(by_product)} SKUs Generate 80% of Revenue",
        subtitle="SKU sales bars (left) vs cumulative revenue curve (right) | Dashed lines mark the 80% threshold",
    )
    plt.show()


def plot_category_bars(
    series: pd.Series,
    *,
    colors: Sequence[str],
    title: str,
    subtitle: str,
    x_labels: Sequence[str] | None = None,
    share_base: float | None = None,
    two_line_sales: Sequence[float] | None = None,
    ref_line: float | None = None,
    legend_items: Sequence[tuple[str, str]] | None = None,
) -> None:
    """Plot directly labeled vertical category/tier/weekday bars."""
    fig, ax = plt.subplots(figsize=(10.2, 4.6))
    bars = ax.bar(
        series.index.astype(str),
        series.values,
        color=list(colors),
        edgecolor=[_bar_edge(c) for c in colors],
        linewidth=0.8,
        width=0.52,
    )
    if ref_line is not None:
        ax.axhline(ref_line, color=SUB_TEXT, linestyle="--", linewidth=1.3, zorder=2)

    for idx, (bar, val) in enumerate(zip(bars, series.values)):
        if two_line_sales is not None:
            lbl = f"{val:.1f}%\n({two_line_sales[idx] / 1000:.0f}K)"
        elif share_base is not None:
            lbl = f"{val:,.0f} ({val / share_base * 100:.1f}%)"
        else:
            lbl = f"{val:,.0f}"
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + float(series.max()) * 0.022,
            lbl,
            ha="center",
            va="bottom",
            fontsize=10.0,
            fontweight="bold",
            color=DARK_TEXT,
            bbox=dict(facecolor=PLOT_BG, edgecolor="none", pad=0.9),
            zorder=4,
        )

    if x_labels is not None:
        ax.set_xticks(range(len(series)))
        ax.set_xticklabels(list(x_labels))

    if legend_items:
        ax.legend(
            handles=[Patch(facecolor=c, label=lbl) for lbl, c in legend_items],
            ncol=len(legend_items),
            loc="lower left",
            bbox_to_anchor=(0.0, 1.01),
            frameon=False,
        )
        t_pad, s_pad = 48, 29
    else:
        t_pad, s_pad = 30, 11

    ax.set_ylim(0, float(series.max()) * (1.24 if two_line_sales is not None else 1.19))
    finalize_editorial_chart(
        ax,
        title=title,
        subtitle=subtitle,
        hide_y_axis=True,
        title_pad=t_pad,
        subtitle_pad=s_pad,
    )
    plt.show()


def plot_period_mix_stacked(period_mix: pd.DataFrame) -> None:
    """Plot 16.4 100% stacked horizontal day-period mix by store."""
    mix_order = period_mix.sort_values("Morning", ascending=True)
    fig, ax = plt.subplots(figsize=(10.6, 4.1))
    left = np.zeros(len(mix_order))

    for period in mix_order.columns:
        vals = mix_order[period].to_numpy()
        color = DAY_PERIOD_COLORS[str(period)]
        ax.barh(
            mix_order.index.astype(str),
            vals,
            left=left,
            color=color,
            height=0.52,
            edgecolor=PLOT_BG,
            linewidth=1.5,
            label=str(period),
        )
        txt_color = WHITE if color in (ESPRESSO, TERRACOTTA) else DARK_TEXT
        for y_i, (l_val, w_val) in enumerate(zip(left, vals)):
            if w_val >= 8.0:
                ax.text(
                    l_val + w_val / 2,
                    y_i,
                    f"{w_val:.1f}%",
                    ha="center",
                    va="center",
                    fontsize=9.8,
                    fontweight="bold",
                    color=txt_color,
                )
        left += vals

    ax.set_xlim(0, 100)
    ax.legend(
        ncol=4,
        loc="lower left",
        bbox_to_anchor=(0.0, 1.01),
        frameon=False,
        handlelength=1.2,
        columnspacing=1.5,
    )
    top_s = str(mix_order.index[-1])
    bot_s = str(mix_order.index[0])
    finalize_editorial_chart(
        ax,
        title=(
            f"{top_s} Concentrates {mix_order.loc[top_s, 'Morning']:.1f}% of Visits "
            f"in the Morning vs {mix_order.loc[bot_s, 'Morning']:.1f}% at {bot_s}"
        ),
        subtitle="Share of each branch's transactions across day periods (100% stacked)",
        hide_x_axis=True,
        title_pad=48,
        subtitle_pad=29,
    )
    plt.show()


def plot_price_sales_scatter(sample: pd.DataFrame) -> None:
    """Plot 17.1 log-log unit_price vs sales_amount scatter with quantity rays."""
    fig, ax = plt.subplots(figsize=(10.6, 4.8))
    ax.scatter(
        sample["unit_price"],
        sample["sales_amount"],
        s=18,
        alpha=0.38,
        color=ESPRESSO,
        edgecolors="none",
        zorder=3,
    )
    x_ray = np.array([0.8, 45.0])
    for mult, label in [(1, "1 unit (y = x)"), (2, "2 units"), (3, "3 units")]:
        ax.plot(x_ray, x_ray * mult, color=CARAMEL, linestyle="--", linewidth=1.1, alpha=0.9, zorder=2)
        ax.text(48.5, 45.0 * mult, label, ha="left", va="center", fontsize=9.4, color=SUB_TEXT, fontweight="bold")

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xticks([1, 2, 5, 10, 20, 45])
    ax.set_yticks([1, 2, 5, 10, 20, 50, 100, 360])
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"{x:g}"))
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda y, _: f"{y:g}"))
    ax.set_xlim(0.7, 84)
    ax.set_ylim(0.7, 450)
    ax.set_xlabel("unit_price (log scale)")
    ax.set_ylabel("sales_amount (log scale)")
    finalize_editorial_chart(
        ax,
        title="Discrete Order Quantities Form Parallel Revenue Bands Across Unit Prices",
        subtitle=f"Unit price vs calculated sales on log-log axes (random sample of {len(sample):,} transactions)",
        grid_axis="both",
    )
    plt.show()


def plot_price_sales_hexbin(df: pd.DataFrame) -> None:
    """Plot 17.2 full-dataset log-log hexbin density."""
    civet_n = int((df["sales_amount"] == 360.0).sum())
    fig, ax = plt.subplots(figsize=(10.6, 4.8))
    hb = ax.hexbin(
        df["unit_price"],
        df["sales_amount"],
        gridsize=38,
        bins="log",
        xscale="log",
        yscale="log",
        mincnt=1,
        cmap=COFFEE_CMAP,
    )
    cb = fig.colorbar(hb, ax=ax)
    cb.set_label("Transactions (log10 count)")
    ax.annotate(
        f"Civet Cat bulk cluster\n({civet_n} rows at 45 x 8 = 360)",
        xy=(45, 360),
        xytext=(10.2, 220),
        fontsize=9.4,
        fontweight="semibold",
        color=DARK_TEXT,
        bbox=dict(boxstyle="round,pad=0.38", facecolor=CANVAS_BG, edgecolor=ESPRESSO, lw=1.0),
        arrowprops=dict(arrowstyle="->", color=ESPRESSO, lw=1.1),
    )
    ax.set_xticks([1, 2, 5, 10, 20, 45])
    ax.set_yticks([1, 2, 5, 10, 20, 50, 100, 360])
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"{x:g}"))
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda y, _: f"{y:g}"))
    ax.set_xlabel("unit_price (log scale)")
    ax.set_ylabel("sales_amount (log scale)")
    finalize_editorial_chart(
        ax,
        title=f"Full-Dataset Density Concentrates Around 2.50–4.50 Drinks Across {len(df):,} Rows",
        subtitle="Log-log hexbin density of unit_price vs sales_amount (all transactions)",
        grid_axis="both",
    )
    plt.show()


def plot_store_kde(sample: pd.DataFrame) -> None:
    """Plot 17.3 log-scale ticket density by branch."""
    fig, ax = plt.subplots(figsize=(10.6, 4.6))
    sns.kdeplot(
        data=sample,
        x="sales_amount",
        hue="store_location",
        log_scale=True,
        common_norm=False,
        palette=STORE_COLORS,
        linewidth=2.4,
        fill=True,
        alpha=0.10,
        ax=ax,
    )
    leg = ax.get_legend()
    if leg is not None:
        leg.set_title("")
        leg.set_frame_on(False)
    ax.set_xticks([1, 2, 3, 5, 10, 20, 50, 100, 360])
    ax.xaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"{x:g}"))
    ax.set_xlabel("sales_amount per transaction (log scale)")
    ax.set_ylabel("Density")
    finalize_editorial_chart(
        ax,
        title="Ticket-Size Distributions Overlap Closely Across All Three Stores",
        subtitle=f"Kernel density of sales_amount on log10 scale by branch ({len(sample):,}-row sample)",
    )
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
    from pygments.token import (
        Comment,
        Error,
        Keyword,
        Name,
        Number,
        Operator,
        Punctuation,
        String,
        Text,
    )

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
            lvl = match.group(1)
            inner = match.group(2)
            plain = html.unescape(re.sub(r"<[^>]+>", "", inner).strip())
            slug = _slugify(plain)
            if lvl in ("2",):
                toc_items.append((2, slug, plain))
            return f'<h{lvl} id="{slug}">{inner}</h{lvl}>'
        return re.sub(r"<h([1-3])>(.*?)</h\1>", _add_id, raw_html, flags=re.DOTALL)

    for cell in nb.cells:
        if cell.cell_type == "markdown":
            src = cell.source.strip()
            if src == "---":
                body_blocks.append('<hr class="section-divider" />')
            else:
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
            otype = out.get("output_type")
            if otype == "stream":
                txt = "".join(out.get("text", ""))
                if txt.strip():
                    out_parts.append(f'<pre class="stream-out">{html.escape(txt.rstrip())}</pre>')
            else:
                data = out.get("data", {})
                if "image/png" in data:
                    b64 = data["image/png"]
                    if isinstance(b64, list):
                        b64 = "".join(b64)
                    b64 = b64.strip()
                    out_parts.append(
                        f'<div class="chart-frame"><img src="data:image/png;base64,{b64}" '
                        f'alt="Coffee Shop Chart" /></div>'
                    )
                elif "text/html" in data:
                    h_val = data["text/html"]
                    if isinstance(h_val, list):
                        h_val = "".join(h_val)
                    out_parts.append(f'<div class="html-out">{h_val}</div>')
                elif "text/plain" in data:
                    p_val = data["text/plain"]
                    if isinstance(p_val, list):
                        p_val = "".join(p_val)
                    if p_val.strip():
                        out_parts.append(f'<pre class="stream-out">{html.escape(p_val.rstrip())}</pre>')

        outputs_html = "".join(out_parts)
        if code_html or outputs_html:
            body_blocks.append(f'<div class="cell-block">{code_html}{outputs_html}</div>')

    toc_html = "".join(
        f'<a class="toc-link" href="#{slug}">{html.escape(title)}</a>'
        for _, slug, title in toc_items
    )

    page_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>NYC Coffee Shop Retail Analytics — Executive Report</title>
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
  body {{
    margin: 0;
    background-color: var(--canvas);
    color: var(--dark-roast);
    font-family: {FONT_STACK};
    line-height: 1.55;
  }}
  .layout {{
    display: flex;
    max-width: 1380px;
    margin: 0 auto;
    padding: 20px 24px 60px 24px;
    gap: 26px;
    align-items: flex-start;
  }}
  .sidebar {{
    position: sticky;
    top: 20px;
    width: 245px;
    flex-shrink: 0;
    background-color: var(--surface);
    border: 1px solid var(--sand-edge);
    border-top: 5px solid var(--espresso);
    border-radius: 10px;
    padding: 14px 14px 16px 14px;
    max-height: calc(100vh - 40px);
    overflow-y: auto;
  }}
  .sidebar-title {{
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 0.9px;
    text-transform: uppercase;
    color: var(--espresso);
    margin: 0 0 10px 0;
    padding-bottom: 8px;
    border-bottom: 1px solid var(--border);
  }}
  .toc-link {{
    display: block;
    color: var(--sub-text);
    text-decoration: none;
    font-size: 12.5px;
    font-weight: 600;
    padding: 5px 8px;
    border-radius: 6px;
    margin-bottom: 2px;
    border-left: 3px solid transparent;
  }}
  .toc-link:hover, .toc-link.active {{
    background-color: var(--canvas);
    color: var(--dark-roast);
    border-left-color: var(--terracotta);
  }}
  .main-col {{
    flex: 1 1 0;
    min-width: 0;
    max-width: 1060px;
  }}
  .report-toolbar {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    background-color: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 8px 14px;
    margin-bottom: 14px;
    font-size: 12.5px;
    color: var(--sub-text);
    font-weight: 600;
  }}
  .btn-code-all {{
    background-color: var(--espresso);
    color: #FFFFFF;
    border: none;
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    font-family: inherit;
  }}
  .btn-code-all:hover {{ background-color: #2B1A12; }}
  .md-block h1 {{
    font-size: 24px;
    color: var(--dark-roast);
    margin: 18px 0 8px 0;
  }}
  .md-block h2 {{
    font-size: 19px;
    font-weight: 800;
    color: var(--espresso);
    margin: 26px 0 10px 0;
    padding: 7px 12px;
    background-color: var(--surface);
    border: 1px solid var(--border);
    border-left: 5px solid var(--espresso);
    border-radius: 6px;
  }}
  .md-block h3 {{
    font-size: 15.5px;
    font-weight: 700;
    color: var(--sub-text);
    margin: 18px 0 8px 0;
  }}
  .md-block blockquote {{
    margin: 10px 0;
    padding: 10px 14px;
    background-color: var(--surface);
    border: 1px solid var(--border);
    border-left: 4px solid var(--terracotta);
    border-radius: 6px;
    color: var(--dark-roast);
  }}
  .section-divider {{
    border: none;
    border-top: 1px solid var(--sand-edge);
    margin: 26px 0 6px 0;
  }}
  .cell-block {{ margin: 8px 0 14px 0; }}
  details.code-fold {{
    margin: 6px 0 8px 0;
    border: 1px solid #3B271D;
    border-radius: 8px;
    overflow: hidden;
    background-color: #231712;
  }}
  summary.code-toggle {{
    list-style: none;
    cursor: pointer;
    padding: 7px 12px;
    background-color: #2E1D15;
    color: #F3D3A3;
    font-size: 12px;
    font-weight: 700;
    display: flex;
    align-items: center;
    gap: 6px;
    user-select: none;
  }}
  summary.code-toggle::-webkit-details-marker {{ display: none; }}
  details.code-fold[open] summary.code-toggle .chev {{ transform: rotate(90deg); }}
  .chev {{ display: inline-block; transition: transform 0.15s ease; }}
  .exec-badge {{ color: #E8B178; font-family: Consolas, 'Courier New', monospace; }}
  .code-wrap {{ overflow-x: auto; padding: 2px 0; }}
  .coffee-code {{ margin: 0; padding: 12px 14px; background-color: #231712 !important; }}
  .coffee-code pre {{
    margin: 0;
    font-family: Consolas, 'Cascadia Code', 'Courier New', monospace;
    font-size: 12.5px;
    line-height: 1.5;
    background-color: transparent !important;
  }}
  .stream-out {{
    background-color: var(--surface);
    color: var(--dark-roast);
    border: 1px solid var(--border);
    border-left: 4px solid var(--caramel);
    border-radius: 6px;
    padding: 9px 13px;
    margin: 6px 0 10px 0;
    font-family: Consolas, 'Courier New', monospace;
    font-size: 12.5px;
    font-weight: 600;
    overflow-x: auto;
  }}
  .chart-frame {{
    margin: 8px 0 14px 0;
    background-color: var(--canvas);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 6px;
  }}
  .chart-frame img {{
    display: block;
    width: 100%;
    height: auto;
    border-radius: 6px;
  }}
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
      <div class="sidebar-title">Report Contents</div>
      {toc_html}
    </aside>
    <main class="main-col">
      <div class="report-toolbar">
        <span>Coffee Shop Retail Analytics &middot; Static Interactive Edition (Code Collapsed by Default)</span>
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
