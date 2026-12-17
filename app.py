import streamlit as st
import pandas as pd
import altair as alt
from pathlib import Path


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Industrial Intelligence",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
PROCESSED_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = PROCESSED_DIR / "analysis_outputs"


# ============================================================
# 2. THEME: BABY BLUE EDITORIAL PALETTE
# ============================================================

COLORS = {
    "background": "#EAF6FF",
    "sidebar": "#B9E2FF",
    "card": "#F8FCFF",
    "primary": "#2676A8",
    "accent": "#4D9CCB",
    "soft": "#8CCBF0",
    "deep": "#14527A",
    "text": "#18384D",
    "muted": "#52758C",
    "grid": "#D2E8F5",
    "border": "#C7E2F2",
    "highlight": "#E0F2FF",
    "surface": "#F8FCFF",
    "white": "#F8FCFF"
}

SERIES_COLORS = ["#14527A", "#4D9CCB", "#8CCBF0"]
PAIR_COLORS = ["#4D9CCB", "#14527A"]

COST_COLORS = {
    "Raw materials": "#14527A",
    "Direct overheads": "#8CCBF0",
    "Direct labour": "#2676A8",
    "Freight": "#B3DDF7",
    "Purchased finished goods": "#0B3552",
    "Cost-of-sales depreciation": "#4D9CCB"
}

FOOTER_TEXT = (
    "NIGERIAN INDUSTRIAL COST SHOCK AND MARGIN RECOVERY DECISION ENGINE"
    " | BY AJAYI-KADIR OLUWATOYOSI SARAH "
)


# ============================================================
# 3. CSS STYLING
# ============================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500;1,600&family=Inter:wght@400;500;600;700&display=swap');

