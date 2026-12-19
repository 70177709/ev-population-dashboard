"""
Publication-grade Matplotlib & Seaborn chart functions for the
Washington State Electric Vehicle Intelligence Dashboard.

Executive Dark Slate Theme:
- Canvas / Card Background: #1E293B
- Primary Accent: Electric Teal #14B8A6
- Secondary Accent: Cyan #38BDF8
- Highlight Accent: Amber #F59E0B
- Text: Soft White #F8FAFC / Muted Slate #94A3B8
"""

from __future__ import annotations

from typing import Optional

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

# Executive Dark Slate Palette
BG_PAGE = "#0F172A"
BG_CARD = "#1E293B"
BORDER_COLOR = "#334155"
GRID_COLOR = "#334155"
TEXT_PRIMARY = "#F8FAFC"
TEXT_MUTED = "#94A3B8"

ACCENT_TEAL = "#14B8A6"
ACCENT_CYAN = "#38BDF8"
ACCENT_AMBER = "#F59E0B"
ACCENT_INDIGO = "#818CF8"
ACCENT_EMERALD = "#34D399"
ACCENT_ROSE = "#FB7185"

PALETTE_MAIN = [
    "#14B8A6",  # electric teal
    "#38BDF8",  # cyan
    "#F59E0B",  # amber
    "#818CF8",  # indigo
    "#34D399",  # emerald
    "#FB7185",  # rose
    "#2DD4BF",  # mint
    "#60A5FA",  # blue
    "#FBBF24",  # gold
    "#A78BFA",  # violet
]

TYPE_PALETTE = {
    "BEV": ACCENT_TEAL,
    "PHEV": ACCENT_CYAN,
}

CHART_DPI = 150


def _compact_num(x: float, pos: int) -> str:
    """Format large numbers cleanly (e.g. 50K, 120K, 1.2M)."""
    abs_x = abs(x)
    if abs_x >= 1_000_000:
        return f"{x / 1_000_000:.1f}M"
    if abs_x >= 1_000:
        val = x / 1_000
        return f"{val:.0f}K" if val == int(val) else f"{val:.1f}K"
    return f"{int(x)}" if x == int(x) else f"{x:.1f}"


def apply_chart_theme() -> None:
    """Configure a cohesive dark executive Matplotlib/Seaborn rcParams theme."""
    sns.set_theme(style="darkgrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.dpi": CHART_DPI,
            "figure.facecolor": BG_CARD,
            "axes.facecolor": BG_CARD,
            "axes.edgecolor": BORDER_COLOR,
            "axes.linewidth": 0.9,
            "axes.titlesize": 12.5,
            "axes.titleweight": "bold",
            "axes.titlecolor": TEXT_PRIMARY,
            "axes.labelsize": 9.8,
            "axes.labelcolor": TEXT_MUTED,
            "axes.grid": True,
            "xtick.color": TEXT_MUTED,
            "ytick.color": TEXT_MUTED,
            "xtick.labelsize": 8.8,
            "ytick.labelsize": 8.8,
            "grid.color": GRID_COLOR,
            "grid.linestyle": "--",
            "grid.linewidth": 0.65,
            "grid.alpha": 0.55,
            "legend.frameon": True,
            "legend.facecolor": BG_PAGE,
            "legend.edgecolor": BORDER_COLOR,
            "legend.fontsize": 8.8,
            "legend.labelcolor": TEXT_PRIMARY,
            "legend.title_fontsize": 9.0,
            "text.color": TEXT_PRIMARY,
            "font.family": "sans-serif",
            "font.sans-serif": ["Inter", "Segoe UI", "DejaVu Sans", "Arial"],
        }
    )


def _style_legend(legend) -> None:
    if legend is not None:
        legend.get_frame().set_facecolor(BG_PAGE)
        legend.get_frame().set_edgecolor(BORDER_COLOR)
        legend.get_frame().set_alpha(0.95)
        if legend.get_title():
            legend.get_title().set_color(TEXT_MUTED)
        for text in legend.get_texts():
            text.set_color(TEXT_PRIMARY)


