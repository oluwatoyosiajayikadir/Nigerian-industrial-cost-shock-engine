# ============================================================
# NESTLE NIGERIA INDUSTRIAL COST-SHOCK ENGINE
# Financial performance, cost structure and scenario analysis
# ============================================================
"""
Analytical engine for the Nigerian Industrial Cost-Shock & Margin Recovery
Decision Engine.

Research question
-----------------
How do changes in industrial input costs affect Nestle Nigeria's cost of sales
and gross margin, and what recovery options could help offset those pressures?

How to run (from the project root)
----------------------------------
    python src/financial_metrics.py

Input
-----
    data/processed/nestle_cleaned.csv   (the source of truth for this script)

Output
------
    data/processed/analysis_outputs/*.csv

Three kinds of numbers, kept apart on purpose
---------------------------------------------
1. OBSERVED   Figures reported in the dataset (revenue, gross profit, the six
              disclosed cost lines, profits, total depreciation).
2. DERIVED    Arithmetic on observed figures (cost of sales = revenue - gross
              profit, margins, growth rates, shares, reconciliation).
3. HYPOTHETICAL  Scenario results. They rest on stated assumptions, not on
              observation. Scenario files carry a `result_type` column that
              says so.

Data limits that this script respects
-------------------------------------
* The six detailed cost lines are disclosed for 2023, 2024 and 2025.
  Nothing is estimated, back-cast or zero-filled for 2021-2022.
* "Direct overheads" is a reported cost line. It is NOT an energy-cost measure.
* "Cost-of-sales depreciation" is the depreciation charged inside cost of
  sales. It is NOT total company depreciation (kept in its own column).
* The dataset contains no product-level prices, sales volumes or demand
  elasticities, so no scenario here is, or should be described as, an optimal
  pricing decision.
* The dataset does not split the gap between operating profit and profit
  before tax into finance costs, FX losses or other items.

The module has no side effects on import. Every stage is a function, so the
Streamlit app can import and reuse them later.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

# ------------------------------------------------------------
# 1. FILE PATHS AND SETTINGS
# ------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "nestle_cleaned.csv"
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed" / "analysis_outputs"

# The detailed cost breakdown is disclosed for 2023, 2024 and 2025 only.
DETAILED_COST_YEARS = [2023, 2024, 2025]

# The year whose cost structure is the main baseline for decisions.
# 2024 is also modelled so the two years can be compared.
PRIMARY_BASELINE_YEAR = 2025

# Individual and combined cost shocks (hypothetical assumptions).
COST_SHOCK_RATES = [0.05, 0.10, 0.15, 0.20]

# Raw-material recovery analysis (hypothetical assumptions).
RAW_MATERIAL_SHOCK_RATE = 0.10
RECOVERY_RATES = [0.25, 0.50, 0.75, 1.00]

# Share of each naira of additional revenue that reaches gross profit.
# 1.0 means additional revenue carries no extra cost of sales, i.e. no lost
# volume and no extra variable cost. Must be in (0, 1].
GROSS_CONTRIBUTION_RATE = 1.0

# Source figures are stored to 6 decimal places of NGN billion (NGN 1,000).
# Six components plus two inputs can each carry 0.5e-6 of rounding, so a
# reconciliation gap above 1e-5 (NGN 10,000) is treated as a real difference.
RECONCILIATION_TOLERANCE = 0.00001

# Tolerance for pure arithmetic identities (floating-point noise only).
CALCULATION_TOLERANCE = 1e-9

# Output precision matches the source precision.
OUTPUT_DECIMALS = 6

# 2025 raw-material cost quoted in the project brief. Used only as a data check.
BRIEF_RAW_MATERIAL_2025_NGN_BILLION = 436.21

COST_COLUMNS = {
    "Raw materials": "cos_raw_materials_ngn_billion",
    "Direct overheads": "cos_direct_overheads_ngn_billion",
    "Direct labour": "cos_direct_labour_ngn_billion",
    "Freight": "cos_freight_ngn_billion",
    "Purchased finished goods": "cos_purchased_finished_goods_ngn_billion",
    "Cost-of-sales depreciation": "cos_depreciation_ngn_billion",
}

COMBINED_SCENARIOS = {
    "Core inputs combined": [
        "Raw materials",
        "Direct overheads",
        "Direct labour",
    ],
    "All six categories combined": list(COST_COLUMNS),
}

CORE_FINANCIAL_COLUMNS = [
    "revenue_ngn_billion",
    "gross_profit_ngn_billion",
    "operating_profit_ngn_billion",
    "profit_before_tax_ngn_billion",
    "profit_after_tax_ngn_billion",
    "depreciation_total_ngn_billion",
]

REQUIRED_COLUMNS = [
    "company",
    "year",
    *CORE_FINANCIAL_COLUMNS,
    *COST_COLUMNS.values(),
]

NUMERIC_COLUMNS = [
    column for column in REQUIRED_COLUMNS
    if column not in ("company", "year")
]

OUTPUT_FILES = {
    "historical": "historical_financial_performance.csv",
    "structure": "cost_structure_2024_2025.csv",
    "reconciliation": "cost_reconciliation_2024_2025.csv",
    "cost_growth": "cost_growth_2024_2025.csv",
    "growth_comparison": "revenue_vs_cost_growth_2024_2025.csv",
    "context": "supporting_financial_context.csv",
    "shocks": "cost_shock_scenarios_2024_2025.csv",
    "recovery": "raw_material_recovery_scenarios_2024_2025.csv",
    "comparison": "recovery_decision_comparison_2024_2025.csv",
    "validation": "data_validation_report.csv",
}


# ------------------------------------------------------------
# 2. VALIDATION LOG
# ------------------------------------------------------------

class ValidationLog:
    """Collects every check so the result is saved, not just printed.

    Statuses:
        PASS  the check succeeded
        INFO  a fact the reader should know (not a problem)
        WARN  a data issue that is reported but does not stop the run
        FAIL  a calculation or data problem that makes results unreliable
    """

    def __init__(self) -> None:
        self.records: list[dict] = []

    def add(self, check: str, status: str, detail: str) -> None:
        self.records.append(
            {"check": check, "status": status, "detail": detail}
        )

    def to_frame(self) -> pd.DataFrame:
        return pd.DataFrame(self.records)

    def failures(self) -> list[dict]:
        return [r for r in self.records if r["status"] == "FAIL"]

    def warnings(self) -> list[dict]:
        return [r for r in self.records if r["status"] == "WARN"]


# ------------------------------------------------------------
# 3. SMALL HELPERS
# ------------------------------------------------------------

def percent_label(rate: float) -> str:
    """0.05 -> '5', 0.125 -> '12.5' (avoids 0.29 * 100 = 28.999... errors)."""
    return f"{round(rate * 100, 6):g}"


def year_on_year_growth_pct(values_by_year: pd.Series) -> pd.Series:
    """Growth versus the immediately preceding calendar year.

    * The first year has no prior year, so its growth stays blank (NaN).
    * A missing year in the middle gives blank growth, not a multi-year jump.
    * Growth from a zero or negative base is blank because it is not
      meaningful as a percentage.
    """
    prior = values_by_year.copy()
    prior.index = prior.index + 1
    prior = prior.reindex(values_by_year.index)
    growth = (values_by_year - prior) / prior * 100
    return growth.where(prior > 0)


# ------------------------------------------------------------
# 4. LOAD AND VALIDATE THE CLEANED DATASET
# ------------------------------------------------------------

def load_and_validate(path: Path, log: ValidationLog) -> pd.DataFrame:
    """Read the cleaned dataset and apply the data-integrity checks.

    Missing values are never replaced with zero or estimated.
    """
    if not path.exists():
        raise FileNotFoundError(
            f"Cleaned dataset not found: {path}\n"
            "Check that nestle_cleaned.csv is saved in data/processed/."
        )

    df = pd.read_csv(path)

    # --- required columns -------------------------------------------------
    missing_columns = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_columns:
        log.add("Required columns", "FAIL", "Missing: " + ", ".join(missing_columns))
        raise ValueError(
            "The cleaned dataset is missing required columns:\n"
            + "\n".join(missing_columns)
        )
    log.add(
        "Required columns", "PASS",
        f"All {len(REQUIRED_COLUMNS)} required columns are present."
    )

    # --- year -------------------------------------------------------------
    year_numeric = pd.to_numeric(df["year"], errors="coerce")
    if year_numeric.isna().any() or (year_numeric % 1 != 0).any():
        raise ValueError("The year column must contain whole-number years.")
    df["year"] = year_numeric.astype(int)

    # --- numeric data types ----------------------------------------------
    # Values that cannot be read as numbers are reported, not silently
    # turned into blanks.
    invalid_values: dict[str, list[int]] = {}
    for column in NUMERIC_COLUMNS:
        coerced = pd.to_numeric(df[column], errors="coerce")
        unreadable = df[column].notna() & coerced.isna()
        if unreadable.any():
            invalid_values[column] = df.loc[unreadable, "year"].tolist()
        df[column] = coerced

    if invalid_values:
        detail = "; ".join(f"{c}: year(s) {y}" for c, y in invalid_values.items())
        log.add("Numeric data types", "FAIL", "Non-numeric entries found. " + detail)
        raise ValueError("Non-numeric entries in numeric columns. " + detail)
    log.add(
        "Numeric data types", "PASS",
        f"All {len(NUMERIC_COLUMNS)} numeric columns contain only numbers or blanks."
    )

    # --- company and duplicate company-year records ----------------------
    if df["company"].isna().any():
        raise ValueError("The company column contains blanks.")

    companies = df["company"].unique()
    if len(companies) != 1:
        raise ValueError(
            "This engine analyses one company at a time. "
            f"Found {len(companies)}: {list(companies)}"
        )
    log.add("Company scope", "INFO", f"Single company in dataset: {companies[0]}.")

    duplicated = df.duplicated(subset=["company", "year"], keep=False)
    if duplicated.any():
        duplicates = df.loc[duplicated, ["company", "year"]].drop_duplicates()
        log.add(
            "Duplicate company-year records", "FAIL",
            duplicates.to_string(index=False)
        )
        raise ValueError(f"Duplicate company-year record(s):\n{duplicates}")
    log.add(
        "Duplicate company-year records", "PASS",
        "Each company-year appears exactly once."
    )

    df = df.sort_values("year").reset_index(drop=True)

    years = df["year"].tolist()
    if years != list(range(years[0], years[-1] + 1)):
        log.add(
            "Consecutive years", "WARN",
            f"Years are not consecutive: {years}. Growth is left blank "
            "wherever the preceding year is absent."
        )
    else:
        log.add("Consecutive years", "PASS", f"Years {years[0]}-{years[-1]} are consecutive.")

    # --- missing values: core financial columns --------------------------
    for column in ("revenue_ngn_billion", "gross_profit_ngn_billion"):
        if df[column].isna().any():
            log.add(f"Missing values: {column}", "FAIL", "Required for every year.")
            raise ValueError(f"{column} contains missing values.")

    other_core_gaps = {
        column: int(df[column].isna().sum())
        for column in CORE_FINANCIAL_COLUMNS
        if df[column].isna().any()
    }
    if other_core_gaps:
        log.add(
            "Missing values: core financial columns", "WARN",
            f"Blank values left blank (not zero-filled): {other_core_gaps}"
        )
    else:
        log.add(
            "Missing values: core financial columns", "PASS",
            "No blanks in revenue, profit lines or total depreciation."
        )

    # --- missing values: detailed cost components ------------------------
    cost_columns = list(COST_COLUMNS.values())
    in_window = df["year"].isin(DETAILED_COST_YEARS)

    gaps_in_window = {
        column: df.loc[in_window & df[column].isna(), "year"].tolist()
        for column in cost_columns
        if (in_window & df[column].isna()).any()
    }
    if gaps_in_window:
        log.add(
            "Missing values: detailed cost components", "FAIL",
            f"Blank in the disclosure years {DETAILED_COST_YEARS}: {gaps_in_window}"
        )
        raise ValueError(f"Detailed cost components are missing: {gaps_in_window}")

    populated_outside = int(df.loc[~in_window, cost_columns].notna().sum().sum())
    blank_outside = int(df.loc[~in_window, cost_columns].isna().sum().sum())
    log.add(
        "Missing values: detailed cost components", "INFO",
        f"Complete for {DETAILED_COST_YEARS}. Outside those years: "
        f"{blank_outside} blank cell(s) left blank (not estimated, not zero-filled) "
        f"and {populated_outside} populated cell(s) (ignored by the cost-structure "
        "and scenario analysis)."
    )

    # --- value sanity -----------------------------------------------------
    if (df["revenue_ngn_billion"] <= 0).any():
        raise ValueError("Revenue must be positive for ratio calculations.")

    if ((df["revenue_ngn_billion"] - df["gross_profit_ngn_billion"]) < 0).any():
        raise ValueError("Derived cost of sales is negative. Check revenue and gross profit.")

    negative_costs = (df[cost_columns] < 0).any()
    if negative_costs.any():
        raise ValueError(
            "Negative cost component(s): " + ", ".join(negative_costs[negative_costs].index)
        )

    cos_depreciation_too_high = (
        df["cos_depreciation_ngn_billion"] > df["depreciation_total_ngn_billion"]
    )
    if cos_depreciation_too_high.any():
        log.add(
            "Depreciation consistency", "WARN",
            "Depreciation inside cost of sales exceeds total depreciation in "
            f"year(s) {df.loc[cos_depreciation_too_high, 'year'].tolist()}."
        )
    else:
        log.add(
            "Depreciation consistency", "PASS",
            "Depreciation inside cost of sales never exceeds total depreciation."
        )

    log.add("Value sanity", "PASS", "Revenue positive; cost of sales and cost components non-negative.")
    return df


# ------------------------------------------------------------
# 5. HISTORICAL FINANCIAL PERFORMANCE (ALL YEARS)
# ------------------------------------------------------------

def build_historical_performance(df: pd.DataFrame) -> pd.DataFrame:
    """Observed profit lines plus derived cost of sales, ratios and growth.

    Cost of sales (COS) = Revenue - Gross profit          (derived)
    Gross margin        = Gross profit / Revenue x 100
    COS ratio           = COS / Revenue x 100
    """
    h = df.set_index("year").sort_index()

    revenue = h["revenue_ngn_billion"]
    gross_profit = h["gross_profit_ngn_billion"]
    cost_of_sales = revenue - gross_profit

    out = pd.DataFrame(index=h.index)
    out["revenue_ngn_billion"] = revenue
    out["cost_of_sales_ngn_billion"] = cost_of_sales
    out["gross_profit_ngn_billion"] = gross_profit
    out["operating_profit_ngn_billion"] = h["operating_profit_ngn_billion"]
    out["profit_before_tax_ngn_billion"] = h["profit_before_tax_ngn_billion"]
    out["profit_after_tax_ngn_billion"] = h["profit_after_tax_ngn_billion"]

    out["revenue_growth_pct"] = year_on_year_growth_pct(revenue)
    out["cost_of_sales_growth_pct"] = year_on_year_growth_pct(cost_of_sales)
    out["gross_profit_growth_pct"] = year_on_year_growth_pct(gross_profit)
    out["revenue_minus_cost_of_sales_growth_pp"] = (
        out["revenue_growth_pct"] - out["cost_of_sales_growth_pct"]
    )

    out["gross_profit_margin_pct"] = gross_profit / revenue * 100
    prior_margin = out["gross_profit_margin_pct"].copy()
    prior_margin.index = prior_margin.index + 1
    out["gross_margin_change_pp"] = (
        out["gross_profit_margin_pct"] - prior_margin.reindex(out.index)
    )
    out["cost_of_sales_ratio_pct"] = cost_of_sales / revenue * 100
    out["operating_profit_margin_pct"] = h["operating_profit_ngn_billion"] / revenue * 100
    out["net_profit_margin_pct"] = h["profit_after_tax_ngn_billion"] / revenue * 100

    return out.reset_index()


# ------------------------------------------------------------
# 6. DETAILED COST YEARS: STRUCTURE, RECONCILIATION, GROWTH
# ------------------------------------------------------------

def prepare_detail_years(df: pd.DataFrame) -> pd.DataFrame:
    """Rows for the disclosure years, indexed by year, with derived totals."""
    detail = (
        df[df["year"].isin(DETAILED_COST_YEARS)]
        .set_index("year")
        .sort_index()
        .copy()
    )

    if set(detail.index) != set(DETAILED_COST_YEARS):
        raise ValueError(
            f"Detailed cost analysis requires all of {DETAILED_COST_YEARS}; "
            f"found {sorted(detail.index)}."
        )

    detail["cost_of_sales_ngn_billion"] = (
        detail["revenue_ngn_billion"] - detail["gross_profit_ngn_billion"]
    )
    detail["total_detailed_costs_ngn_billion"] = (
        detail[list(COST_COLUMNS.values())].sum(axis=1, skipna=False)
    )
    return detail


def build_reconciliation(detail: pd.DataFrame, log: ValidationLog) -> pd.DataFrame:
    """Compare the six disclosed lines with total cost of sales.

    A difference is reported, never absorbed or adjusted.
    """
    rec = pd.DataFrame({
        "cost_of_sales_ngn_billion": detail["cost_of_sales_ngn_billion"],
        "total_detailed_costs_ngn_billion": detail["total_detailed_costs_ngn_billion"],
    })
    rec["reconciliation_difference_ngn_billion"] = (
        rec["total_detailed_costs_ngn_billion"] - rec["cost_of_sales_ngn_billion"]
    )
    rec["difference_pct_of_cost_of_sales"] = (
        rec["reconciliation_difference_ngn_billion"]
        / rec["cost_of_sales_ngn_billion"] * 100
    )
    rec["reconciled"] = (
        rec["reconciliation_difference_ngn_billion"].abs() <= RECONCILIATION_TOLERANCE
    )
    rec["status"] = rec["reconciled"].map({
        True: "Reconciled within tolerance",
        False: "DIFFERENCE - six disclosed lines do not equal cost of sales",
    })
    rec = rec.reset_index()

    for _, row in rec.iterrows():
        year = int(row["year"])
        difference = row["reconciliation_difference_ngn_billion"]
        if row["reconciled"]:
            log.add(
                f"Cost reconciliation {year}", "PASS",
                f"Six components sum to cost of sales; difference "
                f"{difference:.9f} NGN bn (tolerance {RECONCILIATION_TOLERANCE})."
            )
        else:
            log.add(
                f"Cost reconciliation {year}", "WARN",
                f"Six components differ from cost of sales by {difference:.6f} NGN bn "
                f"({row['difference_pct_of_cost_of_sales']:.4f}% of cost of sales). "
                "Left unadjusted. Review the source data."
            )
    return rec


def build_cost_structure(detail: pd.DataFrame) -> pd.DataFrame:
    """Each category's cost and its share of total cost of sales and revenue."""
    rows = []
    for year in DETAILED_COST_YEARS:
        row = detail.loc[year]
        for category, column in COST_COLUMNS.items():
            amount = row[column]
            rows.append({
                "year": year,
                "cost_category": category,
                "cost_ngn_billion": amount,
                "share_of_cost_of_sales_pct": amount / row["cost_of_sales_ngn_billion"] * 100,
                "share_of_revenue_pct": amount / row["revenue_ngn_billion"] * 100,
            })
    return pd.DataFrame(rows)



