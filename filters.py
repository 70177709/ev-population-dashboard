"""
Data loading, dynamic schema detection, cleaning pipeline, and interactive
sidebar filtering logic for the Washington State Electric Vehicle Intelligence
Dashboard.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
import streamlit as st

# Default dataset path relative to this file
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DEFAULT_DATA_FILE = DATA_DIR / "Electric_Vehicle_Population_Data.csv"


def discover_csv_file() -> Optional[Path]:
    """Return the default EV CSV if present, otherwise the first CSV in data/."""
    if DEFAULT_DATA_FILE.exists():
        return DEFAULT_DATA_FILE
    if DATA_DIR.exists():
        csv_files = sorted(DATA_DIR.glob("*.csv"))
        if csv_files:
            return csv_files[0]
    return None


def detect_column_types(df: pd.DataFrame) -> Dict[str, List[str]]:
    """
    Auto-detect numerical, categorical, and time/year columns using Pandas
    so the dashboard adapts cleanly if a dataset with extra columns is used.
    """
    numerical_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(
        include=["object", "category", "bool", "string"]
    ).columns.tolist()

    time_year_cols: List[str] = []
    for col in df.columns:
        col_lower = col.lower()
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            time_year_cols.append(col)
        elif any(tok in col_lower for tok in ("year", "date", "time")):
            if col in numerical_cols or col in categorical_cols:
                time_year_cols.append(col)

    return {
        "numerical": numerical_cols,
        "categorical": categorical_cols,
        "time_year": time_year_cols,
    }


def _standardize_text_series(series: pd.Series, mode: str = "title") -> pd.Series:
    """Strip whitespace, collapse internal spaces, and apply consistent casing."""
    s = series.astype("string").str.strip().str.replace(r"\s+", " ", regex=True)
    if mode == "upper":
        return s.str.upper()
    if mode == "title":
        return s.str.title()
    return s


def _run_cleaning_pipeline(raw_df: pd.DataFrame, source_name: str) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Shared dynamic cleaning pipeline for both disk CSVs and uploaded CSVs."""
    rows_before = len(raw_df)
    cols_before = len(raw_df.columns)
    missing_before = int(raw_df.isna().sum().sum())

    df = raw_df.copy()

    # 1. Strip whitespace from column names
    df.columns = [str(c).strip() for c in df.columns]

    # 2. Remove exact duplicate rows
    duplicates_removed = int(df.duplicated().sum())
    df = df.drop_duplicates().reset_index(drop=True)

    # 3. Standardize text formatting on known string columns + general object columns
    upper_cols = {"Make"}
    title_cols = {"Model", "City", "County"}
    for col in df.select_dtypes(include=["object", "string"]).columns:
        if col in upper_cols:
            df[col] = _standardize_text_series(df[col], mode="upper")
        elif col in title_cols:
            df[col] = _standardize_text_series(df[col], mode="title")
        else:
            df[col] = _standardize_text_series(df[col], mode="strip")

    # 4. Handle missing values in categorical columns
    known_cat_fill = [
        "County",
        "City",
        "Electric Utility",
        "Clean Alternative Fuel Vehicle (CAFV) Eligibility",
        "Make",
        "Model",
        "Electric Vehicle Type",
    ]
    nulls_filled_cat = 0
    for col in df.select_dtypes(include=["object", "string", "category"]).columns:
        na_count = int(df[col].isna().sum())
        if na_count > 0:
            df[col] = df[col].fillna("Unknown")
            empty_mask = df[col].astype(str).str.strip() == ""
            df.loc[empty_mask, col] = "Unknown"
            nulls_filled_cat += na_count
        elif col in known_cat_fill:
            empty_mask = df[col].astype(str).str.strip() == ""
            if empty_mask.any():
                df.loc[empty_mask, col] = "Unknown"
                nulls_filled_cat += int(empty_mask.sum())

    # 5. Coerce numeric columns cleanly and handle missing numerics
    numeric_coerce_candidates = [
        "Model Year",
        "Electric Range",
        "Base MSRP",
        "Legislative District",
        "Postal Code",
        "DOL Vehicle ID",
        "2020 Census Tract",
        "2020 GEOID",
    ]
    for col in numeric_coerce_candidates:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    nulls_handled_num = 0
    rows_dropped_missing_year = 0
    if "Model Year" in df.columns:
        missing_year_mask = df["Model Year"].isna()
        rows_dropped_missing_year = int(missing_year_mask.sum())
        if rows_dropped_missing_year > 0:
            df = df.loc[~missing_year_mask].copy()
        df["Model Year"] = df["Model Year"].astype(int)

    for col in df.select_dtypes(include=[np.number]).columns:
        na_count = int(df[col].isna().sum())
        if na_count > 0:
            if col in ("Electric Range", "Base MSRP"):
                df[col] = df[col].fillna(0)
            else:
                median_val = df[col].median()
                if pd.notna(median_val):
                    df[col] = df[col].fillna(median_val)
            nulls_handled_num += na_count

    # 6. Flag real-world zero-value anomalies for Electric Range and Base MSRP
    range_zero_count = 0
    range_valid_count = 0
    if "Electric Range" in df.columns:
        range_zero_count = int((df["Electric Range"] == 0).sum())
        range_valid_count = int((df["Electric Range"] > 0).sum())
        df["Has_Valid_Range"] = df["Electric Range"] > 0

    msrp_zero_count = 0
    msrp_valid_count = 0
    if "Base MSRP" in df.columns:
        msrp_zero_count = int((df["Base MSRP"] == 0).sum())
        msrp_valid_count = int((df["Base MSRP"] > 0).sum())
        df["Has_Valid_MSRP"] = df["Base MSRP"] > 0

    # Short label helper for Electric Vehicle Type
    if "Electric Vehicle Type" in df.columns:
        df["EV_Type_Short"] = df["Electric Vehicle Type"].apply(
            lambda x: "BEV"
            if "BEV" in str(x) or "Battery Electric" in str(x)
            else ("PHEV" if "PHEV" in str(x) or "Plug-in Hybrid" in str(x) else str(x))
        )

    col_types = detect_column_types(df)
    missing_after = int(df.isna().sum().sum())

    cleaning_summary: Dict[str, Any] = {
        "file_name": source_name,
        "rows_before": rows_before,
        "rows_after": len(df),
        "columns_count": cols_before,
        "duplicates_removed": duplicates_removed,
        "rows_dropped_missing_year": rows_dropped_missing_year,
        "missing_values_before": missing_before,
        "missing_values_after": missing_after,
        "categorical_nulls_filled": nulls_filled_cat,
        "numeric_nulls_handled": nulls_handled_num,
        "electric_range_zeros": range_zero_count,
        "electric_range_valid": range_valid_count,
        "base_msrp_zeros": msrp_zero_count,
        "base_msrp_valid": msrp_valid_count,
        "detected_columns": col_types,
    }

    return df, cleaning_summary


