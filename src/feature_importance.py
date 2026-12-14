import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from xgboost import XGBRegressor

df = pd.read_parquet("data/processed/ml_overtime.parquet")
df = df[df["ot_paid"] > 0].copy()
cats = ["agency", "title", "borough", "pay_basis"]
nums = ["annual_salary_est", "tenure_years"]
for c in cats:
    df[c] = df[c].fillna("UNKNOWN")

X = df[cats + nums]
y = np.log1p(df["ot_paid"])
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

pre = ColumnTransformer([
    ("cat", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=100), cats),
    ("num", StandardScaler(), nums),
])
pipe = Pipeline([("pre", pre), ("model", XGBRegressor(
    n_estimators=300, max_depth=8, learning_rate=0.1,
    tree_method="hist", n_jobs=-1, random_state=42))])
pipe.fit(X_tr, y_tr)

names = pipe.named_steps["pre"].get_feature_names_out()
imp = pipe.named_steps["model"].feature_importances_
fi = pd.DataFrame({"feature": [n.split("__", 1)[1] for n in names], "importance": imp})

def group(f):
    for c in cats + nums:
        if f == c or f.startswith(c + "_"):
            return c
    return "other"

fi["group"] = fi["feature"].map(group)
g = fi.groupby("group")["importance"].sum().sort_values(ascending=False)
g = (100 * g / g.sum()).round(1)
print("Importance by feature group (%):")
print(g.to_string())
print()
print("Top 10 individual features:")
print(fi.sort_values("importance", ascending=False).head(10)[["feature", "importance"]].round(4).to_string(index=False))

ax = g.sort_values().plot(kind="barh", figsize=(8, 4.5), color="#1f4e79")
ax.set_xlabel("Share of model importance (%)")
ax.set_ylabel("")
ax.set_title("What drives overtime pay? XGBoost feature importance (FY2024)")
plt.tight_layout()
plt.savefig("docs/feature_importance.png", dpi=150)
print("saved docs/feature_importance.png")
