# Economic "Chest" → Grasshopper Torso — Project Brief & Instructions

This file is the handoff. It summarises what was built and why, then gives exact,
ordered tasks. Read it fully before touching the files.

---

## 1. The idea (what we're building)

A visualisation that renders the state of the US economy in a given year (or date)
as an anthropomorphic **"torso"** built from stacked trapezoids. It is the "chest" of a
larger "market-body" model, where tradeable asset classes (stocks, bonds, real estate,
commodities…) are the *limbs* and the macro vital-signs are the *chest*.

The chest has **five vertical segments** (top → bottom):

| Segment    | Drives it            | Metric (column)        | Colour (RGB)      |
|------------|----------------------|------------------------|-------------------|
| Labor (top)| labour utilisation   | `labor_util`           | 87,196,163 teal   |
| Shoulders  | money vs output      | `m2_gdp`               | 107,163,224 blue  |
| Heart      | pace of money creation| `m2_growth`           | 232,119,162 pink  |
| Waist      | inflation            | `inflation_dec_yoy`    | 239,159,39 amber  |
| Hips       | fiscal leverage      | `debt_gdp`             | 140,132,224 purple|

Each segment encodes **three independent statistical moments** in its geometry:

- **WIDTH  = level**       (the value that year)
- **TAPER  = tendency**    (slope over an adaptive time window; flares *wider toward the
  bottom* = rising, narrows toward the bottom = falling)
- **THICKNESS = volatility** (dispersion over the window; relative, apportioned within a
  *fixed total height* so torsos stay comparable across years)

Discontinuities between segments (the bottom width of one ≠ the top width of the next)
are **intentional** — they mark that these are genuinely different measures, not one
smooth body.

### Key design decisions (do not silently reverse these)
- **Ratios, never raw nominal dollars.** $97B (1928) vs $14.7T (2008) is meaningless;
  their `/GDP` ratios are not. Everything the torso uses is already a ratio or a rate.
- **Inflation is stored as December year-over-year**, not annual average — deliberately,
  because the 2008 case proved the annual average (+3.8%) hides the intra-year collapse
  (Dec YoY 0.1%). The Dec value shows where the year *ended*.
- **Real GDP is chained 2012 dollars** (the vintage the full series came in), not 2017.
- **Velocity = GDP/M2 = 1/(M2/GDP)** — reciprocal of the shoulders. Reference only,
  NEVER a separate segment (it would be definitionally correlated).
- **Gross debt/GDP (chest) ≠ publicly-held Treasuries (the bond limb).** Don't double-count.
- **Provenance over completeness.** Do not fabricate numbers from memory. Every value
  traces to a source; gaps stay blank and get flagged, not guessed.

---

## 2. Files

- **`US_Chest_Dataset.xlsx`** — the source of truth. Sheets:
  - `README` — conventions, colour legend, encoding map.
  - `Annual` — one row per year 1900–2025. Yellow columns = raw inputs, blue = guarded
    `ISNUMBER()` formulas that auto-compute ratios the moment inputs are filled. This is
    where you add data.
  - `Event_Monthly` — monthly rows inside event windows (2008 & 2020 populated; 1929
    skeleton). Where an annual average lies, fine resolution lives here.
  - `Events` — consensus event chronology (NBER recessions, crises, policy breaks).
    Drives the adaptive window.
  - `Sources`, `Formulas` — every series' provenance and every conversion.
- **`chest_data.csv`** — the flat interface the GH component reads. Columns:
  `year, labor_util, m2_gdp, m2_growth, inflation_dec_yoy, debt_gdp, confidence`.
  **Re-export this from the workbook whenever you change data** (see task B).
- **`chest_torso_ghpython.py`** — the Grasshopper Python component. Reads the CSV,
  interpolates for any year, computes tendency & volatility over the adaptive window,
  builds the 5 trapezoids as Rhino surfaces + curves + colours.

---

## 3. Data status (what's filled, what's not)

Continuous **1929–2021** (parsed from BEA / U.S. Treasury / BLS): `labor_util`,
`inflation_dec_yoy`, `debt_gdp`, plus nominal & real GDP in the workbook. Three of the
five torso segments are dense.

**Sparse — the one real gap:** `m2_gdp` (shoulders) and `m2_growth` (heart) exist only at
~8 anchor years, because M2 could not be cleanly pulled in the previous environment. The
component handles this by interpolating and tagging those segments `sparse`/`clamp` at
runtime. **Task A fixes this properly.**

