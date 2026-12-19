import pandas as pd, glob, os

folder = r"C:\Freelancing_MiniProj_01\cleaned datasets"
for f in sorted(glob.glob(os.path.join(folder, "*.csv"))):
    d = pd.read_csv(f, usecols=["time", "route_service_type", "passenger_count"])
    print(os.path.basename(f), "| rows:", len(d),
          "| first time:", d["time"].iloc[0], "| last time:", d["time"].iloc[-1],
          "| routes:", d["route_service_type"].nunique())