def _empty_figure(title: str, message: str = "No data available for this view.") -> plt.Figure:
    """Return a clean dark-themed placeholder figure when data is missing or empty."""
    apply_chart_theme()
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ax.text(
        0.5,
        0.5,
        message,
        ha="center",
        va="center",
        fontsize=10.5,
        color=TEXT_MUTED,
        transform=ax.transAxes,
    )
    ax.set_title(title, pad=12, loc="left")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.tight_layout()
    return fig


def _get_ev_type_col(df: pd.DataFrame) -> Optional[str]:
    if "EV_Type_Short" in df.columns:
        return "EV_Type_Short"
    if "Electric Vehicle Type" in df.columns:
        return "Electric Vehicle Type"
    return None


# ---------------------------------------------------------------------------
# 1. Pie / Donut Chart: EV Type (BEV vs PHEV) or CAFV Eligibility
# ---------------------------------------------------------------------------
def chart_pie_distribution(
    df: pd.DataFrame,
    column: str = "EV_Type_Short",
    title: str = "EV Type Distribution (BEV vs. PHEV)",
) -> plt.Figure:
    apply_chart_theme()
    if column not in df.columns:
        fallback = _get_ev_type_col(df)
        if fallback is None:
            return _empty_figure(title, f"Column '{column}' not found.")
        column = fallback

    counts = df[column].fillna("Unknown").value_counts()
    if counts.empty:
        return _empty_figure(title)

    if len(counts) > 5:
        total = counts.sum()
        major = counts[counts / total >= 0.015].copy()
        minor_sum = counts[counts / total < 0.015].sum()
        if minor_sum > 0:
            major["Other"] = minor_sum
        counts = major

    colors = [
        TYPE_PALETTE.get(str(lbl), PALETTE_MAIN[i % len(PALETTE_MAIN)])
        for i, lbl in enumerate(counts.index)
    ]

    fig, ax = plt.subplots(figsize=(6.8, 4.3))
    wedges, _, autotexts = ax.pie(
        counts.values,
        labels=None,
        autopct=lambda pct: f"{pct:.1f}%" if pct >= 2.5 else "",
        startangle=140,
        colors=colors,
        pctdistance=0.73,
        wedgeprops={"edgecolor": BG_CARD, "linewidth": 2.4, "width": 0.52},
    )
    for at in autotexts:
        at.set_color(BG_PAGE)
        at.set_fontweight("bold")
        at.set_fontsize(9.2)

    # Center total annotation inside donut
    ax.text(0, 0.06, f"{int(counts.sum()):,}", ha="center", va="center", fontsize=14, fontweight="bold", color=TEXT_PRIMARY)
    ax.text(0, -0.14, "Vehicles", ha="center", va="center", fontsize=8.5, color=TEXT_MUTED)

    legend_labels = [
        f"{str(lbl)[:28] + ('...' if len(str(lbl)) > 28 else '')} ({val:,})"
        for lbl, val in zip(counts.index, counts.values)
    ]
    leg = ax.legend(
        wedges,
        legend_labels,
        title="Category",
        loc="center left",
        bbox_to_anchor=(0.94, 0.5),
    )
    _style_legend(leg)
    ax.set_title(title, pad=12, loc="left")
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 2. Histogram: Electric Range distribution (excluding 0s) with optional KDE
# ---------------------------------------------------------------------------
def chart_range_histogram(df: pd.DataFrame, show_kde: bool = True) -> plt.Figure:
    apply_chart_theme()
    title = "Electric Range Distribution (Valid > 0 Miles)"
    if "Electric Range" not in df.columns:
        return _empty_figure(title, "Column 'Electric Range' not found.")

    valid = df.loc[df["Electric Range"] > 0, "Electric Range"].dropna()
    if valid.empty:
        return _empty_figure(title, "No vehicles with Electric Range > 0 in current filter.")

    fig, ax = plt.subplots(figsize=(6.8, 4.3))
    sns.histplot(
        valid,
        bins=30,
        kde=show_kde,
        color=ACCENT_TEAL,
        edgecolor=BG_CARD,
        alpha=0.80,
        ax=ax,
        line_kws={"color": ACCENT_CYAN, "linewidth": 2.2},
    )
    mean_val = valid.mean()
    median_val = valid.median()
    ax.axvline(mean_val, color=ACCENT_AMBER, linestyle="--", linewidth=1.8, label=f"Mean: {mean_val:.1f} mi")
    ax.axvline(median_val, color=ACCENT_CYAN, linestyle=":", linewidth=2.0, label=f"Median: {median_val:.1f} mi")

    ax.set_title(title, pad=12, loc="left")
    ax.set_xlabel("Electric Range (miles)")
    ax.set_ylabel("Vehicles")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(_compact_num))
    leg = ax.legend(loc="upper right")
    _style_legend(leg)
    sns.despine(ax=ax, top=True, right=True)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 3. Line Chart: Trend of EV registrations over Model Year
