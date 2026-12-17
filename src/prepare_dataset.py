
from pathlib import Path
import pandas as pd
import numpy as np


# ============================================================
# 1. PROJECT PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

MASTER_PATH = PROJECT_ROOT / "data" / "raw" / "nestle_master.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "nestle_cleaned.csv"

# Master financial figures are generally reported in ₦'000.
# Divide by 1,000,000 to convert ₦'000 into ₦ billions.
THOUSAND_TO_BILLION = 1_000_000


# ============================================================
# 2. COLUMN MAPPING
# ============================================================

# Each cleaned column is mapped to its corresponding
# source column in nestle_master.csv.

COLUMN_MAPPING = {
    "revenue_ngn_billion":
        "revenue_ngn_thousand",

    "gross_profit_ngn_billion":
        "gross_profit_ngn_thousand",

    "operating_profit_ngn_billion":
        "operating_profit_ngn_thousand",

    "profit_before_tax_ngn_billion":
        "profit_before_tax_ngn_thousand",

    "profit_after_tax_ngn_billion":
        "profit_after_tax_ngn_thousand",

    "depreciation_total_ngn_billion":
        "depreciation_total_ngn_thousand",

    "cos_raw_materials_ngn_billion":
        "cos_raw_materials_ngn_thousand",

    "cos_direct_overheads_ngn_billion":
        "cos_direct_overheads_ngn_thousand",

    "cos_direct_labour_ngn_billion":
        "cos_direct_labour_ngn_thousand",

    "cos_freight_ngn_billion":
        "cos_freight_ngn_thousand",

    "cos_purchased_finished_goods_ngn_billion":
        "cos_purchased_finished_goods_ngn_thousand",

    "cos_depreciation_ngn_billion":
        "cos_depreciation_ngn_thousand",
}

CLEANED_COLUMNS = [
    "company",
    "year",
    *COLUMN_MAPPING.keys(),
]

DETAILED_COST_COLUMNS = [
    "cos_raw_materials_ngn_billion",
    "cos_direct_overheads_ngn_billion",
    "cos_direct_labour_ngn_billion",
    "cos_freight_ngn_billion",
    "cos_purchased_finished_goods_ngn_billion",
    "cos_depreciation_ngn_billion",
]

DETAILED_COST_YEARS = [2023, 2024, 2025]


# ============================================================
# 3. LOAD MASTER DATASET
# ============================================================

def load_master_dataset():
    if not MASTER_PATH.exists():
        raise FileNotFoundError(
            f"Master dataset not found: {MASTER_PATH}"
        )

    df = pd.read_csv(MASTER_PATH)

    required_source_columns = [
        "company",
        "year",
        "cost_of_sales_ngn_thousand",
        *COLUMN_MAPPING.values(),
    ]

    missing = [
        column for column in required_source_columns
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            "The master dataset is missing required columns:\n"
            + "\n".join(missing)
        )

    print("MASTER DATASET LOADED")
    print(f"Records found: {len(df)}")

    return df


# ============================================================
# 4. VALIDATE SOURCE DATA
# ============================================================

def validate_source_data(df):

    # Check year values.
    years = pd.to_numeric(df["year"], errors="coerce")

    if years.isna().any() or (years % 1 != 0).any():
        raise ValueError(
            "The year column contains invalid values."
        )

    df["year"] = years.astype(int)

    # Check for duplicate years.
    if df["year"].duplicated().any():
        raise ValueError(
            "Duplicate years detected in the master dataset."
        )

    # Check that all source numeric columns contain valid numbers.
    numeric_columns = [
        "cost_of_sales_ngn_thousand",
        *COLUMN_MAPPING.values(),
    ]

    for column in numeric_columns:
        original = df[column]
        converted = pd.to_numeric(original, errors="coerce")

        invalid = original.notna() & converted.isna()

        if invalid.any():
            raise ValueError(
                f"Invalid numeric values found in {column}."
            )

        df[column] = converted

    # Check that the expected five years are present.
    expected_years = {2021, 2022, 2023, 2024, 2025}
    actual_years = set(df["year"])

    if actual_years != expected_years:
        raise ValueError(
            f"Expected years {sorted(expected_years)}, "
            f"but found {sorted(actual_years)}."
        )

    print("SOURCE DATA VALIDATION PASSED")

    return df


