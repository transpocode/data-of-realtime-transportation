import pandas as pd, glob, os, re

folder = r"C:\Freelancing_MiniProj_01\cleaned datasets"
out = r"C:\Freelancing_MiniProj_01\module_e_output.xlsx"
YEAR = 2025
cols = ["passenger_amount", "luggage_amount", "total_ticket_amount",
        "passenger_count", "payment_type"]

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
money = ["passenger_amount", "luggage_amount", "total_ticket_amount"]
for c in money + ["passenger_count"]:
    df[c] = pd.to_numeric(df[c], errors="coerce")

print("\nBlank or non-numeric values:")
for c in money + ["passenger_count"]:
    print(f"  {c}: {df[c].isna().sum():,}")

df = df[df["passenger_count"].notna()].copy()
df[money] = df[money].fillna(0)

pt = df["payment_type"].fillna("").str.replace(r"\s+", " ", regex=True)
pt = pt.str.strip().str.upper()
df["payment_type"] = pt.where(pt != "", "(blank)")

dates = sorted(df["date"].unique())
day_cols = [f"Day {i+1} ({d})" for i, d in enumerate(dates)]

# ---------- 3. Block 1: E1 to E4 ----------
daily = df.groupby("date")[money + ["passenger_count"]].sum().reindex(dates)
tot = daily.sum()

rows = {
    "E1 Total ticket revenue": ("total_ticket_amount", None),
    "E2 Passenger revenue": ("passenger_amount", None),
    "E3 Luggage revenue": ("luggage_amount", None),
}
b1 = pd.DataFrame(columns=["KPI"] + day_cols + ["7-day summary"])
for name, (c, _) in rows.items():
    b1.loc[len(b1)] = [name] + list(daily[c]) + [tot[c]]
e4_days = daily["total_ticket_amount"] / daily["passenger_count"]
e4_tot = tot["total_ticket_amount"] / tot["passenger_count"]
b1.loc[len(b1)] = ["E4 Average revenue per passenger"] \
    + list(e4_days) + [e4_tot]

# ---------- 4. Block 2: E5 payment-type contribution ----------
rev = (df.groupby(["payment_type", "date"])["total_ticket_amount"].sum()
         .unstack("date").reindex(columns=dates).fillna(0))
share = rev.div(daily["total_ticket_amount"], axis=1) * 100
share["7-day"] = rev.sum(axis=1) / tot["total_ticket_amount"] * 100
share = share.sort_values("7-day", ascending=False)
share.columns = day_cols + ["7-day summary"]
share.index.name = "Payment type"
b2 = share.reset_index()
total_row = ["Total"] + list(share.sum().values)
b2.loc[len(b2)] = total_row

# ---------- 5. Checks ----------
print("\n=== CHECKS ===")
print(f"Passengers: {tot['passenger_count']:,.0f} (expected 8,470,592)")
print(f"E1 total ticket revenue: {tot['total_ticket_amount']:,.2f}")
print(f"E2 passenger revenue:    {tot['passenger_amount']:,.2f}")
print(f"E3 luggage revenue:      {tot['luggage_amount']:,.2f}")
gap = tot["total_ticket_amount"] - tot["passenger_amount"] \
    - tot["luggage_amount"]
print(f"E1 - (E2 + E3): {gap:,.2f} "
      f"({gap / tot['total_ticket_amount'] * 100:.3f}% of E1)")
diff = (df["total_ticket_amount"] - df["passenger_amount"]
        - df["luggage_amount"]).abs() > 0.01
print(f"Rows where E1 differs from E2 + E3: {diff.sum():,}")
print("\nPayment types (revenue):")
print(rev.sum(axis=1).sort_values(ascending=False)
        .map("{:,.2f}".format).to_string())
print("\nE5 total per day (should be 100):",
      [round(x, 2) for x in share.sum().values])

# ---------- 6. Write one sheet ----------
sheet = "Module E"
with pd.ExcelWriter(out) as w:
    pd.DataFrame([["Module E: Revenue and Fare Performance"]]).to_excel(
        w, sheet_name=sheet, startrow=0, header=False, index=False)
    pd.DataFrame([["E1 to E4: revenue KPIs"]]).to_excel(
        w, sheet_name=sheet, startrow=2, header=False, index=False)
    b1.round(2).to_excel(w, sheet_name=sheet, startrow=3, index=False)
    start2 = 3 + len(b1) + 4
    pd.DataFrame([["E5 Payment-type revenue contribution (%)"]]).to_excel(
        w, sheet_name=sheet, startrow=start2 - 1,
        header=False, index=False)
    b2.round(2).to_excel(w, sheet_name=sheet, startrow=start2, index=False)

    ws = w.sheets[sheet]
    ws.column_dimensions["A"].width = 40
    for letter in "BCDEFGHI":
        ws.column_dimensions[letter].width = 20

print("\nSaved", out)