import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.tsa.holtwinters import ExponentialSmoothing

warnings.filterwarnings("ignore")

df = pd.read_parquet("data/processed/311_monthly_2022_2025.parquet")
df["month"] = pd.to_datetime(df["month"] + "-01")
p = df.pivot_table(index="month", columns="agency", values="requests", aggfunc="sum").sort_index()
p = p.asfreq("MS").fillna(0)
top = p.sum().sort_values(ascending=False).head(5).index.tolist()
train, test = p.loc[:"2024-12-01"], p.loc["2025-01-01":]

def forecasts(y, h):
    out = {"Naive": y.iloc[-12:].values[:h]}
    out["SARIMA"] = SARIMAX(y, order=(1, 1, 1), seasonal_order=(0, 1, 0, 12)).fit(disp=False).forecast(h).values
    out["SARIMA-light"] = SARIMAX(y, order=(1, 0, 0), seasonal_order=(1, 0, 0, 12), trend="c").fit(disp=False).forecast(h).values
    out["Holt-Winters"] = ExponentialSmoothing(y, trend="add", damped_trend=True, seasonal="add", seasonal_periods=12).fit().forecast(h).values
    return out

rows, store = [], {}
for ag in top:
    y_tr, y_te = train[ag], test[ag]
    fc = forecasts(y_tr, len(y_te))
    store[ag] = fc
    for name, f in fc.items():
        err = f - y_te.values
        rows.append({"agency": ag, "model": name,
                     "MAE": round(float(np.mean(np.abs(err)))),
                     "MAPE_pct": round(float(np.mean(np.abs(err) / y_te.values) * 100), 1)})

res = pd.DataFrame(rows)
print(res.pivot(index="agency", columns="model", values="MAPE_pct").to_string())
print()
print("Average MAPE by model:")
print(res.groupby("model")["MAPE_pct"].mean().round(1).sort_values().to_string())
res.to_csv("docs/forecast_comparison.csv", index=False)

best = res.groupby("model")["MAPE_pct"].mean().idxmin()
fig, axes = plt.subplots(len(top), 1, figsize=(9, 3 * len(top)), sharex=True)
for ax, ag in zip(axes, top):
    ax.plot(p.index, p[ag], color="black", label="actual")
    ax.plot(test.index, store[ag][best], color="#c0392b", label=best + " forecast")
    ax.axvline(pd.Timestamp("2025-01-01"), color="grey", linestyle="--")
    ax.set_title(ag + " monthly 311 requests")
    ax.legend(loc="upper left", fontsize=8)
plt.tight_layout()
plt.savefig("docs/forecast_311.png", dpi=130)
print("best on average:", best)
print("saved docs/forecast_311.png and docs/forecast_comparison.csv")
