import os
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

url = URL.create("postgresql+psycopg2", username="postgres",
                 password=os.environ["PGPASSWORD"], host="localhost",
                 port=5432, database="nyc_workforce")
engine = create_engine(url)

sql = """
SELECT a.agency_payroll_name AS agency,
       t.title_description   AS title,
       f.work_location_borough AS borough,
       f.pay_basis,
       CASE f.pay_basis WHEN 'per Day'  THEN f.base_salary * 260
                        WHEN 'per Hour' THEN f.base_salary * 2080
                        ELSE f.base_salary END AS annual_salary_est,
       ((DATE '2024-06-30' - f.agency_start_date) / 365.25)::float AS tenure_years,
       f.total_ot_paid AS ot_paid
FROM dw.fact_payroll f
JOIN dw.dim_agency a    ON a.agency_key = f.agency_key
JOIN dw.dim_job_title t ON t.title_key = f.title_key
WHERE NOT f.is_negative_pay
  AND f.total_ot_paid IS NOT NULL
  AND f.base_salary > 0
  AND f.agency_start_date IS NOT NULL
"""
df = pd.read_sql(sql, engine)
df.to_parquet("data/processed/ml_overtime.parquet", index=False)
print(df.shape)
print(df["ot_paid"].describe().round(0))
print("share with zero overtime:", round((df["ot_paid"] == 0).mean(), 2))
print("unique agencies:", df["agency"].nunique(), "unique titles:", df["title"].nunique())