@st.cache_data(show_spinner="Loading and cleaning dataset...")
def load_and_clean_data(file_path: Optional[str] = None) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Load a CSV from disk, clean it, and return (cleaned_df, cleaning_summary)."""
    path = Path(file_path) if file_path else discover_csv_file()
    if path is None or not path.exists():
        raise FileNotFoundError(
            f"Dataset not found at '{DEFAULT_DATA_FILE}'. "
            "Please place 'Electric_Vehicle_Population_Data.csv' inside the 'data/' folder."
        )
    raw_df = pd.read_csv(path, low_memory=False)
    return _run_cleaning_pipeline(raw_df, path.name)


def load_uploaded_csv(uploaded_file) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Load and clean a user-uploaded CSV via st.file_uploader."""
    raw_df = pd.read_csv(uploaded_file, low_memory=False)
    return _run_cleaning_pipeline(raw_df, uploaded_file.name)


def generate_executive_insights(df: pd.DataFrame) -> List[str]:
    """Compute 4-5 sharp, data-backed executive insight bullets from df."""
    if df.empty:
        return ["No records match the current filters."]

    insights: List[str] = []
    total = len(df)

    # 1. Dominant Make share
    if "Make" in df.columns:
        vc = df["Make"].value_counts()
        if not vc.empty:
            top_make, top_cnt = str(vc.index[0]), int(vc.iloc[0])
            share = top_cnt / total * 100
            insights.append(
                f"**Market Leader:** {top_make} dominates the current slice with **{top_cnt:,}** EVs (**{share:.1f}%** market share)."
            )

    # 2. BEV vs PHEV gap
    if "EV_Type_Short" in df.columns:
        bev = int((df["EV_Type_Short"] == "BEV").sum())
        phev = int((df["EV_Type_Short"] == "PHEV").sum())
        bev_pct = bev / total * 100
        phev_pct = phev / total * 100
        insights.append(
            f"**Powertrain Mix:** BEVs represent **{bev_pct:.1f}%** ({bev:,}) vs. PHEVs at **{phev_pct:.1f}%** ({phev:,}) — a **{abs(bev_pct - phev_pct):.1f} pp** gap."
        )

    # 3. Highest-range vehicle (excluding 0s)
    if "Electric Range" in df.columns:
        valid = df.loc[df["Electric Range"] > 0]
        if not valid.empty:
            idx = valid["Electric Range"].idxmax()
            row = valid.loc[idx]
            make = str(row["Make"]) if "Make" in valid.columns else ""
            model = str(row["Model"]) if "Model" in valid.columns else ""
            avg_r = valid["Electric Range"].mean()
            insights.append(
                f"**Range Benchmark:** Highest recorded range is **{int(row['Electric Range'])} mi** ({make} {model}".strip()
                + f"); fleet average (excl. 0s) is **{avg_r:.1f} mi**."
            )

    # 4. Top-growing Model Year YoY %
    if "Model Year" in df.columns and df["Model Year"].nunique() >= 2:
        yearly = df.groupby("Model Year").size().sort_index()
        pct_change = yearly.pct_change().replace([np.inf, -np.inf], np.nan).dropna()
        # Only consider years with >= 50 vehicles so tiny early years don't skew
        meaningful = pct_change[yearly.loc[pct_change.index] >= min(50, max(5, total * 0.005))]
        if not meaningful.empty:
            best_yr = int(meaningful.idxmax())
            best_growth = float(meaningful.max()) * 100
            insights.append(
                f"**Peak Growth Year:** Model year **{best_yr}** surged **+{best_growth:.1f}% YoY** to **{int(yearly.loc[best_yr]):,}** registered EVs."
            )

    # 5. Top County concentration
    if "County" in df.columns:
        vc_c = df["County"].value_counts()
        if not vc_c.empty:
            top_c, top_c_cnt = str(vc_c.index[0]), int(vc_c.iloc[0])
            insights.append(
                f"**Regional Hub:** {top_c} County leads adoption with **{top_c_cnt:,}** EVs (**{top_c_cnt / total * 100:.1f}%** of selection)."
            )

    return insights[:5]


