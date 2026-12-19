import pandas as pd, glob, os, re

folder = r"C:\Freelancing_MiniProj_01\cleaned datasets"
YEAR = 2025
cols = ["fleet_no", "schedule_no", "trip_no", "ticket_no", "ticket_type", "passenger_count"]

frames = []
for f in sorted(glob.glob(os.path.join(folder, "*.csv"))):
    m = re.search(r"_(\d{2})_(\d{2})\.csv$", os.path.basename(f))
    d = pd.read_csv(f, usecols=cols, dtype=str)
    d["date"] = f"{YEAR}-{m.group(2)}-{m.group(1)}"      # day_month
    frames.append(d)
    print("Loaded", os.path.basename(f), len(d))
df = pd.concat(frames, ignore_index=True)
del frames

df["passenger_count"] = pd.to_numeric(df["passenger_count"], errors="coerce")
df = df[df["passenger_count"].notna()].copy()
df["ticket_no"] = df["ticket_no"].str.strip()
df["ticket_type"] = df["ticket_type"].fillna("(blank)").str.strip().str.upper()

# trip key = same as Modules A and B
df["trip_id"] = pd.factorize(df["date"] + "|" + df["fleet_no"] + "|"
                             + df["schedule_no"] + "|" + df["trip_no"])[0]

print("\nTotal rows:", f"{len(df):,}", "| passengers:", f"{df['passenger_count'].sum():,.0f}")
print("Trips:", f"{df.loc[df['trip_id'] >= 0, 'trip_id'].nunique():,}")

# ---------- 1. Blank and zero rows ----------
blank = df["ticket_no"].isna() | (df["ticket_no"] == "")
print("\n=== 1. Blank / zero rows ===")
print("Rows with blank ticket_no:", f"{blank.sum():,}",
      "| passengers on them:", f"{df.loc[blank, 'passenger_count'].sum():,.0f}")
print("Rows with passenger_count = 0:", f"{(df['passenger_count'] == 0).sum():,}")
print("Rows with passenger_count < 0:", f"{(df['passenger_count'] < 0).sum():,}")

# ---------- 2. Rows vs distinct tickets ----------
ok = df[~blank]
pair = ok.groupby(["trip_id", "ticket_no"]).agg(
    rows=("passenger_count", "size"),
    pax=("passenger_count", "sum"),
    types=("ticket_type", "nunique"))
print("\n=== 2. Rows vs distinct tickets (within a trip) ===")
print("Rows (non-blank ticket_no):", f"{len(ok):,}")
print("Distinct (trip, ticket_no):", f"{len(pair):,}")
print("Tickets spanning more than 1 row:", f"{(pair['rows'] > 1).sum():,}",
      f"({(pair['rows'] > 1).mean() * 100:.2f}%)")
print("Rows per ticket:")
print(pair["rows"].value_counts().sort_index().head(10).to_string())

# ---------- 3. Reuse of ticket numbers ----------
print("\n=== 3. Reuse of ticket_no across trips ===")
print("Distinct ticket_no overall:", f"{ok['ticket_no'].nunique():,}")
print("Distinct (trip, ticket_no):", f"{len(pair):,}")

# ---------- 4. Per-trip preview ----------
n_trips = ok["trip_id"].nunique()
print("\n=== 4. Per-trip preview (C3 and C4) ===")
print(f"Avg rows per trip: {len(ok) / n_trips:.2f}")
print(f"Avg distinct tickets per trip: {len(pair) / n_trips:.2f}")
print(f"Passengers per distinct ticket: {pair['pax'].sum() / len(pair):.3f}")
print(f"Passengers per row: {ok['passenger_count'].sum() / len(ok):.3f}")
print("Tickets with 0 passengers in total:", f"{(pair['pax'] == 0).sum():,}")

# ---------- 5. ticket_type ----------
print("\n=== 5. ticket_type ===")
tt = df.groupby("ticket_type").agg(
    rows=("passenger_count", "size"),
    passengers=("passenger_count", "sum"),
    zero_pax_rows=("passenger_count", lambda s: (s == 0).sum()))
print("Distinct ticket_type values:", len(tt))
print(tt.sort_values("rows", ascending=False).head(30).to_string())
print("\nTickets carrying more than one ticket_type:", f"{(pair['types'] > 1).sum():,}")