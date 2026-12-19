import pandas as pd

d = pd.read_csv(r"C:\Freelancing_MiniProj_01\module_a_consolidated.csv", usecols=["date"])
print(d["date"].value_counts().sort_index())
print("Total rows:", len(d))