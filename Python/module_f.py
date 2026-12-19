import pandas as pd, glob, os, re

folder = r"C:\Freelancing_MiniProj_01\cleaned datasets"
out = r"C:\Freelancing_MiniProj_01\module_f_output.xlsx"
YEAR = 2025
cols = ["time", "passenger_count", "operating_days"]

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

t = df["time"].str.strip()
t = t.where(t.str.count(":") != 1, t + ":00")
secs = pd.to_timedelta(t, errors="coerce").dt.total_seconds()
df["hour"] = secs // 3600                     # ticket issue hour, 0 to 23

dates = sorted(df["date"].unique())
day_cols = [f"Day {i+1} ({d})" for i, d in enumerate(dates)]
day_names = [pd.Timestamp(d).day_name() for d in dates]
tot_pax = df["passenger_count"].sum()

# ---------- 3. F1: daily passenger demand ----------
daily = df.groupby("date")["passenger_count"].sum().reindex(dates)
f1 = pd.DataFrame(
    [["Day of week"] + day_names + [""],
     ["Passengers"] + list(daily.values) + [daily.sum()]],
    columns=["KPI"] + day_cols + ["7-day summary"])

# ---------- 4. F2: hourly passenger demand ----------
valid = df[df["hour"].notna()].copy()
valid["hour"] = valid["hour"].astype(int)
h = (valid.groupby(["hour", "date"])["passenger_count"].sum()
          .unstack("date").reindex(index=range(24), columns=dates)
          .fillna(0))
h.columns = day_cols
h["7-day total"] = h.sum(axis=1)

def label(x):
    return f"{x:02d}:00 to {x:02d}:59"

f2 = h.copy()
f2["Share of 7-day (%)"] = f2["7-day total"] / f2["7-day total"].sum() * 100
f2.insert(0, "Hour (ticket issue time)", [label(i) for i in f2.index])
f2 = f2.reset_index(drop=True)
f2.loc[len(f2)] = ["Total"] + list(h.sum().values) + [100.0]

# ---------- 5. F3: peak-hour ridership ----------
peak_idx = h.idxmax()
peak_pax = h.max()
peak_pct = peak_pax / h.sum() * 100
f3 = pd.DataFrame(
    [["Peak hour (ticket issue time)"] + [label(i) for i in peak_idx],
     ["Peak-hour passengers"] + list(peak_pax.values),
     ["Peak hour as % of day"] + list(peak_pct.values)],
    columns=["KPI"] + day_cols + ["7-day summary"])

# ---------- 6. F4: weekday vs weekend ----------
is_wkend = pd.Series([pd.Timestamp(d).dayofweek >= 5 for d in dates],
                     index=dates)
wk_tot = daily[~is_wkend].sum()
we_tot = daily[is_wkend].sum()
wk_n, we_n = int((~is_wkend).sum()), int(is_wkend.sum())
wk_avg, we_avg = wk_tot / wk_n, we_tot / we_n
f4 = pd.DataFrame(
    [["Weekday (Mon to Fri)", wk_n, wk_tot, wk_avg],
     ["Weekend (Sat, Sun)", we_n, we_tot, we_avg],
     ["Weekend vs weekday, average per day (% difference)", "", "",
      (we_avg / wk_avg - 1) * 100]],
    columns=["Day type", "Days", "Total passengers", "Average per day"])

# ---------- 7. Checks ----------
print("\n=== CHECKS ===")
print(f"Passengers: {tot_pax:,.0f} (expected 8,470,592)")
print(f"F1 total: {daily.sum():,.0f} | F2 total: {h['7-day total'].sum():,.0f}"
      f" | F4 total: {wk_tot + we_tot:,.0f}")
bad = df[df["hour"].isna()]
print(f"Rows with unreadable time (left out of F2/F3): {len(bad):,} | "
      f"passengers {bad['passenger_count'].sum():,.0f}")
print("\nDay of week from the file date vs operating_days in the data:")
for d, n in zip(dates, day_names):
    s = df.loc[df["date"] == d, "operating_days"].fillna("(blank)")
    top = s.str.strip().value_counts().head(3)
    print(f"  {d} ({n}): " + ", ".join(f"{k} [{v:,}]"
                                       for k, v in top.items()))

# ---------- 8. Write one sheet ----------
sheet = "Module F"
with pd.ExcelWriter(out) as w:
    pd.DataFrame([["Module F: Temporal Passenger Demand"]]).to_excel(
        w, sheet_name=sheet, startrow=0, header=False, index=False)
    row = 2
    blocks = [
        ("F1 Daily passenger demand", f1),
        ("F2 Hourly passenger demand (by ticket issue time)", f2),
        ("F3 Peak-hour ridership (by ticket issue time)", f3),
        ("F4 Weekday vs weekend ridership", f4),
    ]
    for title, t in blocks:
        pd.DataFrame([[title]]).to_excel(
            w, sheet_name=sheet, startrow=row, header=False, index=False)
        t.round(2).to_excel(w, sheet_name=sheet, startrow=row + 1,
                            index=False)
        row += len(t) + 4
    ws = w.sheets[sheet]
    ws.column_dimensions["A"].width = 48
    for letter in "BCDEFGHIJ":
        ws.column_dimensions[letter].width = 22

print("\nSaved", out)