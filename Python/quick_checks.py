import pandas as pd, glob, os

folder = r"C:\Freelancing_MiniProj_01\cleaned datasets"
for f in sorted(glob.glob(os.path.join(folder, "*.csv"))):
    d = pd.read_csv(f, usecols=["time"], dtype=str)
    t = d["time"].str.strip()
    t = t.where(t.str.count(":") != 1, t + ":00")
    t = pd.to_timedelta(t, errors="coerce")
    print(os.path.basename(f), "| rows:", len(d), "| earliest:", t.min(), "| latest:", t.max())