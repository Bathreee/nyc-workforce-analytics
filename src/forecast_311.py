import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from statsmodels.tsa.statespace.sarimax import SARIMAX

warnings.filterwarnings("ignore")

df = pd.read_parquet("data/processed/311_monthly_2022_2025.parquet")
df["month"] = pd.to_datetime(df["month"] + "-01")
p = df.pivot_table(index="month", columns="agency", values="requests", aggfunc="sum").sort_index()
p = p.asfreq("MS").fillna(0)

top = p.sum().sort_values(ascending=False).head(5).index.tolist()
print("agencies:", top)
print("months:", p.index.min().date(), "to", p.index.max().date(), len(p))

train = p.loc[:"2024-12-01"]
test = p.loc["2025-01-01":]

rows = []
fig, axes = plt.subplots(len(top), 1, figsize=(9, 3 * len(top)), sharex=True)
for ax, ag in zip(axes, top):
    y_tr, y_te = train[ag], test[ag]
    base = y_tr.iloc[-12:].values[: len(y_te)]
    res = SARIMAX(y_tr, order=(1, 1, 1), seasonal_order=(0, 1, 0, 12)).fit(disp=False)
    pred = res.forecast(len(y_te)).values
    for name, f in [("Seasonal naive", base), ("SARIMA", pred)]:
        err = f - y_te.values
        rows.append({
            "agency": ag, "model": name,
            "MAE": round(float(np.mean(np.abs(err)))),
            "MAPE_pct": round(float(np.mean(np.abs(err) / y_te.values) * 100), 1),
        })
    ax.plot(p.index, p[ag], color="black", label="actual")
    ax.plot(y_te.index, pred, color="#c0392b", label="SARIMA forecast")
    ax.axvline(pd.Timestamp("2025-01-01"), color="grey", linestyle="--")
    ax.set_title(ag + " monthly 311 requests")
    ax.legend(loc="upper left", fontsize=8)

plt.tight_layout()
plt.savefig("docs/forecast_311.png", dpi=130)

res_df = pd.DataFrame(rows)
print(res_df.to_string(index=False))
print(res_df.groupby("model")["MAPE_pct"].mean().round(1))
res_df.to_csv("docs/sarima_results.csv", index=False)
print("saved docs/forecast_311.png and docs/sarima_results.csv")
