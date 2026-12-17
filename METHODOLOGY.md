# Methodology

**Project:** Nigerian Industrial Cost-Shock & Margin Recovery Decision Engine  
**Case Study:** Nestlé Nigeria Plc  
**Analysis Period:** 2021–2025  
**Detailed Cost Analysis:** 2023–2025  
**Reporting Currency:** Nigerian Naira (₦)  
**Reporting Unit:** Nigerian Naira Billions (₦bn)

## 1. Introduction

This document describes the analytical framework, financial calculations, data processing procedures and scenario assumptions applied in the Nigerian Industrial Cost-Shock & Margin Recovery Decision Engine.

The project uses publicly reported financial information from Nestlé Nigeria Plc to examine historical financial performance, analyse cost-structure movements and evaluate hypothetical raw-material cost shocks and margin-recovery scenarios.

The methodology combines descriptive financial analysis, diagnostic cost analysis, financial reconciliation and scenario-based decision support.

## 2. Data Preparation and Processing

The analytical process begins with the master financial dataset, which contains the company's annual financial information.

The data preparation process is implemented in:

`src/prepare_dataset.py`

The preparation process includes:

1. Loading the master financial dataset.
2. Standardising variable names and financial reporting periods.
3. Converting financial values into consistent analytical units.
4. Checking required fields and data types.
5. Preserving unavailable detailed cost disclosures as missing values.
6. Producing the cleaned dataset used by the financial metrics engine.

The resulting dataset is saved as:

`data/processed/nestle_cleaned.csv`

The cleaned dataset contains five annual observations covering 2021–2025 and 14 variables.

## 3. Historical Financial Performance Analysis

Historical financial performance is examined across the 2021–2025 period.

The analysis uses reported financial information, including revenue, gross profit, operating profit, profit before tax and profit after tax.

Cost of sales is derived from reported revenue and gross profit.

### 3.1 Cost of Sales

Cost of sales is calculated as:

\[
\text{Cost of Sales}=\text{Revenue}-\text{Gross Profit}
\]

This derived value is used consistently in the historical financial analysis and detailed cost reconciliation.

### 3.2 Gross Profit Margin

Gross profit margin measures gross profit relative to revenue.

\[
\text{Gross Profit Margin}=
\frac{\text{Gross Profit}}{\text{Revenue}}\times100
\]

### 3.3 Cost of Sales Ratio

The cost of sales ratio measures the proportion of revenue absorbed by cost of sales.

\[
\text{Cost of Sales Ratio}=
\frac{\text{Cost of Sales}}{\text{Revenue}}\times100
\]

### 3.4 Operating Profit Margin

\[
\text{Operating Profit Margin}=
\frac{\text{Operating Profit}}{\text{Revenue}}\times100
\]

### 3.5 Net Profit Margin

\[
\text{Net Profit Margin}=
\frac{\text{Profit After Tax}}{\text{Revenue}}\times100
\]

### 3.6 Revenue Growth

Annual revenue growth measures the percentage change in revenue relative to the preceding financial year.

\[
\text{Revenue Growth}=
\frac{\text{Current Year Revenue}-\text{Previous Year Revenue}}
{\text{Previous Year Revenue}}\times100
\]

### 3.7 Cost of Sales Growth

\[
\text{Cost of Sales Growth}=
\frac{\text{Current Year Cost of Sales}-\text{Previous Year Cost of Sales}}
{\text{Previous Year Cost of Sales}}\times100
\]

The comparison between revenue growth and cost-of-sales growth helps assess whether the company's cost base is expanding faster or slower than revenue.

These calculations describe observed financial movements. They do not independently establish the causes of those movements.

## 4. Detailed Cost Structure Analysis

Detailed cost-structure analysis covers 2023, 2024 and 2025.

Six disclosed cost-of-sales categories are examined:

1. Raw materials
2. Direct overheads
3. Direct labour
4. Freight
5. Purchased finished goods
6. Depreciation charged within cost of sales

The analysis examines the monetary value, relative share and annual movement of each category.

Detailed cost structure analysis is conducted for 2023, 2024 and 2025, the years for which the six cost-of-sales categories are available and reconciled. The six categories are raw materials, direct overheads, direct labour, freight, purchased finished goods and depreciation charged within cost of sales. Detailed cost-category analysis is not performed for 2021 and 2022 because the required breakdowns are unavailable.

### 4.1 Total Disclosed Cost Components

