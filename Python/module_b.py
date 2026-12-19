import pandas as pd, numpy as np, glob, os, re

folder = r"C:\Freelancing_MiniProj_01\cleaned datasets"
out = r"C:\Freelancing_MiniProj_01\module_b_output.xlsx"
YEAR = 2025
cols = ["depot_code", "depot", "fleet_no", "schedule_no", "trip_no", "direction",
        "time", "passenger_count", "passenger_amount", "luggage_amount",
        "total_ticket_amount"]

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

# ---------- 2. Clean (same rules as Module A) ----------
t = df["time"].str.strip()
t = t.where(t.str.count(":") != 1, t + ":00")
time_ok = pd.to_timedelta(t, errors="coerce").notna()
for c in ["passenger_count", "passenger_amount", "luggage_amount", "total_ticket_amount"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")
df["depot_code"] = df["depot_code"].str.strip().str.upper()
df["depot"] = df["depot"].str.strip().str.upper()

before = len(df)
df = df[time_ok & df["passenger_count"].notna()].copy()
print("Rows dropped (bad time or passenger count):", before - len(df))

# trip key = same as Module A
base = (df["date"] + "|" + df["fleet_no"] + "|" + df["schedule_no"] + "|" + df["trip_no"])
codes = pd.factorize(base)[0]
df["trip_id"] = np.where(codes >= 0, codes, np.nan)
del base, codes

# route = text before "- UP/DOWN", with all spaces removed
route = (df["direction"].fillna("").str.strip().str.upper()
           .str.extract(r"^(.+?)\s*-\s*(UP|DOWN)$")[0]
           .str.replace(r"\s+", "", regex=True))
codes = pd.factorize(route)[0]
df["route_id"] = np.where(codes >= 0, codes, np.nan)
del route, codes

dates = sorted(df["date"].unique())
day_cols = [f"Day {i+1} ({d})" for i, d in enumerate(dates)]

# ---------- 3. Checks ----------
print("\n=== CHECKS ===")
diff = (df["total_ticket_amount"]
        - (df["passenger_amount"].fillna(0) + df["luggage_amount"].fillna(0))).abs() > 0.01
print(f"total_ticket_amount missing: {df['total_ticket_amount'].isna().sum():,}")
print(f"total_ticket_amount != passenger_amount + luggage_amount: "
      f"{diff.sum():,} rows ({diff.mean()*100:.2f}%)")

n_names = df.groupby("depot_code")["depot"].nunique()
multi = n_names[n_names > 1]
print("Depot codes with more than one depot name:",
      list(multi.index) if len(multi) else "None")

name_map = (df.groupby("depot_code")["depot"]
              .agg(lambda s: s.value_counts().index[0] if s.notna().any() else ""))

tot_pax = df["passenger_count"].sum()
n_trips = df["trip_id"].nunique()
print(f"Network passengers: {tot_pax:,.0f} (Module A: 8,470,592)")
print(f"Network trips: {n_trips:,} | avg pax/trip: {tot_pax / n_trips:.2f} (Module A: 80.56)")

blank = df[df["route_id"].isna()]
print(f"\nRows with blank route: {len(blank):,} | passengers on them: "
      f"{blank['passenger_count'].sum():,.0f}")
if len(blank):
    print(blank.groupby("depot_code")["passenger_count"].agg(["size", "sum"])
               .rename(columns={"size": "rows", "sum": "passengers"}).to_string())

# ---------- 4. Aggregations ----------
def by_day(col, how):
    return (df.groupby(["depot_code", "date"])[col].agg(how)
              .unstack("date").reindex(columns=dates).fillna(0))

def by_depot(col, how):
    return df.groupby("depot_code")[col].agg(how)

def net_day(col, how):
    return df.groupby("date")[col].agg(how).reindex(dates)

pax_d, pax_t = by_day("passenger_count", "sum"), by_depot("passenger_count", "sum")
rev_d, rev_t = by_day("total_ticket_amount", "sum"), by_depot("total_ticket_amount", "sum")
trp_d, trp_t = by_day("trip_id", "nunique"), by_depot("trip_id", "nunique")
rte_d, rte_t = by_day("route_id", "nunique"), by_depot("route_id", "nunique")

pax_nd, pax_nt = net_day("passenger_count", "sum"), tot_pax
rev_nd, rev_nt = net_day("total_ticket_amount", "sum"), df["total_ticket_amount"].sum()
trp_nd, trp_nt = net_day("trip_id", "nunique"), n_trips
rte_nd, rte_nt = net_day("route_id", "nunique"), df["route_id"].nunique()

order = pax_t.sort_values(ascending=False).index     # depots sorted by 7-day ridership

# ---------- 5. Build blocks ----------
def make_block(title, depot_day, depot_tot, nday, ntot):
    t = depot_day.reindex(order).copy()
    t.columns = day_cols
    t["7-day summary"] = depot_tot.reindex(order)
    t.insert(0, "Depot code", t.index)
    t.insert(0, "Depot", [name_map[c] for c in t.index])
    t = t.reset_index(drop=True)
    net = pd.DataFrame([["Network total", "", *nday.values, ntot]], columns=t.columns)
    b = pd.concat([t, net], ignore_index=True)
    b.insert(0, "KPI", "")
    b.loc[0, "KPI"] = title
    return b

ones = pd.Series(100.0, index=dates)
safe = lambda s: s.replace(0, np.nan)

blocks = [
    make_block("B1 Total depot ridership", pax_d, pax_t, pax_nd, pax_nt),
    make_block("B2 Depot ridership contribution (%)",
               pax_d.div(pax_nd, axis=1) * 100, pax_t / pax_nt * 100, ones, 100.0),
    make_block("B3 Total depot revenue", rev_d, rev_t, rev_nd, rev_nt),
    make_block("B4 Average passengers per trip",
               pax_d / safe(trp_d), pax_t / trp_t.replace(0, np.nan),
               pax_nd / trp_nd, pax_nt / trp_nt),
    make_block("B5 Route coverage (distinct routes)", rte_d, rte_t, rte_nd, rte_nt),
]

# ---------- 6. Write one sheet ----------
with pd.ExcelWriter(out) as w:
    pd.DataFrame([["Module B: Depot-wise Performance"]]).to_excel(
        w, sheet_name="Module B", startrow=0, header=False, index=False)
    row = 2
    for b in blocks:
        b.round(2).to_excel(w, sheet_name="Module B", startrow=row, index=False)
        row += len(b) + 3

    ws = w.sheets["Module B"]
    ws.column_dimensions["A"].width = 40     # KPI titles
    ws.column_dimensions["B"].width = 30     # depot names
    ws.column_dimensions["C"].width = 12     # depot code
    for col in "DEFGHIJK":                   # Day 1-7 and 7-day summary
        ws.column_dimensions[col].width = 18

print("\nSaved", out)