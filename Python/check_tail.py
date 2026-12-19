import pandas as pd, glob, os

folder = r"C:\Freelancing_MiniProj_01\cleaned datasets"
for f in sorted(glob.glob(os.path.join(folder, "*.csv"))):
    d = pd.read_csv(f, dtype=str)
    d.columns = [c.strip().lstrip("\ufeff") for c in d.columns]
    first_col = d.columns[0]
    print(os.path.basename(f),
          "| depots:", d["depot_code"].nunique(),
          "| fleets:", d["fleet_no"].nunique(),
          "| first", first_col + ":", d[first_col].iloc[0],
          "| last", first_col + ":", d[first_col].iloc[-1],
          "| last row depot:", d["depot_code"].iloc[-1])