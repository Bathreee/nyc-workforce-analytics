import requests, pandas as pd, time

url = "https://data.cityofnewyork.us/resource/erm2-nwe9.json"
frames = []

for m in range(1, 13):
    start = f"2024-{m:02d}-01T00:00:00"
    end = f"2024-{m+1:02d}-01T00:00:00" if m < 12 else "2025-01-01T00:00:00"
    params = {
        "$select": "agency, count(*) as requests",
        "$where": f"created_date >= '{start}' AND created_date < '{end}'",
        "$group": "agency",
        "$limit": 5000,
    }
    for attempt in range(3):
        try:
            r = requests.get(url, params=params, timeout=300)
            r.raise_for_status()
            break
        except Exception as e:
            print("retry", m, attempt + 1, type(e).__name__)
            time.sleep(5)
    else:
        raise SystemExit(f"month {m} failed")
    df = pd.DataFrame(r.json())
    df["requests"] = df["requests"].astype(int)
    df["month"] = f"2024-{m:02d}"
    frames.append(df)
    print("done month", m, "agencies:", len(df))

out = pd.concat(frames, ignore_index=True)
out.to_parquet("data/processed/311_monthly_2024.parquet", index=False)
print(out.shape)
print(out.groupby("agency")["requests"].sum().sort_values(ascending=False).head(10))