def compute_outlier_report(df: pd.DataFrame) -> pd.DataFrame:
    """Compute real IQR and Z-score outlier statistics for key numeric columns."""
    candidates = [c for c in ("Electric Range", "Base MSRP") if c in df.columns]
    rows: List[Dict[str, Any]] = []
    for col in candidates:
        series = df.loc[df[col] > 0, col].dropna()
        if series.empty:
            continue
        q1 = float(series.quantile(0.25))
        q3 = float(series.quantile(0.75))
        iqr = q3 - q1
        lower = max(0.0, q1 - 1.5 * iqr)
        upper = q3 + 1.5 * iqr
        iqr_outliers = int(((series < lower) | (series > upper)).sum())

        std = float(series.std(ddof=0))
        if std > 0:
            z_scores = (series - float(series.mean())) / std
            z_outliers = int((z_scores.abs() > 3.0).sum())
        else:
            z_outliers = 0

        rows.append(
            {
                "Feature": col,
                "Valid Rows (>0)": f"{len(series):,}",
                "Q1": f"{q1:,.1f}",
                "Q3": f"{q3:,.1f}",
                "IQR": f"{iqr:,.1f}",
                "Lower Bound": f"{lower:,.1f}",
                "Upper Bound": f"{upper:,.1f}",
                "IQR Outliers": f"{iqr_outliers:,}",
                "Z-Score Outliers (|z|>3)": f"{z_outliers:,}",
            }
        )
    return pd.DataFrame(rows)


