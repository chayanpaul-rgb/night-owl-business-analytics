# Food Delivery Business Analytics

## Project Overview

This project analyses food delivery operations to evaluate business performance, customer behaviour, delivery efficiency, and unit economics.

The analysis focuses on comparing night-time and daytime operations, identifying city-level profitability gaps, evaluating refund patterns, and measuring the impact of a free-delivery experiment.

An interactive Streamlit dashboard presents key performance indicators, visualisations, and business insights to support data-driven decision-making.

## Business Objectives

- Compare night-time and daytime order performance.
- Analyse city-wise GMV and contribution margins.
- Evaluate delivery efficiency and on-time delivery rates.
- Measure refund rates and customer repeat behaviour.
- Assess the impact of free delivery using experiment data.
- Investigate data quality issues, duplicate records, and timestamp inconsistencies.
- Identify opportunities to improve operational efficiency and profitability.

## Key Analysis Areas

The project addresses 12 business questions covering:

1. Total delivered orders.
2. City-wise net GMV since launch.
3. Night-time order share.
4. Average order value: night vs. day.
5. On-time delivery performance.
6. Contribution margin per order: night vs. day.
7. City with the lowest contribution margin per night order.
8. Night-time customer repeat rate.
9. Refund rate: night vs. day.
10. Duplicate order removal during data cleaning.
11. Raw records containing UTC-stamped timestamps.
12. Free-delivery experiment performance.

## Technology Stack

- **Programming:** Python
- **Data Processing:** Pandas, NumPy
- **Database & Querying:** DuckDB, SQL
- **Statistical Analysis:** SciPy, Statsmodels
- **Visualisation:** Plotly
- **Dashboard:** Streamlit
- **Development Environment:** Jupyter Notebook, VS Code
- **Version Control:** Git and GitHub

## Data Processing & Methodology

The project follows a structured analytical workflow:

1. **Data Exploration:** Examined raw datasets, identified inconsistencies, and assessed data quality.
2. **Data Cleaning:** Standardised city names, removed duplicate records, reconciled cross-source duplicates, and prepared cleaned datasets.
3. **Business Analysis:** Used SQL queries to calculate operational, financial, and customer-related metrics.
4. **Experiment Analysis:** Compared night-time orders per assigned user between control and free-delivery groups.
5. **Visualisation:** Developed an interactive Streamlit dashboard to communicate findings.

## Project Structure

```text
food-delivery-business-analytics/
│
├── app.py
├── requirements.txt
├── README.md
│
├── .streamlit/
│   └── config.toml
│
├── data/
│   ├── raw/
│   └── processed/
│
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_data_cleaning.ipynb
│   └── 03_sql_business_analysis.ipynb
│
├── sql/
│
├── src/
│
└── reports/
    └── Final_Business_Analysis_Report.docx
```

*Note: Raw and processed datasets may be excluded from the public repository where data-sharing restrictions apply.*

## Dashboard Features

The Streamlit dashboard provides:

- Interactive date-range filtering.
- City-level filtering.
- Night vs. day performance comparisons.
- Revenue and profitability analysis.
- Delivery efficiency metrics.
- Refund and customer behaviour analysis.
- Free-delivery experiment results.
- Interactive charts and KPI cards.

## Key Deliverables

1. Public GitHub repository containing the analytical code and notebooks.
2. Interactive Streamlit dashboard.
3. Business analysis report with SQL queries and findings.
4. One-page CFO memorandum with key recommendations.

## Project Status

**Analysis and dashboard development completed.**

The project includes data exploration, data cleaning, SQL-based business analysis, experiment evaluation, and an interactive Streamlit dashboard.

## Future Improvements

- Introduce demand forecasting to predict night-time order volumes.
- Develop city-level profitability forecasting.
- Evaluate alternative delivery incentive strategies.
- Build automated reporting for operational KPIs.

---
**Developed using Python, SQL, DuckDB, and Streamlit.**