The total of the six disclosed cost categories is calculated as:

\[
\text{Total Disclosed Costs}=
\sum_{i=1}^{6}\text{Cost Category}_i
\]

### 4.2 Cost Category Share

Each category's share of cost of sales is calculated as:

\[
\text{Cost Category Share}=
\frac{\text{Individual Cost Category}}
{\text{Total Disclosed Costs}}\times100
\]

This measures the relative importance of each category within the disclosed cost structure.

### 4.3 Cost Reconciliation

The six disclosed cost categories are reconciled against derived cost of sales.

\[
\text{Reconciliation Difference}=
\text{Total Disclosed Costs}-\text{Derived Cost of Sales}
\]

The reconciliation tolerance is ₦0.00001 billion (₦10,000). A cost reconciliation is considered successful when the absolute difference between the sum of the six disclosed cost categories and reported cost of sales does not exceed this tolerance.

The detailed cost categories reconcile to derived cost of sales for 2023, 2024 and 2025 within this tolerance.

This check supports the internal consistency of the disclosed cost breakdown.

## 5. Cost Growth and Contribution Analysis

Cost growth analysis examines changes in the six disclosed cost categories across:

- 2023–2024
- 2024–2025

### 5.1 Absolute Cost Change

\[
\text{Absolute Change}=
\text{Current Year Cost}-\text{Previous Year Cost}
\]

A positive value represents an increase, while a negative value represents a decrease.

### 5.2 Percentage Cost Change

\[
\text{Percentage Change}=
\frac{\text{Absolute Cost Change}}
{\text{Previous Year Cost}}\times100
\]

### 5.3 Contribution to Net Cost Increase

The contribution of each category to the net change in cost of sales is calculated as:

\[
\text{Contribution to Net Increase}=
\frac{\text{Individual Category Change}}
{\text{Net Change in Total Cost of Sales}}\times100
\]

This identifies how much each disclosed category contributed to the overall net increase or decrease.

Categories with negative changes can have negative contributions, indicating that they offset part of the increases recorded in other categories.

The contribution measure is based on the net movement across the six disclosed categories. It is not a measure of the category's share of total cost of sales.

## 6. Raw-Material Cost Exposure

Raw materials are examined as a distinct component of the company's cost structure.

The analysis considers:

- Raw-material expenditure.
- Raw materials as a percentage of total cost of sales.
- Absolute and percentage changes in raw-material costs.
- Contribution of raw-material movements to the net change in disclosed cost of sales.

This provides an indication of the relative importance of raw materials within the reported cost structure.

The analysis does not independently identify the economic or operational factors responsible for changes in raw-material expenditure.

## 7. Cost-Shock Scenario Analysis

The scenario framework examines the hypothetical financial implications of increases in disclosed cost categories.

The scenario analysis uses the reported financial position for 2025 as its baseline in the interactive simulator.

The engine evaluates cost shocks at 5%, 10%, 15% and 20% across individual cost categories and selected combined cost scenarios.

### 7.1 Additional Cost from a Shock

For an assumed percentage increase in raw-material costs:

\[
\text{Additional Cost}=
\text{Baseline Raw-Material Cost}\times\text{Shock Rate}
\]

For example, a 10% shock represents an assumed 10% increase in the baseline raw-material cost.

### 7.2 Revised Cost of Sales

\[
\text{Revised Cost of Sales}=
\text{Baseline Cost of Sales}+\text{Additional Cost}
\]

### 7.3 Revised Gross Profit Before Recovery

\[
\text{Revised Gross Profit}=
\text{Baseline Gross Profit}-\text{Additional Cost}
\]

### 7.4 Revised Gross Profit Margin

\[
\text{Revised Gross Profit Margin}=
\frac{\text{Revised Gross Profit}}
{\text{Baseline Revenue}}\times100
\]

The basic cost-shock scenario holds revenue and all non-shocked costs constant.

It isolates the direct arithmetic effect of the assumed additional cost on gross profit and gross margin.

## 8. Cost-Recovery and Revenue-Recovery Scenarios

The simulator evaluates alternative assumptions for recovering the additional cost arising from a raw-material shock.

The recovery percentage represents the proportion of the additional cost assumed to be recovered through an intervention.

### 8.1 Amount Recovered

\[
\text{Amount Recovered}=
\text{Additional Cost}\times\text{Recovery Rate}
\]

### 8.2 Unrecovered Cost

