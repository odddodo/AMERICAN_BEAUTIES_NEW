# BUILD — folder structure and ordered tasks

Operational companion to `MARKET_BODY.md` (invariants, architecture) and `PART_HEAD.md`
(head spec). This file says **where files live** and **what to do in what order**.

Outcome of executing this file: two working resolver components (`chest`, `head`), each with
its dataset and CSV, sharing one engine and one set of shared reference files.

---

## 1. Folder structure

```
market-body/
├─ README.md                    one screen: what this is, where to start
├─ spec/
│  ├─ MARKET_BODY.md            master spec — invariants, architecture, storytelling
│  ├─ BUILD.md                  this file
│  ├─ PART_HEAD.md
│  └─ PART_<limb>.md            one per part, added as built
├─ shared/
│  ├─ denominator.csv           year, nominal_gdp, cpi, population
│  ├─ events.csv                event, type, start, end, key_date, source, window
│  ├─ domains.csv               key, lo, hi          (frozen — I12)
│  ├─ sigma_tables.csv          key, window, mu, sigma, n   (window-matched σ — I11)
│  └─ colors.csv                key, r, g, b
├─ lib/
│  └─ bodylib.py                the engine — one copy, imported by every part
├─ parts/
│  ├─ chest/
│  │  ├─ part_chest_dataset.xlsx
│  │  ├─ part_chest.csv
│  │  ├─ part_chest_monthly.csv
│  │  └─ part_chest_gh.py
│  └─ head/
│     ├─ part_head_dataset.xlsx
│     ├─ part_head.csv
│     ├─ part_head_monthly.csv
│     └─ part_head_gh.py
├─ scripts/
│  ├─ fetch_fred.py             one FRED series → tidy frame
│  ├─ build_part.py             raw series → part_<name>_dataset.xlsx
│  ├─ export_csv.py             xlsx → part_<name>.csv  (+ _monthly)
│  ├─ compute_domains.py        full history → shared/domains.csv
│  ├─ compute_sigma_tables.py   rolling changes per window length → shared/sigma_tables.csv
│  ├─ export_snapshot.py        window → snapshots/snapshot_<name>.json
│  └─ validate.py               Rhino-free resolver check (acceptance tests)
├─ snapshots/
│  └─ snapshot_<name>.json      window exports for the storytelling handoff
└─ archive/
   ├─ CLAUDE.md                 chest build log (historical)
   ├─ METHOD.md                 superseded by MARKET_BODY.md
   ├─ CLAUDE_PATCH.md           superseded
   └─ legacy/                   original-named files, kept for provenance
```

**Rules.** `shared/` is written by `compute_domains.py` and by hand, never by a part build.
`lib/bodylib.py` is the only place engine logic lives — if a fix is made per-part, it is in
the wrong file. `archive/` is read-only history; nothing imports from it.

**Windows note.** Grasshopper path inputs must be **absolute** paths including the filename,
set to **Item** access (see master spec §2.7). Keep the repo root path free of spaces if
possible; if not, always quote paths in scripts.

---

## 2. Migration map (existing files → new layout)

| Current | Destination | Action |
|---|---|---|
| `US_Chest_Dataset.xlsx` | `parts/chest/part_chest_dataset.xlsx` | move + rename |
| `chest_data.csv` | `parts/chest/part_chest.csv` | move + rename + **re-header** (§3) |
| `chest_data_monthly.csv` | `parts/chest/part_chest_monthly.csv` | move + rename + re-header |
| `chest_torso_ghpython.py` | `archive/legacy/` | superseded by `part_chest_gh.py` |
| `validate_core.py` | `scripts/validate.py` | move; extend with the new acceptance tests |
| `CLAUDE.md`, `METHOD.md`, `CLAUDE_PATCH.md` | `archive/` | move |

Copy, verify, then remove originals — do not move-and-hope. The xlsx in particular has the
`styles.xml` fragility documented in the master spec.

---

## 3. CSV column mapping (chest)

The chest CSV predates the schema in master spec §1.5. Re-header it:

| Old column | New column |
|---|---|
| `year` | `period` |
| `labor_util` | `seg_labor` |
| `m2_gdp` | `seg_shoulders` |
| `m2_growth` | `seg_heart` |
| `inflation_dec_yoy` | `seg_waist` |
| `debt_gdp` | `seg_hips` |
| `confidence` | `confidence` |
| — | `part_total` — **leave blank** (see below) |

