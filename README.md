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
- [x] Week 1: Data collection and exploration
- [x] Week 2: PostgreSQL schema, loading, cleaning
- [x] Week 3: SQL analysis and custom measures
- [x] Week 4-5: Machine learning (prediction, forecasting, clustering)
- [x] Week 6: Power BI dashboard, automation, documentation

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

## Machine Learning: Overtime Prediction

Overtime pay among employees who received overtime (157,308 rows, FY2024), target on log scale.

| Model | R2 | RMSE (log) | MAE (USD) |
| --- | --- | --- | --- |
| Linear Regression (baseline) | 0.373 | 1.734 | 12,698 |
| Random Forest | 0.532 | 1.499 | 10,477 |
| XGBoost | 0.557 | 1.458 | 10,264 |

![Feature importance](docs/feature_importance.png)

- XGBoost performed best and explains about 56% of the variation in overtime pay.
- Job title (67%) and agency (23%) dominate feature importance; salary and tenure contribute little.
- 72% of employees have zero overtime, so a classification stage is planned.

## Demand Forecasting (311 requests)

Trained on 2022-2024 monthly counts, tested on 2025 (top 5 agencies: NYPD, HPD, DSNY, DOT, DEP).

| Model | Average MAPE |
| --- | --- |
| Seasonal naive (baseline) | 9.8% |
| Holt-Winters | 12.8% |
| SARIMA | 13.6% |
| SARIMA-light | 14.5% |

![311 forecast](docs/forecast_311.png)

- The seasonal naive baseline had the lowest average error, so with 36 months of training data a simple seasonal model was the most reliable.
- SARIMA beat the baseline for NYPD and DSNY but not for HPD, DOT and DEP.

## Agency Clustering (KMeans)

Features: 311 requests per employee (log), overtime % of regular pay, top 5% overtime share. Standardised, k chosen by silhouette score (k = 3, score 0.608). Only 10 agencies matched, so the clusters are illustrative.

| Cluster | Agencies | Requests per employee | Overtime % | Top 5% share | Description |
| --- | --- | --- | --- | --- | --- |
| 0 | DOT, DEP, DSNY, NYPD, DHS | 25.6 | 19.6 | 22.8 | Structural overtime (shift-based services) |
| 1 | DOHMH, DPR | 11.0 | 5.3 | 44.9 | Low demand, occasional overtime |
| 2 | HPD, TLC, DOB | 113.5 | 3.2 | 40.8 | High demand, low overtime |

![Agency clusters](docs/agency_clusters.png)

## Dashboard

![Page 1: Workforce Cost and Service Demand](dashboard/page1.png)

![Page 2: Machine Learning Results](dashboard/page2.png)



## Data Quality and Pipeline Checks

Issues are flagged, not deleted: negative pay (3,038 rows), overtime outliers (4,689) and possible duplicates (49,577) in `dw.fact_payroll`.

- `src/data_quality_checks.py`: 7 SQL checks (row counts, flag counts, agency mapping), report in `docs/data_quality_report.csv`.
- `src/gx_checks.py`: 9 Great Expectations checks (row counts, not-null, uniqueness), report in `docs/gx_report.csv`.
- `dbt_nyc/`: dbt project with 2 models (`matched_agencies`, `payroll_quality_summary`) and 5 data tests.

## Automation (Airflow in Docker)

`docker-compose.yml` starts Postgres and Airflow. The DAG `nyc_workforce_quality` runs weekly: SQL checks, Great Expectations, `dbt run`, `dbt test`.

![Airflow DAG run](docs/airflow_dag.png)

Data download and loading scripts are run manually; the DAG automates checks and dbt. The DAG was run on a 16 GB laptop. The 8 GB development laptop is too small to run Docker with Airflow.

```powershell
Set-Content .env "PG_PASSWORD=<choose-a-demo-password>"
# put a pg_dump of the database in backup\nyc_workforce.dump
docker compose up -d db
docker compose exec db pg_restore -U postgres -d nyc_workforce --no-owner /backup/nyc_workforce.dump
docker compose up -d --build airflow
# open http://localhost:8080 (user: admin, password is printed in: docker compose logs airflow)
```

## How to Run (without Docker)

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
$env:PGPASSWORD = Read-Host "Postgres password"

python src\pull_data.py
python src\pull_311_monthly.py
python src\pull_311_monthly_history.py
python src\load_to_postgres.py
psql -U postgres -h localhost -d nyc_workforce -f sql\01_star_schema.sql
psql -U postgres -h localhost -d nyc_workforce -f sql\02_analysis.sql

python src\make_ml_dataset.py
python src\ml_overtime_models.py
python src\feature_importance.py
python src\forecast_compare.py
python src\cluster_agencies.py
python src\make_dashboard_data.py
python src\data_quality_checks.py
python src\gx_checks.py
```

dbt is installed in a separate environment (`pip install dbt-postgres`), then `cd dbt_nyc; dbt run --profiles-dir .; dbt test --profiles-dir .`.

The Power BI file is `dashboard/nyc_workforce_final.pbix`. It reads the small aggregated CSVs in `dashboard/data/`.

## Project Structure

| Folder | Contents |
| --- | --- |
| `src/` | Python scripts: download, load, ML, forecasting, clustering, quality checks |
| `sql/` | Star schema and analysis queries |
| `dbt_nyc/` | dbt models and tests |
| `airflow/` | Airflow Dockerfile and DAG |
| `docs/` | Charts, result tables and reports |
| `dashboard/` | Power BI file, theme, backgrounds, screenshots, aggregated data |
| `data/` | Raw and processed data (not in the repository) |

## Limitations

- Only 10 agencies have both payroll and 311 data, so correlation and clusters are indicative, not causal.
- Payroll holds the final salary of the fiscal year, and a person who changed agency can appear twice.
- Only FY2024 payroll is loaded.
- Cost per request is a rough estimate, because agencies do more than 311 work.