def build_cost_growth(detail: pd.DataFrame) -> pd.DataFrame:
    """Calculate category-level cost growth for each adjacent year."""

    rows = []

    for from_year, to_year in zip(
        DETAILED_COST_YEARS[:-1],
        DETAILED_COST_YEARS[1:]
    ):
        cos_from = detail.loc[from_year, "cost_of_sales_ngn_billion"]
        cos_to = detail.loc[to_year, "cost_of_sales_ngn_billion"]
        total_change = cos_to - cos_from

        for category, column in COST_COLUMNS.items():
            value_from = detail.loc[from_year, column]
            value_to = detail.loc[to_year, column]
            change = value_to - value_from

            share_from = value_from / cos_from * 100
            share_to = value_to / cos_to * 100

            rows.append({
                "from_year": from_year,
                "to_year": to_year,
                "cost_category": category,
                "from_year_cost_ngn_billion": value_from,
                "to_year_cost_ngn_billion": value_to,
                "absolute_change_ngn_billion": change,
                "percentage_change_pct": (
                    change / value_from * 100
                    if value_from != 0 else float("nan")
                ),
                "share_of_cost_of_sales_from_year_pct": share_from,
                "share_of_cost_of_sales_to_year_pct": share_to,
                "share_change_pp": share_to - share_from,
                "contribution_to_net_cost_increase_pct": (
                    change / total_change * 100
                    if total_change != 0 else float("nan")
                ),
                "contribution_to_cos_growth_pp": (
                    change / cos_from * 100
                ),
            })

    return pd.DataFrame(rows)