**`part_total` is meaningful only for limbs.** In a limb, segments are components of one
quantity and sum to the limb's volume, so the total and the shares are real. In the chest and
the head, segments measure different *kinds* of thing — labour utilisation plus money-to-GDP
plus inflation sums to nothing. Both parts therefore carry a blank `part_total` and no
`seg_*_share` columns. Any reconciliation check should skip parts whose `part_total` is
blank.

Values themselves do **not** change in this step. Only headers and column order.

---

## 4. Shared files — what goes in them

**`denominator.csv`** — extract from the existing chest workbook (`Annual` columns: year,
nominal GDP, CPI, population). It already holds these; this step just publishes them where
every part can divide by the same numbers. Population is currently sparse — leave blanks.

**`events.csv`** — currently embedded in two places: the `Events` sheet of the chest workbook
and a hard-coded `EVENTS` list inside the chest component. Publish one CSV and **delete the
hard-coded list**; drift between the two is a real failure mode.

**`domains.csv`** — computed by `compute_domains.py` from each series' full history plus ~5 %
headroom, then **frozen** (I12). Provisional chest values, to be replaced by computed ones
and logged against them:
```
chest.labor        lo  74    hi 100      # 1933 utilisation ≈ 75
chest.shoulders    lo  35    hi  95      # M2/GDP, 2020 peak
chest.heart        lo −15    hi  30      # M2 growth YoY, signed
chest.waist        lo −12    hi  20      # Dec YoY inflation, signed
chest.hips         lo  15    hi 135      # gross debt/GDP
```
Head provisional values are in `PART_HEAD.md` §5. **Signed domains stay signed** — do not
shift `heart`, `waist` or `head.neck` to make everything positive; the zero crossing is the
information.

**`colors.csv`** — chest hues from master spec §2.6 (grandfathered five), head red family
from `PART_HEAD.md` §2.

---

## 5. Ordered tasks

Each is independently testable. Do not start the next until the previous passes.

**T1 — Scaffold and migrate.** Create the tree in §1; execute the migration map in §2;
re-header the chest CSVs per §3. *Check:* the old chest component, pointed at the re-headered
CSV, still fails only on the renamed columns — i.e. nothing else broke.

**T2 — Publish shared files.** Build `denominator.csv` and `events.csv` per §4. *Check:*
`events.csv` contains every entry that was in the hard-coded `EVENTS` list, and the workbook's
`Events` sheet reconciles with it row for row.

