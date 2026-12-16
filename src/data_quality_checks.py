import os
import sys
import pandas as pd
from sqlalchemy import create_engine, text

from urllib.parse import quote_plus
pw = quote_plus(os.environ["PGPASSWORD"])
engine = create_engine(f"postgresql+psycopg2://postgres:{pw}@{os.environ.get('PGHOST', 'localhost')}:5432/nyc_workforce")

def scalar(sql):
    with engine.connect() as c:
        return c.execute(text(sql)).scalar()

# (check name, SQL returning a number, expected value or None for "must be 0")
checks = [
    ("raw payroll row count",        "SELECT COUNT(*) FROM raw.payroll_fy2024", 562898),
    ("raw 311 Jan 2024 row count",   "SELECT COUNT(*) FROM raw.requests_311_2024_01", 287253),
    ("agency mapping has 10 rows",   "SELECT COUNT(*) FROM raw.agency_mapping", 10),
    ("negative-pay rows flagged",    "SELECT COUNT(*) FROM dw.fact_payroll WHERE is_negative_pay", 3038),
    ("overtime outliers flagged",    "SELECT COUNT(*) FROM dw.fact_payroll WHERE is_ot_outlier", 4689),
    ("duplicate-group rows flagged", "SELECT COUNT(*) FROM dw.fact_payroll WHERE is_possible_duplicate", 49577),
    ("agencies matched to a 311 code", "SELECT COUNT(*) FROM dw.dim_agency WHERE agency_311_code IS NOT NULL", 10),
]

failed = 0
rows = []
for name, sql, expected in checks:
    exp = 0 if expected is None else expected
    try:
        value = scalar(sql)
        ok = value == exp
        status = "PASS" if ok else "FAIL"
    except Exception as e:
        value, status, ok = str(e)[:60], "ERROR", False
    failed += 0 if ok else 1
    rows.append((name, value, exp, status))
    print(f"{status:5} | {name} | got {value} | expected {exp}")

pd.DataFrame(rows, columns=["check", "got", "expected", "status"]).to_csv("docs/data_quality_report.csv", index=False)
print(f"\n{len(checks) - failed}/{len(checks)} checks passed")
sys.exit(1 if failed else 0)