def build_growth_comparison(historical: pd.DataFrame) -> pd.DataFrame:
    """Compare revenue and cost-of-sales growth for each adjacent year."""

    h = historical.set_index("year")
    rows = []

    for from_year, to_year in zip(
        DETAILED_COST_YEARS[:-1],
        DETAILED_COST_YEARS[1:]
    ):
        revenue_from = h.loc[from_year, "revenue_ngn_billion"]
        revenue_to = h.loc[to_year, "revenue_ngn_billion"]

        cos_from = h.loc[from_year, "cost_of_sales_ngn_billion"]
        cos_to = h.loc[to_year, "cost_of_sales_ngn_billion"]

        gp_from = h.loc[from_year, "gross_profit_ngn_billion"]
        gp_to = h.loc[to_year, "gross_profit_ngn_billion"]

        revenue_growth = (revenue_to - revenue_from) / revenue_from * 100
        cos_growth = (cos_to - cos_from) / cos_from * 100
        gp_growth = (gp_to - gp_from) / gp_from * 100

        gap = revenue_growth - cos_growth

        margin_from = h.loc[from_year, "gross_profit_margin_pct"]
        margin_to = h.loc[to_year, "gross_profit_margin_pct"]
        margin_change = margin_to - margin_from

        if gap > 0:
            relation = "Revenue grew faster than cost of sales"
        elif gap < 0:
            relation = "Cost of sales grew faster than revenue"
        else:
            relation = "Revenue and cost of sales grew at the same rate"

        interpretation = (
            f"{relation} between {from_year} and {to_year} "
            f"(revenue {revenue_growth:+.2f}% versus cost of sales "
            f"{cos_growth:+.2f}%, a gap of {gap:+.2f} percentage points). "
            f"Gross margin moved from {margin_from:.2f}% to {margin_to:.2f}% "
            f"({margin_change:+.2f} percentage points). This is an observed "
            "association in reported totals. It does not identify the cause."
        )

        rows.append({
            "from_year": from_year,
            "to_year": to_year,
            "revenue_from_year_ngn_billion": revenue_from,
            "revenue_to_year_ngn_billion": revenue_to,
            "cost_of_sales_from_year_ngn_billion": cos_from,
            "cost_of_sales_to_year_ngn_billion": cos_to,
            "revenue_growth_pct": revenue_growth,
            "cost_of_sales_growth_pct": cos_growth,
            "gross_profit_growth_pct": gp_growth,
            "growth_gap_revenue_minus_cos_pp": gap,
            "gross_margin_from_year_pct": margin_from,
            "gross_margin_to_year_pct": margin_to,
            "gross_margin_change_pp": margin_change,
            "cost_of_sales_ratio_from_year_pct":
                h.loc[from_year, "cost_of_sales_ratio_pct"],
            "cost_of_sales_ratio_to_year_pct":
                h.loc[to_year, "cost_of_sales_ratio_pct"],
            "interpretation": interpretation,
        })

    return pd.DataFrame(rows)


