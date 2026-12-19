import pandas as pd, glob, os

folder = r"C:\Freelancing_MiniProj_01\cleaned datasets"
for f in sorted(glob.glob(os.path.join(folder, "*.csv"))):
    print(os.path.basename(f), list(pd.read_csv(f, nrows=0).columns))