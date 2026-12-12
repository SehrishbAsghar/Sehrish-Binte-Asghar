import pandas as pd, numpy as np
from sklearn.cluster import KMeans

# Hourly totals from the 11 appliance circuits (Home A, meter 2)
m = pd.read_csv("smart/HomeA/2014/HomeA-meter2_2014.csv")
m["Date & Time"] = pd.to_datetime(m["Date & Time"])
appl = ["FurnaceHRV [kW]", "CellarOutlets [kW]", "WashingMachine [kW]", "FridgeRange [kW]",
        "DisposalDishwasher [kW]", "KitchenLights [kW]", "BedroomOutlets [kW]", "BedroomLights [kW]",
        "MasterOutlets [kW]", "MasterLights [kW]", "DuctHeaterHRV [kW]"]
hourly = m.set_index("Date & Time")[appl].resample("h").sum()

# Hourly weather, joined on the hour
w = pd.read_csv("smart/HomeA/homeA2014.csv")
w["time"] = pd.to_datetime(w["time"], unit="s")
w = w.set_index("time").resample("h").mean(numeric_only=True)
weather_cols = ["temperature", "apparentTemperature", "humidity", "pressure",
                "windSpeed", "precipIntensity"]
df = hourly.join(w[weather_cols], how="inner").dropna()

# K-means: 4 usage types from the 11 circuits
km = KMeans(n_clusters=4, n_init=10, random_state=0).fit(df[appl])
df["usage"] = km.labels_

# Label weather with Yang & Wu's cut points (Table 1)
def mark(s, bins, labels):
    return pd.cut(s, bins=bins, labels=labels).astype(str)
T  = mark(df["temperature"], [-np.inf, 14, 30, 48, 80, 95, np.inf], ["T1","T2","T3","T4","T5","T6"])
H  = mark(df["humidity"], [-np.inf, .2, .3, .4, .5, .6, .7, .8, np.inf], [f"H{i}" for i in range(1, 9)])
aT = mark(df["apparentTemperature"], [-np.inf, 5, 23, 41, 59, 77, 86, np.inf], [f"aT{i}" for i in range(1, 8)])
P  = mark(df["pressure"], [-np.inf, 1013, 1015, 1028, np.inf], ["P1","P2","P3","P4"])
S  = mark(df["windSpeed"], [-np.inf, .2, 3.3, 7.9, 13.8, np.inf], ["S1","S2","S3","S4","S5"])
I  = mark(df["precipIntensity"], [-np.inf, .0001, .0249, .0499, .0999, .2499, np.inf], ["I1","I2","I3","I4","I5","I6"])

# One basket of 7 labels per hour
items = pd.DataFrame({"usage": "U" + df["usage"].astype(str),
                      "T": T, "H": H, "aT": aT, "P": P, "S": S, "I": I})
trans = items.apply(lambda r: ",".join(r.values), axis=1)
trans.to_csv("transactions_homeA_2014.csv", header=False)
print("transactions:", len(trans))