# ---------------------------------------------------------------------------
def chart_registrations_trend(df: pd.DataFrame) -> plt.Figure:
    apply_chart_theme()
    title = "EV Registrations by Model Year"
    if "Model Year" not in df.columns:
        return _empty_figure(title, "Column 'Model Year' not found.")

    yearly = df.groupby("Model Year").size().sort_index()
    if yearly.empty:
        return _empty_figure(title)

    fig, ax = plt.subplots(figsize=(6.8, 4.3))
    ax.plot(
        yearly.index,
        yearly.values,
        color=ACCENT_TEAL,
        linewidth=2.6,
        marker="o",
        markersize=5.2,
        markerfacecolor=BG_CARD,
        markeredgecolor=ACCENT_TEAL,
        markeredgewidth=1.8,
        label="Total EVs",
    )

    ev_col = _get_ev_type_col(df)
    if ev_col is not None and df[ev_col].nunique() <= 3:
        for ev_type, grp in df.groupby(ev_col):
            sub = grp.groupby("Model Year").size().sort_index()
            color = TYPE_PALETTE.get(str(ev_type), ACCENT_AMBER)
            ax.plot(
                sub.index,
                sub.values,
                color=color,
                linewidth=1.5,
                linestyle="--",
                alpha=0.88,
                label=str(ev_type),
            )

    ax.set_title(title, pad=12, loc="left")
    ax.set_xlabel("Model Year")
    ax.set_ylabel("Registered Vehicles")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(_compact_num))
    ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    leg = ax.legend(loc="upper left")
    _style_legend(leg)
    sns.despine(ax=ax, top=True, right=True)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 4. Horizontal Bar Chart: Top 10 EV Makes
# ---------------------------------------------------------------------------
def chart_top_makes_bar(df: pd.DataFrame, top_n: int = 10) -> plt.Figure:
    apply_chart_theme()
    title = f"Top {top_n} EV Makes by Registrations"
    if "Make" not in df.columns:
        return _empty_figure(title, "Column 'Make' not found.")

    counts = df["Make"].value_counts().head(top_n).sort_values(ascending=True)
    if counts.empty:
        return _empty_figure(title)

    fig, ax = plt.subplots(figsize=(6.8, 4.3))
    colors = [ACCENT_TEAL if i == len(counts) - 1 else ACCENT_CYAN if i >= len(counts) - 3 else "#3B82F6" for i in range(len(counts))]
    bars = ax.barh(counts.index, counts.values, color=colors, edgecolor=BG_CARD, height=0.66)

    max_val = counts.values.max()
    total_all = max(len(df), 1)
    for bar, val in zip(bars, counts.values):
        pct = val / total_all * 100
        ax.text(
            val + max_val * 0.018,
            bar.get_y() + bar.get_height() / 2,
            f"{val:,} ({pct:.1f}%)",
            va="center",
            ha="left",
            fontsize=8.2,
            color=TEXT_PRIMARY,
            fontweight="bold",
        )

    ax.set_xlim(0, max_val * 1.28)
    ax.set_title(title, pad=12, loc="left")
    ax.set_xlabel("Registered Vehicles")
    ax.set_ylabel("")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(_compact_num))
    ax.grid(axis="y", visible=False)
    sns.despine(ax=ax, top=True, right=True)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 5. Scatter Plot: Model Year vs Electric Range (colored by EV Type)
