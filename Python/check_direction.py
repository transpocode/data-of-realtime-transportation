import pandas as pd, glob, os, re

folder = r"C:\Freelancing_MiniProj_01\cleaned datasets"
YEAR = 2025
cols = ["depot_code", "fleet_no", "schedule_no", "trip_no",
        "direction", "time", "passenger_count"]

frames = []
for f in sorted(glob.glob(os.path.join(folder, "*.csv"))):
    m = re.search(r"_(\d{2})_(\d{2})\.csv$", os.path.basename(f))
    d = pd.read_csv(f, usecols=cols, dtype=str)
    d["date"] = f"{YEAR}-{m.group(2)}-{m.group(1)}"      # day_month
    frames.append(d)
    print("Loaded", os.path.basename(f), len(d))
df = pd.concat(frames, ignore_index=True)

# clean
t = df["time"].str.strip()
t = t.where(t.str.count(":") != 1, t + ":00")
df["secs"] = pd.to_timedelta(t, errors="coerce").dt.total_seconds()
df["passenger_count"] = pd.to_numeric(df["passenger_count"], errors="coerce")
df["depot_code"] = df["depot_code"].str.strip().str.upper()
df["direction"] = df["direction"].fillna("NA").str.strip().str.upper()
df = df.dropna(subset=["secs", "passenger_count"])

print("\nDirection values:")
print(df["direction"].value_counts())

base = (df["date"] + "|" + df["fleet_no"] + "|" + df["schedule_no"] + "|" + df["trip_no"])
df["k_base"] = base
df["k_dir"] = base + "|" + df["direction"]

def per_trip(key):
    g = df.groupby(["depot_code", key]).agg(
        pax=("passenger_count", "sum"),
        t_min=("secs", "min"),
        t_max=("secs", "max"))
    g["span_hrs"] = (g["t_max"] - g["t_min"]) / 3600
    return g

b, d = per_trip("k_base"), per_trip("k_dir")

print("\n=== Part 1: network-wide ===")
for name, g in [("Base key (Module A)", b), ("Base key + direction", d)]:
    print(f"{name:24s} trips: {len(g):>8,} | avg pax/trip: {g['pax'].sum()/len(g):7.2f}"
          f" | trips > 4 hrs: {(g['span_hrs'] > 4).mean()*100:5.2f}%")

print("\n=== Part 2: per depot ===")
out = pd.DataFrame({
    "trips_base": b.groupby("depot_code").size(),
    "trips_dir": d.groupby("depot_code").size(),
    "pax": b.groupby("depot_code")["pax"].sum(),
})
out["avg_pax_base"] = (out["pax"] / out["trips_base"]).round(2)
out["avg_pax_dir"] = (out["pax"] / out["trips_dir"]).round(2)
print(out.drop(columns="pax").to_string())