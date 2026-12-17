# Data Sources and Extraction Notes

## 1. Primary Sources

The analysis uses Nestle Nigeria Plc's published audited financial statements.

| Source | Coverage | Purpose |
|---|---|---|
| Nestle Nigeria audited financial statements, 2023 | 2022-2023 financial information and comparative figures | Historical financial performance and relevant financial disclosures |
| Nestle Nigeria audited financial statements, 2025 | 2024-2025 financial information and comparative figures | Historical financial performance, detailed cost-of-sales breakdown and relevant financial disclosures |

## 2. Data Collected

The master dataset contains financial information collected from the published statements, including:

- Revenue
- Cost of sales
- Gross profit
- Operating profit
- Net finance costs
- Profit before tax
- Profit after tax
- Depreciation
- Detailed cost-of-sales categories
- Selected balance sheet and cash flow information
- Foreign exchange exposure and sensitivity disclosures

Not every collected variable is used in the current analytical engine. The current project focuses on historical financial performance, disclosed cost structure, cost growth and hypothetical cost-recovery scenarios.

## 3. Detailed Cost-of-Sales Data

Six cost-of-sales categories are used in the detailed cost structure analysis:

- Raw materials
- Direct overheads
- Direct labour
- Freight
- Purchased finished goods
- Depreciation charged within cost of sales

Detailed cost analysis covers 2023, 2024 and 2025. The six categories reconcile to reported cost of sales for all three years.

Detailed category values for 2021 and 2022 are unavailable in the current dataset. These values are retained as missing rather than estimated or replaced with zeros.

## 4. Data Processing

Financial figures originally reported in thousands of Nigerian Naira were converted into billions of Nigerian Naira where appropriate.

The conversion applied was:

NGN billion = NGN thousand / 1,000,000

Figures already reported in billions were not converted again.

The extracted information was organised into raw and processed datasets for analysis.

## 5. Validation

Financial relationships and data consistency were checked, including:

- Gross profit = Revenue + Cost of sales, where cost of sales is represented as a negative amount in the source dataset.
- Profit before tax = Operating profit + Net finance costs, where applicable.
- Profit after tax = Profit before tax + Income tax expense or credit.
- Detailed cost categories reconcile to reported cost of sales for 2023-2025.

These checks establish arithmetic consistency within the dataset. They do not independently verify every extracted figure against its original published disclosure.

## 6. Limitations

- The analysis covers Nestle Nigeria Plc and does not represent the wider Nigerian manufacturing sector.
- Detailed cost-category analysis is limited to 2023-2025.
- The engine does not independently identify or quantify the underlying macroeconomic and operational factors influencing cost movements.
- Foreign exchange exposure and sensitivity information collected in the master dataset is not separately modelled in the current cost-shock engine.
- The dataset does not provide sufficient product-level information for product-level pricing or demand modelling.
- Historical financial relationships should not be interpreted as proof of causation.

## 7. Source Verification

Exact financial statement note numbers, printed page references and extraction details should be retained alongside source figures during the final source audit.

The published financial statements remain the primary reference for verifying extracted values.