### Interpolation-flag semantics (how the component "understands" gaps)
The CSV carries **measured values only; a blank means "not measured."** The component's
`_interp()` returns a flag per segment per query:
- `data`   — exact year present (measured)
- `interp` — linearly interpolated between adjacent measured years (gap ≤ 2 yr)
- `sparse` — interpolated across a gap > 2 yr (unreliable, e.g. M2 today)
- `clamp`  — beyond the series' first/last measured year
These already print in the `info` output. **Task C** exposes them as a structured list so
Grasshopper can branch on them (e.g. render `sparse`/`clamp` segments dashed or dimmed).

---

## 4. Encoding spec (authoritative — the component must match this)

Segment order top→bottom and width functions (level → px):
```
labor      width = (labor_util - 70) * 3.6      min 8
shoulders  width = 34 + m2_gdp   * 1.05         min 10
heart      width = 20 + m2_growth* 4.0          min 12
waist      width = 30 + inflation* 4.0          min 14
hips       width = 22 + debt_gdp * 1.05         min 12
```
Taper (px):  `taper = clamp(taper_sens * slope, -16, +16)`, with
`taper_sens = [labor 3.0, shoulders 6.0, heart 2.0, waist 2.0, hips 2.0]`,
`slope` = least-squares slope of the series over the window. `topW = width - taper/2`,
`botW = width + taper/2` (slope > 0 ⇒ bottom wider ⇒ rising).

Thickness: `MIN_H = 20`, `TOTAL_H = 170`.
`height_i = MIN_H + (vol_i / Σvol) * (TOTAL_H - 5*MIN_H)`, where `vol_i` = std-dev of the
series over the window. If Σvol = 0, equal heights.

Adaptive window (years): `w = clamp(W_MIN + W_K*d, W_MIN, W_MAX)` with
`W_MIN=3, W_MAX=13, W_K=0.6`, and `d` = distance in years to the nearest event in the
embedded `EVENTS` list (mirror of the `Events` sheet). Tendency and volatility are both
computed over `[year - w/2, year + w/2]`.

These constants were hand-tuned to reproduce the reference diagrams; Task D re-tunes them
against the now-complete data.

---

## 5. Tasks (in order)

**Status as of 2026-07-22: A–E done, verified working in Rhino 7 GH. Only F (open-ended
Rhino scrubbing/QA) remains. See §8 for the full session log, gotchas, and new files.**

### A. Fill M2 from FRED (highest value — unlocks shoulders + heart)  ✅ DONE
FRED serves clean CSVs. Run this on the user's machine (it has internet + pandas):
```python
import pandas as pd, openpyxl
def fred(series):
    df = pd.read_csv("https://fred.stlouisfed.org/graph/fredgraph.csv?id=" + series)
    df.columns = ["date", "value"]
    df["date"] = pd.to_datetime(df["date"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    return df
m2 = fred("M2SL")                       # nominal M2, $B, monthly, from 1959
dec = (m2[m2["date"].dt.month == 12]     # December value each year (matches the Dec convention)
         .assign(year=lambda d: d["date"].dt.year)
         .set_index("year")["value"])
# write dec[year] into the Annual sheet column H (M2 $B) for 1959+; keep the pre-1959
# Friedman-Schwartz anchors already there. M2/GDP and M2-growth are formulas — they
# recompute automatically. Sanity-check anchors: 1980≈1600, 2008≈8190, 2020≈19100.
```
Optional, same pattern: `CPIAUCSL` (CPI index → fills the CPI column, lets annual-average
inflation be derived) and `POPTHM` (population → per-capita). Mark FRED-sourced rows
confidence `H`; keep pre-1959 M2 as `L`.
After filling, **run the recalc step** (task B) so the formulas evaluate.

### B. Re-export the CSV after any data change  ✅ DONE
```bash
python /path/to/skills/xlsx/scripts/recalc.py US_Chest_Dataset.xlsx   # evaluate formulas
```
Then export the flat CSV (year, labor_util, m2_gdp, m2_growth, inflation_dec_yoy,
debt_gdp, confidence) reading the workbook with `openpyxl(..., data_only=True)` from the
`Annual` sheet columns: year=A, inflation=J, m2_gdp=L, m2_growth=M, labor_util=N,
debt_gdp=O, confidence=S. Write blanks for empty cells (do **not** write 0).