def build_supporting_context(df: pd.DataFrame) -> pd.DataFrame:
    """Company-level context. None of this feeds the cost-shock model.

    The two `items_between_...` columns are plain subtraction. The dataset
    does not break them down, so they must not be read as finance costs,
    FX losses or any other single item.
    """
    c = df.set_index("year").sort_index()

    out = pd.DataFrame(index=c.index)
    out["depreciation_total_ngn_billion"] = c["depreciation_total_ngn_billion"]

    # Depreciation inside cost of sales exists for the disclosure years only.
    in_cos = c["cos_depreciation_ngn_billion"].where(c.index.isin(DETAILED_COST_YEARS))
    out["depreciation_in_cost_of_sales_ngn_billion"] = in_cos
    out["depreciation_in_cost_of_sales_share_of_total_pct"] = (
        in_cos / c["depreciation_total_ngn_billion"] * 100
    )

    out["operating_profit_ngn_billion"] = c["operating_profit_ngn_billion"]
    out["profit_before_tax_ngn_billion"] = c["profit_before_tax_ngn_billion"]
    out["profit_after_tax_ngn_billion"] = c["profit_after_tax_ngn_billion"]
    out["items_between_operating_profit_and_pbt_ngn_billion"] = (
        c["operating_profit_ngn_billion"] - c["profit_before_tax_ngn_billion"]
    )
    out["items_between_pbt_and_pat_ngn_billion"] = (
        c["profit_before_tax_ngn_billion"] - c["profit_after_tax_ngn_billion"]
    )
    return out.reset_index()


