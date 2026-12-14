import os
import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

Path("dashboard/data").mkdir(parents=True, exist_ok=True)
url = URL.create("postgresql+psycopg2", username="postgres",
                 password=os.environ["PGPASSWORD"], host="localhost",
                 port=5432, database="nyc_workforce")
engine = create_engine(url)

# 1. Agency summary (10 matched agencies) with cluster names
cl = pd.read_csv("docs/agency_clusters.csv")
names = {0: "Structural overtime", 1: "Low demand, occasional overtime", 2: "High demand, low overtime"}
cl["cluster_name"] = cl["cluster"].map(names)
m = pd.read_csv("data/processed/agency_mapping.csv")
cl = cl.merge(m, on="agency_311", how="left")
sql = """
SELECT a.agency_311_code AS agency_311,
       SUM(f.total_ot_paid)::float AS ot_paid,
       SUM(f.regular_gross_paid)::float AS regular_paid
FROM dw.fact_payroll f JOIN dw.dim_agency a ON a.agency_key = f.agency_key
WHERE a.agency_311_code IS NOT NULL
GROUP BY a.agency_311_code
"""
cl = cl.merge(pd.read_sql(sql, engine), on="agency_311", how="left")
cl.to_csv("dashboard/data/agency_summary.csv", index=False)

# 2. Monthly 311 demand, 2022-2025
mo = pd.read_parquet("data/processed/311_monthly_2022_2025.parquet")
mo["month"] = pd.to_datetime(mo["month"] + "-01")
mo.to_csv("dashboard/data/monthly_311.csv", index=False)

# 3. Top 20 job titles by total overtime (no names, only titles)
sql = """
SELECT t.title_description AS job_title, COUNT(*) AS employees,
       SUM(f.total_ot_paid)::float AS total_ot_paid,
       AVG(f.total_ot_paid)::float AS avg_ot_per_employee
FROM dw.fact_payroll f JOIN dw.dim_job_title t ON t.title_key = f.title_key
WHERE NOT f.is_negative_pay
GROUP BY t.title_description
ORDER BY total_ot_paid DESC LIMIT 20
"""
pd.read_sql(sql, engine).to_csv("dashboard/data/top_titles_overtime.csv", index=False)

# 4. ML results
pd.read_csv("docs/ml_results.csv").to_csv("dashboard/data/ml_models.csv", index=False)
pd.read_csv("docs/forecast_comparison.csv").to_csv("dashboard/data/forecast_models.csv", index=False)
pd.DataFrame({
    "feature_group": ["Job title", "Agency", "Pay basis", "Borough", "Annual salary", "Tenure"],
    "importance_pct": [67.3, 23.4, 7.3, 1.0, 0.9, 0.1],
}).to_csv("dashboard/data/feature_importance.csv", index=False)

for f in sorted(Path("dashboard/data").glob("*.csv")):
    print(f.name, pd.read_csv(f).shape)
