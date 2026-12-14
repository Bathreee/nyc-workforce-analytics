import time
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from xgboost import XGBRegressor

df = pd.read_parquet("data/processed/ml_overtime.parquet")
df = df[df["ot_paid"] > 0].copy()
cats = ["agency", "title", "borough", "pay_basis"]
nums = ["annual_salary_est", "tenure_years"]
for c in cats:
    df[c] = df[c].fillna("UNKNOWN")
print("rows used (overtime > 0):", len(df))

X = df[cats + nums]
y = np.log1p(df["ot_paid"])
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

pre = ColumnTransformer([
    ("cat", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=100), cats),
    ("num", StandardScaler(), nums),
])

models = {
    "Linear Regression": LinearRegression(),
    "Random Forest": RandomForestRegressor(n_estimators=100, max_depth=18,
                                           min_samples_leaf=5, n_jobs=-1, random_state=42),
    "XGBoost": XGBRegressor(n_estimators=300, max_depth=8, learning_rate=0.1,
                            tree_method="hist", n_jobs=-1, random_state=42),
}

rows = []
for name, model in models.items():
    t0 = time.time()
    pipe = Pipeline([("pre", pre), ("model", model)])
    pipe.fit(X_tr, y_tr)
    pred = pipe.predict(X_te)
    rows.append({
        "model": name,
        "RMSE_log": round(float(np.sqrt(mean_squared_error(y_te, pred))), 3),
        "MAE_log": round(float(mean_absolute_error(y_te, pred)), 3),
        "R2": round(float(r2_score(y_te, pred)), 3),
        "MAE_dollars": round(float(mean_absolute_error(np.expm1(y_te), np.expm1(pred)))),
        "seconds": round(time.time() - t0),
    })
    print("done", name)

res = pd.DataFrame(rows)
print(res.to_string(index=False))
res.to_csv("docs/ml_results.csv", index=False)
