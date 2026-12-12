import pandas as pd, numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

log = pd.read_csv("sweep_log.csv")
log["engine_code"] = (log["engine"] == "hadoop").astype(int)
X_cols = ["rows", "min_support", "engine_code"]

results = []
for (rows, sup), _ in log.groupby(["rows", "min_support"]):
    test = log[(log.rows == rows) & (log.min_support == sup)]
    train = log.drop(test.index)
    model = RandomForestRegressor(n_estimators=100, random_state=0)
    model.fit(train[X_cols], train["seconds"])
    pred = model.predict(test[X_cols])
    base = test["engine_code"].map(train.groupby("engine_code")["seconds"].mean())
    results.append({"held_out_rows": rows, "held_out_support": sup,
                    "MAE_model": mean_absolute_error(test["seconds"], pred),
                    "MAE_baseline": mean_absolute_error(test["seconds"], base)})

res = pd.DataFrame(results).round(2)
print(res.to_string())
print("mean MAE model:", res["MAE_model"].mean().round(2),
      " mean MAE baseline:", res["MAE_baseline"].mean().round(2))
