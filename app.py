"""
Washington State Electric Vehicle Intelligence Dashboard
Executive Dark-Slate SaaS Edition with CSS Motion, Head-to-Head Comparator,
Dynamic CSV Uploader, Automated Insights, Outlier Inspector & One-Click Exports.
"""

from __future__ import annotations

import io
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import charts
from filters import (
    build_column_health_table,
    build_executive_report_md,
    compute_outlier_report,
    discover_csv_file,
    generate_executive_insights,
    load_and_clean_data,
    load_uploaded_csv,
    render_sidebar_filters,
)

# ---------------------------------------------------------------------------
# Page Config & Executive Custom CSS + Smooth Motion Effects
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="WA EV Intelligence Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    /* Keyframe Animations */
    @keyframes fadeSlideUp {
        0% { opacity: 0; transform: translateY(14px); }
        100% { opacity: 1; transform: translateY(0); }
    }
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    @keyframes pulseDot {
        0%, 100% { opacity: 1; transform: scale(1); box-shadow: 0 0 6px #14B8A6; }
        50% { opacity: 0.65; transform: scale(1.25); box-shadow: 0 0 14px #14B8A6; }
    }

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
    }

    /* Hide default Streamlit branding & tighten top spacing */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    .block-container {
        padding-top: 1.2rem !important;
        padding-bottom: 2.2rem !important;
        max-width: 1480px;
    }

    /* Sidebar polish */
    section[data-testid="stSidebar"] {
        background-color: #0B1220 !important;
        border-right: 1px solid #1E293B;
    }
    .sidebar-brand {
        padding: 0.2rem 0 0.7rem 0;
        border-bottom: 1px solid #1E293B;
        margin-bottom: 0.85rem;
    }
    .sidebar-brand-title {
        font-size: 1.05rem;
        font-weight: 700;
        color: #F8FAFC;
        letter-spacing: -0.01em;
    }
    .sidebar-brand-sub {
        font-size: 0.75rem;
        color: #64748B;
        margin-top: 0.1rem;
    }
    .coverage-box {
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 0.65rem 0.85rem;
        margin-bottom: 0.35rem;
    }
    .coverage-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        color: #94A3B8;
    }
    .coverage-pct {
        color: #14B8A6;
        font-size: 0.82rem;
    }
    .coverage-sub {
        font-size: 0.78rem;
        color: #E2E8F0;
        margin-top: 0.2rem;
        font-weight: 500;
    }
    .sidebar-group-title {
        font-size: 0.70rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        color: #38BDF8;
        margin: 0.6rem 0 0.35rem 0;
    }
    .sidebar-divider {
        height: 1px;
        background: #1E293B;
        margin: 0.85rem 0;
    }

    /* Animated Gradient Hero Header */
    .hero-banner {
        background: linear-gradient(125deg, #0F172A, #134E4A, #0C4A6E, #0F172A);
        background-size: 260% 260%;
        animation: gradientShift 14s ease infinite, fadeSlideUp 0.55s ease both;
        border: 1px solid #334155;
        border-radius: 16px;
        padding: 1.55rem 1.9rem;
        margin-bottom: 1.15rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 1.2rem;
        box-shadow: 0 10px 28px rgba(0, 0, 0, 0.36);
    }
    .hero-title {
        margin: 0 0 0.35rem 0;
        font-size: 1.75rem;
        font-weight: 800;
        letter-spacing: -0.025em;
        color: #F8FAFC;
        line-height: 1.2;
    }
    .hero-sub {
        margin: 0;
        font-size: 0.92rem;
        color: #CBD5E1;
        line-height: 1.5;
        max-width: 760px;
    }
    .status-pill {
        background: rgba(15, 23, 42, 0.78);
        border: 1px solid rgba(20, 184, 166, 0.55);
        border-radius: 999px;
        padding: 0.5rem 1rem;
        font-size: 0.80rem;
        font-weight: 600;
        color: #F8FAFC;
        white-space: nowrap;
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
    }
    .status-dot {
        width: 8px;
        height: 8px;
        background: #14B8A6;
        border-radius: 50%;
        display: inline-block;
        animation: pulseDot 2.2s ease-in-out infinite;
    }

    /* Active Filters Strip */
    .active-filters-bar {
        background: rgba(30, 41, 59, 0.78);
        border: 1px solid #334155;
        border-left: 3px solid #38BDF8;
        border-radius: 10px;
        padding: 0.55rem 0.9rem;
        margin: 0.8rem 0 0.9rem 0;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.45rem;
        font-size: 0.78rem;
        color: #CBD5E1;
        animation: fadeSlideUp 0.4s ease both;
    }
    .filter-chip {
        background: #0F172A;
        border: 1px solid #475569;
        color: #38BDF8;
        padding: 0.18rem 0.6rem;
        border-radius: 999px;
        font-weight: 600;
        font-size: 0.74rem;
    }

    /* KPI Cards with Entrance & Hover Lift */
    .kpi-card {
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 1.05rem 1.2rem;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.22);
        height: 100%;
        animation: fadeSlideUp 0.5s ease both;
        transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
    }
    .kpi-card:hover {
        transform: translateY(-4px);
        border-color: rgba(20, 184, 166, 0.75);
        box-shadow: 0 10px 24px rgba(20, 184, 166, 0.14);
    }
    .kpi-accent-teal { border-top: 3px solid #14B8A6; }
    .kpi-accent-cyan { border-top: 3px solid #38BDF8; }
    .kpi-accent-amber { border-top: 3px solid #F59E0B; }
    .kpi-accent-indigo { border-top: 3px solid #818CF8; }
    .kpi-accent-emerald { border-top: 3px solid #34D399; }

    .kpi-label {
        font-size: 0.70rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: #94A3B8;
        margin-bottom: 0.35rem;
    }
    .kpi-value {
        font-size: 1.55rem;
        font-weight: 800;
        color: #F8FAFC;
        letter-spacing: -0.02em;
        line-height: 1.15;
    }
    .kpi-sub {
        font-size: 0.76rem;
        color: #94A3B8;
        margin-top: 0.3rem;
        line-height: 1.3;
    }

    /* Executive Insights Panel */
    .insights-panel {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.96) 0%, rgba(15, 23, 42, 0.96) 100%);
        border: 1px solid #334155;
        border-left: 4px solid #14B8A6;
        border-radius: 12px;
        padding: 0.95rem 1.25rem;
        margin: 0.25rem 0 1.05rem 0;
        animation: fadeSlideUp 0.45s ease both;
        transition: border-color 0.25s ease, box-shadow 0.25s ease;
    }
    .insights-panel:hover {
        border-color: rgba(20, 184, 166, 0.7);
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.28);
    }
    .insights-title {
        font-size: 0.76rem;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: #14B8A6;
        margin-bottom: 0.45rem;
    }

    /* Chart Card Wrapper with Hover Lift */
    .chart-card {
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 14px;
        padding: 0.85rem 0.95rem 0.55rem 0.95rem;
        box-shadow: 0 6px 18px rgba(0, 0, 0, 0.24);
        margin-bottom: 0.3rem;
        animation: fadeSlideUp 0.5s ease both;
        transition: transform 0.25s ease, border-color 0.25s ease, box-shadow 0.25s ease;
    }
    .chart-card:hover {
        transform: translateY(-4px);
        border-color: rgba(20, 184, 166, 0.65);
        box-shadow: 0 12px 26px rgba(20, 184, 166, 0.12);
    }
    .insight-caption {
        font-size: 0.80rem;
        color: #CBD5E1;
        background: rgba(15, 23, 42, 0.6);
        border: 1px solid #334155;
        border-left: 3px solid #14B8A6;
        border-radius: 8px;
        padding: 0.46rem 0.78rem;
        margin: 0.12rem 0 0.4rem 0;
    }

    /* Modern Pill Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background: #1E293B;
        border: 1px solid #334155;
        border-radius: 12px;
        padding: 0.32rem;
        gap: 0.32rem;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 0.48rem 0.95rem;
        font-size: 0.83rem;
        font-weight: 600;
        color: #94A3B8;
        border: none !important;
        transition: all 0.2s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #F8FAFC;
        background: rgba(51, 65, 85, 0.65);
        transform: translateY(-1px);
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #0D9488 0%, #0284C7 100%) !important;
        color: #FFFFFF !important;
        box-shadow: 0 3px 12px rgba(20, 184, 166, 0.34);
    }

    /* Button Hover Elevation */
    div.stButton > button, div.stDownloadButton > button {
        border-radius: 9px !important;
        transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease !important;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(20, 184, 166, 0.24);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def render_kpi_card(label: str, value: str, subtitle: str, accent_class: str) -> str:
    return f"""
    <div class="kpi-card {accent_class}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-sub">{subtitle}</div>
    </div>
    """


def render_chart_card(
    fig: plt.Figure,
    insight_text: str,
    export_key: str | None = None,
    export_filename: str | None = None,
) -> None:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    st.pyplot(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown(f'<div class="insight-caption">💡 {insight_text}</div>', unsafe_allow_html=True)

    if export_key and export_filename:
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
        buf.seek(0)
        st.download_button(
            label="📥 Download Chart PNG",
            data=buf,
            file_name=export_filename,
            mime="image/png",
            key=export_key,
        )
    plt.close(fig)


# ---------------------------------------------------------------------------
# Sidebar: Live "Drop-In Any CSV" Dataset Switcher
# ---------------------------------------------------------------------------
with st.sidebar.expander("Switch / Upload Custom CSV", expanded=False):
    uploaded_file = st.file_uploader(
        "Upload any compatible CSV",
        type=["csv"],
        key="custom_csv_uploader",
        help="Defaults to Electric_Vehicle_Population_Data.csv. Uploaded CSVs are dynamically cleaned and analyzed.",
    )

if uploaded_file is not None:
    try:
        df, summary = load_uploaded_csv(uploaded_file)
        active_source_label = f"Custom: {summary['file_name']}"
    except Exception as exc:
        st.error(f"Failed to read uploaded CSV: {exc}")
        st.stop()
else:
    csv_path = discover_csv_file()
    if csv_path is None:
        st.error(
            "Dataset not found! Please place `Electric_Vehicle_Population_Data.csv` inside "
            "`dashboard_project/data/` or upload a CSV in the sidebar."
        )
        st.stop()
    try:
        df, summary = load_and_clean_data(str(csv_path))
        active_source_label = "Live Dataset Active"
    except Exception as exc:
        st.error(f"Failed to load dataset: {exc}")
        st.stop()

# ---------------------------------------------------------------------------
# Sidebar Filters
# ---------------------------------------------------------------------------
filtered_df, active_filters = render_sidebar_filters(df)

# ---------------------------------------------------------------------------
# Animated Hero Header with Pulsing Status Dot
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="hero-banner">
        <div>
            <h1 class="hero-title">Washington State Electric Vehicle Intelligence</h1>
            <p class="hero-sub">
                Executive analytics on registered Battery Electric Vehicles (BEVs) and Plug-in Hybrids (PHEVs)
                from the Washington State Department of Licensing. Explore adoption trends, electric range
                performance, market share, head-to-head comparisons, and regional concentration in real time.
            </p>
        </div>
        <div class="status-pill">
            <span class="status-dot"></span>
            {active_source_label} · {len(filtered_df):,} / {len(df):,} EVs
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Empty State Handling
# ---------------------------------------------------------------------------
if filtered_df.empty:
    st.warning(
        "No vehicles match your current filter selection. "
        "Try widening the Model Year / Electric Range sliders, clearing search text, "
        "or clicking **Reset All Filters** in the sidebar."
    )
    st.stop()

# ---------------------------------------------------------------------------
# KPI Cards Row
# ---------------------------------------------------------------------------
total_vehicles = len(filtered_df)
fleet_share_pct = (total_vehicles / max(len(df), 1)) * 100

if "Electric Range" in filtered_df.columns:
    valid_range_df = filtered_df.loc[filtered_df["Electric Range"] > 0]
    if not valid_range_df.empty:
        avg_range_val = valid_range_df["Electric Range"].mean()
        avg_range_str = f"{avg_range_val:.1f} mi"
        avg_range_sub = f"Excl. unrecorded 0s ({len(valid_range_df):,} valid)"
        max_idx = valid_range_df["Electric Range"].idxmax()
        max_row = valid_range_df.loc[max_idx]
        max_range_str = f"{int(max_row['Electric Range'])} mi"
        make_lbl = max_row["Make"] if "Make" in valid_range_df.columns else ""
        model_lbl = max_row["Model"] if "Model" in valid_range_df.columns else ""
        max_range_sub = f"{make_lbl} {model_lbl}".strip()
    else:
        avg_range_val = 0.0
        avg_range_str, avg_range_sub = "N/A", "No valid (> 0 mi) EVs"
        max_range_str, max_range_sub = "N/A", "No valid (> 0 mi) EVs"
else:
    valid_range_df = pd.DataFrame()
    avg_range_val = 0.0
    avg_range_str, avg_range_sub = "N/A", "Column missing"
    max_range_str, max_range_sub = "N/A", "Column missing"

if "Make" in filtered_df.columns and not filtered_df["Make"].empty:
    make_counts = filtered_df["Make"].value_counts()
    top_make = str(make_counts.index[0])
    top_make_count = int(make_counts.iloc[0])
    top_make_share = (top_make_count / total_vehicles) * 100
    top_make_str = top_make
    top_make_sub = f"{top_make_count:,} EVs ({top_make_share:.1f}% share)"
else:
    top_make, top_make_share = "N/A", 0.0
    top_make_str, top_make_sub = "N/A", "Column missing"

if "EV_Type_Short" in filtered_df.columns:
    bev_count = int((filtered_df["EV_Type_Short"] == "BEV").sum())
    phev_count = int((filtered_df["EV_Type_Short"] == "PHEV").sum())
    bev_pct = (bev_count / total_vehicles) * 100
    phev_pct = (phev_count / total_vehicles) * 100
    ratio_str = f"{bev_pct:.0f}% / {phev_pct:.0f}%"
    ratio_sub = f"BEV ({bev_count:,}) vs. PHEV ({phev_count:,})"
else:
    bev_pct, phev_pct = 0.0, 0.0
    ratio_str, ratio_sub = "N/A", "Column missing"

k1, k2, k3, k4, k5 = st.columns(5)
with k1:
    st.markdown(
        render_kpi_card("Total Filtered EVs", f"{total_vehicles:,}", f"{fleet_share_pct:.1f}% of total fleet", "kpi-accent-teal"),
        unsafe_allow_html=True,
    )
with k2:
    st.markdown(
        render_kpi_card("Avg Electric Range", avg_range_str, avg_range_sub, "kpi-accent-cyan"),
        unsafe_allow_html=True,
    )
with k3:
    st.markdown(
        render_kpi_card("Highest Range", max_range_str, max_range_sub, "kpi-accent-amber"),
        unsafe_allow_html=True,
    )
with k4:
    st.markdown(
        render_kpi_card("Leading Make", top_make_str, top_make_sub, "kpi-accent-indigo"),
        unsafe_allow_html=True,
    )
with k5:
    st.markdown(
        render_kpi_card("BEV / PHEV Split", ratio_str, ratio_sub, "kpi-accent-emerald"),
        unsafe_allow_html=True,
    )

# Active Filters Summary Strip
if active_filters:
    chips = "".join(f'<span class="filter-chip">{lbl}</span>' for lbl in active_filters)
    st.markdown(
        f'<div class="active-filters-bar"><strong>Active Filters:</strong> {chips}</div>',
        unsafe_allow_html=True,
    )
else:
    st.markdown("<div style='height: 0.75rem;'></div>", unsafe_allow_html=True)

# Pre-compute dynamic insights for Tab 1 & Executive Report export
exec_insights = generate_executive_insights(filtered_df)


def _peak_year_insight(data: pd.DataFrame) -> str:
    if "Model Year" not in data.columns or data.empty:
        return "Model year trend reflects registered vehicle distribution."
    vc = data["Model Year"].value_counts()
    peak_yr, peak_cnt = int(vc.index[0]), int(vc.iloc[0])
    return f"Peak model year in selection is <strong>{peak_yr}</strong> with <strong>{peak_cnt:,}</strong> registered EVs."


def _county_insight(data: pd.DataFrame, col: str) -> str:
    if col not in data.columns or data.empty:
        return "Geographic breakdown shows top registered areas."
    vc = data[col].value_counts()
    top_loc, top_cnt = str(vc.index[0]), int(vc.iloc[0])
    share = top_cnt / len(data) * 100
    return f"<strong>{top_loc}</strong> leads the current selection with <strong>{top_cnt:,}</strong> EVs (<strong>{share:.1f}%</strong> share)."


# ---------------------------------------------------------------------------
# 6 Organized Executive Tabs
# ---------------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    [
        "📊 Executive Overview",
        "📈 Growth & Adoption",
        "🔋 Range & Features",
        "🗺️ Geo & Bonus",
        "⚖️ Compare",
        "🗂️ Data Explorer & Cleaning",
    ]
)

with tab1:
    # Automated Executive Insights Card
    bullets_html = "".join(f"<li style='margin-bottom:0.25rem;'>{item.replace('**', '<strong>', 1).replace('**', '</strong>', 1)}</li>" for item in exec_insights)
    # Cleanly convert all remaining markdown bold markers
    for _ in range(4):
        bullets_html = bullets_html.replace("**", "<strong>", 1).replace("**", "</strong>", 1)
    st.markdown(
        f"""
        <div class="insights-panel">
            <div class="insights-title">⚡ Automated Executive Insights (Live)</div>
            <ul style="margin:0; padding-left:1.2rem; color:#E2E8F0; font-size:0.86rem; line-height:1.45;">
                {bullets_html}
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2)
    with col1:
        pie_choice = st.radio(
            "Breakdown:",
            options=["EV Type (BEV vs. PHEV)", "CAFV Eligibility"],
            horizontal=True,
            key="pie_choice",
        )
        if pie_choice == "CAFV Eligibility" and "Clean Alternative Fuel Vehicle (CAFV) Eligibility" in filtered_df.columns:
            fig_pie = charts.chart_pie_distribution(
                filtered_df,
                column="Clean Alternative Fuel Vehicle (CAFV) Eligibility",
                title="CAFV Eligibility Distribution",
            )
            cafv_top = filtered_df["Clean Alternative Fuel Vehicle (CAFV) Eligibility"].value_counts()
            pie_insight = (
                f"Largest eligibility group: <strong>{str(cafv_top.index[0])[:48]}</strong> "
                f"({cafv_top.iloc[0] / total_vehicles * 100:.1f}% of selection)."
            )
        else:
            fig_pie = charts.chart_pie_distribution(filtered_df)
            pie_insight = f"BEVs account for <strong>{bev_pct:.1f}%</strong> of the current selection vs. <strong>{phev_pct:.1f}%</strong> PHEVs."
        render_chart_card(fig_pie, pie_insight, export_key="dl_pie", export_filename="ev_pie_distribution.png")
    with col2:
        st.markdown("<div style='height: 2.35rem;'></div>", unsafe_allow_html=True)
        render_chart_card(
            charts.chart_top_makes_bar(filtered_df, top_n=10),
            f"<strong>{top_make}</strong> leads the current selection with <strong>{top_make_share:.1f}%</strong> of registered EVs.",
            export_key="dl_makes",
            export_filename="top_10_ev_makes.png",
        )

with tab2:
    col1, col2 = st.columns(2)
    with col1:
        render_chart_card(
            charts.chart_registrations_trend(filtered_df),
            _peak_year_insight(filtered_df),
            export_key="dl_trend",
            export_filename="ev_registrations_trend.png",
        )
    with col2:
        if "Model Year" in filtered_df.columns:
            yr_min = int(filtered_df["Model Year"].min())
            yr_max = int(filtered_df["Model Year"].max())
            cum_insight = f"Cumulative fleet expands to <strong>{total_vehicles:,}</strong> EVs across model years <strong>{yr_min}–{yr_max}</strong>."
        else:
            cum_insight = f"Cumulative total reaches <strong>{total_vehicles:,}</strong> registered EVs."
        render_chart_card(
            charts.chart_cumulative_area(filtered_df),
            cum_insight,
            export_key="dl_area",
            export_filename="ev_cumulative_growth.png",
        )

with tab3:
    show_kde = st.checkbox("Show KDE density curve on Histogram", value=True, key="show_kde")
    r1c1, r1c2 = st.columns(2)
    with r1c1:
        hist_insight = (
            f"Average valid range is <strong>{avg_range_val:.1f} mi</strong> across <strong>{len(valid_range_df):,}</strong> EVs with recorded range."
            if not valid_range_df.empty
            else "No EVs with recorded range (> 0 mi) in the current filter."
        )
        render_chart_card(
            charts.chart_range_histogram(filtered_df, show_kde=show_kde),
            hist_insight,
            export_key="dl_hist",
            export_filename="electric_range_histogram.png",
        )
    with r1c2:
        render_chart_card(
            charts.chart_year_vs_range_scatter(filtered_df),
            "Newer BEV model years show higher upper-bound electric ranges compared to earlier generations.",
            export_key="dl_scatter",
            export_filename="model_year_vs_range.png",
        )

    r2c1, r2c2 = st.columns(2)
    with r2c1:
        render_chart_card(
            charts.chart_range_boxplot_top_makes(filtered_df, top_n=6),
            "Box plot compares median, interquartile spread, and outliers among the top 6 makes with valid range.",
        )
    with r2c2:
        render_chart_card(
            charts.chart_range_violin_by_type(filtered_df),
            "Violin density highlights how BEVs span significantly higher electric ranges than PHEVs.",
        )

    render_chart_card(
        charts.chart_correlation_heatmap(filtered_df),
        "Lower-triangle correlation matrix summarizes linear relationships across numerical attributes in the current selection.",
        export_key="dl_heatmap",
        export_filename="ev_correlation_heatmap.png",
    )

with tab4:
    loc_col = st.radio(
        "Group count plot by:",
        options=["County", "City"],
        horizontal=True,
        key="loc_choice",
    )
    col1, col2 = st.columns([1.05, 1.2])
    with col1:
        render_chart_card(
            charts.chart_location_countplot(filtered_df, location_col=loc_col, top_n=10),
            _county_insight(filtered_df, loc_col),
            export_key="dl_countplot",
            export_filename=f"top_10_{loc_col.lower()}.png",
        )
    with col2:
        st.markdown("<div style='height: 0.1rem;'></div>", unsafe_allow_html=True)
        render_chart_card(
            charts.chart_bonus_make_bubble(filtered_df, top_n=12),
            "Bubble size scales with vehicle count (valid > 0 mi range); top-right indicates newer, longer-range fleets.",
            export_key="dl_bubble",
            export_filename="ev_make_bubble_positioning.png",
        )

with tab5:
    st.markdown("### Head-to-Head Comparator")
    cmp_dim = st.radio(
        "Compare by:",
        options=[c for c in ("Make", "County") if c in filtered_df.columns],
        horizontal=True,
        key="cmp_dim",
    )
    if cmp_dim:
        options_list = filtered_df[cmp_dim].value_counts().index.tolist()
        if len(options_list) >= 2:
            c_left, c_right = st.columns(2)
            with c_left:
                entity_a = st.selectbox(f"First {cmp_dim}", options_list, index=0, key="cmp_a")
            with c_right:
                entity_b = st.selectbox(f"Second {cmp_dim}", options_list, index=1, key="cmp_b")

            def _entity_metrics(name: str) -> dict:
                sub = filtered_df.loc[filtered_df[cmp_dim] == name]
                cnt = len(sub)
                share = (cnt / total_vehicles * 100) if total_vehicles else 0.0
                if "Electric Range" in sub.columns:
                    vr = sub.loc[sub["Electric Range"] > 0, "Electric Range"]
                    avg_r = f"{vr.mean():.1f} mi" if not vr.empty else "N/A"
                    med_r = f"{vr.median():.1f} mi" if not vr.empty else "N/A"
                    max_r = f"{int(vr.max())} mi" if not vr.empty else "N/A"
                else:
                    avg_r = med_r = max_r = "N/A"
                bev_s = (
                    f"{(sub['EV_Type_Short'] == 'BEV').sum() / max(cnt, 1) * 100:.1f}%"
                    if "EV_Type_Short" in sub.columns
                    else "N/A"
                )
                top_mod = (
                    str(sub["Model"].value_counts().index[0])
                    if "Model" in sub.columns and not sub["Model"].empty
                    else "N/A"
                )
                return {
                    cmp_dim: name,
                    "Total Vehicles": f"{cnt:,}",
                    "Market Share %": f"{share:.1f}%",
                    "Avg Range (>0)": avg_r,
                    "Median Range (>0)": med_r,
                    "Max Range": max_r,
                    "BEV %": bev_s,
                    "Most Popular Model": top_mod,
                }

            cmp_df = pd.DataFrame([_entity_metrics(entity_a), _entity_metrics(entity_b)])
            st.dataframe(cmp_df, use_container_width=True, hide_index=True)

            render_chart_card(
                charts.chart_head_to_head_comparison(filtered_df, cmp_dim, entity_a, entity_b),
                f"Side-by-side volume and valid range distribution comparing <strong>{entity_a}</strong> vs. <strong>{entity_b}</strong>.",
                export_key="dl_compare",
                export_filename=f"compare_{entity_a}_{entity_b}.png".lower().replace(" ", "_"),
            )
        else:
            st.info(f"Need at least two distinct values in **{cmp_dim}** to compare. Try broadening your filters.")
    else:
        st.info("Uploaded dataset does not contain `Make` or `County` columns for comparison.")

with tab6:
    with st.expander("Data Cleaning Summary (Before vs. After)", expanded=True):
        c1, c2, c3, c4, c5 = st.columns(5)
        c1.metric("Raw Rows", f"{summary['rows_before']:,}")
        c2.metric("Cleaned Rows", f"{summary['rows_after']:,}")
        c3.metric("Duplicates Removed", f"{summary['duplicates_removed']:,}")
        c4.metric(
            "Nulls Handled",
            f"{summary['categorical_nulls_filled'] + summary['numeric_nulls_handled']:,}",
        )
        c5.metric("Zero-Range Flagged", f"{summary['electric_range_zeros']:,}")

    st.markdown("#### Statistical Outlier Inspector (IQR & Z-Score)")
    outlier_df = compute_outlier_report(filtered_df)
    if not outlier_df.empty:
        st.dataframe(outlier_df, use_container_width=True, hide_index=True)
    else:
        st.info("No numeric range/MSRP features with valid (>0) values available for outlier analysis.")

    st.markdown("#### Column Health Table")
    health_df = build_column_health_table(filtered_df)
    st.dataframe(health_df, use_container_width=True, hide_index=True, height=300)

    st.markdown("#### Filtered Dataset Preview & Exports")
    exp_c1, exp_c2, exp_c3 = st.columns([2, 1, 1])
    with exp_c1:
        st.caption(f"Showing first 100 of **{len(filtered_df):,}** filtered rows.")
    with exp_c2:
        csv_bytes = filtered_df.head(50000).to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇ Download Filtered CSV",
            data=csv_bytes,
            file_name="filtered_ev_population.csv",
            mime="text/csv",
            use_container_width=True,
        )
    with exp_c3:
        report_md = build_executive_report_md(filtered_df, active_filters, exec_insights)
        st.download_button(
            label="📄 Download Summary (.md)",
            data=report_md.encode("utf-8"),
            file_name="ev_executive_summary.md",
            mime="text/markdown",
            use_container_width=True,
        )

    display_cols = [
        c
        for c in [
            "Make",
            "Model",
            "Model Year",
            "EV_Type_Short",
            "Electric Range",
            "County",
            "City",
            "Electric Utility",
            "Clean Alternative Fuel Vehicle (CAFV) Eligibility",
        ]
        if c in filtered_df.columns
    ]
    st.dataframe(filtered_df[display_cols].head(100), use_container_width=True, height=360)

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown("---")
st.caption(
    "Data Source: Washington State Department of Licensing via "
    "[Data.gov](https://catalog.data.gov/dataset/electric-vehicle-population-data) "
    "| Licensed under [ODbL 1.0](http://opendatacommons.org/licenses/odbl/1.0/)"
)
