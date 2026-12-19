import pandas as pd, glob, os, re

folder = r"C:\Freelancing_MiniProj_01\cleaned datasets"
out = r"C:\Freelancing_MiniProj_01\module_d_output.xlsx"
YEAR = 2025
TOP_N = 50
LIMIT = 1_048_000
cols = ["from_stage", "to_stage", "source", "destination",
        "passenger_count", "direction"]

def clean_text(s):
    s = s.fillna("").str.replace(r"\s+", " ", regex=True)
    s = s.str.strip().str.upper()
    return s.where(s != "", "(blank)")

def clean_stage(s):
    s = s.fillna("").str.strip()
    num = pd.to_numeric(s, errors="coerce")
    whole = num.notna() & (num == num.round())
    res = s.copy()
    res[whole] = num[whole].astype("int64").astype(str)
    return res.where(res != "", "(blank)")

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
df["source"] = clean_text(df["source"])
df["destination"] = clean_text(df["destination"])
df["from_stage"] = clean_stage(df["from_stage"])
df["to_stage"] = clean_stage(df["to_stage"])
# drop rows with no direction, but only if they carry no passengers
no_dir = (df["direction"] == "(blank)") & (df["passenger_count"] == 0)
print("Dropped rows with blank direction and 0 passengers:",
      f"{no_dir.sum():,}")
df = df[~no_dir].copy()

dates = sorted(df["date"].unique())
day_cols = [f"Day {i+1} ({d})" for i, d in enumerate(dates)]
tot_pax = df["passenger_count"].sum()

# ---------- 3. Stop name for each direction + stage ----------
def stop_map(stage_col, name_col, label):
    keys = ["direction", stage_col]
    t = (df.groupby(keys + [name_col]).size()
           .reset_index(name="n")
           .sort_values("n", ascending=False))
    multi = (t.groupby(keys).size() > 1).sum()
    print(f"{label}: stages with more than one stop name: {multi:,}")
    return t.drop_duplicates(keys)[keys + [name_col]]

from_names = stop_map("from_stage", "source", "from stage")
to_names = stop_map("to_stage", "destination", "to stage")

# ---------- 4. Build the blocks ----------
def num(s):
    return pd.to_numeric(s, errors="coerce")

def day_table(keys):
    g = (df.groupby(keys + ["date"])["passenger_count"].sum()
           .unstack("date").reindex(columns=dates).fillna(0))
    g.columns = day_cols
    g["7-day total"] = g.sum(axis=1)
    return g.reset_index()

def sort_by(t, stage_cols):
    t = t.copy()
    sort_cols = ["direction"]
    for i, c in enumerate(stage_cols):
        t[f"_k{i}"] = num(t[c])
        sort_cols.append(f"_k{i}")
    t = t.sort_values(sort_cols, na_position="last")
    return t.drop(columns=[c for c in t.columns if c.startswith("_k")])

# D1: boarding volume by from_stage
d1 = day_table(["direction", "from_stage"])
d1 = d1.merge(from_names, on=["direction", "from_stage"], how="left")
d1 = sort_by(d1, ["from_stage"])
d1 = d1[["direction", "from_stage", "source"] + day_cols + ["7-day total"]]
d1.columns = ["Direction", "From stage", "From stop (source)"] \
    + day_cols + ["7-day total"]

# D2: destination volume by to_stage
d2 = day_table(["direction", "to_stage"])
d2 = d2.merge(to_names, on=["direction", "to_stage"], how="left")
d2 = sort_by(d2, ["to_stage"])
d2 = d2[["direction", "to_stage", "destination"] + day_cols + ["7-day total"]]
d2.columns = ["Direction", "To stage", "To stop (destination)"] \
    + day_cols + ["7-day total"]

# D3: origin-destination flow, with a "Destination known" column
d3 = day_table(["direction", "from_stage", "to_stage"])
d3 = d3.merge(from_names, on=["direction", "from_stage"], how="left")
d3 = d3.merge(to_names, on=["direction", "to_stage"], how="left")
d3 = sort_by(d3, ["from_stage", "to_stage"])
d3["known"] = (d3["to_stage"] != "(blank)").map({True: "Yes", False: "No"})
d3 = d3[["direction", "from_stage", "source", "to_stage", "destination",
         "known"] + day_cols + ["7-day total"]]
d3.columns = ["Direction", "From stage", "From stop", "To stage", "To stop",
              "Destination known"] + day_cols + ["7-day total"]

# D4: top pairs across the network (blank-destination pairs kept in)
d4 = d3.sort_values("7-day total", ascending=False).head(TOP_N).copy()
d4.insert(0, "Rank", range(1, len(d4) + 1))
d4["Share of all passengers (%)"] = d4["7-day total"] / tot_pax * 100
d4 = d4[["Rank", "Direction", "From stage", "From stop", "To stage",
         "To stop", "7-day total", "Share of all passengers (%)"]]
d4 = d4.rename(columns={"7-day total": "7-day passengers"})

# ---------- 5. Checks ----------
print("\n=== CHECKS ===")
print(f"Rows: {len(df):,} | passengers: {tot_pax:,.0f} (expected 8,470,592)")
for name, t in [("D1", d1), ("D2", d2), ("D3", d3)]:
    print(f"{name}: {len(t):,} rows | passengers "
          f"{t['7-day total'].sum():,.0f}")
    if len(t) > LIMIT:
        raise ValueError(name + " is too long for one Excel sheet")
unk = d3[d3["Destination known"] == "No"]
print(f"D3 pairs with blank destination: {len(unk):,} | passengers "
      f"{unk['7-day total'].sum():,.0f}")
print(f"D4 pairs with blank destination: "
      f"{(d4['To stage'] == '(blank)').sum()} of {len(d4)}")

# ---------- 6. Write four sheets ----------
sheets = [
    ("D1 Boarding", "D1 Boarding passenger volume (by from_stage)", d1,
     {"A": 22, "B": 12, "C": 34}, 18),
    ("D2 Destination", "D2 Destination passenger volume (by to_stage)", d2,
     {"A": 22, "B": 12, "C": 34}, 18),
    ("D3 OD flow", "D3 Origin-destination passenger flow", d3,
     {"A": 22, "B": 12, "C": 34, "D": 12, "E": 34, "F": 20}, 18),
    ("D4 Top 50", f"D4 Top {TOP_N} passenger movement pairs", d4,
     {"A": 8, "B": 22, "C": 12, "D": 34, "E": 12, "F": 34,
      "G": 18, "H": 26}, 18),
]

with pd.ExcelWriter(out) as w:
    for name, title, t, widths, default in sheets:
        t.round(2).to_excel(w, sheet_name=name, startrow=2, index=False)
        ws = w.sheets[name]
        ws["A1"] = title
        ws.freeze_panes = "A4"
        ws.auto_filter.ref = ws.dimensions.replace("A1", "A3")
        for i in range(1, len(t.columns) + 1):
            letter = ws.cell(row=3, column=i).column_letter
            ws.column_dimensions[letter].width = widths.get(letter, default)

print("\nSaved", out)