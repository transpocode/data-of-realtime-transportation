import pandas as pd

df = pd.read_csv(r"C:\Freelancing_MiniProj_01\module_a_consolidated.csv",
                 usecols=["route_service_type","passenger_count","time","trip_key"])
print(df["route_service_type"].unique())      # shows the exact names in the file

o = df[df["route_service_type"].str.upper() == "ORDINARY"].copy()
o["secs"] = pd.to_timedelta(o["time"]).dt.total_seconds()

g = o.groupby("trip_key").agg(pax=("passenger_count","sum"),
                              span_hrs=("secs", lambda s: (s.max()-s.min())/3600))
print(g["pax"].describe())
print("Trips spanning more than 4 hours:", (g["span_hrs"] > 4).sum(), "of", len(g))
print(g["span_hrs"].describe())