# ------------------------------------------------------------
# 7. COST-SHOCK SCENARIOS (HYPOTHETICAL)
# ------------------------------------------------------------

def _scenario_note(categories: list[str]) -> str:
    notes = []
    if "Direct overheads" in categories:
        notes.append(
            "Direct overheads is a reported cost line, not an energy-cost measure."
        )
    if "Cost-of-sales depreciation" in categories:
        notes.append(
            "Applies to depreciation charged inside cost of sales only, "
            "not total company depreciation."
        )
    return " ".join(notes)


def build_cost_shock_scenarios(detail: pd.DataFrame) -> pd.DataFrame:
    """Raise one or more cost lines by a stated percentage.

    Assumptions (stated, not observed): revenue and every cost line that is
    not shocked stay at their reported level.
    """
    definitions = {category: [category] for category in COST_COLUMNS}
    definitions.update(COMBINED_SCENARIOS)

    rows = []
    for year in DETAILED_COST_YEARS:
        base = detail.loc[year]
        revenue = base["revenue_ngn_billion"]
        baseline_cos = base["cost_of_sales_ngn_billion"]
        baseline_gp = base["gross_profit_ngn_billion"]
        baseline_gm = baseline_gp / revenue * 100

        def make_row(name, result_type, categories, shock_rate, baseline_cost, extra_cost):
            revised_cos = baseline_cos + extra_cost
            revised_gp = baseline_gp - extra_cost
            revised_gm = revised_gp / revenue * 100
            return {
                "year": year,
                "is_primary_baseline": year == PRIMARY_BASELINE_YEAR,
                "result_type": result_type,
                "scenario": name,
                "shocked_categories": "; ".join(categories),
                "cost_shock_pct": shock_rate * 100,
                "revenue_ngn_billion": revenue,
                "baseline_cost_of_shocked_categories_ngn_billion": baseline_cost,
                "additional_cost_ngn_billion": extra_cost,
                "baseline_cost_of_sales_ngn_billion": baseline_cos,
                "revised_cost_of_sales_ngn_billion": revised_cos,
                "baseline_gross_profit_ngn_billion": baseline_gp,
                "revised_gross_profit_ngn_billion": revised_gp,
                "baseline_gross_margin_pct": baseline_gm,
                "revised_gross_margin_pct": revised_gm,
                "gross_margin_change_pp": revised_gm - baseline_gm,
                "notes": _scenario_note(categories),
            }

        rows.append(make_row(
            "Baseline (reported)", "Observed baseline", [], 0.0, 0.0, 0.0
        ))

        for rate in COST_SHOCK_RATES:
            for name, categories in definitions.items():
                baseline_cost = sum(base[COST_COLUMNS[c]] for c in categories)
                rows.append(make_row(
                    f"{name} +{percent_label(rate)}%",
                    "Hypothetical scenario",
                    categories,
                    rate,
                    baseline_cost,
                    baseline_cost * rate,
                ))
    return pd.DataFrame(rows)


# ------------------------------------------------------------
# 8. RAW-MATERIAL RECOVERY (HYPOTHETICAL)
# ------------------------------------------------------------

