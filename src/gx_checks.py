import os
os.environ["GX_ANALYTICS_ENABLED"] = "False"
import sys
from urllib.parse import quote_plus
import pandas as pd
import great_expectations as gx

pw = quote_plus(os.environ["PGPASSWORD"])
conn = f"postgresql+psycopg2://postgres:{pw}@{os.environ.get('PGHOST', 'localhost')}:5432/nyc_workforce"

context = gx.get_context(mode="ephemeral")
source = context.data_sources.add_postgres(name="nyc_pg", connection_string=conn)
E = gx.expectations

# (schema, table, [expectations])
suites = [
    ("raw", "payroll_fy2024", [E.ExpectTableRowCountToEqual(value=562898)]),
    ("raw", "agency_mapping", [E.ExpectTableRowCountToEqual(value=10)]),
    ("dw", "dim_agency", [
        E.ExpectColumnValuesToNotBeNull(column="agency_key"),
        E.ExpectColumnValuesToBeUnique(column="agency_key"),
        E.ExpectColumnValuesToNotBeNull(column="agency_payroll_name"),
        E.ExpectColumnValuesToBeUnique(column="agency_payroll_name"),
    ]),
    ("dw", "fact_payroll", [
        E.ExpectColumnValuesToNotBeNull(column="is_negative_pay"),
        E.ExpectColumnValuesToNotBeNull(column="is_ot_outlier"),
        E.ExpectColumnValuesToNotBeNull(column="is_possible_duplicate"),
    ]),
]

rows = []
for schema, table, expectations in suites:
    asset = source.add_table_asset(name=f"{schema}_{table}", table_name=table, schema_name=schema)
    batch = asset.add_batch_definition_whole_table("whole").get_batch()
    for exp in expectations:
        res = batch.validate(exp)
        col = getattr(exp, "column", "") or ""
        status = "PASS" if res.success else "FAIL"
        rows.append((f"{schema}.{table}", type(exp).__name__, col, status))
        print(f"{status} | {schema}.{table} | {type(exp).__name__} | {col}")

pd.DataFrame(rows, columns=["table", "expectation", "column", "status"]).to_csv("docs/gx_report.csv", index=False)
failed = sum(1 for r in rows if r[3] != "PASS")
print(f"\n{len(rows) - failed}/{len(rows)} expectations passed")
sys.exit(1 if failed else 0)

