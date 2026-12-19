import pandas as pd, glob, os

folder = r"C:\Freelancing_MiniProj_01\cleaned datasets"
out = r"C:\Freelancing_MiniProj_01\direction_and_stops.xlsx"
LIMIT = 1_048_000
cols = ["depot_code", "direction", "Trip_Origin",
        "Trip_Destination", "passenger_count"]

# ---------- 1. Load ----------
frames = []
for f in sorted(glob.glob(os.path.join(folder, "*.csv"))):
    d = pd.read_csv(f, usecols=cols, dtype=str)
    frames.append(d)
    print("Loaded", os.path.basename(f), len(d))
df = pd.concat(frames, ignore_index=True)
del frames

df["passenger_count"] = pd.to_numeric(df["passenger_count"], errors="coerce")
df = df[df["passenger_count"].notna()].copy()

# ---------- 2. Clean ----------
def clean_text(s):
    s = s.fillna("").str.replace(r"\s+", " ", regex=True)
    s = s.str.strip().str.upper()
    return s.where(s != "", "(blank)")

df["depot_code"] = clean_text(df["depot_code"])
df["Trip_Origin"] = clean_text(df["Trip_Origin"])
df["Trip_Destination"] = clean_text(df["Trip_Destination"])

# direction stays exactly as in the data; only blanks are labelled
df["direction"] = df["direction"].fillna("")
blank = df["direction"].str.strip() == ""
df.loc[blank, "direction"] = "(blank)"

# ---------- 3. Build the two tables ----------
def build(keys, names):
    t = df.groupby(keys)["passenger_count"].sum().reset_index()
    t.columns = names + ["Passengers"]
    t = t.sort_values(["depot_code", "Passengers"],
                      ascending=[True, False])
    return t.reset_index(drop=True)

t_dir = build(["depot_code", "direction"],
              ["depot_code", "Direction (as in data)"])
t_od = build(["depot_code", "Trip_Origin", "Trip_Destination"],
             ["depot_code", "Trip_Origin", "Trip_Destination"])

# ---------- 4. Checks ----------
print("\n=== CHECKS ===")
print("Rows:", f"{len(df):,}", "(expected 7,340,025)")
print("Distinct depot codes:", df["depot_code"].nunique(), "(expected 33)")
for name, t in [("Direction table", t_dir), ("Origin-destination table", t_od)]:
    print(name + ":", f"{len(t):,}", "rows | passengers",
          f"{t['Passengers'].sum():,.0f}", "(expected 8,470,592)")
same = (t_od["Trip_Origin"] == t_od["Trip_Destination"]).sum()
print("Origin = destination rows (kept):", f"{same:,}")

# ---------- 5. Write ----------
too_big = len(t_dir) > LIMIT or len(t_od) > LIMIT
if too_big:
    t_dir.to_csv(out.replace(".xlsx", "_direction.csv"), index=False)
    t_od.to_csv(out.replace(".xlsx", "_origin_destination.csv"), index=False)
    print("\nA table is too large for one Excel sheet. Saved as CSV files.")
else:
    sheet = "Direction and stops"
    with pd.ExcelWriter(out) as w:
        t_dir.to_excel(w, sheet_name=sheet, startcol=0, index=False)
        t_od.to_excel(w, sheet_name=sheet, startcol=4, index=False)
        ws = w.sheets[sheet]
        widths = {"A": 12, "B": 28, "C": 14, "D": 4,
                  "E": 12, "F": 36, "G": 36, "H": 14}
        for letter, width in widths.items():
            ws.column_dimensions[letter].width = width
    print("\nSaved", out)