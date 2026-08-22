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

**Status as of 2026-07-23: T1–T8 done, `scripts/validate.py` passes all 24 checks. Only T9
(Rhino GUI wiring) remains — that one needs a human at Grasshopper. See §8 for the session
log: what was built, two real findings worth knowing before continuing, and how to run the
Rhino step.**

**T1 — Scaffold and migrate.** ✅ DONE (kept, not deleted — see §8) Create the tree in §1;
execute the migration map in §2; re-header the chest CSVs per §3. *Check:* the old chest
component, pointed at the re-headered CSV, still fails only on the renamed columns — i.e.
nothing else broke.

**T2 — Publish shared files.** ✅ DONE (found & fixed real drift — see §8) Build
`denominator.csv` and `events.csv` per §4. *Check:*
`events.csv` contains every entry that was in the hard-coded `EVENTS` list, and the workbook's
`Events` sheet reconciles with it row for row.

**T3 — Extract `lib/bodylib.py`.** ✅ DONE — exact reproduction confirmed. Lift `load_series`, `resolve`, `window`, `slope_std` from
the existing chest component unchanged; add `standardise` (z-score vs the series' own history)
and `normalise` (frozen-domain 0–1) and `emit` (keys/values/flags assembly) per master spec
§2.3 and §2.5. *Check:* a script that imports `bodylib` and reproduces the **old** chest
numbers for 1980 and 2008.75 exactly — extraction must be behaviour-preserving before
anything new is added.

**T4 — Compute and freeze `domains.csv`.** ✅ DONE (chest.heart/shoulders drift is sparse
pre-1959 M2 data, not a bug — see §8) Run `compute_domains.py` over the chest series.
Log computed vs provisional (§4). *Check:* large disagreements are investigated as parsing or
units errors, not accepted as surprising economics.

**T5 — Chest resolver: `parts/chest/part_chest_gh.py`.** ✅ DONE — all 3 narrative checks
pass. Config block plus a `bodylib` call.
Emits `keys`, `values`, `flags`, `segments`, `json` per master spec §2.4. This **replaces**
the five hand-tuned `taper_sens` constants with frozen domains plus z-scored sigma — the
migration the master spec flags as deliberate. *Check (acceptance):* re-run the reference
years 1928, 1934, 1980, 2008 and the 2008 pre/post split. The *shape story* must survive the
change — 1980's waist still the widest segment, 2008.75 still a collapsing waist and a
maximum-taper hips. Numeric values will differ; the narrative must not. If it does, the
migration is wrong, not the reference.

**T6 — Head data.** ✅ DONE — all 4 data walls match exactly (see §8 for a design deviation
worth knowing). Execute `PART_HEAD.md` §6 tasks A–D: pull `FEDFUNDS`, `VIXCLS`, `AAA`,
`BAA`, `GS10`, `TB3MS`; compute `jaw = BAA − AAA` and `neck = GS10 − TB3MS`; build
`part_head_dataset.xlsx`; export `part_head.csv`; extend `domains.csv` with the four head
keys. *Check:* every segment's coverage matches the verified data walls in `PART_HEAD.md` §4
— crown from 1954, eyes from 1990, jaw from 1919, neck from 1953. If a series appears to
start earlier than stated, something is wrong with the parse.

**T7 — Head resolver: `parts/head/part_head_gh.py`.** ✅ DONE — all 4 windows pass. Config
block plus a `bodylib` call.
Leave `part_total` blank (§3). *Check (acceptance):* the four windows in `PART_HEAD.md` §6-F.
The decisive one is **2019** — neck negative while eyes stay low.

**T8 — Snapshot exporter.** ✅ DONE. A script writing `snapshots/snapshot_<name>.json` in the format
of master spec §3.1, for handing a window to an AI reader. *Check:* export the dot-com window
(1999–2002) and confirm it is self-describing — someone with only that file and
`MARKET_BODY.md` can read it.

**T9 — Rhino verification.** ⏳ NOT STARTED — needs a human at Grasshopper (see §8). Load
both components in Grasshopper, wire absolute paths at Item access, confirm `keys`/`values`
arrive as parallel lists and `flags` aligns to `segments`. Geometry is downstream and out of
scope.

---

## 6. Definition of done

- Both resolvers emit the §2.2 key set with no `None` values — unmeasured segments carry a
  flag, never a fabricated number.
- `bodylib.py` is the only file containing engine logic; both parts are config-plus-call.
- `domains.csv` is frozen and committed; nothing recomputes it at render time.
- No hard-coded event list survives anywhere in the codebase.
- `scripts/validate.py` runs Rhino-free and passes every acceptance check in T3, T5, T6, T7.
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

## 8. Session log — 2026-07-23 (T1–T8 completed)

### What changed
- **`market-body/` tree created** under `AMERICAN_BEAUTIES/`, per §1. The old
  `claude_code_input/` folder was **not deleted** — the user asked for an archive instead of
  removal, so a full verified byte-identical snapshot lives at
  `archive/claude_code_input_snapshot/`, and the live `claude_code_input/` folder is also
  untouched. Nothing from the old build was lost or removed anywhere.
- **`shared/denominator.csv`, `shared/events.csv`, `shared/colors.csv`, `shared/domains.csv`**
  built from `parts/chest/part_chest_dataset.xlsx`'s `Annual`/`Events` sheets.
- **Real drift found and fixed (T2):** the old hard-coded `EVENTS` list (19 anchors, in
  `archive/legacy/chest_torso_ghpython.py`) had **8 recession anchors with no corresponding
  row in the workbook's `Events` sheet** — 1937-38, 1945, 1948-49, 1953-54, 1957-58, 1960-61,
  1969-70, 1990-91. These are standard NBER recession dates, added to the `Events` sheet and
  `events.csv` (source noted `NBER`) so the two stop silently disagreeing. Full reconciliation
  confirmed programmatically after the fix (all 19 old anchors now match an `events.csv`-derived
  point within 0.15yr).
- **`lib/bodylib.py`** — `load_series`/`resolve`/`window`/`slope_std`/`blocks` lifted from the
  old chest component; `standardise`/`normalise`/`emit`/`load_domains`/`load_events` added new.
  T3's check (reproduce old 1980 and 2008.75 numbers exactly) passes bit-for-bit.
- **`shared/domains.csv` frozen (T4)** from full history (annual + monthly) via
  `scripts/compute_domains.py`. `chest.heart`'s computed low (-4.05) is much tighter than the
  -15 provisional guess — **this is sparse pre-1959 M2 data, not a bug**: the actual 1930-33
  monetary contraction isn't in the computed range because we don't have annual M2 values for
  1930-32 (still blank, per the original chest build's known gap), not because the contraction
  didn't happen.
- **`parts/chest/part_chest_gh.py` (T5)** — resolver takes an explicit `[start,end]` range
  (not a point + adaptive window), z-scores `change` against a history built by sliding a
  same-length window across the segment's own full annual record, and normalises against the
  frozen domains. Monthly event-window override (Task E precedent) preserved: if both `start`
  and `end` fall inside the same contiguous block of `part_chest_monthly.csv`, that block's own
  points are used instead of the annual series. All three T5 acceptance checks pass: 1980
  waist still widest, 2008 post-Lehman waist sigma negative (collapsing), hips taper near max.
- **`parts/head/part_head_dataset.xlsx` + `part_head.csv` (T6)** — pulled `FEDFUNDS`, `VIXCLS`,
  `AAA`, `BAA`, `GS10`, `TB3MS` from FRED. **Deliberate deviation from the generic per-part
  file pattern, documented in the workbook's own `README` sheet:** the head's `Event_Monthly`
  sheet holds *every* month (1291 rows, 1919–2026), not an event-window-only subset like the
  chest's — because the head's own acceptance test (the 2019 quiet-warning inversion) falls in
  a year with no crisis event at all, so continuous monthly resolution is load-bearing, not
  optional. `part_head.csv` is therefore monthly throughout and **is** the primary interface;
  there is no separate `part_head_monthly.csv`. `eyes` (VIXCLS) is a **monthly mean of daily
  closes**, computed here, not a FRED-native series — worth knowing before comparing to
  commonly-cited daily VIX peaks (e.g. "VIX hit 82 in March 2020" won't appear; the monthly
  mean smooths that down). All four data walls confirmed exactly: crown 1954-07, eyes 1990-01,
  jaw 1919-01, neck 1953-04 (binding leg).
- **`parts/head/part_head_gh.py` (T7)** — same config-plus-call shape as the chest resolver,
  no monthly-override logic needed (the single CSV is already monthly). All four §6-F windows
  pass, including the decisive 2019 case (neck goes negative Jul/Aug 2019 while eyes stay in
  the 12-20 range all year — confirmed directly in the data, not just asserted).
- **`scripts/validate.py`** rewritten as the single accumulating acceptance suite (T3/T5/T6/T7,
  24 checks, all passing) instead of one-off per-task scripts — matches this file's own
  Definition of Done (§6).
- **`scripts/compute_domains.py`, `scripts/fetch_fred.py`, `scripts/build_part_head.py`,
  `scripts/export_snapshot.py`** — new, reusable for the next part (a limb).
- **`snapshots/snapshot_dotcom_1999_2002.json` (T8)** — exported and inspected; self-describing
  per §3.1's format, correctly picks up the Dot-com recession from `events.csv` as an
  overlapping event, and explicitly notes that the four limbs aren't built yet rather than
  silently omitting them.

### What's left
- **T9** needs a human in Grasshopper: wire `start`/`end`/`csv`/`csv_monthly`/`domains` (chest)
  or `start`/`end`/`csv`/`domains` (head) as **Item**-access, absolute-path inputs; confirm
  `keys`/`values` arrive as parallel lists and `flags` aligns to `segments`. No geometry to
  build or check — that's explicitly out of scope for this component generation.
- `CPI`/`population` in `denominator.csv` remain sparse (pre-existing gap, not touched this
  session).
- The next limb (bonds is named as the cleanest first limb, MARKET_BODY.md §1.9) would reuse
  `fetch_fred.py`/`compute_domains.py`/`bodylib.py` unchanged — only a new config block and a
  new per-part xlsx/CSV pair are needed, per the architecture's own claim.
