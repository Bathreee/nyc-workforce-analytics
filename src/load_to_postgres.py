import os
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

url = URL.create("postgresql+psycopg2", username="postgres",
                 password=os.environ["PGPASSWORD"], host="localhost",
                 port=5432, database="nyc_workforce")
engine = create_engine(url)

with engine.begin() as c:
    c.execute(text("CREATE SCHEMA IF NOT EXISTS raw"))

def save(df, name):
    df.to_sql(name, engine, schema="raw", if_exists="replace",
              index=False, chunksize=20000)
    print("loaded raw." + name, len(df))

pay = pd.read_parquet("data/raw/payroll_fy2024.parquet")
for col in ["fiscal_year", "base_salary", "regular_hours", "regular_gross_paid",
            "ot_hours", "total_ot_paid", "total_other_pay"]:
    pay[col] = pd.to_numeric(pay[col], errors="coerce")
pay["agency_start_date"] = pd.to_datetime(pay["agency_start_date"], errors="coerce")
save(pay, "payroll_fy2024")

req = pd.read_parquet("data/raw/311_2024_01.parquet")
for col in ["created_date", "closed_date"]:
    req[col] = pd.to_datetime(req[col], errors="coerce")
save(req, "requests_311_2024_01")

save(pd.read_parquet("data/processed/311_monthly_2024.parquet"), "requests_311_monthly_2024")
save(pd.read_csv("data/processed/agency_mapping.csv"), "agency_mapping")