# ---------------------------------------------------------------------------
def chart_year_vs_range_scatter(df: pd.DataFrame, max_samples: int = 8000) -> plt.Figure:
    apply_chart_theme()
    title = "Model Year vs. Electric Range (Valid > 0 mi)"
    if "Model Year" not in df.columns or "Electric Range" not in df.columns:
        return _empty_figure(title, "Required columns 'Model Year' or 'Electric Range' not found.")

    valid = df.loc[df["Electric Range"] > 0].copy()
    if valid.empty:
        return _empty_figure(title, "No vehicles with Electric Range > 0 in current filter.")

    sampled_note = ""
    if len(valid) > max_samples:
        valid = valid.sample(n=max_samples, random_state=42)
        sampled_note = f"  ·  sample {max_samples:,}"

    ev_col = _get_ev_type_col(valid)

    fig, ax = plt.subplots(figsize=(6.8, 4.3))
    if ev_col is not None:
        sns.scatterplot(
            data=valid,
            x="Model Year",
            y="Electric Range",
            hue=ev_col,
            palette=TYPE_PALETTE,
            alpha=0.58,
            s=30,
            edgecolor="none",
            ax=ax,
        )
        leg = ax.legend(title="EV Type", loc="upper left")
        _style_legend(leg)
    else:
        sns.scatterplot(
            data=valid,
            x="Model Year",
            y="Electric Range",
            color=ACCENT_TEAL,
            alpha=0.58,
            s=30,
            edgecolor="none",
            ax=ax,
        )

    ax.set_title(title + sampled_note, pad=12, loc="left")
    ax.set_xlabel("Model Year")
    ax.set_ylabel("Electric Range (miles)")
    ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    sns.despine(ax=ax, top=True, right=True)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 6. Box Plot: Electric Range across Top 6 EV Makes (FutureWarning-free)
# ---------------------------------------------------------------------------
def chart_range_boxplot_top_makes(df: pd.DataFrame, top_n: int = 6) -> plt.Figure:
    apply_chart_theme()
    title = f"Electric Range Spread — Top {top_n} Makes"
    if "Make" not in df.columns or "Electric Range" not in df.columns:
        return _empty_figure(title, "Required columns 'Make' or 'Electric Range' not found.")

    valid = df.loc[df["Electric Range"] > 0].copy()
    if valid.empty:
        return _empty_figure(title, "No vehicles with Electric Range > 0 in current filter.")

    top_makes = valid["Make"].value_counts().head(top_n).index.tolist()
    subset = valid.loc[valid["Make"].isin(top_makes)].copy()
    order = (
        subset.groupby("Make")["Electric Range"]
        .median()
        .sort_values(ascending=False)
        .index.tolist()
    )

    fig, ax = plt.subplots(figsize=(6.8, 4.3))
    sns.boxplot(
        data=subset,
        x="Make",
        y="Electric Range",
        hue="Make",
        order=order,
        hue_order=order,
        palette=PALETTE_MAIN[: len(order)],
        legend=False,
        width=0.56,
        fliersize=2.8,
        linewidth=1.2,
        flierprops={"markerfacecolor": TEXT_MUTED, "markeredgecolor": "none", "alpha": 0.45},
        medianprops={"color": TEXT_PRIMARY, "linewidth": 1.8},
        whiskerprops={"color": TEXT_MUTED},
        capprops={"color": TEXT_MUTED},
        ax=ax,
    )
    ax.set_title(title, pad=12, loc="left")
    ax.set_xlabel("")
    ax.set_ylabel("Electric Range (miles)")
    plt.setp(ax.get_xticklabels(), rotation=18, ha="right")
    sns.despine(ax=ax, top=True, right=True)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 7. Heatmap: Correlation matrix of numerical features
