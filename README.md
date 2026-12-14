# Workforce Cost and Service Demand Analytics

Final year project (B.Sc Computer Science, Cognitive Systems)
Hindusthan College of Arts and Science, Coimbatore

## Goal
Combine NYC Citywide Payroll data with NYC 311 service request data
to study overtime dependence, workload per employee and service demand
across city agencies.

## Data Sources
- NYC Citywide Payroll Data (NYC Open Data)
- NYC 311 Service Requests (NYC Open Data)

## Tech Stack
Python, pandas, NumPy, SQL, PostgreSQL, Airflow, dbt, Docker,
Great Expectations, scikit-learn, XGBoost, statsmodels, Excel,
Google Colab, Power BI, Git and GitHub

## Project Plan
- [ ] Week 1: Data collection and exploration
- [ ] Week 2: PostgreSQL schema, loading, cleaning
- [ ] Week 3: SQL analysis and custom measures
- [ ] Week 4-5: Machine learning (prediction, forecasting, clustering)
- [ ] Week 6: Power BI dashboard, automation, documentation

## Privacy
Employee names are removed during loading. Raw data is not stored in this repository.

## Author
Bathriprasanth K | Guide: Jaya Kumar

## Early Findings (FY2024, 10 agencies)

![Overtime as % of regular pay](docs/overtime_chart.png)

![311 requests per employee](docs/workload_chart.png)

- Overtime dependence is highest in Police (24.8%), Homeless Services (22.5%), Transportation (19.5%) and Sanitation (19.4%).
- Housing Preservation has the highest request load per employee (234 in 2024) but only 1.8% overtime.
- Spearman correlation between workload and overtime is -0.47 across 10 agencies. The sample is small, so this is indicative, not conclusive.
- The top 5% of overtime earners receive 23.3% of all overtime pay.