def build_column_health_table(df: pd.DataFrame) -> pd.DataFrame:
    """Return a data quality table showing dtype, non-null %, unique count, and summary."""
    rows: List[Dict[str, Any]] = []
    total = max(len(df), 1)
    for col in df.columns:
        non_null_pct = float(df[col].notna().sum()) / total * 100
        nunique = int(df[col].nunique(dropna=True))
        dtype_str = str(df[col].dtype)
        if pd.api.types.is_numeric_dtype(df[col]) and not pd.api.types.is_bool_dtype(df[col]):
            col_min = df[col].min()
            col_max = df[col].max()
            summary_val = f"min: {col_min:,.0f} | max: {col_max:,.0f}" if pd.notna(col_min) else "N/A"
        else:
            vc = df[col].dropna().value_counts()
            summary_val = f"top: {str(vc.index[0])[:32]}" if not vc.empty else "N/A"
        rows.append(
            {
                "Column": col,
                "Type": dtype_str,
                "Non-Null %": f"{non_null_pct:.1f}%",
                "Unique Values": f"{nunique:,}",
                "Min / Max / Top": summary_val,
            }
        )
    return pd.DataFrame(rows)


def build_executive_report_md(
    df: pd.DataFrame,
    active_filters: List[str],
    insights: List[str],
) -> str:
    """Generate a clean Markdown executive summary report for download."""
    lines = [
        "# Washington State Electric Vehicle Intelligence — Executive Summary",
        "",
        f"**Filtered Vehicles:** {len(df):,}",
        f"**Active Filters:** {', '.join(active_filters) if active_filters else 'None (Full Dataset)'}",
        "",
        "## Automated Key Insights",
    ]
    for item in insights:
        clean_item = item.replace("**", "")
        lines.append(f"- {clean_item}")
    lines.extend(
        [
            "",
            "---",
            "Source: Washington State Department of Licensing (Data.gov) | License: ODbL 1.0",
        ]
    )
    return "\n".join(lines)


