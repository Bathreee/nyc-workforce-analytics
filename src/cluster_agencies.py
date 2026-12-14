import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

url = URL.create("postgresql+psycopg2", username="postgres",
                 password=os.environ["PGPASSWORD"], host="localhost",
                 port=5432, database="nyc_workforce")
engine = create_engine(url)

sql = """
WITH r AS (
    SELECT a.agency_311_code, f.total_ot_paid,
           NTILE(20) OVER (PARTITION BY f.agency_key ORDER BY f.total_ot_paid DESC) AS bucket
    FROM dw.fact_payroll f
    JOIN dw.dim_agency a ON a.agency_key = f.agency_key
    WHERE a.agency_311_code IS NOT NULL AND f.total_ot_paid > 0 AND NOT f.is_negative_pay
)
SELECT agency_311_code AS agency_311,
       (100*SUM(total_ot_paid) FILTER (WHERE bucket = 1)/SUM(total_ot_paid))::float AS top5pct_share
FROM r GROUP BY agency_311_code
"""
conc = pd.read_sql(sql, engine)
w = pd.read_csv("data/processed/workload_vs_overtime.csv")
d = w.merge(conc, on="agency_311")

X = pd.DataFrame({
    "log_requests_per_employee": np.log(d["requests_per_employee"]),
    "ot_pct": d["ot_pct"],
    "top5pct_share": d["top5pct_share"],
})
Xs = StandardScaler().fit_transform(X)

print("Silhouette score by k:")
scores = {}
for k in (2, 3, 4):
    labels = KMeans(n_clusters=k, n_init=20, random_state=42).fit_predict(Xs)
    scores[k] = silhouette_score(Xs, labels)
    print(" k =", k, "->", round(scores[k], 3))
best_k = max(scores, key=scores.get)
print("best k:", best_k)

d["cluster"] = KMeans(n_clusters=best_k, n_init=20, random_state=42).fit_predict(Xs)
cols = ["requests_per_employee", "ot_pct", "top5pct_share"]
print()
print("Cluster averages:")
print(d.groupby("cluster")[cols].mean().round(1).to_string())
print()
for c, g in d.groupby("cluster"):
    print("Cluster", c, ":", ", ".join(g["agency_311"]))

d.round(1).to_csv("docs/agency_clusters.csv", index=False)

fig, ax = plt.subplots(figsize=(8, 5))
for c, g in d.groupby("cluster"):
    ax.scatter(g["requests_per_employee"], g["ot_pct"], s=130, label="Cluster " + str(c))
    for _, r in g.iterrows():
        ax.annotate(r["agency_311"], (r["requests_per_employee"], r["ot_pct"]),
                    textcoords="offset points", xytext=(6, 6), fontsize=9)
ax.set_xscale("log")
ax.set_xlabel("311 requests per employee (log scale, 2024)")
ax.set_ylabel("Overtime as % of regular pay (FY2024)")
ax.set_title("Agency clusters: workload vs overtime")
ax.legend()
plt.tight_layout()
plt.savefig("docs/agency_clusters.png", dpi=150)
print("saved docs/agency_clusters.png and docs/agency_clusters.csv")