# ---------------------------------------------------------------------------
def chart_correlation_heatmap(df: pd.DataFrame) -> plt.Figure:
    apply_chart_theme()
    title = "Correlation Matrix of Numerical Features"

    preferred = [
        "Model Year",
        "Electric Range",
        "Base MSRP",
        "Legislative District",
        "Postal Code",
    ]
    num_cols = [c for c in preferred if c in df.columns and pd.api.types.is_numeric_dtype(df[c])]
    if len(num_cols) < 2:
        num_cols = [
            c
            for c in df.select_dtypes(include=[np.number]).columns
            if c not in ("DOL Vehicle ID",)
        ][:6]

    if len(num_cols) < 2:
        return _empty_figure(title, "At least two numeric columns are required.")

    corr = df[num_cols].corr()
    mask = np.triu(np.ones_like(corr, dtype=bool), k=1)

    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    cmap = sns.diverging_palette(205, 168, s=85, l=48, center="dark", as_cmap=True)
    hm = sns.heatmap(
        corr,
        mask=mask,
        annot=True,
        fmt=".2f",
        cmap=cmap,
        vmin=-1,
        vmax=1,
        center=0,
        square=True,
        linewidths=1.2,
        linecolor=BG_CARD,
        annot_kws={"color": TEXT_PRIMARY, "fontsize": 9.2, "fontweight": "bold"},
        cbar_kws={"shrink": 0.82},
        ax=ax,
    )
    cbar = hm.collections[0].colorbar
    cbar.ax.yaxis.set_tick_params(color=TEXT_MUTED)
    plt.setp(cbar.ax.get_yticklabels(), color=TEXT_MUTED, fontsize=8.5)
    cbar.outline.set_edgecolor(BORDER_COLOR)

    ax.set_title(title, pad=12, loc="left")
    plt.setp(ax.get_xticklabels(), rotation=20, ha="right")
    plt.setp(ax.get_yticklabels(), rotation=0)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 8. Area Chart: Cumulative EV registrations over Model Year
# ---------------------------------------------------------------------------
def chart_cumulative_area(df: pd.DataFrame) -> plt.Figure:
    apply_chart_theme()
    title = "Cumulative EV Fleet Growth"
    if "Model Year" not in df.columns:
        return _empty_figure(title, "Column 'Model Year' not found.")

    yearly = df.groupby("Model Year").size().sort_index()
    if yearly.empty:
        return _empty_figure(title)

    cumulative = yearly.cumsum()

    fig, ax = plt.subplots(figsize=(6.8, 4.3))
    ax.fill_between(
        cumulative.index,
        cumulative.values,
        color=ACCENT_TEAL,
        alpha=0.22,
    )
    ax.plot(
        cumulative.index,
        cumulative.values,
        color=ACCENT_CYAN,
        linewidth=2.6,
        label="Cumulative EVs",
    )

    ax.set_title(title, pad=12, loc="left")
    ax.set_xlabel("Model Year")
    ax.set_ylabel("Cumulative Vehicles")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(_compact_num))
    ax.xaxis.set_major_locator(mticker.MaxNLocator(integer=True))
    leg = ax.legend(loc="upper left")
    _style_legend(leg)
    sns.despine(ax=ax, top=True, right=True)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 9. Count Plot: Top 10 County or City locations (FutureWarning-free)
# ---------------------------------------------------------------------------
def chart_location_countplot(
    df: pd.DataFrame,
    location_col: str = "County",
    top_n: int = 10,
) -> plt.Figure:
    apply_chart_theme()
    title = f"Top {top_n} {location_col} Locations"
    if location_col not in df.columns:
        fallback = "City" if location_col == "County" and "City" in df.columns else None
        if fallback is None:
            return _empty_figure(title, f"Column '{location_col}' not found.")
        location_col = fallback
        title = f"Top {top_n} {location_col} Locations"

    top_locs = df[location_col].value_counts().head(top_n).index.tolist()
    subset = df.loc[df[location_col].isin(top_locs)].copy()
    if subset.empty:
        return _empty_figure(title)

    fig, ax = plt.subplots(figsize=(6.8, 4.3))
    sns.countplot(
        data=subset,
        y=location_col,
        hue=location_col,
        order=top_locs,
        hue_order=top_locs,
        palette=sns.color_palette("mako_r", n_colors=len(top_locs)),
        legend=False,
        ax=ax,
    )

    counts = subset[location_col].value_counts().reindex(top_locs)
    max_val = counts.max()
    for i, val in enumerate(counts.values):
        ax.text(
            val + max_val * 0.018,
            i,
            f"{val:,}",
            va="center",
            ha="left",
            fontsize=8.4,
            color=TEXT_PRIMARY,
            fontweight="bold",
        )

    ax.set_xlim(0, max_val * 1.18)
    ax.set_title(title, pad=12, loc="left")
    ax.set_xlabel("Registered Vehicles")
    ax.set_ylabel("")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(_compact_num))
    ax.grid(axis="y", visible=False)
    sns.despine(ax=ax, top=True, right=True)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 10. Violin Plot: Electric Range distribution by EV Type (FutureWarning-free)
