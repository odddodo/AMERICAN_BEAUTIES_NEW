# PATCH to CLAUDE.md — build the CSV without LibreOffice

Apply this. It supersedes **Tasks A and B** in `CLAUDE.md` and resolves the `recalc.py`
failure. The workbook is fine — do not "repair" it.

## What went wrong (so you don't repeat it)
- `recalc.py` failed for **environment** reasons, not data reasons: it needs **LibreOffice**
  (not installed / not on PATH) and **Python ≥ 3.9** (the `'ABCMeta' object is not
  subscriptable` error is a 3.8 type-hint incompatibility in `soffice.py`).
- The `styles.xml` / `cellStyleXfs` / `xfId` investigation is a **false lead**. That
  "missing named-style" pattern is a harmless openpyxl artifact, not corruption.
- You never needed formula evaluation for this pipeline at all.

## STOP doing these
1. **Stop patching `styles.xml` / `xfId`.** Revert every such edit.
2. If `US_Chest_Dataset.xlsx` was modified while investigating, **restore the pristine
   copy** (re-download it) before running anything below.
3. Do **not** run `find /` or hunt for `soffice`/`recalc.py`. (`find /` scans the whole
   disk and times out on Windows.)

## DO this instead — one script does Tasks A + B
Save as `build_chest_csv.py` in the folder with the workbook and run with `python`
(needs `openpyxl` and `pandas`; internet for the FRED pull).

```python
# build_chest_csv.py — fill M2 from FRED, write chest_data.csv. No LibreOffice, no recalc.
import openpyxl, pandas as pd

XLSX = "US_Chest_Dataset.xlsx"
wb = openpyxl.load_workbook(XLSX)      # NOT data_only: the input cells are literal numbers
ws = wb["Annual"]

# Annual columns: A1 year · B2 nominal GDP · G7 unemployment · H8 M2 · I9 gross debt · J10 inflation(Dec YoY)
raw = {}
for r in range(4, ws.max_row + 1):
    y = ws.cell(r, 1).value
    if isinstance(y, (int, float)):
        raw[int(y)] = {"row": r, "gdp": ws.cell(r,2).value, "unemp": ws.cell(r,7).value,
                       "m2": ws.cell(r,8).value, "debt": ws.cell(r,9).value,
                       "infl": ws.cell(r,10).value}

# --- Task A: nominal M2 from FRED (M2SL), December value each year, 1959+ ---
m2 = pd.read_csv("https://fred.stlouisfed.org/graph/fredgraph.csv?id=M2SL")
m2.columns = ["date", "val"]
m2["date"] = pd.to_datetime(m2["date"])
m2["val"]  = pd.to_numeric(m2["val"], errors="coerce")
for _, rw in m2[m2["date"].dt.month == 12].iterrows():
    y = int(rw["date"].year)
    if y in raw and pd.notna(rw["val"]):
        raw[y]["m2"] = float(rw["val"])
        ws.cell(raw[y]["row"], 8).value = float(rw["val"])   # write M2 back into the workbook
wb.save(XLSX)   # workbook now carries M2; its ratio formulas recalc when opened in Excel/LibreOffice

# --- Task B: compute the five torso series in Python and write the CSV the component reads ---
num = lambda x: x if isinstance(x, (int, float)) else None
out = []
for y in sorted(raw):
    d = raw[y]
    gdp, unemp, m2v, debt, infl = (num(d["gdp"]), num(d["unemp"]),
                                   num(d["m2"]), num(d["debt"]), num(d["infl"]))
    pm2 = num(raw.get(y - 1, {}).get("m2"))
    out.append([y,
        round(100 - unemp, 3)           if unemp is not None else "",
        round(m2v / gdp * 100, 3)       if (m2v and gdp)  else "",
        round((m2v / pm2 - 1) * 100, 3) if (m2v and pm2)  else "",   # true YoY only (needs adjacent year)
        infl                            if infl  is not None else "",
        round(debt / gdp * 100, 3)      if (debt and gdp) else ""])

pd.DataFrame(out, columns=["year","labor_util","m2_gdp","m2_growth",
                           "inflation_dec_yoy","debt_gdp"]).to_csv("chest_data.csv", index=False)
print("done: M2 filled, chest_data.csv written -", len(out), "rows")
```

## Why this is correct
- The **raw input** cells (GDP, unemployment, M2, debt, inflation) are literal numbers, so
  `openpyxl` reads them directly — `data_only` and formula evaluation are irrelevant.
- The five torso series are just ratios and a year-over-year change, so they're computed in
  **Python**. Excel formulas never need to run.
- `chest_data.csv` is the only file the Grasshopper component reads. The `.xlsx` is the
  human-facing source of truth; it was saved with `fullCalcOnLoad`, so its blue formula
  columns recalc automatically the first time it's opened in Excel or LibreOffice.

## Verify (print a few rows after running)
- `1980` → `labor_util 92.8`, `m2_gdp ≈ 56.0`, `debt_gdp 31.8`
- `2008` → `debt_gdp 68.1`, `inflation_dec_yoy 0.1`
- `m2_growth` should now be populated continuously from ~1960 onward (it was blank before).
If those match, Tasks A + B are done — proceed to Task C (expose `flags`) in `CLAUDE.md`.

## About recalc.py (for later, not now)
`recalc.py` is only a convenience for caching Excel formula results, and it's the wrong
dependency here. If you want it for other spreadsheet work later: install LibreOffice and
run it under Python ≥ 3.9. This project never requires it.
