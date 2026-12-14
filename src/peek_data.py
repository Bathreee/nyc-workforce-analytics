import requests, pandas as pd

def peek(dataset, name):
    url = f"https://data.cityofnewyork.us/resource/{dataset}.json"
    r = requests.get(url, params={"$limit": 5}, timeout=60)
    print(name, "status:", r.status_code)
    df = pd.DataFrame(r.json())
    print(list(df.columns))
    print()

peek("k397-673e", "PAYROLL")
peek("erm2-nwe9", "311")