# ---------------------------------------------------------------------------
def chart_range_violin_by_type(df: pd.DataFrame) -> plt.Figure:
    apply_chart_theme()
    title = "Electric Range Density by EV Type"
    ev_col = _get_ev_type_col(df)
    if ev_col is None or "Electric Range" not in df.columns:
        return _empty_figure(title, "Required columns for EV Type or Electric Range not found.")

    valid = df.loc[df["Electric Range"] > 0].copy()
    if valid.empty:
        return _empty_figure(title, "No vehicles with Electric Range > 0 in current filter.")

    order = valid[ev_col].value_counts().index.tolist()
    palette = {
        lbl: TYPE_PALETTE.get(str(lbl), PALETTE_MAIN[i % len(PALETTE_MAIN)])
        for i, lbl in enumerate(order)
    }

    fig, ax = plt.subplots(figsize=(6.8, 4.3))
    sns.violinplot(
        data=valid,
        x=ev_col,
        y="Electric Range",
        hue=ev_col,
        order=order,
        hue_order=order,
        palette=palette,
        legend=False,
        inner="quartile",
        cut=0,
        linewidth=1.2,
        ax=ax,
    )
    ax.set_title(title, pad=12, loc="left")
    ax.set_xlabel("")
    ax.set_ylabel("Electric Range (miles)")
    sns.despine(ax=ax, top=True, right=True)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Bonus Chart: Bubble Chart of Top 12 Makes (Count vs Avg Range vs Avg Year)
# ---------------------------------------------------------------------------
def chart_bonus_make_bubble(df: pd.DataFrame, top_n: int = 12) -> plt.Figure:
    apply_chart_theme()
    title = f"Manufacturer Positioning — Top {top_n} Makes"
    needed = {"Make", "Electric Range", "Model Year"}
    if not needed.issubset(df.columns):
        return _empty_figure(title, "Required columns missing for bubble chart.")

    valid = df.loc[df["Electric Range"] > 0].copy()
    if valid.empty:
        return _empty_figure(title, "No vehicles with Electric Range > 0 in current filter.")

    agg = (
        valid.groupby("Make")
        .agg(
            count=("Electric Range", "size"),
            avg_range=("Electric Range", "mean"),
            avg_year=("Model Year", "mean"),
        )
        .sort_values("count", ascending=False)
        .head(top_n)
        .reset_index()
    )

    fig, ax = plt.subplots(figsize=(9.5, 4.4))
    sizes = (agg["count"] / agg["count"].max()) * 1700 + 130
    scatter = ax.scatter(
        agg["avg_year"],
        agg["avg_range"],
        s=sizes,
        c=agg["avg_range"],
        cmap="winter",
        alpha=0.78,
        edgecolors=TEXT_PRIMARY,
        linewidth=1.1,
    )

    for _, row in agg.iterrows():
        ax.annotate(
            row["Make"],
            (row["avg_year"], row["avg_range"]),
            xytext=(0, 7),
            textcoords="offset points",
            ha="center",
            fontsize=8.0,
            fontweight="bold",
            color=TEXT_PRIMARY,
        )

    cbar = fig.colorbar(scatter, ax=ax, shrink=0.84)
    cbar.set_label("Avg Electric Range (mi)", color=TEXT_MUTED, fontsize=8.8)
    cbar.ax.yaxis.set_tick_params(color=TEXT_MUTED)
    plt.setp(cbar.ax.get_yticklabels(), color=TEXT_MUTED, fontsize=8.3)
    cbar.outline.set_edgecolor(BORDER_COLOR)

    ax.set_title(title, pad=12, loc="left")
    ax.set_xlabel("Average Model Year")
    ax.set_ylabel("Average Electric Range (miles)")
    sns.despine(ax=ax, top=True, right=True)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Head-to-Head Comparator Chart (Two Makes or Two Counties)