**T3 — Extract `lib/bodylib.py`.** *(spec amended — see §5b before writing this)* Lift `load_series`, `resolve`, `window`, `slope_std` from
the existing chest component unchanged; add `standardise` (z-score vs the series' own history)
and `normalise` (frozen-domain 0–1) and `emit` (keys/values/flags assembly) per master spec
§2.3 and §2.5. *Check:* a script that imports `bodylib` and reproduces the **old** chest
numbers for 1980 and 2008.75 exactly — extraction must be behaviour-preserving before
anything new is added.

**T4 — Compute and freeze `domains.csv`.** Run `compute_domains.py` over the chest series.
Log computed vs provisional (§4). *Check:* large disagreements are investigated as parsing or
units errors, not accepted as surprising economics.

**T4b — Build the window-matched sigma tables.** For each series and each supported window
length w ∈ {1mo, 3mo, 6mo, 1y, 2y, 3y}, compute μ and σ of *all* historical changes of that
length, and cache to `shared/sigma_tables.csv` (`key, window, mu, sigma, n`). Required by I11.
*Check:* σ grows with w — if it does not, the rolling-change computation is wrong. A 1-month
and a 3-year change of equal economic significance must yield comparable sigma values.

**T5 — Chest resolver: `parts/chest/part_chest_gh.py`.** Config block plus a `bodylib` call.
Emits `keys`, `values`, `flags`, `segments`, `json` per master spec §2.4. This **replaces**
the five hand-tuned `taper_sens` constants with frozen domains plus z-scored sigma — the
migration the master spec flags as deliberate. *Check (acceptance):* re-run the reference
years 1928, 1934, 1980, 2008 and the 2008 pre/post split. The *shape story* must survive the
change — 1980's waist still the widest segment, 2008.75 still a collapsing waist and a
maximum-taper hips. Numeric values will differ; the narrative must not. If it does, the
migration is wrong, not the reference.

**T6 — Head data.** Execute `PART_HEAD.md` §6 tasks A–D: pull `FEDFUNDS`, `VIXCLS`, `AAA`,
`BAA`, `GS10`, `TB3MS`; compute `jaw = BAA − AAA` and `neck = GS10 − TB3MS`; build
`part_head_dataset.xlsx`; export `part_head.csv`; extend `domains.csv` with the four head
keys. *Check:* every segment's coverage matches the verified data walls in `PART_HEAD.md` §4
— crown from 1954, eyes from 1990, jaw from 1919, neck from 1953. If a series appears to
start earlier than stated, something is wrong with the parse.

**T7 — Head resolver: `parts/head/part_head_gh.py`.** Config block plus a `bodylib` call.
Leave `part_total` blank (§3). *Check (acceptance):* the four windows in `PART_HEAD.md` §6-F.
The decisive one is **2019** — neck negative while eyes stay low.

**T8 — Snapshot exporter.** A script writing `snapshots/snapshot_<name>.json` in the format
of master spec §3.1, for handing a window to an AI reader. *Check:* export the dot-com window
(1999–2002) and confirm it is self-describing — someone with only that file and
`MARKET_BODY.md` can read it.

**T9 — Rhino verification.** Load both components in Grasshopper, wire absolute paths at Item
access, confirm `keys`/`values` arrive as parallel lists and `flags` aligns to `segments`.
Geometry is downstream and out of scope.

---

## 5b. Spec amendments (apply to both resolvers)

Four changes were made to `MARKET_BODY.md` after the first renders. They alter component
behaviour and must be implemented in `bodylib.py`, not per part.

**A. Window-matched sigma (I11).** `sigma` z-scores the change against the distribution of
that series' historical changes **of the same window length**, read from
`shared/sigma_tables.csv` (task T4b). A single fixed-length σ would saturate every long window
at maximum taper. Unsupported window lengths interpolate between the nearest two table rows
and flag `approx`.

**B. Width is the level at `end` (I13).** Not a window mean. Over a range the mean describes no
actual moment — the same error the December-inflation convention exists to avoid. `width`
becomes a point property; `taper` alone carries the span.

**C. Thickness decouples from the display window (I13).** Volatility is computed over a
**fixed trailing period** — `TRAIL_YEARS 10` — regardless of `start`/`end`. Rationale: with a
one-month window `slope_std` sees about two points, and a standard deviation on two points is
noise. Fewer than `MIN_OBS 24` observations → equal thickness for the part, every segment
flagged `thin`. Thickness is a property of the era, not of the slice being viewed.

**D. New flag value `thin`,** joining `data|interp|sparse|clamp`. Flags are per segment and may
now carry more than one value; emit as a comma-joined string.

**Window guidance to enforce.** Reject or warn on windows under one month (only market-priced
series update daily — the chest would be frozen by construction). Default window one year. For
spans over three years, the correct output is a **strip**: N bodies at successive sub-windows,
not one averaged body (I14). Add a `strip_n` input, default 1; when `strip_n > 1`, divide
`start`→`end` into N equal sub-windows and emit N resolutions, keys suffixed `.f0`, `.f1`, …

**Snapshot exporter must record `window`, `resolution` and per-part `scale`/`height`.** Neither
is recoverable from geometry, and a reader who lacks them will misread tapers and cross-part
widths. This is not optional metadata; it is what makes a snapshot self-describing.

## 6. Definition of done

- Both resolvers emit the §2.2 key set with no `None` values — unmeasured segments carry a
  flag, never a fabricated number.
- `bodylib.py` is the only file containing engine logic; both parts are config-plus-call.
- `domains.csv` is frozen and committed; nothing recomputes it at render time.
- No hard-coded event list survives anywhere in the codebase.
- `scripts/validate.py` runs Rhino-free and passes every acceptance check in T3, T4b, T5, T6, T7.
- Sigma is window-matched: the same economic event at 1-month and 1-year windows yields
  comparable sigma, and no window length saturates at the clamp for ordinary moves.
- Thickness is stable when only `start`/`end` change — it must not move with the display
  window (I13-C).
- A window under one month warns; a window over three years suggests `strip_n`.
- The chest's pre-migration narrative for 1980 and 2008 is reproduced by the post-migration
  resolver.

## 7. Guardrails for this build

- **Behaviour-preserving first, improvement second.** T3 must reproduce old numbers before T5
  changes them. Doing both at once makes any discrepancy undiagnosable.
- **Never fabricate to fill a gap** (I4). Blank plus flag.
- **Do not depend on Excel formula evaluation** — read literal cells with `openpyxl`, compute
  in Python. `recalc.py`/LibreOffice does not work on this machine.
- **`openpyxl.save()` can corrupt `xl/styles.xml`.** If a later `load_workbook()` throws
  `IndexError`, apply the zip-level `xfId` remap; it is cosmetic, the data is fine.
- **Verify, then delete.** Every migration step copies first.
