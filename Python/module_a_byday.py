import pandas as pd

src = r"C:\Freelancing_MiniProj_01\module_a_consolidated.csv"
out = r"C:\Freelancing_MiniProj_01\module_a_by_day.xlsx"

df = pd.read_csv(src, usecols=["route_service_type", "passenger_count", "date", "trip_key"])

dates = sorted(df["date"].unique())
labels = {d: f"Day {i+1} ({d})" for i, d in enumerate(dates)}
day_cols = list(labels.values())

# ---------- Table 1: KPIs as rows (all services combined) ----------
tot = df.groupby("date")["passenger_count"].sum()
trips = df.groupby("date")["trip_key"].nunique()

t1 = pd.DataFrame(index=["Total route ridership", "Avg daily ridership",
                         "Avg passengers per trip"],
                  columns=day_cols + ["7-day summary"], dtype=float)
for d in dates:
    t1.loc["Total route ridership", labels[d]] = tot[d]
    t1.loc["Avg passengers per trip", labels[d]] = tot[d] / trips[d]
t1.loc["Total route ridership", "7-day summary"] = tot.sum()
t1.loc["Avg daily ridership", "7-day summary"] = tot.mean()
t1.loc["Avg passengers per trip", "7-day summary"] = tot.sum() / trips.sum()
t1.index.name = "KPIs"

# ---------- Table 2: per service type (share % and daily variation) ----------
g = (df.groupby(["route_service_type", "date"])["passenger_count"]
       .sum().unstack("date")[dates])

share = g / g.sum() * 100
t2 = share.rename(columns=labels)
t2.columns = [c + " share %" for c in t2.columns]
t2["Overall share %"] = g.sum(axis=1) / g.sum().sum() * 100
t2["Avg daily"] = g.mean(axis=1)
t2["Std dev"] = g.std(axis=1)
t2["CV %"] = t2["Std dev"] / t2["Avg daily"] * 100
t2.index.name = "Service type"

# ---------- Write both to one sheet ----------
with pd.ExcelWriter(out) as w:
    pd.DataFrame([["Module A: Routewise passenger demand"]]).to_excel(
        w, sheet_name="Module A", startrow=0, header=False, index=False)
    t1.round(2).to_excel(w, sheet_name="Module A", startrow=2)
    start2 = 2 + len(t1) + 3
    pd.DataFrame([["Share and daily variation by service type"]]).to_excel(
        w, sheet_name="Module A", startrow=start2 - 1, header=False, index=False)
    t2.round(2).to_excel(w, sheet_name="Module A", startrow=start2)
print("Saved", out)