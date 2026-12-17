# Data Dictionary

**Project:** Nigerian Industrial Cost-Shock & Margin Recovery Decision Engine  
**Case Study:** Nestlé Nigeria Plc  
**Dataset:** `nestle_cleaned.csv`  
**Coverage:** 2021–2025  
**Number of observations:** 5 annual records  
**Number of variables:** 14  

## 1. Overview

This document defines the variables contained in the cleaned financial dataset used by the Nigerian Industrial Cost-Shock & Margin Recovery Decision Engine.

The dataset contains annual financial information for Nestlé Nigeria Plc covering the 2021–2025 financial years. It includes company identification, reporting periods, key financial performance indicators and six disclosed cost-of-sales categories.

All monetary variables are expressed in Nigerian naira billions (₦bn), unless otherwise stated.

Detailed cost-category information is available for 2023–2025. Missing values for these categories in 2021 and 2022 represent unavailable detailed disclosures and are not treated as zero expenditure.

## 2. Variable Definitions

| Variable | Description | Unit / Format |
|---|---|---|
| `company` | Identifies the company to which the financial observation relates. | Text |
| `year` | Financial reporting year associated with the observation. | Calendar year |
| `revenue_ngn_billion` | Total revenue reported by the company for the financial year. | ₦bn |
| `gross_profit_ngn_billion` | Gross profit reported by the company after deducting cost of sales from revenue. | ₦bn |
| `operating_profit_ngn_billion` | Reported operating profit for the financial year. | ₦bn |
| `profit_before_tax_ngn_billion` | Profit or loss before taxation for the financial year. | ₦bn |
| `profit_after_tax_ngn_billion` | Profit or loss after taxation for the financial year. | ₦bn |
| `depreciation_total_ngn_billion` | Total depreciation expense reported by the company across its operations. | ₦bn |
| `cos_raw_materials_ngn_billion` | Raw-material costs disclosed as part of cost of sales. | ₦bn |
| `cos_direct_overheads_ngn_billion` | Direct overhead costs disclosed as part of cost of sales. | ₦bn |
| `cos_direct_labour_ngn_billion` | Direct labour costs disclosed as part of cost of sales. | ₦bn |
| `cos_freight_ngn_billion` | Freight costs disclosed as part of cost of sales. | ₦bn |
| `cos_purchased_finished_goods_ngn_billion` | Costs associated with purchased finished goods disclosed as part of cost of sales. | ₦bn |
| `cos_depreciation_ngn_billion` | Depreciation expense specifically charged within cost of sales. | ₦bn |

## 3. Variable Groups

The dataset variables can be organised into four analytical groups.

### A. Identification Variables

- `company`
- `year`

These identify the reporting entity and financial period associated with each observation.

### B. Financial Performance Variables

- `revenue_ngn_billion`
- `gross_profit_ngn_billion`
- `operating_profit_ngn_billion`
- `profit_before_tax_ngn_billion`
- `profit_after_tax_ngn_billion`

These variables support the analysis of revenue performance, profitability and changes in financial results over time.

### C. Depreciation Variables

- `depreciation_total_ngn_billion`
- `cos_depreciation_ngn_billion`

These variables represent different depreciation measures.

Total depreciation covers depreciation reported across the company's operations, while cost-of-sales depreciation represents the portion specifically disclosed within cost of sales.

The two variables should not be treated as interchangeable.

### D. Cost-of-Sales Components

- `cos_raw_materials_ngn_billion`
- `cos_direct_overheads_ngn_billion`
- `cos_direct_labour_ngn_billion`
- `cos_freight_ngn_billion`
- `cos_purchased_finished_goods_ngn_billion`
- `cos_depreciation_ngn_billion`

These variables represent the six disclosed categories used in the project's detailed cost-structure analysis.

They support the examination of cost composition, annual cost movements and the contribution of individual categories to changes in total cost of sales.

## 4. Data Coverage and Missing Values

The dataset contains five annual observations covering 2021–2025.

However, detailed cost-category disclosures are available only for 2023, 2024 and 2025.

| Financial Years | Financial Performance Data | Detailed Cost Categories |
|---|---|---|
| 2021–2022 | Available | Not available |
| 2023–2025 | Available | Available |

Missing detailed cost-category values for 2021 and 2022 are intentionally retained as missing values.

They are not replaced with zeros, estimated values or historical extrapolations.

This distinction is important because unavailable disclosure does not mean that the company incurred no expenditure in those categories.

## 5. Analytical Use of the Dataset

The cleaned dataset serves as the primary financial input to the project's analytical engine.

It supports:

- Historical financial performance analysis.
- Revenue and cost-of-sales growth comparisons.
- Gross profit and profitability margin calculations.
- Detailed cost-structure analysis.
- Cost-category growth and contribution calculations.
- Raw-material cost exposure analysis.
- Hypothetical cost-shock and margin-recovery simulations.

The dataset is processed by `src/financial_metrics.py`, which generates the analytical outputs consumed by the Streamlit application.

## 6. Important Methodological Notes

1. All monetary variables use Nigerian naira billions (₦bn).
2. The dataset contains annual observations rather than monthly or quarterly records.
3. Detailed cost-category analysis is restricted to 2023–2025.
4. Total depreciation and depreciation within cost of sales represent different measures.
5. Direct overheads are not treated as a direct measure of energy costs.
6. The dataset contains reported financial information and does not independently identify the economic or operational causes of changes in expenditure.
7. Derived analytical metrics are calculated by the financial metrics engine rather than stored as additional variables in this cleaned dataset.

---

**End of Data Dictionary**