# ---------------------------------------------------------------------------
def chart_head_to_head_comparison(
    df: pd.DataFrame,
    entity_col: str,
    entity_a: str,
    entity_b: str,
) -> plt.Figure:
    apply_chart_theme()
    title = f"{entity_a} vs. {entity_b} ({entity_col})"
    if entity_col not in df.columns:
        return _empty_figure(title, f"Column '{entity_col}' not found.")

    sub = df.loc[df[entity_col].isin([entity_a, entity_b])].copy()
    if sub.empty:
        return _empty_figure(title, "No records found for the selected items.")

    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2))
    order = [entity_a, entity_b]
    pal = {entity_a: ACCENT_TEAL, entity_b: ACCENT_CYAN}

    # Left: Registered Vehicles Bar Comparison
    counts = sub[entity_col].value_counts().reindex(order, fill_value=0)
    bars = axes[0].bar(order, counts.values, color=[ACCENT_TEAL, ACCENT_CYAN], edgecolor=BG_CARD, width=0.52)
    max_v = max(counts.values.max(), 1)
    for bar, val in zip(bars, counts.values):
        axes[0].text(
            bar.get_x() + bar.get_width() / 2,
            val + max_v * 0.03,
            f"{int(val):,}",
            ha="center",
            va="bottom",
            fontsize=9.2,
            fontweight="bold",
            color=TEXT_PRIMARY,
        )
    axes[0].set_ylim(0, max_v * 1.18)
    axes[0].set_title("Total Registered EVs", loc="left", pad=10)
    axes[0].set_ylabel("Vehicles")
    axes[0].yaxis.set_major_formatter(mticker.FuncFormatter(_compact_num))
    axes[0].grid(axis="x", visible=False)
    sns.despine(ax=axes[0], top=True, right=True)

    # Right: Electric Range Box Plot (valid > 0)
    if "Electric Range" in sub.columns:
        valid = sub.loc[sub["Electric Range"] > 0].copy()
        if not valid.empty:
            sns.boxplot(
                data=valid,
                x=entity_col,
                y="Electric Range",
                hue=entity_col,
                order=order,
                hue_order=order,
                palette=pal,
                legend=False,
                width=0.46,
                fliersize=2.8,
                linewidth=1.2,
                flierprops={"markerfacecolor": TEXT_MUTED, "markeredgecolor": "none", "alpha": 0.45},
                medianprops={"color": TEXT_PRIMARY, "linewidth": 1.8},
                whiskerprops={"color": TEXT_MUTED},
                capprops={"color": TEXT_MUTED},
                ax=axes[1],
            )
            axes[1].set_title("Electric Range Spread (> 0 mi)", loc="left", pad=10)
            axes[1].set_xlabel("")
            axes[1].set_ylabel("Electric Range (miles)")
            sns.despine(ax=axes[1], top=True, right=True)
        else:
            axes[1].text(0.5, 0.5, "No valid (>0 mi) range data", ha="center", va="center", color=TEXT_MUTED, transform=axes[1].transAxes)
            axes[1].set_axis_off()
    else:
        axes[1].text(0.5, 0.5, "No 'Electric Range' column", ha="center", va="center", color=TEXT_MUTED, transform=axes[1].transAxes)
        axes[1].set_axis_off()

    fig.suptitle(title, fontsize=12.8, fontweight="bold", color=TEXT_PRIMARY, x=0.02, ha="left", y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    return fig