\[
\text{Unrecovered Cost}=
\text{Additional Cost}-\text{Amount Recovered}
\]

### 8.3 Revised Gross Profit After Recovery

\[
\text{Revised Gross Profit}=
\text{Baseline Gross Profit}-\text{Unrecovered Cost}
\]

### 8.4 Additional Revenue Required

The revenue-recovery channel uses an assumed gross contribution rate to estimate the revenue required to offset unrecovered costs.

\[
\text{Additional Revenue Required}=
\frac{\text{Unrecovered Cost}}
{\text{Assumed Contribution Rate}}
\]

The contribution rate represents the assumed proportion of additional revenue that contributes to gross profit.

### 8.5 Additional Revenue Generated Through Recovery

The revenue associated with the recovered portion of the cost shock is calculated as:

\[
\text{Revenue Generated Through Recovery}=
\frac{\text{Amount Recovered}}
{\text{Assumed Contribution Rate}}
\]

### 8.6 Gross Profit Margin Under the Revenue-Recovery Scenario

\[
\text{Revised Revenue}=
\text{Baseline Revenue}+\text{Additional Revenue Generated}
\]

\[
\text{Revised Gross Profit Margin}=
\frac{\text{Revised Gross Profit}}
{\text{Revised Revenue}}\times100
\]

The simulator also examines the gross margin under the cost-savings channel, where the remaining cost exposure is reduced without increasing baseline revenue.

The two channels represent different illustrative approaches to recovering the financial impact of a cost shock.

The revenue recovery model assumes a gross contribution rate of 100%. Under this simplifying assumption, every ₦1 of additional revenue is treated as generating ₦1 of gross profit. The model therefore excludes incremental production costs and other variable costs associated with generating additional sales. This is a hypothetical modelling assumption, not an assertion about the company's actual contribution margin.

## 9. Validation and Reconciliation

The analytical pipeline incorporates validation checks to assess data quality, financial consistency and calculation reliability.

These checks include:

- Presence of required dataset variables.
- Numeric validity of financial fields.
- Uniqueness of company-year observations.
- Completeness of required historical financial information.
- Availability of detailed cost disclosures for the specified years.
- Reconciliation of disclosed cost categories to derived cost of sales.
- Consistency of financial calculations.
- Validation of cost shares and contribution calculations.
- Consistency of scenario and recovery calculations.
- Comparison of engine calculations with application outputs.

Validation results distinguish between passed checks, informational limitations and failed checks.

A successful validation result establishes that the specified structural and computational checks have passed. It does not independently prove the accuracy of every figure extracted from the original financial statements.

## 10. Methodological Assumptions and Limitations

The methodology operates under the following assumptions and limitations:

1. Historical financial analysis relies on publicly reported annual financial information.
2. Cost of sales is derived as revenue less gross profit.
3. Detailed cost-structure analysis is restricted to 2023–2025.
4. Missing detailed cost disclosures for 2021 and 2022 are not replaced with estimates or zero values.
5. The six disclosed cost categories are treated as the detailed cost structure for the specified years.
6. Total depreciation is distinguished from depreciation charged within cost of sales.
7. Direct overheads are not treated as a direct measure of energy expenditure.
8. The analysis does not separately quantify foreign exchange effects, input-price inflation, energy costs, import duties, supply-chain conditions, production volumes or capacity utilisation.
9. The scenario simulator assumes that non-shocked costs and baseline operating conditions remain constant unless explicitly adjusted.
10. Revenue-recovery scenarios use an assumed gross contribution rate and do not model demand elasticity, customer responses or incremental production costs.
11. Scenario outputs are hypothetical illustrations rather than forecasts or optimal pricing recommendations.
12. The analysis does not identify causal relationships between individual economic factors and changes in reported financial performance.

## 11. Analytical Interpretation

The methodology supports three main forms of analysis.

**Descriptive Analysis:** Explains the company's historical financial performance, profitability and cost composition.

**Diagnostic Analysis:** Identifies significant financial movements, cost pressure points and changes in the contribution of disclosed cost categories.

**Scenario-Based Decision Support:** Examines the potential financial implications of hypothetical cost shocks and alternative recovery assumptions.

Together, these approaches provide a structured framework for examining financial performance and exploring potential management responses.

The engine is intended to support preliminary financial analysis and decision-making. It does not replace detailed internal management accounts, operational analysis or company-specific forecasting systems.

---

**End of Methodology Document**
