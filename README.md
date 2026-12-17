# Nigerian Industrial Cost-Shock & Margin Recovery Decision Engine

**Financial Intelligence and Decision-Support Tool | Nestlé Nigeria Plc Case Study**

## 1. Project Overview

The Nigerian Industrial Cost-Shock & Margin Recovery Decision Engine is a financial analysis and decision-support tool developed to examine historical financial performance, diagnose cost-structure movements and evaluate hypothetical cost-shock and margin-recovery scenarios.

Using publicly reported financial information from Nestlé Nigeria Plc, the project transforms historical financial statement data into structured analytical outputs through Python-based data processing, financial calculations and interactive visualisation.

The engine focuses on identifying cost pressure points, examining the relationship between revenue growth and cost growth, assessing the contribution of individual cost categories to changes in cost of sales, and modelling the potential financial implications of different cost-shock and recovery assumptions.

The project demonstrates how financial data can be transformed into an analytical tool that supports preliminary financial assessment and management decision-making.

## 2. Case Study: Nestlé Nigeria Plc

Nestlé Nigeria Plc serves as the case study for examining the financial performance and cost structure of a major manufacturing business operating in Nigeria.

The analysis covers the 2021–2025 financial period, using reported annual financial information.

Detailed cost-structure analysis is available for 2023–2025, based on the six disclosed cost-of-sales categories used in the company's financial reporting.

All financial figures are presented in Nigerian naira billions (₦bn), unless otherwise stated.

## 3. Project Objectives

The project was developed to:

- Analyse historical financial performance and profitability trends.
- Examine the relationship between revenue growth and cost-of-sales growth.
- Identify the cost categories contributing most to changes in cost of sales.
- Assess the composition of cost of sales and the relative importance of individual cost categories.
- Examine raw-material cost exposure within the company's reported cost structure.
- Simulate hypothetical cost shocks and evaluate alternative cost-recovery assumptions.
- Provide an interactive interface for exploring financial data, analytical outputs and scenario results.
- Apply data validation and financial reconciliation checks to improve analytical reliability.

## 4. Key Features

### Financial Performance Analysis

Examines historical financial performance between 2021 and 2025, including:

- Revenue
- Cost of sales
- Gross profit
- Operating profit
- Profit before tax
- Profit after tax
- Gross profit margin
- Annual revenue and cost growth

### Cost Structure Analysis

Examines six disclosed cost-of-sales categories for 2023, 2024 and 2025:

1. Raw materials
2. Direct overheads
3. Direct labour
4. Freight
5. Purchased finished goods
6. Depreciation charged within cost of sales

The analysis examines the composition of cost of sales, changes in individual categories and their contributions to the overall increase or decrease in cost of sales.

### Cost Growth Analysis

Compares changes in the six disclosed cost categories across two periods:

- 2023–2024
- 2024–2025

The analysis identifies the absolute and percentage change in each category and its contribution to the net movement in total cost of sales.

### Raw-Material Cost Exposure

Examines the contribution of raw materials to total cost of sales and evaluates their role in changes in the company's cost structure.

### Scenario Simulator

Provides an interactive environment for testing hypothetical raw-material cost shocks and alternative recovery assumptions using 2025 as the financial baseline.

The simulator examines:

- Additional raw-material cost arising from an assumed cost shock.
- The amount of additional cost recovered under a selected recovery assumption.
- Remaining unrecovered cost.
- Revised gross profit.
- Additional revenue required to recover unrecovered costs under the model's contribution assumption.
- The resulting gross profit margin under alternative recovery scenarios.

The scenario outputs are hypothetical and are not forecasts of Nestlé Nigeria's future financial performance.

### Data Validation and Reconciliation

The analytical pipeline includes validation checks covering data structure, financial relationships, cost-category completeness, cost reconciliation and consistency between engine calculations and application outputs.

## 5. Analytical Framework

The project combines three analytical approaches:

**Descriptive Financial Analysis**

Examines what happened to the company's financial performance over the analysis period through reported financial figures, growth rates, margins and cost composition.

**Diagnostic Financial Analysis**

Identifies significant movements and potential pressure points within the financial results. This includes examining cost growth relative to revenue growth and identifying the cost categories contributing most to changes in cost of sales.

**Scenario-Based Decision Support**

Uses hypothetical assumptions to examine how changes in raw-material costs and alternative recovery levels could affect gross profit, unrecovered costs and revenue requirements.

Together, these approaches provide a structured view of historical financial performance, cost movements and potential financial responses.

## 6. Data and Methodology

The project uses publicly reported financial information from Nestlé Nigeria Plc's annual financial statements.

The data preparation process includes:

- Consolidation of source financial information into a master dataset.
- Standardisation of financial variables and reporting periods.
- Conversion of financial values into consistent analytical units.
- Validation of required financial fields.
- Preparation of a cleaned dataset for downstream analysis.
- Generation of financial metrics, cost-structure outputs and scenario results.

Detailed cost categories are analysed only for 2023–2025, where the required disclosures are available and can be reconciled to reported cost of sales.

The six disclosed cost categories reconcile to reported cost of sales for each of the three detailed-analysis years, with zero unexplained variance.