:root {
    --bg:#EAF6FF; --sidebar:#B9E2FF; --card:#F8FCFF;
    --primary:#2676A8; --accent:#4D9CCB; --soft:#8CCBF0;
    --deep:#14527A; --text:#18384D; --muted:#52758C;
    --grid:#D2E8F5; --border:#C7E2F2; --highlight:#E0F2FF;
}
html, body, .stApp, .stApp p, .stApp li, .stApp label,
.stApp input, .stApp textarea, .stApp button, .stApp th, .stApp td,
[data-testid="stCaptionContainer"], [data-testid="stMetric"] div,
[data-baseweb="select"] div, [data-baseweb="popover"] li,
[data-testid="stSidebar"] p {font-family:'Inter',sans-serif;}
.stApp {background-color:var(--bg);color:var(--text);}
#MainMenu, footer {visibility:hidden;}
[data-testid="stDecoration"] {display:none;}
header[data-testid="stHeader"] {background:transparent;}
[data-testid="stDeployButton"] {display:none;}
.main .block-container,[data-testid="stMainBlockContainer"] {
    padding:3rem 3.5rem 4rem;max-width:1320px;color:var(--text);
}
.stApp h1,.stApp h2,.stApp h3,.stApp h4 {
    font-family:'Cormorant Garamond',Georgia,serif!important;
    color:var(--deep)!important;letter-spacing:.005em;
}
.stApp h1 {font-size:2.9rem!important;font-weight:600!important;line-height:1.1!important;}
.stApp h2 {font-size:2.2rem!important;font-weight:600!important;padding-top:1.2rem;}
.stApp h3 {font-size:1.65rem!important;font-weight:500!important;font-style:italic;padding-top:1.4rem;color:var(--primary)!important;}
.stApp p,.stApp li {color:var(--text);line-height:1.65;}
[data-testid="stCaptionContainer"],[data-testid="stCaptionContainer"] p {
    color:var(--muted)!important;font-size:.85rem;letter-spacing:.02em;opacity:1!important;
}
[data-testid="stSidebar"] {background-color:var(--sidebar);border-right:1px solid var(--soft);}
[data-testid="stSidebar"] .block-container,[data-testid="stSidebarContent"] {padding-top:2.2rem;}
[data-testid="stSidebar"] h1 {font-size:2.2rem!important;letter-spacing:.16em;font-weight:600!important;color:var(--deep)!important;}
[data-testid="stSidebar"] p,[data-testid="stSidebar"] label {color:var(--text);}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color:#2F5D7C!important;font-size:.72rem;letter-spacing:.18em;text-transform:uppercase;font-weight:500;
}
[data-testid="stSidebar"] hr {border-color:rgba(38,118,168,.30);margin:1.2rem 0;}
[data-testid="stSidebar"] [data-testid="stRadio"]>label p {
    font-size:.72rem;letter-spacing:.18em;font-weight:600;color:#2F5D7C!important;text-transform:uppercase;
}
[data-testid="stSidebar"] label[data-baseweb="radio"] {
    padding:.5rem .8rem;border-radius:10px;margin-bottom:.15rem;transition:background-color .2s ease;
}
[data-testid="stSidebar"] label[data-baseweb="radio"]:hover {background-color:rgba(248,252,255,.55);}
[data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked) {
    background-color:var(--card);box-shadow:0 1px 6px rgba(20,82,122,.12);
}
[data-testid="stSidebar"] label[data-baseweb="radio"] p {font-size:.95rem;font-weight:500;}
[data-testid="stSidebar"] label[data-baseweb="radio"]:has(input:checked) p {color:var(--deep);font-weight:600;}
[data-testid="stMetric"] {
    background-color:var(--card);border:1px solid var(--border);border-radius:16px;
    padding:1.3rem 1.4rem;min-height:128px;box-shadow:0 2px 12px rgba(38,118,168,.10);
}
[data-testid="stMetricLabel"],[data-testid="stMetricLabel"] p {
    color:var(--muted)!important;font-size:.72rem!important;letter-spacing:.14em;text-transform:uppercase;font-weight:600;
}
[data-testid="stMetricValue"],[data-testid="stMetricValue"] div {
    color:var(--primary)!important;font-family:'Inter',sans-serif!important;font-weight:600!important;
    font-size:1.65rem!important;letter-spacing:-.01em;
}
[data-testid="stMetricDelta"],[data-testid="stMetricDelta"] div {color:var(--accent)!important;font-size:.82rem!important;font-weight:500;}
[data-testid="stMetricDelta"] svg {fill:var(--accent)!important;}
div[data-testid="stDataFrame"] {border:1px solid var(--border);border-radius:14px;overflow:hidden;background-color:var(--card);}
div[data-testid="stVerticalBlockBorderWrapper"] {border-color:var(--border)!important;border-radius:16px!important;}
.stSelectbox label,.stRadio label,.stTextInput label,.stNumberInput label,.stSlider label {
    color:var(--deep);font-weight:600;letter-spacing:.02em;
}
.stSelectbox div[data-baseweb="select"]>div,[data-testid="stSelectbox"] [data-baseweb="select"]>div,
.stTextInput input,.stNumberInput input {
    background-color:var(--highlight);border:1px solid var(--soft);border-radius:10px;color:var(--text);
}
.stSelectbox div[data-baseweb="select"]>div:hover {border-color:var(--accent);}
[data-baseweb="popover"] ul,[data-baseweb="menu"] {background-color:var(--card)!important;}
[data-baseweb="popover"] li {color:var(--text)!important;}
[data-baseweb="popover"] li:hover,[data-baseweb="popover"] li[aria-selected="true"] {background-color:var(--highlight)!important;}
[data-testid="stSlider"] [role="slider"] {background-color:var(--primary)!important;box-shadow:none!important;}
[data-testid="stSliderThumbValue"],[data-testid="stSliderThumbValue"] div {color:var(--primary)!important;font-weight:600;}
.stButton button,.stDownloadButton button {
    background-color:var(--primary);color:var(--card);border-radius:10px;border:none;
    font-weight:600;letter-spacing:.04em;padding:.55rem 1.3rem;transition:background-color .2s ease;
}
.stButton button p,.stDownloadButton button p {color:var(--card)!important;}
.stButton button:hover,.stDownloadButton button:hover {background-color:var(--deep);color:var(--card);border:none;}
hr {border-color:var(--border);margin:1.8rem 0;}
[data-testid="stExpander"] {background-color:var(--card);border:1px solid var(--border);border-radius:14px;}
.stTabs [data-baseweb="tab"] {color:var(--muted);font-weight:500;}
.stTabs [aria-selected="true"] {color:var(--deep)!important;}
.stTabs [data-baseweb="tab-highlight"] {background-color:var(--primary);}
a {color:var(--primary);}
[data-testid="stAlert"] {background-color:var(--highlight);border:1px solid var(--soft);border-radius:14px;padding:.4rem;}
[data-testid="stAlert"]>div,[data-testid="stAlert"] [data-testid="stAlertContainer"] {background-color:transparent!important;}
[data-testid="stAlert"] p {color:var(--text)!important;}
#vg-tooltip-element {
    font-family:'Inter',sans-serif!important;background-color:var(--card)!important;color:var(--text)!important;
    border:1px solid var(--soft)!important;border-radius:10px!important;box-shadow:0 4px 14px rgba(20,82,122,.18)!important;
}
.app-footer {
    text-align:center;font-family:'Inter',sans-serif;font-size:.7rem;font-weight:500;
    letter-spacing:.16em;line-height:1.8;color:var(--deep);padding:1.4rem 1rem .5rem;
    margin-top:.5rem;border-top:1px solid var(--accent);
}
</style>
""", unsafe_allow_html=True)


# ============================================================
# 4. LOAD ENGINE OUTPUTS AND CLEANED DATASET
# ============================================================

@st.cache_data
def _read_csv_cached(path, modified_time):
    # modified_time is part of the cache key, so re-running the engine
    # (which rewrites the CSVs) refreshes the dashboard automatically.
    return pd.read_csv(path)


def read_csv(path):
    csv_path = Path(path)
    return _read_csv_cached(str(csv_path), csv_path.stat().st_mtime_ns)


def load_required_csv(filename):
    path = OUTPUT_DIR / filename
    if not path.exists():
        raise FileNotFoundError(
            f"Required engine output is missing: {path.relative_to(BASE_DIR)}"
        )
    return read_csv(str(path))


try:
    financial = load_required_csv("historical_financial_performance.csv")
    cost_structure = load_required_csv("cost_structure_2024_2025.csv")
    cost_growth = load_required_csv("cost_growth_2024_2025.csv")
    reconciliation = load_required_csv("cost_reconciliation_2024_2025.csv")
    cost_shocks = load_required_csv("cost_shock_scenarios_2024_2025.csv")
    recovery_scenarios = load_required_csv("recovery_decision_comparison_2024_2025.csv")
    recovery_detail = load_required_csv("raw_material_recovery_scenarios_2024_2025.csv")
    growth_comparison = load_required_csv("revenue_vs_cost_growth_2024_2025.csv")
    validation = load_required_csv("data_validation_report.csv")
    supporting_context = load_required_csv("supporting_financial_context.csv")
    df = read_csv(str(PROCESSED_DIR / "nestle_cleaned.csv"))

except FileNotFoundError as error:
    st.error(str(error))
    st.info(
        "Run `python src/financial_metrics.py` from the project folder, "
        "then confirm that the generated CSV files are inside "
        "`data/processed/analysis_outputs/`."
    )
    st.stop()
except Exception as error:
    st.error(f"Unable to load the project data: {error}")
    st.stop()


# ============================================================
# 5. DATA CHECKS AND HELPER FUNCTIONS
# ============================================================

financial["year"] = pd.to_numeric(financial["year"], errors="coerce")
financial = financial.dropna(subset=["year"]).copy()
financial["year"] = financial["year"].astype(int)
financial = financial.sort_values("year").reset_index(drop=True)

df["year"] = pd.to_numeric(df["year"], errors="coerce")
df = df.dropna(subset=["year"]).copy()
df["year"] = df["year"].astype(int)
df = df.sort_values("year").reset_index(drop=True)

for frame, year_columns in [
    (cost_structure, ["year"]),
    (cost_growth, ["from_year", "to_year"]),
    (reconciliation, ["year"]),
    (cost_shocks, ["year"]),
    (recovery_scenarios, ["year"]),
    (supporting_context, ["year"]),
]:
    for column in year_columns:
        if column in frame.columns:
            frame[column] = pd.to_numeric(frame[column], errors="coerce")

cost_years = sorted(
    pd.to_numeric(cost_structure["year"], errors="coerce").dropna().astype(int).unique().tolist()
)
cost_years_text = ", ".join(str(y) for y in cost_years)

required_financial = [
    "year", "revenue_ngn_billion", "cost_of_sales_ngn_billion",
    "gross_profit_ngn_billion", "operating_profit_ngn_billion",
    "profit_before_tax_ngn_billion", "profit_after_tax_ngn_billion",
    "gross_profit_margin_pct"
]
missing = [c for c in required_financial if c not in financial.columns]
if missing:
    st.error("The historical financial output is missing: " + ", ".join(missing))
    st.stop()

if financial["year"].duplicated().any():
    st.error("The historical financial output contains duplicate years.")
    st.stop()


def money(value):
    if pd.isna(value):
        return "N/A"
    return f"₦{value:,.2f}bn"


def percentage(value):
    if pd.isna(value):
        return "N/A"
    return f"{value:.2f}%"


def style_chart(chart):
    return (
        chart
        .configure(background="rgba(0,0,0,0)")
        .configure_view(strokeWidth=0)
        .configure_axis(
            labelColor=COLORS["muted"],
            titleColor=COLORS["text"],
            gridColor=COLORS["grid"],
            domainColor=COLORS["accent"],
            tickColor=COLORS["accent"],
            labelFont="Inter",
            titleFont="Inter",
            labelFontSize=12,
            titleFontSize=12,
            titleFontWeight=500
        )
        .configure_legend(
            labelColor=COLORS["text"],
            titleColor=COLORS["muted"],
            labelFont="Inter",
            titleFont="Inter",
            labelFontSize=12,
            titleFontSize=12,
            titleFontWeight=600
        )
        .configure_title(font="Cormorant Garamond", color=COLORS["primary"])
    )


# ============================================================
# 6. SIDEBAR AND GLOBAL YEAR SELECTION
# ============================================================

with st.sidebar:
    st.caption("BY AJAYI-KADIR OLUWATOYOSI SARAH")
    st.caption("COST-SHOCK ANALYSIS")
    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Executive Overview",
            "Financial Performance",
            "Cost Structure",
            "Scenario Simulator",
            "Key Findings",
            "Dataset"
        ]
    )

    st.divider()
    st.caption("CASE STUDY")
    st.markdown("**Nestlé Nigeria Plc**")
    st.caption("ANALYSIS PERIOD")
    st.markdown("**2021–2025**")
    st.caption("REPORTING UNIT")
    st.markdown("**NGN Billion**")


st.title("Industrial Cost-Shock & Margin Recovery")
st.caption("Financial intelligence and cost structure analysis | Nestlé Nigeria Plc")

available_years = financial["year"].tolist()
selected_year = st.selectbox(
    "Select reporting year",
    available_years,
    index=len(available_years) - 1
)
selected = financial.loc[financial["year"] == selected_year].iloc[0]


# ============================================================
# 7. EXECUTIVE OVERVIEW
# ============================================================

if page == "Executive Overview":
    st.header("Executive Overview")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("REVENUE", money(selected["revenue_ngn_billion"]))
    with col2:
        st.metric("GROSS PROFIT", money(selected["gross_profit_ngn_billion"]))
    with col3:
        st.metric("GROSS PROFIT MARGIN", percentage(selected["gross_profit_margin_pct"]))
    with col4:
        st.metric("PROFIT AFTER TAX", money(selected["profit_after_tax_ngn_billion"]))

    st.subheader("Financial Performance Trend")
    trend_columns = {
        "Revenue": "revenue_ngn_billion",
        "Gross Profit": "gross_profit_ngn_billion",
        "Operating Profit": "operating_profit_ngn_billion"
    }
    trend_data = financial[["year"] + list(trend_columns.values())].melt(
        id_vars="year", var_name="Metric", value_name="Value"
    )
    trend_data["Metric"] = trend_data["Metric"].map(
        {v: k for k, v in trend_columns.items()}
    )

    chart = alt.Chart(trend_data).mark_line(
        point=alt.OverlayMarkDef(filled=True, size=70), strokeWidth=3
    ).encode(
        x=alt.X("year:O", title="Financial Year"),
        y=alt.Y("Value:Q", title="NGN Billion"),
        color=alt.Color(
            "Metric:N",
            scale=alt.Scale(
                domain=["Revenue", "Gross Profit", "Operating Profit"],
                range=SERIES_COLORS
            )
        ),
        tooltip=["year", "Metric", alt.Tooltip("Value:Q", format=",.2f")]
    ).properties(height=350)

    with st.container(border=True):
        st.altair_chart(style_chart(chart), width="stretch", theme=None)

    st.subheader("Selected Year Summary")
    col1, col2 = st.columns(2)
    with col1:
        st.info(
            f"**Operating performance**\n\n"
            f"Operating profit reached "
            f"**{money(selected['operating_profit_ngn_billion'])}** "
            f"in {selected_year}. "
        )

    with col2:
        st.info(
            f"**Bottom-line performance**\n\n"
            f"Profit after tax reached "
            f"**{money(selected['profit_after_tax_ngn_billion'])}** "
            f"in {selected_year}. "
        )


# ============================================================
# 8. FINANCIAL PERFORMANCE
# ============================================================

elif page == "Financial Performance":
    st.header("Financial Performance Analysis")

    display_columns = {
        "revenue_ngn_billion": "Revenue (₦bn)",
        "cost_of_sales_ngn_billion": "Cost of Sales (₦bn)",
        "gross_profit_ngn_billion": "Gross Profit (₦bn)",
        "operating_profit_ngn_billion": "Operating Profit (₦bn)",
        "profit_before_tax_ngn_billion": "Profit Before Tax (₦bn)",
        "profit_after_tax_ngn_billion": "Profit After Tax (₦bn)",
        "revenue_growth_pct": "Revenue Growth (%)",
        "cost_of_sales_growth_pct": "Cost of Sales Growth (%)",
        "gross_profit_margin_pct": "Gross Profit Margin (%)"
    }

    available_columns = ["year"] + [c for c in display_columns if c in financial.columns]
    financial_table = financial[available_columns].rename(
        columns={"year": "Year", **{k: v for k, v in display_columns.items() if k in available_columns}}
    )
    st.caption("Historical financial indicators are loaded directly from the engine output.")
    st.dataframe(financial_table.round(2), width="stretch", hide_index=True)

    st.subheader("Revenue and Profit Comparison")
    comparison = financial[
        ["year", "revenue_ngn_billion", "gross_profit_ngn_billion", "operating_profit_ngn_billion"]
    ].melt(id_vars="year", var_name="Metric", value_name="Value")
    comparison["Metric"] = comparison["Metric"].map({
        "revenue_ngn_billion": "Revenue",
        "gross_profit_ngn_billion": "Gross Profit",
        "operating_profit_ngn_billion": "Operating Profit"
    })

    chart = alt.Chart(comparison).mark_bar(cornerRadiusEnd=4).encode(
        x=alt.X("year:O", title="Financial Year"),
        y=alt.Y("Value:Q", title="NGN Billion"),
        xOffset="Metric:N",
        color=alt.Color(
            "Metric:N",
            scale=alt.Scale(
                domain=["Revenue", "Gross Profit", "Operating Profit"],
                range=SERIES_COLORS
            )
        ),
        tooltip=["year", "Metric", alt.Tooltip("Value:Q", format=",.2f")]
    ).properties(height=350)

    with st.container(border=True):
        st.altair_chart(style_chart(chart), width="stretch", theme=None)

    st.subheader("Annual Growth Comparisons")

    # The historical financial output contains annual growth metrics for 2024 and 2025.
    annual_growth_rows = financial[
        financial["year"].isin([2024, 2025])
    ].sort_values("year")

    if annual_growth_rows.empty:
        st.warning("Annual growth metrics for 2023–2025 are not available.")
    else:
        for _, growth_row in annual_growth_rows.iterrows():
            comparison_from_year = int(growth_row["year"]) - 1
            comparison_to_year = int(growth_row["year"])

            st.markdown(
                f"**{comparison_from_year}–{comparison_to_year}**"
            )

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "REVENUE GROWTH",
                    percentage(growth_row["revenue_growth_pct"])
                )

            with col2:
                st.metric(
                    "COST OF SALES GROWTH",
                    percentage(growth_row["cost_of_sales_growth_pct"])
                )

            with col3:
                st.metric(
                    "GROSS MARGIN CHANGE",
                    f"{growth_row['gross_margin_change_pp']:+.2f} pp"
                )

            revenue_growth = growth_row["revenue_growth_pct"]
            cos_growth = growth_row["cost_of_sales_growth_pct"]
            margin_change = growth_row["gross_margin_change_pp"]

            if pd.notna(revenue_growth) and pd.notna(cos_growth) and pd.notna(margin_change):
                growth_gap = revenue_growth - cos_growth
                if growth_gap < 0:
                    interpretation = (
                        f"Cost of sales grew faster than revenue by {abs(growth_gap):.2f} "
                        f"percentage points. Gross margin changed by {margin_change:+.2f} "
                        "percentage points. These reported movements do not, by themselves, "
                        "identify the cause."
                    )
                else:
                    interpretation = (
                        f"Revenue grew faster than cost of sales by {growth_gap:.2f} "
                        f"percentage points. Gross margin changed by {margin_change:+.2f} "
                        "percentage points. These reported movements do not, by themselves, "
                        "identify the cause."
                    )
                st.info(interpretation)


# 9. COST STRUCTURE
# ============================================================

elif page == "Cost Structure":

    st.header("Cost Structure Analysis")
    st.caption(
        f"Six disclosed cost categories for {cost_years_text}. "
        "All figures are presented in NGN billions."
    )

    required_cost_columns = [
        "year",
        "cost_category",
        "cost_ngn_billion",
        "share_of_cost_of_sales_pct",
        "share_of_revenue_pct"
    ]
    missing_cost_columns = [
        column for column in required_cost_columns
        if column not in cost_structure.columns
    ]
    if missing_cost_columns:
        st.error(
            "The cost-structure output is missing required columns: "
            + ", ".join(missing_cost_columns)
        )
        st.stop()

    cost_data = cost_structure.copy()
    for column in [
        "year",
        "cost_ngn_billion",
        "share_of_cost_of_sales_pct",
        "share_of_revenue_pct"
    ]:
        cost_data[column] = pd.to_numeric(cost_data[column], errors="coerce")

    cost_data = cost_data.dropna(
        subset=["year", "cost_category", "cost_ngn_billion"]
    ).copy()
    cost_data["year"] = cost_data["year"].astype(int)
    actual_years = set(cost_data["year"].unique().tolist())
    if not {2024, 2025}.issubset(actual_years):
        st.error(
            "The engine cost-structure output must contain at least 2024 and 2025. "
            f"The dashboard currently detects: {sorted(actual_years)}."
        )
        st.caption(f"CSV loaded from: {OUTPUT_DIR / 'cost_structure_2024_2025.csv'}")
        st.stop()

    category_order = [
        "Raw materials",
        "Direct overheads",
        "Direct labour",
        "Freight",
        "Purchased finished goods",
        "Cost-of-sales depreciation"
    ]
    category_counts = cost_data.groupby("year")["cost_category"].nunique()
    if not category_counts.eq(6).all():
        st.error(
            "Each year must contain six distinct disclosed "
            f"cost categories. Detected counts: {category_counts.to_dict()}."
        )
        st.stop()

    if cost_data.duplicated(subset=["year", "cost_category"]).any():
        st.error("The cost-structure output contains duplicate year/category rows.")
        st.stop()

    pivot_cost = cost_data.pivot(
        index="cost_category",
        columns="year",
        values="cost_ngn_billion"
    ).reindex(category_order)

    cost_table = pivot_cost.reset_index().rename(columns={
        "cost_category": "Cost Category",
        **{y: f"{y} (₦bn)" for y in sorted(actual_years)}
    })

    # The engine's cost-growth file compares 2024 with 2025. Newer versions
    # may carry from_year and to_year columns, so filter only when they exist.
    if "from_year" in cost_growth.columns and "to_year" in cost_growth.columns:
        latest_growth = cost_growth[
            (cost_growth["from_year"] == 2024) &
            (cost_growth["to_year"] == 2025)
        ].copy()
    else:
        latest_growth = cost_growth.copy()
    if latest_growth.empty:
        st.error("The engine cost-growth output is missing the 2024–2025 comparison.")
        st.stop()

    growth_display = latest_growth.rename(columns={
        "cost_category": "Cost Category",
        "absolute_change_ngn_billion": "Absolute Change (₦bn)",
        "percentage_change_pct": "Percentage Change (%)",
        "share_of_cost_of_sales_to_year_pct": "2025 Cost Share (%)",
        "share_of_cost_of_sales_2025_pct": "2025 Cost Share (%)",
        "contribution_to_net_cost_increase_pct": "Contribution to Increase (%)"
    })

    required_growth_display = [
        "Cost Category",
        "Absolute Change (₦bn)",
        "Percentage Change (%)",
        "2025 Cost Share (%)",
        "Contribution to Increase (%)"
    ]
    missing_growth_columns = [
        column for column in required_growth_display
        if column not in growth_display.columns
    ]
    if missing_growth_columns:
        st.error(
            "The 2024–2025 cost-growth output is missing required fields: "
            + ", ".join(missing_growth_columns)
        )
        st.stop()

    cost_table = cost_table.merge(
        growth_display[required_growth_display],
        on="Cost Category",
        how="left"
    )

    totals = cost_data.groupby("year")["cost_ngn_billion"].sum()
    increase_2025 = float(totals.loc[2025]) - float(totals.loc[2024])

    metric_columns = st.columns(len(totals) + 1)
    for column, (year, total) in zip(metric_columns, totals.items()):
        with column:
            st.metric(f"{year} DISCLOSED COSTS", money(float(total)))
    with metric_columns[-1]:
        st.metric("2024–2025 COST INCREASE", money(increase_2025))

    st.subheader("2025 Cost Composition")
    composition = cost_data[cost_data["year"] == 2025].copy()
    composition["Share"] = composition["share_of_cost_of_sales_pct"]

    largest_share = composition.loc[
        composition["share_of_cost_of_sales_pct"].idxmax()
    ]

    donut = alt.Chart(composition).mark_arc(
        innerRadius=90, outerRadius=150,
        stroke=COLORS["surface"], strokeWidth=3
    ).encode(
        theta=alt.Theta("cost_ngn_billion:Q", title="Cost"),
        color=alt.Color(
            "cost_category:N",
            scale=alt.Scale(
                domain=list(COST_COLORS.keys()),
                range=list(COST_COLORS.values())
            ),
            legend=alt.Legend(title="Cost Category")
        ),
        tooltip=[
            alt.Tooltip("cost_category:N", title="Cost Category"),
            alt.Tooltip("cost_ngn_billion:Q", title="Cost (₦bn)", format=",.2f"),
            alt.Tooltip("Share:Q", title="Share of Cost of Sales (%)", format=".2f")
        ]
    ).properties(height=400)

    with st.container(border=True):
        st.altair_chart(style_chart(donut), width="stretch", theme=None)

    st.subheader(f"{min(actual_years)}–{max(actual_years)} Cost Comparison")
    comparison = cost_data.pivot(
        index="cost_category",
        columns="year",
        values="cost_ngn_billion"
    ).reindex(category_order).reset_index().melt(
        id_vars="cost_category",
        var_name="Year",
        value_name="Cost"
    )
    comparison["Year"] = comparison["Year"].astype(str)

    chart = alt.Chart(comparison).mark_bar(
        cornerRadiusEnd=4
    ).encode(
        x=alt.X("Cost:Q", title="Cost (NGN Billion)"),
        y=alt.Y("cost_category:N", title=None, sort=category_order),
        yOffset="Year:N",
        color=alt.Color(
            "Year:N",
            scale=alt.Scale(
                domain=[str(y) for y in sorted(actual_years)],
                range=PAIR_COLORS if len(actual_years) == 2 else SERIES_COLORS
            ),
            legend=alt.Legend(title="Financial Year")
        ),
        tooltip=[
            alt.Tooltip("cost_category:N", title="Cost Category"),
            "Year",
            alt.Tooltip("Cost:Q", title="Cost (₦bn)", format=",.2f")
        ]
    ).properties(height=350)

    with st.container(border=True):
        st.altair_chart(style_chart(chart), width="stretch", theme=None)

    st.subheader("Detailed Cost Analysis")
    st.dataframe(cost_table.round(2), width="stretch", hide_index=True)

    largest_increase = latest_growth.loc[
        latest_growth["absolute_change_ngn_billion"].idxmax()
    ]

    col1, col2 = st.columns(2)
    with col1:
        st.info(
            "**Largest contributor to cost growth**\n\n"
            f"{largest_increase['cost_category']} recorded the largest absolute increase, "
            f"rising by **{money(largest_increase['absolute_change_ngn_billion'])}** "
            "between 2024 and 2025."
        )
    with col2:
        st.info(
            "**Largest cost category in 2025**\n\n"
            f"{largest_share['cost_category']} accounted for "
            f"**{largest_share['share_of_cost_of_sales_pct']:.2f}%** "
            "of reported cost of sales."
        )

    st.subheader("Cost Reconciliation")
    st.dataframe(reconciliation, width="stretch", hide_index=True)

    if "reconciled" not in reconciliation.columns:
        st.warning("The reconciliation output does not contain a 'reconciled' status column.")
    elif reconciliation["reconciled"].fillna(False).astype(bool).all():
        st.success(
            "The six disclosed cost categories reconcile to reported cost of sales "
            f"in every year shown: {cost_years_text}."
        )
    else:
        st.warning(
            "At least one year does not reconcile within the engine's stated tolerance."
        )

    st.warning(
        f"The six disclosed cost categories are available for {cost_years_text} only. "
        "They are not a complete breakdown of every operating expense. "
        "The dataset contains no energy-cost field, so direct overheads "
        "must not be interpreted as an energy-cost measure."
    )


# 10. SCENARIO SIMULATOR
# ============================================================

elif page == "Scenario Simulator":
    st.header("Cost-Shock Scenario Simulator")
    st.caption(
        "Explore a hypothetical raw-material cost increase using the "
        "2025 reported financial position as the baseline."
    )

    baseline_row = financial.loc[financial["year"] == 2025].iloc[0]
    baseline_revenue = float(baseline_row["revenue_ngn_billion"])
    baseline_gp = float(baseline_row["gross_profit_ngn_billion"])
    baseline_margin = float(baseline_row["gross_profit_margin_pct"])

    raw_2025 = cost_structure[
        (cost_structure["year"] == 2025) &
        (cost_structure["cost_category"] == "Raw materials")
    ]
    if raw_2025.empty:
        st.error("The engine output does not contain the 2025 raw-material cost.")
        st.stop()
    raw_material_cost = float(raw_2025.iloc[0]["cost_ngn_billion"])

    st.subheader("Scenario Assumptions")
    col1, col2 = st.columns(2)
    with col1:
        shock_percentage = st.select_slider(
            "Raw material cost increase (%)",
            options=[0, 5, 10, 15, 20],
            value=10
        )
    with col2:
        recovery_percentage = st.slider(
            "Share of the cost shock recovered (%)",
            min_value=0, max_value=100, value=50, step=5
        )

    # Use the engine's precomputed shock results for the selected shock.
    if shock_percentage == 0:
        additional_cost = 0.0
    else:
        selected_shock = cost_shocks[
            (cost_shocks["year"] == 2025) &
            (cost_shocks["shocked_categories"] == "Raw materials") &
            (cost_shocks["cost_shock_pct"] == shock_percentage)
        ]
        if selected_shock.empty:
            st.error("The selected shock level is not available in the engine output.")
            st.stop()
        additional_cost = float(selected_shock.iloc[0]["additional_cost_ngn_billion"])

    # Gross contribution rate used by the engine for the revenue channel.
    if "gross_contribution_rate_assumed" not in recovery_detail.columns:
        st.error("The engine output is missing gross_contribution_rate_assumed.")
        st.stop()
    contribution_rate = float(recovery_detail["gross_contribution_rate_assumed"].iloc[0])
    if contribution_rate <= 0:
        st.error("The engine's gross contribution rate must be above zero.")
        st.stop()

    # Same logic as the engine. Recovery is the share of the added cost that is
    # recouped. Gross profit falls by the unrecovered part only. In the revenue
    # channel the recovered amount is earned as extra revenue, so revenue rises
    # by recovered / contribution rate.
    amount_recovered = additional_cost * recovery_percentage / 100
    unrecovered_cost = additional_cost - amount_recovered
    revised_gp = baseline_gp - unrecovered_cost

    additional_revenue_required = unrecovered_cost / contribution_rate
    revenue_from_recovery = amount_recovered / contribution_rate
    revised_revenue_revenue_channel = baseline_revenue + revenue_from_recovery
    revenue_channel_margin = (
        revised_gp / revised_revenue_revenue_channel * 100
        if revised_revenue_revenue_channel else 0
    )
    cost_savings_margin = (
        revised_gp / baseline_revenue * 100 if baseline_revenue else 0
    )

    st.divider()
    st.subheader("Scenario Results")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("ADDITIONAL RAW-MATERIAL COST", money(additional_cost))
    with col2:
        st.metric("COST RECOVERED", money(amount_recovered))
    with col3:
        st.metric("UNRECOVERED COST", money(unrecovered_cost))

    st.subheader("Two Possible Recovery Channels")
    st.write(
        "The model separates cost savings from additional revenue. "
        "They are different routes to recovering the same added cost."
    )

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Channel 1: Cost savings**")
        st.metric("Revised Gross Profit", money(revised_gp))
        st.metric("Revised Gross Margin", percentage(cost_savings_margin))
        st.caption("Revenue remains at its 2025 baseline. Recovery reduces the cost shock.")
    with col2:
        st.markdown("**Channel 2: Additional revenue**")
        st.metric("Additional Revenue Generated Through Recovery", money(revenue_from_recovery))
        st.metric("Revenue After Recovery", money(revised_revenue_revenue_channel))
        st.metric("Revised Gross Margin", percentage(revenue_channel_margin))
        st.caption(
            "The recovered amount is earned as extra revenue, assuming a "
            f"{contribution_rate:.0%} gross contribution rate. Extra revenue "
            f"still needed to offset the unrecovered cost: "
            f"{money(additional_revenue_required)}."
        )

    st.subheader("Baseline vs Scenario")
    comparison = pd.DataFrame({
        "Indicator": ["Revenue (₦bn)", "Gross Profit (₦bn)", "Gross Margin (%)"],
        "2025 Baseline": [baseline_revenue, baseline_gp, baseline_margin],
        "Cost Savings Channel": [baseline_revenue, revised_gp, cost_savings_margin],
        "Additional Revenue Channel": [
            revised_revenue_revenue_channel, revised_gp, revenue_channel_margin
        ]
    })
    st.dataframe(comparison.round(2), width="stretch", hide_index=True)

    st.subheader("Gross Margin Comparison")
    margin_data = pd.DataFrame({
        "Scenario": ["2025 Baseline", "No Recovery", "Cost Savings", "Additional Revenue"],
        "Gross Margin": [
            baseline_margin,
            (baseline_gp - additional_cost) / baseline_revenue * 100,
            cost_savings_margin,
            revenue_channel_margin
        ]
    })
    margin_chart = alt.Chart(margin_data).mark_bar(
        cornerRadiusEnd=6, size=55
    ).encode(
        x=alt.X("Scenario:N", title=None, sort=None),
        y=alt.Y("Gross Margin:Q", title="Gross Profit Margin (%)", scale=alt.Scale(zero=True)),
        color=alt.Color(
            "Scenario:N", legend=None,
            scale=alt.Scale(
                domain=["2025 Baseline", "No Recovery", "Cost Savings", "Additional Revenue"],
                range=["#4D9CCB", "#8CCBF0", "#14527A", "#2676A8"]
            )
        ),
        tooltip=["Scenario", alt.Tooltip("Gross Margin:Q", format=".2f")]
    ).properties(height=320)

    with st.container(border=True):
        st.altair_chart(style_chart(margin_chart), width="stretch", theme=None)

    st.subheader("Recovery Sensitivity")
    sensitivity_rows = []
    for recovery in [0, 25, 50, 75, 100]:
        recovered = additional_cost * recovery / 100
        remaining = additional_cost - recovered
        gp_after = baseline_gp - remaining
        extra_revenue = remaining / contribution_rate
        rev_after = baseline_revenue + recovered / contribution_rate
        sensitivity_rows.append({
            "Cost Recovery (%)": recovery,
            "Cost Recovered (₦bn)": recovered,
            "Unrecovered Cost (₦bn)": remaining,
            "Extra Revenue Still Needed (₦bn)": extra_revenue,
            "Gross Profit (₦bn)": gp_after,
            "Gross Margin: Cost Savings (%)": gp_after / baseline_revenue * 100,
            "Gross Margin: Revenue Channel (%)": gp_after / rev_after * 100
        })
    st.dataframe(pd.DataFrame(sensitivity_rows).round(2), width="stretch", hide_index=True)

    # Show the engine's exact 10% shock comparison when that scenario is selected.
    if shock_percentage == 10:
        engine_rows = recovery_scenarios[
            (recovery_scenarios["year"] == 2025) &
            (recovery_scenarios["cost_recovery_pct"].isin([25, 50, 75, 100]))
        ][[
            "cost_recovery_pct",
            "additional_cost_ngn_billion",
            "amount_recovered_ngn_billion",
            "unrecovered_cost_ngn_billion",
            "additional_revenue_required_ngn_billion",
            "revised_gross_margin_cost_savings_channel_pct",
            "revised_gross_margin_revenue_channel_pct"
        ]].copy()
        with st.expander("View the engine's precomputed 10% shock recovery results"):
            st.dataframe(engine_rows.round(2), width="stretch", hide_index=True)

    st.info(
        f"A {shock_percentage}% raw-material cost shock adds {money(additional_cost)} "
        f"to the 2025 cost base. At {recovery_percentage}% recovery, "
        f"{money(unrecovered_cost)} remains unrecovered."
    )
    st.caption(
    "Model assumptions: the 2025 financial position is the baseline; "
    "sales volume and other costs are held constant. Additional revenue "
    f"is assumed to contribute {contribution_rate:.0%} of its value "
    "to gross profit. This simplifies the revenue recovery scenario "
    "by excluding incremental production costs and other variable "
    "costs associated with generating additional sales. The model "
    "does not estimate demand elasticity, customer responses or an "
    "optimal pricing decision. Results are hypothetical, not forecasts."
)


# ============================================================
# 11. KEY FINDINGS
# ============================================================

elif page == "Key Findings":
    st.header("Key Findings")
    st.caption("NESTLÉ NIGERIA | 2021–2025")

    row_2024 = financial.loc[financial["year"] == 2024].iloc[0]
    row_2025 = financial.loc[financial["year"] == 2025].iloc[0]

    if "from_year" in cost_growth.columns and "to_year" in cost_growth.columns:
        latest_cost_growth = cost_growth[
            (cost_growth["from_year"] == 2024) &
            (cost_growth["to_year"] == 2025)
        ]
    else:
        latest_cost_growth = cost_growth
    raw_growth_rows = latest_cost_growth[
        latest_cost_growth["cost_category"] == "Raw materials"
    ]
    if raw_growth_rows.empty:
        st.error("The engine cost-growth output is missing the 2024–2025 raw-material row.")
        st.stop()
    raw_growth = raw_growth_rows.iloc[0]

    raw_2025_rows = cost_structure[
        (cost_structure["year"] == 2025) &
        (cost_structure["cost_category"] == "Raw materials")
    ]
    if raw_2025_rows.empty:
        st.error("The engine cost-structure output is missing 2025 raw materials.")
        st.stop()
    raw_2025_share = float(raw_2025_rows.iloc[0]["share_of_cost_of_sales_pct"])
    growth_row = row_2025

    st.subheader("1. Revenue Growth vs Cost Growth")
    st.write(
        f"Revenue grew by {growth_row['revenue_growth_pct']:.2f}% between 2024 and 2025, "
        f"while cost of sales grew by {growth_row['cost_of_sales_growth_pct']:.2f}%. "
        f"Gross margin increased by {growth_row['gross_margin_change_pp']:.2f} "
        "percentage points. The engine notes that these reported totals do not identify "
        "the underlying causes of the change."
    )

    st.subheader("2. Raw Material Cost Exposure")
    st.write(
        f"Raw materials represented {raw_2025_share:.2f}% "
        f"of 2025 cost of sales. Their cost increased by "
        f"{money(raw_growth['absolute_change_ngn_billion'])} from 2024 to 2025, "
        f"contributing {raw_growth['contribution_to_net_cost_increase_pct']:.2f}% "
        "of the net increase in the six disclosed cost categories."
    )

    st.subheader("3. Unclassified Difference Between Operating Profit and PBT")
    context_2024 = supporting_context.loc[
        supporting_context["year"] == 2024
    ].iloc[0]
    st.write(
        f"2024 operating profit was {money(context_2024['operating_profit_ngn_billion'])}, "
        f"while profit before tax was {money(context_2024['profit_before_tax_ngn_billion'])}. "
        f"The difference between these reported figures was "
        f"{money(context_2024['items_between_operating_profit_and_pbt_ngn_billion'])}. "
        "The available output does not classify this entire difference as net finance costs."
    )

    st.subheader("4. Financial Recovery in 2025")
    st.write(
        f"Profit after tax moved from {money(row_2024['profit_after_tax_ngn_billion'])} "
        f"in 2024 to {money(row_2025['profit_after_tax_ngn_billion'])} in 2025. "
        "The drivers of this recovery require separate investigation."
    )

    st.subheader("5. Cost Reconciliation and Data Quality")
    pass_count = int((validation["status"] == "PASS").sum())
    info_count = int((validation["status"] == "INFO").sum())
    fail_count = int((validation["status"] == "FAIL").sum())
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("VALIDATION PASSES", pass_count)
    with col2:
        st.metric("INFORMATION NOTES", info_count)
    with col3:
        st.metric("FAILURES", fail_count)

    st.dataframe(validation, width="stretch", hide_index=True)

    st.warning(
        "Historical outputs contain reported and derived figures. Scenario outputs "
        f"are hypothetical. Detailed cost components are available for {cost_years_text} "
        "only. No energy-cost field or FX loss estimate is used in this analysis."
    )


# ============================================================
# 12. DATASET
# ============================================================

elif page == "Dataset":
    st.header("Underlying Dataset")
    st.caption(
        "The cleaned Nestlé Nigeria dataset used as the underlying input "
        "to the financial metrics engine."
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("OBSERVATIONS", f"{df.shape[0]:,}")
    with col2:
        st.metric("VARIABLES", f"{df.shape[1]:,}")
    with col3:
        st.metric("YEARS COVERED", f"{df['year'].min()}–{df['year'].max()}")

    st.subheader("Cleaned Financial Dataset")
    st.dataframe(df, width="stretch", hide_index=True)

    csv_data = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download cleaned dataset",
        data=csv_data,
        file_name="nestle_cleaned.csv",
        mime="text/csv"
    )

    st.subheader("Engine Output Files")
    output_files = sorted(OUTPUT_DIR.glob("*.csv"))
    st.write(f"The engine generated **{len(output_files)} CSV output files**.")
    if output_files:
        selected_name = st.selectbox(
            "Open an engine output file",
            [p.name for p in output_files]
        )
        selected_path = OUTPUT_DIR / selected_name
        selected_df = read_csv(str(selected_path))
        st.caption(
            f"{selected_name} | {selected_df.shape[0]:,} rows, "
            f"{selected_df.shape[1]:,} columns"
        )
        st.dataframe(selected_df, width="stretch", hide_index=True)
        st.download_button(
            label=f"Download {selected_name}",
            data=selected_df.to_csv(index=False).encode("utf-8"),
            file_name=selected_name,
            mime="text/csv",
            key="download_engine_output"
        )


# ============================================================
# 13. FOOTER
# ============================================================

st.divider()
st.caption("Nestlé Nigeria Plc Case Study | 2021–2025")
st.markdown(
    f'<div class="app-footer">{FOOTER_TEXT}</div>',
    unsafe_allow_html=True
)