### C. Expose flags as a component output  ✅ DONE
The component computes `flg` (list of 5 flags) internally and only prints them in `info`.
Add an output param `flags` and assign the `flg` list to it, so Grasshopper can branch on
per-segment reliability (e.g. dim/dash `sparse` and `clamp` segments). Two lines.

### D. Tune the encoding constants  ✅ DONE (validated only — see §8, no reference diagrams available this session)
With M2 filled, re-tune `taper_sens[]` and the window constants (`W_MIN/W_MAX/W_K`) until
the geometry matches the reference torsos for the known years (1928, 1934, 1980, 2008 and
the 2008 pre/post split). Validate the pure-Python core (interp / slope / std / widths)
in a standalone script against `chest_data.csv` before touching Rhino — that's how the
current logic was checked (2008.75 should give a collapsing waist and a +16 hips taper).

### E. Monthly override near events  ✅ DONE
When the requested `year` falls inside an event window (see the `Events` sheet), read
`Event_Monthly` instead of interpolating the annual series, so the pre/post-event torsos
are exact rather than smoothed. Fractional year → month (e.g. 2008.70 ≈ Sep 2008).
Note: monthly M2/GDP & debt/GDP need a quarterly-GDP-interpolated denominator — flag it.

### F. Test the actual Rhino geometry  ⏳ IN PROGRESS (works in Rhino 7, per §8)
The pure-Python logic is validated; the RhinoCommon calls (`Brep.CreatePlanarBreps`,
`Plane.PointAt`, colour output → Custom Preview) are not. Load the component in Rhino 8
GHPython, wire `year` (Number Slider, 1929–2021, floats allowed), `csv` (file path),
`scale`, optional `plane`; wire `col` into a Custom Preview `C`. Confirm the five stacked
trapezoids build and colour correctly, then scrub the slider.

---

## 6. Component I/O (current)
Inputs: `year` (float), `csv` (str path, required — full path to `chest_data.csv`),
`csv_monthly` (str path, optional — full path to `chest_data_monthly.csv`; enables Task E's
monthly override near events), `scale` (float, default 1), `plane` (Plane, optional →
World XY). Outputs: `srf` (5 surfaces), `crv` (5 outlines), `col` (5 colours), `info` (text
readout), `flags` (5 reliability flags, parallel to `srf`/`col`: `data|interp|sparse|clamp`).
GHPython-compatible (no f-strings; RhinoCommon geometry). Confirmed working in **Rhino 7**.

**Both `csv` and `csv_monthly` must be literal file paths, not file contents, and must
include the filename** (not just the containing folder) — e.g.
`C:\...\claude_code_input\chest_data.csv`. Feeding the component a Panel that holds the
CSV's *text* (rather than its path) fails with `open()` trying to open a filename made of
the header row; feeding it a folder fails with an "Access denied" `IOException` (opening a
directory as a file). Set the `csv`/`csv_monthly` inputs to **Item** access so a
multi-line Panel can't silently collapse to line 0.

## 7. Guardrails
- Never fabricate data; blank + flag beats a plausible guess.
- Keep the December convention and 2012$ real base unless you convert the whole column.
- Don't let velocity or any reciprocal become its own segment.
- Keep total torso height fixed (comparable frame); thickness is *relative* volatility.
- Re-export the CSV after every workbook edit, or the component reads stale data.

---

## 8. Session log — 2026-07-22 (Tasks A–E completed)

### What changed
- **`US_Chest_Dataset.xlsx`** — `Annual!H` (M2 $B) filled 1959–2025 from FRED `M2SL`
  (December value/year), confidence marked `H`, source noted in column T. Pre-1959
  Friedman-Schwartz anchors untouched. `Event_Monthly` filled for the 2007-09 Great
  Recession and 2020 COVID windows: M2 (`F`, FRED `M2SL` monthly direct), M2 growth YoY
  (`G`, computed from monthly M2SL, since same-month-prior-year isn't a row in this sparse
  sheet so it's a literal value with source noted, not a cross-cell formula), gross debt
  (`H`, FRED `GFDEBTN`, quarterly, **linearly interpolated to month** — flagged in the
  Notes column), GDP (`I`, FRED `GDP`, quarterly SAAR, **linearly interpolated to month**
  — also flagged). The 1929 skeleton rows in `Event_Monthly` were **not** touched — no
  clean FRED/monthly source for that far back; still needs the Petrosky-Nadeau & Zhang
  fill the sheet itself calls for.
- **`chest_data.csv`** — regenerated straight from `Annual`'s raw input columns using the
  same formulas as the sheet's own blue cells (`labor_util=100-unemployment`,
  `m2_gdp=M2/GDP*100`, `m2_growth=(M2/M2_prevYear-1)*100`, `debt_gdp=debt/GDP*100`) —
  computed in Python, not read from Excel's cached formula results (see gotcha below for
  why). `m2_gdp`/`m2_growth` now populated continuously from ~1960 on, previously only ~8
  anchor years.
