# Vietnam Retail FP&A Dashboard

![Dashboard Preview](assets/github_preview.png)

## 1. Project Overview

This is a finance-first FP&A portfolio project that simulates a monthly business review for a Vietnam-based retail company operating across three business lines: Consumer Electronics, Grocery, and Pharmacy / Healthcare.

The project is designed for Financial Analyst / FP&A Analyst roles. It focuses on business performance interpretation, budget vs actual reporting, margin pressure, EBITDA quality, working capital, free cash flow risk, and management recommendations. The technical layer is intentionally simple: Python is used to generate reproducible synthetic data, calculate metrics, and produce management-ready outputs.

## 2. Business Context

The simulated company is expanding across HCMC, Hanoi, and Central Vietnam. Revenue is growing, but management is concerned that growth is not converting into proportional profit or cash.

Core business problem:

- Revenue is above budget, but gross profit is below plan.
- Gross margin is diluted by business line mix and promotional pressure.
- OPEX increased in 2025 as the company expanded stores and operating infrastructure.
- Inventory buildup tied up cash and weakened free cash flow in selected months.
- Management needs to decide whether to accelerate expansion, maintain the current pace, or tighten cost and working capital controls.

## 3. Key Questions

- Is revenue growth translating into profitable growth?
- Which business line is driving revenue, and which one is diluting margin?
- Which region is underperforming against budget?
- Is OPEX growth creating operating leverage pressure?
- Is working capital expansion weakening cash conversion?
- What actions should management take before approving further expansion?

## 4. Dataset

The dataset is synthetic and generated in Python. It covers 24 monthly periods from January 2024 to December 2025, across three business lines and three regions.

The data generation logic is business-driven rather than purely random:

- Revenue grows over time with seasonality.
- Consumer Electronics has the largest revenue base but lower margin and higher working capital intensity.
- Pharmacy / Healthcare has smaller scale but stronger margin quality.
- Grocery is stable, recurring, and low-margin.
- Actuals differ from budget through controlled demand, margin, and OPEX assumptions.
- 2025 includes expansion-related OPEX pressure.
- Selected months include inventory buildup, creating free cash flow pressure.

## 5. Methodology

The analysis follows a practical FP&A workflow:

- Generate monthly budget and actual data with business assumptions.
- Clean and validate the dataset.
- Calculate revenue growth, budget variance, gross margin, OPEX ratio, EBITDA margin, working capital, free cash flow, and cash conversion cycle proxy.
- Summarize performance by month, business line, and region.
- Create management-ready charts and CSV outputs.
- Write a business review memo with risks, implications, and recommended actions.

## 6. Key Findings

Based on the generated scenario:

- Actual revenue reached approximately VND 8,260bn, around 2.9% above budget.
- 2025 revenue grew approximately 15.5% versus 2024.
- Gross margin was approximately 21.1%, below the budgeted level of 23.3%, creating a margin shortfall of about 220 bps.
- EBITDA margin was approximately 7.1% versus budget of 8.1%, showing that revenue growth did not fully convert into operating profit.
- Consumer Electronics generated the largest revenue pool but had the weakest margin quality, with gross margin around 19.2%.
- Pharmacy / Healthcare had the strongest gross margin at approximately 34.9%, but its smaller scale limited the portfolio benefit.
- Working capital peaked in December 2025, and the weakest monthly free cash flow also occurred in December 2025.
- Central Vietnam was the weakest region against budget, requiring a productivity and expansion review.

## 7. Management Recommendations

- Set category-level margin floors for Consumer Electronics promotions and require gross margin return on inventory discipline before large campaign buys.
- Shift selective expansion capital toward higher-margin, more cash-efficient segments such as Pharmacy / Healthcare.
- Tighten inventory governance by linking open-to-buy decisions to sell-through, aged stock, and regional demand signals.
- Separate expansion OPEX from recurring OPEX and approve new spending only when productivity or payback milestones are clear.
- Review Central Vietnam by store productivity, assortment fit, pricing execution, and logistics cost before committing additional capital.
- Add free cash flow, working capital, DIO proxy, and cash conversion cycle proxy to the monthly management pack alongside EBITDA.

## 8. Outputs

Charts are saved in `outputs/charts/`:

- `monthly_revenue_actual_vs_budget.png`
- `gross_margin_by_business_line.png`
- `ebitda_actual_vs_budget.png`
- `opex_ratio_trend.png`
- `working_capital_trend.png`
- `free_cash_flow_trend.png`
- `revenue_variance_by_region.png`
- `business_line_performance_matrix.png`

Tables are saved in `outputs/tables/`:

- `monthly_summary.csv`
- `business_line_summary.csv`
- `region_summary.csv`
- `variance_summary.csv`
- `working_capital_summary.csv`
- `executive_kpi_summary.csv`
- `management_action_plan.csv`

Management memo:

- `outputs/memo/management_review_memo.md`

## 9. Tools Used

- Python
- pandas
- matplotlib
- Jupyter Notebook
- CSV outputs designed for Excel / Power BI

## 10. Repository Structure

```text
vietnam-retail-fpa-dashboard/
|-- README.md
|-- data/
|   |-- raw/
|   |-- processed/
|   `-- dictionary/
|-- notebooks/
|   `-- 01_fpa_analysis.ipynb
|-- scripts/
|   |-- generate_sample_data.py
|   |-- clean_data.py
|   `-- fpa_analysis.py
|-- outputs/
|   |-- charts/
|   |-- tables/
|   `-- memo/
|-- dashboard/
|   `-- dashboard_mockup.md
|-- requirements.txt
|-- .gitignore
`-- LICENSE
```

## 11. How to Run

```bash
pip install -r requirements.txt
python scripts/generate_sample_data.py
python scripts/clean_data.py
python scripts/fpa_analysis.py
```

## 12. Portfolio Relevance

This project demonstrates how an FP&A analyst turns financial data into management insight. It shows budget vs actual analysis, margin diagnostics, operating leverage review, cash flow interpretation, and action-oriented recommendations. The project is suitable for GitHub, LinkedIn, and interview discussion because it emphasizes business judgment rather than technical complexity.
