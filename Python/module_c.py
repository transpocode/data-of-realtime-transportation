import pandas as pd, numpy as np, glob, os, re

folder = r"C:\Freelancing_MiniProj_01\cleaned datasets"
out = r"C:\Freelancing_MiniProj_01\module_c_output.xlsx"
YEAR = 2025
cols = ["fleet_no", "schedule_no", "trip_no", "ticket_no",
        "passenger_count", "total_ticket_amount"]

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
df["total_ticket_amount"] = pd.to_numeric(df["total_ticket_amount"], errors="coerce")
df["ticket_no"] = df["ticket_no"].str.strip()
df = df[df["passenger_count"].notna()].copy()

# trip key = same as Modules A and B
df["trip_id"] = pd.factorize(df["date"] + "|" + df["fleet_no"] + "|"
                             + df["schedule_no"] + "|" + df["trip_no"])[0]

# ---------- 3. Per-trip values ----------
trip = df.groupby("trip_id").agg(date=("date", "first"),
                                 pax=("passenger_count", "sum"),
                                 rev=("total_ticket_amount", "sum"))

# valid transaction = distinct ticket_no within a trip with at least 1 passenger in total
pair = df.groupby(["trip_id", "ticket_no"])["passenger_count"].sum()
valid = pair[pair > 0]
trip["c3"] = valid.groupby(level=0).size().reindex(trip.index).fillna(0)
trip["c4"] = trip["pax"] / trip["c3"].replace(0, np.nan)

dates = sorted(trip["date"].unique())
day_cols = [f"Day {i+1} ({d})" for i, d in enumerate(dates)]

# ---------- 4. Checks ----------
print("\n=== CHECKS ===")
print(f"Total passengers (C1 summed): {trip['pax'].sum():,.0f} (Modules A/B: 8,470,592)")
print(f"Trips: {len(trip):,} (Modules A/B: 105,150)")
print(f"Valid transactions: {int(trip['c3'].sum()):,}")
print(f"Trips with no valid transaction (C4 blank): {(trip['c3'] == 0).sum():,}")

# ---------- 5. Summary table ----------
stats = [
    ("C1 Total passengers per trip", "Trips counted", lambda t: len(t)),
    ("", "Average per trip", lambda t: t["pax"].mean()),
    ("", "Median per trip", lambda t: t["pax"].median()),
    ("", "Max per trip", lambda t: t["pax"].max()),
    ("C2 Revenue per trip", "Average per trip", lambda t: t["rev"].mean()),
    ("", "Median per trip", lambda t: t["rev"].median()),
    ("C3 Ticket transactions per trip", "Average per trip", lambda t: t["c3"].mean()),
    ("", "Median per trip", lambda t: t["c3"].median()),
    ("C4 Average passengers per transaction", "Passengers ÷ valid transactions",
     lambda t: t["pax"].sum() / t["c3"].sum()),
]

rows = []
for kpi, stat, fn in stats:
    vals = [fn(trip[trip["date"] == d]) for d in dates] + [fn(trip)]
    rows.append([kpi, stat] + vals)
summary = pd.DataFrame(rows, columns=["KPI", "Statistic"] + day_cols + ["7-day summary"])

# ---------- 6. Write ----------
with pd.ExcelWriter(out) as w:
    pd.DataFrame([["Module C: Trip-wise Performance"]]).to_excel(
        w, sheet_name="Module C - Summary", startrow=0, header=False, index=False)
    summary.round(2).to_excel(w, sheet_name="Module C - Summary", startrow=2, index=False)

    ws = w.sheets["Module C - Summary"]
    ws.column_dimensions["A"].width = 40
    ws.column_dimensions["B"].width = 34
    for col in "CDEFGHIJ":
        ws.column_dimensions[col].width = 20

print("\nSaved", out)