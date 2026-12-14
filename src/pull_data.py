import requests, pandas as pd
from pathlib import Path

Path("data/raw").mkdir(parents=True, exist_ok=True)
BASE = "https://data.cityofnewyork.us/resource/{}.json"
PAGE = 50000

def pull(dataset, name, where, select):
    rows, offset = [], 0
    while True:
        params = {"$select": select, "$where": where, "$order": ":id",
                  "$limit": PAGE, "$offset": offset}
        r = requests.get(BASE.format(dataset), params=params, timeout=180)
        r.raise_for_status()
        batch = r.json()
        if not batch:
            break
        rows += batch
        offset += PAGE
        print(name, "rows so far:", len(rows))
    df = pd.DataFrame(rows)
    df.to_parquet(f"data/raw/{name}.parquet", index=False)
    print("saved", name, df.shape)

PAYROLL = ("fiscal_year,payroll_number,agency_name,agency_start_date,"
           "work_location_borough,title_description,leave_status_as_of_june_30,"
           "base_salary,pay_basis,regular_hours,regular_gross_paid,"
           "ot_hours,total_ot_paid,total_other_pay")
C311 = ("unique_key,created_date,closed_date,agency,agency_name,"
        "complaint_type,descriptor,borough,incident_zip,status,"
        "open_data_channel_type")

try:
    pull("k397-673e", "payroll_fy2024", "fiscal_year=2024", PAYROLL)
except requests.HTTPError:
    pull("k397-673e", "payroll_fy2024", "fiscal_year='2024'", PAYROLL)

pull("erm2-nwe9", "311_2024_01",
     "created_date between '2024-01-01T00:00:00' and '2024-01-31T23:59:59'", C311)