- **`chest_data_monthly.csv`** (new file) — same 5 series + `confidence`, keyed by
  `year_frac` (e.g. `2008.6667` ≈ Sep 2008) instead of integer `year`, one row per
  populated `Event_Monthly` row. This is what `csv_monthly` points at.
- **`chest_torso_ghpython.py`**:
  - Added `flags` output (Task C) — two-line change, `flags = flg` after the per-segment
    loop.
  - Added `csv_monthly` input and monthly-override logic (Task E): loads
    `chest_data_monthly.csv` if wired, splits its fractional-year keys into contiguous
    blocks (gap > 0.5 yr starts a new block — this is how the 2008 and 2020 windows stay
    separate from each other and from the annual fallback), and if the query `year` falls
    inside a block's `[min,max]`, uses **that block's own points** (not the annual
    adaptive window) for both level and slope/vol. Falls back to annual data automatically
    outside any block, or if `csv_monthly` isn't wired.
- **`validate_core.py`** (new file) — Rhino-free copy of the `_interp`/`_slope_std`/width
  logic, reads `chest_data.csv` + `chest_data_monthly.csv` directly. Confirms 2008.75 gives
  a **collapsing waist (taper ≈ -10.4)** and **hips taper clamped to +16** — the concrete
  acceptance check the brief names for Task D/E. Re-run with `python validate_core.py`
  whenever constants change; no Rhino needed.

### Gotchas hit this session (don't repeat the investigation)
- **No internet/pandas/openpyxl in the default `python` on this machine** — installed via
  `pip install openpyxl pandas` (network access works fine despite an initial flaky DNS
  blip; don't waste time re-diagnosing that).
- **`recalc.py` (the xlsx skill's LibreOffice-based recalculator) does not work in this
  environment**: LibreOffice isn't installed, and separately `office/soffice.py` uses
  `collections.abc.Iterable[str]`, which requires Python ≥3.9 (this machine's default
  `python` is 3.7.3) — fails with `TypeError: 'ABCMeta' object is not subscriptable`.
  **Don't rely on it here.** Instead: raw input cells (GDP, unemployment, M2, debt,
  inflation) are literal numbers, so read them directly with `openpyxl` and compute the
  ratio/YoY columns in Python — this is exactly what `chest_data.csv`'s export script does
  now. The `Annual`/`Event_Monthly` sheets' own blue formula cells still work fine when the
  file is opened in real Excel (which recalculates on open); they just can't be read back
  as cached values by a script in this environment.
- **`openpyxl.save()` on this workbook triggers a real (if narrow) compaction bug**: it can
  rewrite `xl/styles.xml`'s `cellStyleXfs` table to fewer entries than `cellStyles`'
  `xfId` references expect (e.g. `Comma`/`Currency`/`Percent` pointing at index 15-19 when
  only 6 entries exist post-save). Confirmed **no actual cell uses those named styles**
  (every `cellXfs` entry references `xfId=0`/Normal only), so it's cosmetic, but it still
  makes `openpyxl.load_workbook()` throw `IndexError: list index out of range` on
  **any** subsequent load — not just `data_only=True`. Fix applied: a zip-level patch of
  `xl/styles.xml` remapping those `xfId`s down to where the actual Comma/Currency/Percent
  `xf` entries already sit (1-4, not 15-19) — no data or visible formatting touched. If
  this recurs after another `openpyxl.save()`, same fix: check `cellStyles`' `xfId`s
  against the actual `cellStyleXfs` count and remap, don't rebuild the file from scratch.
- **Grasshopper wiring** (Rhino 7 confirmed working): the `csv`/`csv_monthly` inputs must
  be literal path strings *with the filename*, set to Item access. A Panel holding the
  CSV's text (not its path) fails by trying to `open()` a filename made of the header row;
  a folder-only path fails with an `IOException` "access denied" (opening a directory).

