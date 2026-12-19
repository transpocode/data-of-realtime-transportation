import pandas as pd, glob, os, re

folder = r"C:\Freelancing_MiniProj_01\cleaned datasets"
out_folder = r"C:\Freelancing_MiniProj_01"
YEAR = 2025
cols = ["route_service_type", "passenger_count", "time", "trip_no", "fleet_no", "schedule_no"]

def date_from_name(path):
    m = re.search(r"_(\d{2})_(\d{2})\.csv$", os.path.basename(path))
    if not m:
        raise ValueError("No date found in file name: " + path)
    day, month = int(m.group(1)), int(m.group(2))      # day_month
    return pd.Timestamp(year=YEAR, month=month, day=day).date()

# ---------- 1. Load ----------
files = sorted(glob.glob(os.path.join(folder, "*.csv")))
print("Files found:", len(files))

frames = []
for f in files:
    d = pd.read_csv(f, usecols=cols, dtype=str)
    d["source_file"] = os.path.basename(f)
    d["date"] = date_from_name(f)
    frames.append(d)
    print("Loaded", os.path.basename(f), len(d))

df = pd.concat(frames, ignore_index=True)

# ---------- 2. Clean ----------
t = df["time"].str.strip()
t = t.where(t.str.count(":") != 1, t + ":00")          # "04:05" -> "04:05:00"
df["time"] = pd.to_timedelta(t, errors="coerce")        # time of day
print("Unparsed times:", df["time"].isna().sum())

df["passenger_count"] = pd.to_numeric(df["passenger_count"], errors="coerce")
df["route_service_type"] = df["route_service_type"].str.strip().str.upper()

before = len(df)
df = df.dropna(subset=["time", "passenger_count"])
print("Rows dropped as blank/invalid:", before - len(df))

df["trip_key"] = (df["date"].astype(str) + "|" + df["fleet_no"] + "|"
                  + df["schedule_no"] + "|" + df["trip_no"])

# ---------- 3. Coverage check ----------
cov = df.groupby("date").agg(rows=("time", "size"),
                             first=("time", "min"),
                             last=("time", "max"))
print("\nCoverage per date (a 'last' time far before late night = truncated data):")
print(cov)

# ---------- 4. KPIs ----------
daily = (df.groupby(["route_service_type", "date"])["passenger_count"]
           .sum().reset_index())

kpi = df.groupby("route_service_type").agg(
    total_ridership=("passenger_count", "sum"),
    trips=("trip_key", "nunique"),
    days=("date", "nunique"),
)
kpi["avg_daily_ridership"] = kpi.total_ridership / kpi.days
kpi["avg_pax_per_trip"] = kpi.total_ridership / kpi.trips
kpi["share_pct"] = kpi.total_ridership / kpi.total_ridership.sum() * 100

var = daily.groupby("route_service_type")["passenger_count"].agg(["std", "mean", "min", "max"])
kpi["daily_std"] = var["std"]
kpi["daily_cv_pct"] = var["std"] / var["mean"] * 100
kpi["daily_min"] = var["min"]
kpi["daily_max"] = var["max"]

kpi = kpi.round(2).reset_index()
print("\n", kpi.to_string(index=False))

# ---------- 5. Save ----------
df.to_csv(os.path.join(out_folder, "module_a_consolidated.csv"), index=False)
with pd.ExcelWriter(os.path.join(out_folder, "module_a_kpi.xlsx")) as w:
    kpi.to_excel(w, sheet_name="KPI", index=False)
    daily.to_excel(w, sheet_name="daily_totals", index=False)
    cov.reset_index().astype(str).to_excel(w, sheet_name="coverage", index=False)
print("\nSaved module_a_consolidated.csv and module_a_kpi.xlsx")