def build_recovery_scenarios(detail: pd.DataFrame) -> pd.DataFrame:
    """Raw-material shock with partial recovery, shown through two channels.

    The same recovered amount can arrive in two different ways:

    * COST-SAVINGS channel: savings or efficiencies cut cost of sales.
      Revenue is unchanged.
    * REVENUE channel: extra revenue is earned. Revenue rises, and each naira
      of extra revenue adds GROSS_CONTRIBUTION_RATE naira of gross profit.

    Both give the same gross profit in naira. The revenue channel enlarges the
    margin denominator, so it shows a lower gross margin for the same profit.

    Shortfall: the cost not recovered by either channel. The extra revenue
    needed to cover it is shortfall / GROSS_CONTRIBUTION_RATE.
    """
    rows = []
    for year in DETAILED_COST_YEARS:
        base = detail.loc[year]
        revenue = base["revenue_ngn_billion"]
        baseline_gp = base["gross_profit_ngn_billion"]
        baseline_gm = baseline_gp / revenue * 100
        raw_cost = base[COST_COLUMNS["Raw materials"]]

        additional_cost = raw_cost * RAW_MATERIAL_SHOCK_RATE

        for recovery_rate in RECOVERY_RATES:
            amount_recovered = additional_cost * recovery_rate
            unrecovered = additional_cost - amount_recovered
            revenue_required_for_unrecovered = unrecovered / GROSS_CONTRIBUTION_RATE

            revised_gp = baseline_gp - additional_cost + amount_recovered

            # Savings channel: revenue unchanged.
            revised_gm_savings = revised_gp / revenue * 100

            # Revenue channel: revenue rises by what is needed to deliver the
            # recovered amount of gross profit.
            revenue_added_for_recovery = amount_recovered / GROSS_CONTRIBUTION_RATE
            revised_revenue = revenue + revenue_added_for_recovery
            revised_gm_revenue = revised_gp / revised_revenue * 100

            rows.append({
                "year": year,
                "is_primary_baseline": year == PRIMARY_BASELINE_YEAR,
                "result_type": "Hypothetical scenario",
                "raw_material_cost_ngn_billion": raw_cost,
                "raw_material_cost_shock_pct": RAW_MATERIAL_SHOCK_RATE * 100,
                "cost_recovery_pct": recovery_rate * 100,
                "gross_contribution_rate_assumed": GROSS_CONTRIBUTION_RATE,
                "additional_raw_material_cost_ngn_billion": additional_cost,
                "amount_recovered_ngn_billion": amount_recovered,
                "unrecovered_cost_ngn_billion": unrecovered,
                "additional_revenue_required_to_offset_unrecovered_cost_ngn_billion":
                    revenue_required_for_unrecovered,
                "baseline_revenue_ngn_billion": revenue,
                "baseline_gross_profit_ngn_billion": baseline_gp,
                "baseline_gross_margin_pct": baseline_gm,
                "revised_gross_profit_ngn_billion": revised_gp,
                "gross_profit_change_vs_baseline_ngn_billion": revised_gp - baseline_gp,
                "revised_gross_margin_cost_savings_channel_pct": revised_gm_savings,
                "revised_revenue_revenue_channel_ngn_billion": revised_revenue,
                "revised_gross_margin_revenue_channel_pct": revised_gm_revenue,
            })
    return pd.DataFrame(rows)


def build_recovery_comparison(recovery: pd.DataFrame) -> pd.DataFrame:
    """Evaluation view of the recovery scenarios for a dashboard."""
    r = recovery

    no_recovery_gm = (
        (r["baseline_gross_profit_ngn_billion"] - r["additional_raw_material_cost_ngn_billion"])
        / r["baseline_revenue_ngn_billion"] * 100
    )

    comparison = pd.DataFrame({
        "year": r["year"],
        "is_primary_baseline": r["is_primary_baseline"],
        "result_type": r["result_type"],
        "cost_recovery_pct": r["cost_recovery_pct"],

        # Financial exposure
        "additional_cost_ngn_billion": r["additional_raw_material_cost_ngn_billion"],
        "amount_recovered_ngn_billion": r["amount_recovered_ngn_billion"],
        "unrecovered_cost_ngn_billion": r["unrecovered_cost_ngn_billion"],
        "unrecovered_cost_pct_of_baseline_gross_profit": (
            r["unrecovered_cost_ngn_billion"] / r["baseline_gross_profit_ngn_billion"] * 100
        ),

        # Revenue needed to cover what is left
        "additional_revenue_required_ngn_billion":
            r["additional_revenue_required_to_offset_unrecovered_cost_ngn_billion"],
        "additional_revenue_required_pct_of_baseline_revenue": (
            r["additional_revenue_required_to_offset_unrecovered_cost_ngn_billion"]
            / r["baseline_revenue_ngn_billion"] * 100
        ),

        # Gross profit
        "baseline_gross_profit_ngn_billion": r["baseline_gross_profit_ngn_billion"],
        "revised_gross_profit_ngn_billion": r["revised_gross_profit_ngn_billion"],
        "gross_profit_change_vs_baseline_ngn_billion":
            r["gross_profit_change_vs_baseline_ngn_billion"],

        # Gross margin
        "baseline_gross_margin_pct": r["baseline_gross_margin_pct"],
        "gross_margin_no_recovery_pct": no_recovery_gm,
        "revised_gross_margin_cost_savings_channel_pct":
            r["revised_gross_margin_cost_savings_channel_pct"],
        "gross_margin_change_cost_savings_channel_pp": (
            r["revised_gross_margin_cost_savings_channel_pct"] - r["baseline_gross_margin_pct"]
        ),
        "revised_gross_margin_revenue_channel_pct":
            r["revised_gross_margin_revenue_channel_pct"],
        "gross_margin_change_revenue_channel_pp": (
            r["revised_gross_margin_revenue_channel_pct"] - r["baseline_gross_margin_pct"]
        ),
    })

    comparison["trade_off_note"] = [
        (
            f"Recovering {row.cost_recovery_pct:g}% of the NGN {row.additional_cost_ngn_billion:.2f}bn "
            f"shock leaves NGN {row.unrecovered_cost_ngn_billion:.2f}bn unrecovered, which is "
            f"{row.unrecovered_cost_pct_of_baseline_gross_profit:.2f}% of baseline gross profit. "
            f"Through cost savings, revenue is unchanged and gross margin is "
            f"{row.revised_gross_margin_cost_savings_channel_pct:.2f}%. Through additional "
            f"revenue, the same gross profit sits on a larger revenue base, giving "
            f"{row.revised_gross_margin_revenue_channel_pct:.2f}%. Covering the remaining "
            f"cost with extra revenue would need NGN "
            f"{row.additional_revenue_required_ngn_billion:.2f}bn "
            f"at a {GROSS_CONTRIBUTION_RATE:.0%} gross contribution. "
            "Illustrative scenario, not an optimal pricing recommendation."
        )
        for row in comparison.itertuples(index=False)
    ]
    return comparison


# ------------------------------------------------------------
# 9. CALCULATION CONSISTENCY CHECKS
# ------------------------------------------------------------

def _check(
    log: ValidationLog,
    name: str,
    passed: bool,
    detail: str,
    failure_status: str = "FAIL",
) -> None:
    log.add(name, "PASS" if passed else failure_status, detail)


