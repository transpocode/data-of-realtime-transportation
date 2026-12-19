import pandas as pd, glob, os, re

folder = r"C:\Freelancing_MiniProj_01\cleaned datasets"

frames = [pd.read_csv(f, usecols=["depot_code", "direction"], dtype=str)
          for f in sorted(glob.glob(os.path.join(folder, "*.csv")))]
df = pd.concat(frames, ignore_index=True)

df["depot_code"] = df["depot_code"].str.strip().str.upper()
df["direction"] = df["direction"].fillna("").str.strip().str.upper()

# route = text before the final "- UP" or "- DOWN"
pat = r"^(.+?)\s*-\s*(UP|DOWN)$"
ext = df["direction"].str.extract(pat)
df["route"] = ext[0].str.strip()
matched = df["route"].notna()

print("=== 1. Pattern match ===")
print("Rows matching '<route> - UP/DOWN':", f"{matched.sum():,}",
      f"({matched.mean()*100:.2f}%)")
print("Rows not matching:", f"{(~matched).sum():,}")

print("\n=== 2. Most common irregular values ===")
print(df.loc[~matched, "direction"].replace("", "(blank)").value_counts().head(25))

ok = df[matched]
routes = ok["route"].unique()
print("\n=== 3. Routes ===")
print("Distinct routes in network:", len(routes))
print("Sample:", sorted(routes)[:40])

print("\n=== 4. Routes per depot (B5 preview) ===")
print(ok.groupby("depot_code")["route"].nunique().to_string())

print("\n=== 5. Possible near-duplicate route names ===")
norm = pd.Series(routes).str.replace(r"[^A-Z0-9]", "", regex=True)
dups = pd.Series(routes)[norm.duplicated(keep=False)]
print(sorted(dups) if len(dups) else "None found")