Missing historical cost-category information for 2021 and 2022 is retained as missing data rather than replaced with zero values or estimated figures.

## 7. Project Structure

```text
IndustrialCostShockEngine/
│
├── app.py
│
├── src/
│   ├── financial_metrics.py
│   └── prepare_dataset.py
│
├── data/
│   ├── raw/
│   │   ├── nestle_master.csv
│   │   └── nestle_annual_summary.csv
│   │
│   └── processed/
│       ├── nestle_cleaned.csv
│       └── analysis_outputs/
│
├── requirements.txt
└── README.md
```

### Main Components

- `app.py`: Streamlit application providing the interactive dashboard.
- `src/prepare_dataset.py`: Prepares, standardises and validates the master dataset.
- `src/financial_metrics.py`: Calculates financial metrics, cost-structure analysis, growth comparisons, scenario outputs and validation results.
- `data/raw/`: Contains the source and master datasets.
- `data/processed/`: Contains the cleaned dataset and generated analytical outputs.
- `requirements.txt`: Contains the Python dependencies required to run the project.

## 8. Technologies Used

- **Python:** Core programming language.
- **Pandas:** Data manipulation, cleaning and analysis.
- **NumPy:** Numerical calculations.
- **Streamlit:** Interactive application and dashboard development.
- **Altair:** Data visualisation.
- **Git/GitHub:** Version control and project documentation.

## 9. Methodological Limitations

The project has several limitations that define the scope of its findings and interpretations.

- **Company scope:** The analysis focuses exclusively on Nestlé Nigeria Plc and does not compare its performance with other manufacturing companies.

- **Detailed cost coverage:** The six cost-of-sales categories are available for 2023–2025 only. Detailed category-level analysis is therefore not extended to 2021 and 2022.

- **Underlying cost drivers:** The analysis does not independently identify or quantify the underlying macroeconomic, market and operational factors influencing changes in cost of sales. Factors such as foreign exchange movements, input-price inflation, energy costs, import duties, supply-chain conditions, production volumes and capacity utilisation are not separately modelled. Consequently, observed cost movements cannot be attributed to specific drivers within the current analytical framework.

- **Energy costs:** The dataset does not contain a separately identified energy-cost category. Direct overheads are not treated as a direct measure of energy expenditure.

- **Foreign exchange exposure:** The project does not independently estimate the financial impact of foreign exchange movements on production costs, imports or profitability.

- **Profit before tax analysis:** Differences between operating profit and profit before tax are identified, but the available analytical outputs do not fully classify or independently quantify all the underlying items.

- **Scenario assumptions:** The scenario simulator uses simplified assumptions. It does not model demand elasticity, customer responses, optimal pricing decisions or incremental production costs associated with additional sales.

- **Predictive capability:** Historical analysis and hypothetical scenario modelling do not constitute forecasts of future financial performance.

- **Data scope:** The analysis relies on publicly reported financial information and does not incorporate confidential internal management accounts, supplier-level data, product-level costs or detailed operational records.

These limitations mean that the engine is best understood as a descriptive and diagnostic financial analysis tool with scenario-based decision-support capabilities, rather than a comprehensive causal cost-driver model or a fully operational corporate forecasting system.

## 10. Installation and Execution

### Prerequisites

- Python installed on your computer.
- A terminal or command prompt.
- The project repository or project folder.

### Step 1: Install Dependencies

From the project root directory, run:

```bash
pip install -r requirements.txt
```

### Step 2: Prepare the Dataset

Run:

```bash
python src/prepare_dataset.py
```

This prepares and validates the cleaned dataset.

### Step 3: Generate Financial Metrics and Analytical Outputs

Run:

```bash
python src/financial_metrics.py
```

This generates the financial analysis, cost-structure outputs, scenario calculations and validation results.

### Step 4: Launch the Application

Run:

```bash
streamlit run app.py
```

The interactive dashboard will open in your web browser.

## 11. Application Pages

The Streamlit application contains six main sections:

1. **Executive Overview:** Summary of key financial performance indicators and historical trends.
2. **Financial Performance:** Examination of revenue, profitability and annual growth comparisons.
3. **Cost Structure:** Analysis of disclosed cost categories, their composition and movements.
4. **Scenario Simulator:** Interactive testing of hypothetical raw-material cost shocks and recovery assumptions.
5. **Key Findings:** Consolidated analytical observations and important financial pressure points.
6. **Dataset:** Exploration and download of the underlying cleaned dataset and generated analytical output files.

## 12. Project Status

The current version of the project includes:

- A structured financial dataset covering 2021–2025.
- An automated data preparation and validation pipeline.
- A financial metrics and analytical engine.
- Reconciled cost-structure analysis for 2023–2025.
- Cost growth and contribution analysis.
- A raw-material cost-shock and margin-recovery simulator.
- An interactive Streamlit dashboard.
- Data validation and financial reconciliation checks.
- Project documentation.

The current version establishes a foundation for further analytical development, including the potential investigation of underlying economic and operational cost drivers as additional data becomes available.

---

**Developed by Oluwatoyosi Ajayi-Kadir**

*Nigerian Industrial Cost-Shock & Margin Recovery Decision Engine | Nestlé Nigeria Plc Case Study*