def run_consistency_checks(
    df: pd.DataFrame,
    historical: pd.DataFrame,
    detail: pd.DataFrame,
    structure: pd.DataFrame,
    cost_growth: pd.DataFrame,
    growth_comparison: pd.DataFrame,
    shocks: pd.DataFrame,
    recovery: pd.DataFrame,
    log: ValidationLog,
) -> None:
    """Re-derive key results a second way and confirm the outputs agree."""
    tol = CALCULATION_TOLERANCE
    h = historical.set_index("year")

    # Cost of sales + gross profit = revenue; margin + COS ratio = 100.
    identity = (h["cost_of_sales_ngn_billion"] + h["gross_profit_ngn_billion"]
                - h["revenue_ngn_billion"]).abs().max()
    _check(log, "Identity: COS + gross profit = revenue", identity < tol,
           f"Largest gap {identity:.2e} NGN bn.")

    ratio_sum = (h["gross_profit_margin_pct"] + h["cost_of_sales_ratio_pct"] - 100).abs().max()
    _check(log, "Identity: gross margin + COS ratio = 100%", ratio_sum < tol,
           f"Largest gap {ratio_sum:.2e} percentage points.")

    # Cost-share and contribution totals. These can only add to 100% if the six
    # disclosed lines reconcile to cost of sales. When the source data does not
    # reconcile, the shortfall is a data issue (WARN), not a calculation error.
    data_reconciles = not any(
        record["check"].startswith("Cost reconciliation") and record["status"] == "WARN"
        for record in log.records
    )
    shortfall_status = "FAIL" if data_reconciles else "WARN"
    shortfall_note = (
        "" if data_reconciles
        else " Expected: the six disclosed lines do not reconcile to cost of sales (see reconciliation file)."
    )

    share_totals = structure.groupby("year")["share_of_cost_of_sales_pct"].sum()
    share_gap = (share_totals - 100).abs().max()
    _check(
        log, "Cost shares sum to 100% of cost of sales", share_gap < 1e-4,
        f"Largest gap {share_gap:.2e} percentage points." + shortfall_note,
        failure_status=shortfall_status,
    )

       # Category contributions must sum to 100% within each annual period.
    contribution_totals = (
        cost_growth.groupby(["from_year", "to_year"])
        ["contribution_to_net_cost_increase_pct"]
        .sum()
    )

    contribution_gap = (contribution_totals - 100).abs().max()

    _check(
        log,
        "Category contributions sum to 100% within each period",
        contribution_gap < 1e-4,
        f"Largest gap {contribution_gap:.6f} percentage points.",
        failure_status=shortfall_status,
    )

       # Each annual growth comparison must match the historical table.
    growth_gaps = []

    for _, row in growth_comparison.iterrows():
        year = int(row["to_year"])

        revenue_gap = abs(
            row["revenue_growth_pct"]
            - h.loc[year, "revenue_growth_pct"]
        )

        cos_gap = abs(
            row["cost_of_sales_growth_pct"]
            - h.loc[year, "cost_of_sales_growth_pct"]
        )

        growth_gaps.extend([revenue_gap, cos_gap])

    largest_growth_gap = max(growth_gaps)

    _check(
        log,
        "Growth comparisons match historical table",
        largest_growth_gap < tol,
        f"Largest gap {largest_growth_gap:.2e} percentage points."
    )

    # Baseline scenario rows reproduce the reported margin.
    baseline_rows = shocks[shocks["result_type"] == "Observed baseline"].set_index("year")
    baseline_gap = max(
        abs(baseline_rows.loc[year, "revised_gross_margin_pct"] - h.loc[year, "gross_profit_margin_pct"])
        for year in DETAILED_COST_YEARS
    )
    _check(log, "Baseline scenario reproduces reported gross margin",
           baseline_gap < tol, f"Largest gap {baseline_gap:.2e} percentage points.")

    # Every scenario keeps COS + gross profit = revenue (revenue held constant).
    scenario_identity = (
        shocks["revised_cost_of_sales_ngn_billion"]
        + shocks["revised_gross_profit_ngn_billion"]
        - shocks["revenue_ngn_billion"]
    ).abs().max()
    _check(log, "Scenarios: revised COS + revised gross profit = revenue",
           scenario_identity < tol, f"Largest gap {scenario_identity:.2e} NGN bn.")

    # Combined shocks equal the sum of their parts.
    additive_gap = 0.0
    hypothetical = shocks[shocks["result_type"] == "Hypothetical scenario"]
    for (year, shock_pct), block in hypothetical.groupby(["year", "cost_shock_pct"]):
        by_name = block.set_index("scenario")["additional_cost_ngn_billion"]
        suffix = f" +{percent_label(shock_pct / 100)}%"
        for combined_name, members in COMBINED_SCENARIOS.items():
            expected = sum(by_name[f"{m}{suffix}"] for m in members)
            additive_gap = max(additive_gap, abs(by_name[f"{combined_name}{suffix}"] - expected))
    _check(log, "Combined shocks equal the sum of individual shocks",
           additive_gap < tol, f"Largest gap {additive_gap:.2e} NGN bn.")

    # Recovery identities.
    recovered_gap = (
        recovery["amount_recovered_ngn_billion"] + recovery["unrecovered_cost_ngn_billion"]
        - recovery["additional_raw_material_cost_ngn_billion"]
    ).abs().max()
    _check(log, "Recovery: recovered + unrecovered = additional cost",
           recovered_gap < tol, f"Largest gap {recovered_gap:.2e} NGN bn.")

    full = recovery[recovery["cost_recovery_pct"] == 100]
    full_gap = (
        full["revised_gross_profit_ngn_billion"] - full["baseline_gross_profit_ngn_billion"]
    ).abs().max() if len(full) else 0.0
    _check(log, "Recovery: 100% recovery restores baseline gross profit",
           full_gap < tol, f"Largest gap {full_gap:.2e} NGN bn.")

    # Source figure quoted in the brief.
    raw_2025 = detail.loc[PRIMARY_BASELINE_YEAR, COST_COLUMNS["Raw materials"]]
    _check(
        log, "2025 raw-material cost matches the figure in the project brief",
        round(raw_2025, 2) == BRIEF_RAW_MATERIAL_2025_NGN_BILLION,
        f"Dataset {raw_2025:.6f} NGN bn versus brief "
        f"{BRIEF_RAW_MATERIAL_2025_NGN_BILLION:.2f} NGN bn."
    )

    # Parity with the Streamlit simulator formulas (revenue channel, 10% / 50%).
    if GROSS_CONTRIBUTION_RATE == 1.0 and RAW_MATERIAL_SHOCK_RATE == 0.10 and 0.50 in RECOVERY_RATES:
        base = detail.loc[PRIMARY_BASELINE_YEAR]
        app_additional_cost = base[COST_COLUMNS["Raw materials"]] * 10 / 100
        app_additional_revenue = app_additional_cost * 50 / 100
        app_gross_profit = base["gross_profit_ngn_billion"] - app_additional_cost + app_additional_revenue
        app_revenue = base["revenue_ngn_billion"] + app_additional_revenue
        app_margin = app_gross_profit / app_revenue * 100

        row = recovery[
            (recovery["year"] == PRIMARY_BASELINE_YEAR) & (recovery["cost_recovery_pct"] == 50)
        ].iloc[0]
        parity_gap = abs(row["revised_gross_margin_revenue_channel_pct"] - app_margin)
        _check(
            log, "Parity with Streamlit simulator formulas (10% shock, 50% recovery)",
            parity_gap < tol,
            f"Engine revenue-channel margin {row['revised_gross_margin_revenue_channel_pct']:.6f}% "
            f"versus simulator formula {app_margin:.6f}%."
        )
    else:
        log.add(
            "Parity with Streamlit simulator formulas", "INFO",
            "Skipped: assumptions differ from the simulator defaults."
        )

    # Facts the reader should keep in mind.
    log.add(
        "Energy costs", "INFO",
        "The cleaned dataset has no energy-cost field. Nothing here treats direct "
        "overheads or any other line as energy cost."
    )
    log.add(
        "FX disclosures", "INFO",
        "No FX sensitivity or FX loss data is used. Nothing here is an FX loss, "
        "imported-input expenditure or production-cost estimate."
    )
    log.add(
        "Result types", "INFO",
        "Historical files hold observed and derived figures. Scenario files hold "
        "hypothetical results and carry result_type = 'Hypothetical scenario'."
    )