# ============================================================
# 5. BUILD CLEANED DATASET
# ============================================================

def build_cleaned_dataset(master):

    cleaned = pd.DataFrame()

    cleaned["company"] = master["company"].astype(str).str.strip()
    cleaned["year"] = master["year"]

    for cleaned_column, source_column in COLUMN_MAPPING.items():

        cleaned[cleaned_column] = (
            master[source_column] / THOUSAND_TO_BILLION
        )

    cleaned = cleaned[CLEANED_COLUMNS]

    cleaned = cleaned.sort_values("year").reset_index(drop=True)

    print("CLEANED DATASET CREATED")

    return cleaned


# ============================================================
# 6. VALIDATE DETAILED COST BREAKDOWN
# ============================================================

def validate_cost_breakdown(master, cleaned):

    print("\nDETAILED COST RECONCILIATION")

    for year in DETAILED_COST_YEARS:

        row = cleaned.loc[cleaned["year"] == year].iloc[0]
        source_row = master.loc[master["year"] == year].iloc[0]

        # All six categories must be available for 2023–2025.
        if row[DETAILED_COST_COLUMNS].isna().any():
            raise ValueError(
                f"One or more detailed cost components are missing "
                f"for {year}."
            )

        component_total = row[DETAILED_COST_COLUMNS].sum()

        reported_cost_of_sales = (
            abs(source_row["cost_of_sales_ngn_thousand"])
            / THOUSAND_TO_BILLION
        )

        variance = component_total - reported_cost_of_sales

        print(
            f"{year}: "
            f"Components = ₦{component_total:.6f}bn | "
            f"Reported COS = ₦{reported_cost_of_sales:.6f}bn | "
            f"Variance = ₦{variance:.9f}bn"
        )

        if not np.isclose(
            component_total,
            reported_cost_of_sales,
            atol=1e-9,
            rtol=0,
        ):
            raise ValueError(
                f"Cost-of-sales reconciliation failed for {year}."
            )

    print("\nALL THREE YEARS RECONCILE SUCCESSFULLY.")


# ============================================================
# 7. CHECK HISTORICAL MISSING VALUES
# ============================================================

def validate_historical_missing_values(cleaned):

    historical = cleaned[cleaned["year"].isin([2021, 2022])]

    for column in DETAILED_COST_COLUMNS:

        if historical[column].notna().any():
            raise ValueError(
                f"Unexpected detailed cost values found in "
                f"2021 or 2022 for {column}. "
                "Check the source disclosures before proceeding."
            )

    print(
        "2021 AND 2022 DETAILED COST VALUES REMAIN MISSING. "
        "No estimates or zero substitutions were made."
    )


# ============================================================
# 8. SAVE CLEANED DATASET
# ============================================================

def save_cleaned_dataset(cleaned):

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Write to a temporary file first so a failed write does not
    # partially overwrite the existing cleaned dataset.
    temporary_path = OUTPUT_PATH.with_name(
        OUTPUT_PATH.stem + "_temporary.csv"
    )

    cleaned.to_csv(temporary_path, index=False, float_format="%.9f")

    # Confirm that the saved file can be read.
    check = pd.read_csv(temporary_path)

    if list(check.columns) != CLEANED_COLUMNS:
        temporary_path.unlink(missing_ok=True)
        raise ValueError(
            "Saved dataset column validation failed."
        )

    if len(check) != 5:
        temporary_path.unlink(missing_ok=True)
        raise ValueError(
            "Saved dataset should contain exactly five annual records."
        )

    temporary_path.replace(OUTPUT_PATH)

    print("\nCLEANED DATASET SAVED SUCCESSFULLY")
    print(OUTPUT_PATH)


# ============================================================
# 9. MAIN EXECUTION
# ============================================================

def main():

    print("=" * 60)
    print("NESTLE NIGERIA DATA PREPARATION")
    print("=" * 60)

    master = load_master_dataset()

    master = validate_source_data(master)

    cleaned = build_cleaned_dataset(master)

    validate_cost_breakdown(master, cleaned)

    validate_historical_missing_values(cleaned)

    save_cleaned_dataset(cleaned)

    print("\nFINAL DATASET")
    print(cleaned.to_string(index=False))

    print("\nDATA PREPARATION COMPLETED.")


if __name__ == "__main__":
    main()
