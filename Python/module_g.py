import pandas as pd, numpy as np, glob, os, re

folder = r"C:\Freelancing_MiniProj_01\cleaned datasets"
out = r"C:\Freelancing_MiniProj_01\module_g_output.xlsx"
YEAR = 2025
cols = ["direction", "route_service_type", "passenger_count",
        "fleet_no", "schedule_no", "trip_no"]

def clean_text(s):
    s = s.fillna("").str.replace(r"\s+", " ", regex=True)
    s = s.str.strip().str.upper()
    return s.where(s != "", "(blank)")

# ---------- 1. Load (date comes from the file name, day_month) ----------
frames = []
for f in sorted(glob.glob(os.path.join(folder, "*.csv"))):
    m = re.search(r"_(\d{2})_(\d{2})\.csv$", os.path.basename(f))
    if not m:
        raise ValueError("No date found in file name: " + f)
    d = pd.read_csv(f, usecols=cols, dtype=str)
    d["date"] = f"{YEAR}-{m.group(2)}-{m.group(1)}"
    frames.append(d)
    print("Loaded", os.path.basename(f), len(d))
df = pd.concat(frames, ignore_index=True)
del frames

# ---------- 2. Clean ----------
df["passenger_count"] = pd.to_numeric(df["passenger_count"], errors="coerce")
df = df[df["passenger_count"].notna()].copy()
df["direction"] = clean_text(df["direction"])
df["route_service_type"] = clean_text(df["route_service_type"])

# drop rows with no direction, but only if they carry no passengers
no_dir = (df["direction"] == "(blank)") & (df["passenger_count"] == 0)
print("Dropped rows with blank direction and 0 passengers:",
      f"{no_dir.sum():,}")
df = df[~no_dir].copy()

# route = text before "- UP/DOWN", with all spaces removed
route = (df["direction"].str.extract(r"^(.+?)\s*-\s*(UP|DOWN)$")[0]
           .str.replace(r"\s+", "", regex=True))
df["route"] = route

# trip key = same as Modules A to F
df["trip_id"] = pd.factorize(df["date"] + "|" + df["fleet_no"] + "|"
                             + df["schedule_no"] + "|" + df["trip_no"])[0]

dates = sorted(df["date"].unique())
day_cols = [f"Day {i+1} ({d})" for i, d in enumerate(dates)]
tot_pax = df["passenger_count"].sum()

# ---------- 3. G1: active routes ----------
rd = (df[df["route"].notna()]
        .groupby(["route", "date"])["passenger_count"].sum())
active_day = rd[rd > 0].groupby(level="date").size().reindex(dates)
rt = df[df["route"].notna()].groupby("route")["passenger_count"].sum()
active_all = int((rt > 0).sum())
g1 = pd.DataFrame(
    [["Active routes"] + list(active_day.fillna(0).values) + [active_all]],
    columns=["KPI"] + day_cols + ["7-day summary"])

# ---------- 4. G2 and G3: passenger distribution ----------
def distribution(col, label):
    g = (df.groupby([col, "date"])["passenger_count"].sum()
           .unstack("date").reindex(columns=dates).fillna(0))
    g.columns = day_cols
    g["7-day total"] = g.sum(axis=1)
    g["Share of 7-day (%)"] = g["7-day total"] / g["7-day total"].sum() * 100
    g = g.sort_values("7-day total", ascending=False)
    g.index.name = label
    t = g.reset_index()
    tot = ["Total"] + list(g[day_cols + ["7-day total"]].sum().values) + [100.0]
    t.loc[len(t)] = tot
    return t

g2 = distribution("route_service_type", "Service type")
g3 = distribution("direction", "Direction")

# ---------- 5. G4: distinct trips by route (UP and DOWN combined) ----------
rr = df[df["route"].notna()]
g4 = (rr.groupby(["route", "date"])["trip_id"].nunique()
        .unstack("date").reindex(columns=dates).fillna(0))
g4.columns = day_cols
g4["7-day total"] = rr.groupby("route")["trip_id"].nunique()
g4 = g4.sort_values("7-day total", ascending=False)
g4.index.name = "Route"
g4 = g4.reset_index()

# ---------- 6. Checks ----------
print("\n=== CHECKS ===")
print(f"Passengers: {tot_pax:,.0f} (expected 8,470,592)")
print("G2 total:", f"{g2.iloc[:-1]['7-day total'].sum():,.0f}",
      "| rows:", len(g2) - 1)
print("G3 total:", f"{g3.iloc[:-1]['7-day total'].sum():,.0f}",
      "| rows:", len(g3) - 1)
print("Active routes per day:", [int(x) for x in active_day.fillna(0)])
print("Active routes over the week:", active_all)
n_trips = df["trip_id"].nunique()
print(f"G4 sum of route trips: {int(g4['7-day total'].sum()):,} "
      f"(network trips: {n_trips:,})")
blank_route = df[df["route"].isna()]
print(f"Rows with no route: {len(blank_route):,} | passengers "
      f"{blank_route['passenger_count'].sum():,.0f}")

# ---------- 7. Write ----------
with pd.ExcelWriter(out) as w:
    s1 = "Module G"
    pd.DataFrame([["Module G: Service and Route Structure"]]).to_excel(
        w, sheet_name=s1, startrow=0, header=False, index=False)
    row = 2
    for title, t in [("G1 Number of active routes", g1),
                     ("G2 Service-type distribution (passengers)", g2),
                     ("G3 Direction-wise passenger distribution", g3)]:
        pd.DataFrame([[title]]).to_excel(
            w, sheet_name=s1, startrow=row, header=False, index=False)
        t.round(2).to_excel(w, sheet_name=s1, startrow=row + 1, index=False)
        row += len(t) + 4
    ws = w.sheets[s1]
    ws.column_dimensions["A"].width = 40
    for letter in "BCDEFGHIJ":
        ws.column_dimensions[letter].width = 20

    s2 = "G4 Route trips"
    g4.to_excel(w, sheet_name=s2, startrow=2, index=False)
    ws2 = w.sheets[s2]
    ws2["A1"] = "G4 Route-wise recorded trip count (distinct trip instances)"
    ws2.freeze_panes = "A4"
    ws2.auto_filter.ref = ws2.dimensions.replace("A1", "A3")
    ws2.column_dimensions["A"].width = 16
    for letter in "BCDEFGHI":
        ws2.column_dimensions[letter].width = 20

print("\nSaved", out)