# ------------------------------------------------------------
# 10. SAVE OUTPUTS
# ------------------------------------------------------------

def save_outputs(frames: dict[str, pd.DataFrame], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    for key, frame in frames.items():
        rounded = frame.round(OUTPUT_DECIMALS)
        # Adding 0.0 turns a rounded "-0.0" (floating-point dust) into "0.0".
        float_columns = rounded.select_dtypes(include="float").columns
        rounded[float_columns] = rounded[float_columns] + 0.0
        rounded.to_csv(output_dir / OUTPUT_FILES[key], index=False)


# ------------------------------------------------------------
# 11. RUN
# ------------------------------------------------------------

def _show(title: str, frame: pd.DataFrame, decimals: int = 2) -> None:
    print(f"\n========== {title} ==========")
    print(frame.round(decimals).to_string(index=False))


def main() -> None:
    print("\n============================================================")
    print("NESTLE NIGERIA INDUSTRIAL COST-SHOCK ENGINE")
    print("============================================================")

    log = ValidationLog()

    df = load_and_validate(DATA_PATH, log)
    print(f"\nDataset loaded: {len(df)} annual observations, "
          f"{df['year'].min()}-{df['year'].max()}")

    historical = build_historical_performance(df)
    detail = prepare_detail_years(df)
    reconciliation = build_reconciliation(detail, log)
    structure = build_cost_structure(detail)
    cost_growth = build_cost_growth(detail)
    growth_comparison = build_growth_comparison(historical)
    context = build_supporting_context(df)
    shocks = build_cost_shock_scenarios(detail)
    recovery = build_recovery_scenarios(detail)
    comparison = build_recovery_comparison(recovery)

    run_consistency_checks(
        df, historical, detail, structure, cost_growth,
        growth_comparison, shocks, recovery, log
    )

    frames = {
        "historical": historical,
        "structure": structure,
        "reconciliation": reconciliation,
        "cost_growth": cost_growth,
        "growth_comparison": growth_comparison,
        "context": context,
        "shocks": shocks,
        "recovery": recovery,
        "comparison": comparison,
        "validation": log.to_frame(),
    }
    save_outputs(frames, OUTPUT_DIR)

    # ---- console summary --------------------------------------------------
    _show("HISTORICAL FINANCIAL PERFORMANCE", historical)
    _show("COST STRUCTURE", structure)
    _show("COST RECONCILIATION", reconciliation.drop(columns=["status"]), 6)
    _show("COST GROWTH", cost_growth)
    print("\n========== REVENUE VS COST GROWTH ==========")
    print(growth_comparison.loc[0, "interpretation"])
    _show(
        f"RECOVERY DECISION COMPARISON ({PRIMARY_BASELINE_YEAR} baseline, "
        f"{percent_label(RAW_MATERIAL_SHOCK_RATE)}% raw-material shock)",
        comparison[comparison["year"] == PRIMARY_BASELINE_YEAR].drop(
            columns=["trade_off_note", "result_type", "is_primary_baseline"]
        ),
    )

    print("\n========== VALIDATION SUMMARY ==========")
    summary = log.to_frame()["status"].value_counts().to_dict()
    print(summary)
    for record in log.warnings():
        print(f"WARNING - {record['check']}: {record['detail']}")

    print("\n============================================================")
    print(f"Output files saved to: {OUTPUT_DIR}")
    print("============================================================")

    if log.failures():
        details = "\n".join(f"- {r['check']}: {r['detail']}" for r in log.failures())
        raise RuntimeError(
            "Calculation checks failed. Outputs were saved for inspection, but "
            "should not be used:\n" + details
        )


if __name__ == "__main__":
    main()