def render_sidebar_filters(df: pd.DataFrame) -> Tuple[pd.DataFrame, List[str]]:
    """
    Render grouped executive sidebar filters with a live Fleet Coverage
    progress bar and a reliable Reset All Filters button.

    Returns (filtered_df, active_filter_labels).
    """
    has_year = "Model Year" in df.columns
    has_ev_type = "Electric Vehicle Type" in df.columns
    has_range = "Electric Range" in df.columns
    has_make = "Make" in df.columns
    has_county = "County" in df.columns

    year_min = int(df["Model Year"].min()) if has_year else 2000
    year_max = int(df["Model Year"].max()) if has_year else 2026
    range_min = int(df["Electric Range"].min()) if has_range else 0
    range_max = int(df["Electric Range"].max()) if has_range else 350

    ev_type_options = ["All"]
    if has_ev_type:
        ev_type_options += sorted(df["Electric Vehicle Type"].dropna().unique().tolist())

    make_options = sorted(df["Make"].dropna().unique().tolist()) if has_make else []
    county_options = sorted(df["County"].dropna().unique().tolist()) if has_county else []

    defaults: Dict[str, Any] = {
        "filter_year_range": (year_min, year_max),
        "filter_ev_type": "All",
        "filter_electric_range": (range_min, range_max),
        "filter_makes": [],
        "filter_counties": [],
        "filter_search": "",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

    def _reset_filters() -> None:
        st.session_state["filter_year_range"] = (year_min, year_max)
        st.session_state["filter_ev_type"] = "All"
        st.session_state["filter_electric_range"] = (range_min, range_max)
        st.session_state["filter_makes"] = []
        st.session_state["filter_counties"] = []
        st.session_state["filter_search"] = ""

    st.sidebar.markdown(
        """
        <div class="sidebar-brand">
            <div class="sidebar-brand-title">⚡ WA EV Intelligence</div>
            <div class="sidebar-brand-sub">Interactive Fleet Controls</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Placeholder for the live Fleet Coverage progress bar at top of sidebar
    coverage_placeholder = st.sidebar.empty()

    # Group 1: Time & Vehicle Type
    st.sidebar.markdown('<div class="sidebar-group-title">Time & Vehicle Type</div>', unsafe_allow_html=True)
    if has_year and year_min < year_max:
        selected_years = st.sidebar.slider(
            "Model Year Range",
            min_value=year_min,
            max_value=year_max,
            key="filter_year_range",
        )
    else:
        selected_years = (year_min, year_max)

    if has_ev_type:
        selected_ev_type = st.sidebar.selectbox(
            "Electric Vehicle Type",
            options=ev_type_options,
            key="filter_ev_type",
        )
    else:
        selected_ev_type = "All"

    st.sidebar.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)

    # Group 2: Performance & Brands
    st.sidebar.markdown('<div class="sidebar-group-title">Performance & Brands</div>', unsafe_allow_html=True)
    if has_range and range_min < range_max:
        selected_range = st.sidebar.slider(
            "Electric Range (miles)",
            min_value=range_min,
            max_value=range_max,
            key="filter_electric_range",
            help="Set minimum > 0 to exclude unrecorded (0-mile) vehicles.",
        )
    else:
        selected_range = (range_min, range_max)

    if has_make:
        selected_makes = st.sidebar.multiselect(
            "Make (Manufacturer)",
            options=make_options,
            key="filter_makes",
            placeholder="All makes",
        )
    else:
        selected_makes = []

    if has_county:
        selected_counties = st.sidebar.multiselect(
            "County",
            options=county_options,
            key="filter_counties",
            placeholder="All counties",
        )
    else:
        selected_counties = []

    st.sidebar.markdown('<div class="sidebar-divider"></div>', unsafe_allow_html=True)

    # Group 3: Quick Search
    st.sidebar.markdown('<div class="sidebar-group-title">Quick Search</div>', unsafe_allow_html=True)
    search_query = st.sidebar.text_input(
        "Keyword Search",
        key="filter_search",
        placeholder="Model, City, County, or Make...",
        label_visibility="collapsed",
    ).strip()

    st.sidebar.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)
    st.sidebar.button(
        "↺  Reset All Filters",
        on_click=_reset_filters,
        use_container_width=True,
        type="primary",
    )

    # Apply filters & record active filter tags
    mask = pd.Series(True, index=df.index)
    active_filters: List[str] = []

    if has_year and selected_years != (year_min, year_max):
        mask &= df["Model Year"].between(selected_years[0], selected_years[1])
        active_filters.append(f"Year: {selected_years[0]}–{selected_years[1]}")

    if has_ev_type and selected_ev_type != "All":
        mask &= df["Electric Vehicle Type"] == selected_ev_type
        short_lbl = "BEV" if "BEV" in selected_ev_type else ("PHEV" if "PHEV" in selected_ev_type else selected_ev_type)
        active_filters.append(f"Type: {short_lbl}")

    if has_range and selected_range != (range_min, range_max):
        mask &= df["Electric Range"].between(selected_range[0], selected_range[1])
        active_filters.append(f"Range: {selected_range[0]}–{selected_range[1]} mi")

    if has_make and selected_makes:
        mask &= df["Make"].isin(selected_makes)
        preview = ", ".join(selected_makes[:2]) + (f" +{len(selected_makes) - 2}" if len(selected_makes) > 2 else "")
        active_filters.append(f"Make: {preview}")

    if has_county and selected_counties:
        mask &= df["County"].isin(selected_counties)
        preview = ", ".join(selected_counties[:2]) + (f" +{len(selected_counties) - 2}" if len(selected_counties) > 2 else "")
        active_filters.append(f"County: {preview}")

    if search_query:
        search_cols = [c for c in ("Model", "City", "County", "Make") if c in df.columns]
        if search_cols:
            q_lower = search_query.lower()
            text_mask = pd.Series(False, index=df.index)
            for col in search_cols:
                text_mask |= df[col].astype(str).str.lower().str.contains(q_lower, na=False, regex=False)
            mask &= text_mask
        active_filters.append(f'Search: "{search_query}"')

    filtered_df = df.loc[mask].copy()
    total_count = max(len(df), 1)
    coverage_pct = len(filtered_df) / total_count

    with coverage_placeholder.container():
        st.markdown(
            f"""
            <div class="coverage-box">
                <div class="coverage-header">
                    <span>FLEET COVERAGE</span>
                    <span class="coverage-pct">{coverage_pct * 100:.1f}%</span>
                </div>
                <div class="coverage-sub">{len(filtered_df):,} of {len(df):,} EVs active</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.progress(min(max(coverage_pct, 0.0), 1.0))

    return filtered_df, active_filters
