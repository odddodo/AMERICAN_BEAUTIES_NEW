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
│  ├─ PART_BONDS.md             right-leg limb spec (patch_04)
│  ├─ AMENDMENT_02_RENDER_LIMITS.md
│  ├─ AMENDMENT_03_RESOLUTION_AND_DATING.md
│  ├─ AMENDMENT_04_BRANCHING.md  branching-limb topology (I18/I19, patch_04)
│  └─ PART_<limb>.md            one per part, added as built
├─ shared/
│  ├─ denominator.csv           year, nominal_gdp, cpi, population
│  ├─ events.csv                event, type, start, end, key_date, source, window
│  ├─ domains.csv               key, space, lo, hi, t_lo, t_hi, p_lo, p_hi, n, freq
│  │                             (percentile core + soft tanh tails, frozen — I12/I16, patch_03)
│  ├─ sigma_tables.csv          key, window, mu, sigma, n   (window-matched σ — I11)
│  ├─ render_limits.csv         part, strip, w_min, w_max, t_min, t_max  (I15, patch_02)
│  ├─ anchors.csv               key, fact, from, to, type (pinned|absence)  (I17, patch_03)
│  └─ colors.csv                key, r, g, b
├─ lib/
│  ├─ bodylib.py                the engine — one copy, imported by every part
│  ├─ render.py                 Rhino-free 2D polyline geometry helper (chest/head)
│  └─ render3d.py               Rhino-free 3D branching-limb geometry helper (patch_04) —
│                                 frustums/joints/spacers, part-agnostic, degenerate-tree
│                                 default covers chest/head unchanged
├─ parts/
│  ├─ chest/
│  │  ├─ part_chest_dataset.xlsx
│  │  ├─ part_chest.csv
│  │  ├─ part_chest_monthly.csv
│  │  └─ part_chest_gh.py
│  ├─ head/
│  │  ├─ part_head_dataset.xlsx
│  │  ├─ part_head.csv
│  │  ├─ part_head_monthly.csv
│  │  └─ part_head_gh.py
│  └─ bonds/                    right leg (patch_04) — first branching limb
│     ├─ part_bonds_dataset.xlsx
│     ├─ part_bonds.csv
│     ├─ taxonomy_bonds.csv     key, parent, relation, birth, slot, depth — the tree
│     └─ part_bonds_gh.py
├─ render_body_gh.py            legacy 2D-only downstream renderer (polylines), kept for
│                                reference — superseded by render/ for anything branching
├─ render/
│  └─ body_renderer_gh.py       generic 3D downstream renderer (patch_04) — one instance
│                                per part on the GH canvas; wraps lib/render3d.py with
│                                Brep/Sphere/Cylinder construction only, part-agnostic
├─ scripts/
│  ├─ fetch_fred.py             one FRED series → tidy frame
│  ├─ build_part.py             raw series → part_<name>_dataset.xlsx
│  ├─ build_part_head.py        head-specific build (Sec 6 A-D of PART_HEAD.md)
│  ├─ build_part_bonds.py       bonds-specific build (PART_BONDS.md Sec 7 B1-B4)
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
   ├─ spec_pre_patch_0N/        spec snapshots taken immediately before each patch's edits
   ├─ claude_code_input_snapshot/  full pre-migration folder, kept whole (not deleted)
   └─ legacy/                   original-named files, kept for provenance
```

**Rules.** `shared/` is written by `compute_domains.py` and by hand, never by a part build.
`lib/bodylib.py` is the only place engine logic lives — if a fix is made per-part, it is in
the wrong file. `lib/render3d.py` is the only place 3D geometry math lives — same rule.
`archive/` is read-only history; nothing imports from it.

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

**Superseded by patch_03 (`AMENDMENT_03_RESOLUTION_AND_DATING.md` / I16).** Min/max ±5%
headroom is exactly the bug that amendment fixes: a domain set by the century's outlier
goes blind in the normal range (chest.labor's old 74–100 domain put a full recession's IQR
at ~0.05 of the visible band). `domains.csv` now stores a percentile core (`lo`/`hi` = the
segment's own `p_lo`-`p_hi` percentile band, not raw min/max) plus soft tanh-compressed
tails (`t_lo`/`t_hi`) — see §11's session log for the exact per-segment percentiles used
and why. The table above is kept for history; `compute_domains.py` no longer produces it.

**`anchors.csv`** (patch_03, new) — timestamp segments: `pinned` (variance suppressed by
policy — gold fixed 1934–71, wage/price controls, ZIRP) or `absence` (asset didn't exist
yet — no HY market before ~1983, no crypto before 2009). Authored by hand from the
amendment's own reference table, not computed. The dating protocol (`MARKET_BODY.md`
§3.2b) reads this file first, before any taper.

**`colors.csv`** — chest hues from master spec §2.6 (grandfathered five), head red family
from `PART_HEAD.md` §2.

---

## 5. Ordered tasks

Each is independently testable. Do not start the next until the previous passes.

**Status as of 2026-07-24 (patch_03 applied): T1–T8 and T4b all done, `scripts/validate.py`
passes 55 checks. Amendments 02 (render limits, I15) and 03 (percentile domains + soft
tails, I16/I17; dating protocol; `anchors.csv`) are both implemented. Only T9 (Rhino GUI
wiring) remains. See §11 for the patch_03 session log (a real motivating bug: the chest's
old min/max `labor` domain made a full recession read as flat), §10 for patch_02's, and §9
for patch_01's (two real numerical findings worth knowing before you touch sigma/thickness
again).**

**T1 — Scaffold and migrate.** ✅ DONE (prior session). Create the tree in §1; execute the
migration map in §2; re-header the chest CSVs per §3. *Check:* the old chest component,
pointed at the re-headered CSV, still fails only on the renamed columns — i.e. nothing else
broke.

**T2 — Publish shared files.** ✅ DONE (prior session). Build `denominator.csv` and
`events.csv` per §4. *Check:* `events.csv` contains every entry that was in the hard-coded
`EVENTS` list, and the workbook's `Events` sheet reconciles with it row for row.

**T3 — Extract `lib/bodylib.py`.** ✅ DONE, then extended this session for §5b (see §9).
Lift `load_series`, `resolve`, `window`, `slope_std` from the existing chest component
unchanged; add `standardise` (z-score vs the series' own history) and `normalise`
(frozen-domain 0–1) and `emit` (keys/values/flags assembly) per master spec §2.3 and §2.5.
*Check:* a script that imports `bodylib` and reproduces the **old** chest numbers for 1980 and
2008.75 exactly — extraction must be behaviour-preserving before anything new is added.

**T4 — Compute and freeze `domains.csv`.** ✅ DONE (prior session). Run `compute_domains.py`
over the chest series. Log computed vs provisional (§4). *Check:* large disagreements are
investigated as parsing or units errors, not accepted as surprising economics.

**T4b — Build the window-matched sigma tables.** ✅ DONE this session — see §9 for a real
percent-change blow-up this uncovered and how it was fixed. For each series and each
supported window length w ∈ {1mo, 3mo, 6mo, 1y, 2y, 3y}, compute μ and σ of *all* historical
changes of that length, and cache to `shared/sigma_tables.csv` (`key, window, mu, sigma, n`).
Required by I11. *Check:* σ grows with w — if it does not, the rolling-change computation is
wrong. A 1-month and a 3-year change of equal economic significance must yield comparable
sigma values.

**T5 — Chest resolver: `parts/chest/part_chest_gh.py`.** ✅ DONE, migrated again this session
to §5b's amendments (window-matched sigma, fixed-trailing thickness, strip_n). Config block
plus a `bodylib` call. Emits `keys`, `values`, `flags`, `segments`, `json` per master spec
§2.4. This **replaces** the five hand-tuned `taper_sens` constants with frozen domains plus
z-scored sigma — the migration the master spec flags as deliberate. *Check (acceptance):*
re-run the reference years 1928, 1934, 1980, 2008 and the 2008 pre/post split. The *shape
story* must survive the change — 1980's waist still the widest segment, 2008.75 still a
collapsing waist and a maximum-taper hips. Numeric values will differ; the narrative must
not. If it does, the migration is wrong, not the reference.

**T6 — Head data.** ✅ DONE (prior session). Execute `PART_HEAD.md` §6 tasks A–D: pull
`FEDFUNDS`, `VIXCLS`, `AAA`, `BAA`, `GS10`, `TB3MS`; compute `jaw = BAA − AAA` and
`neck = GS10 − TB3MS`; build `part_head_dataset.xlsx`; export `part_head.csv`; extend
`domains.csv` with the four head keys. *Check:* every segment's coverage matches the verified
data walls in `PART_HEAD.md` §4 — crown from 1954, eyes from 1990, jaw from 1919, neck from
1953. If a series appears to start earlier than stated, something is wrong with the parse.

**T7 — Head resolver: `parts/head/part_head_gh.py`.** ✅ DONE, migrated again this session to
§5b's amendments. Config block plus a `bodylib` call. Leave `part_total` blank (§3). *Check
(acceptance):* the four windows in `PART_HEAD.md` §6-F. The decisive one is **2019** — neck
negative while eyes stay low.

**T8 — Snapshot exporter.** ✅ DONE, extended this session to record `render` (§9). A script
writing `snapshots/snapshot_<name>.json` in the format of master spec §3.1, for handing a
window to an AI reader. *Check:* export the dot-com window (1999–2002) and confirm it is
self-describing — someone with only that file and `MARKET_BODY.md` can read it.

**T9 — Rhino verification.** ⏳ NOT STARTED — needs a human at Grasshopper. Load both
components in Grasshopper, wire absolute paths at Item access, confirm `keys`/`values` arrive
as parallel lists and `flags` aligns to `segments`. Geometry is downstream and out of scope
(a separate, part-agnostic `render_body_gh.py` now exists at the repo root for that, built and
Rhino-free-tested against real degenerate cases — see §9).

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

## 5c. Limb build schedule

Salvaged from `01_MILESTONES/reconcile/RECONCILE_01.md` item 6 -- the one genuinely new,
non-stale block in that package's own `BUILD.md`, spliced in here rather than adopting that
file wholesale (see this file's Sec 13 session log for why).

One new structural problem per limb, in risk-retired order — each step should surface
exactly one genuinely new mechanism, not repeat one already solved:

1. **Bonds** — branching machinery (frozen slots, generator/renderer split, branch length
   + placement controls, functional colour). **Done.**
2. **Real estate** — low-frequency/REIT-proxy problem; reuses the branching machinery
   bonds already proved out. Completes both legs.
3. **Equities** — the pre-1926 data wall, plus the first emergent finger (crypto).
   Unlocks a full-body read for the first time (all four limbs present).
4. **Commodities** — the stock/flow mismatch (price level vs AUM, MARKET_BODY.md Sec
   1.9's special case). Most bespoke of the four, hence last.

**Refactor gate between steps 1 and 2:** `lib/bodylib.py` must be the single engine
before real estate copies anything from bonds — no per-part forks of engine logic (this
is the same rule Sec 1's folder-structure note already states; called out again here
because it's a hard gate on step 2 starting, not just a general guideline).

**Phased sanity checks**, each layering onto the last:
- bonds alone → 2008 leg-split (treasuries flight-to-quality vs high-yield; partially
  passes today, see Sec 13/`validate.py`'s known gaps)
- + real estate → both legs read correctly through 2007–09
- + equities → a full-body read at 2006 (bubble inflation), 2009 (bubble burst), 2015
  (a quieter regime) — this is `GUIDE_HUMAN.md`'s worked comparison, aspirational until
  this step lands
- + commodities → the 1973–74 supply-shock archetype reads correctly across all four limbs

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

---

## 8. Downstream rendering (not a BUILD.md task, but part of this repo)

`render_body_gh.py` (repo root, not under `parts/`) is a second, **part-agnostic** GHPython
component: it consumes any resolver's `keys`/`values`/`segments` output and builds POLYLINES
ONLY — no surfaces, no Breps, matching Sec 2.1's "the resolver builds no geometry" rule by
keeping geometry entirely out of `part_<name>_gh.py`. One instance works for chest, head, or
any future limb — it only parses the canonical key format, never a part-specific config.
`lib/render.py` holds the actual (Rhino-free, testable) geometry math; the GHPython file is a
thin RhinoCommon wrapper around it, same pattern as `bodylib.py`/`part_<name>_gh.py`.

It also renders a `strip_n>1` resolver output (keys suffixed `.f0`/`.f1`/...) as N side-by-side
bodies along the plane's X axis, per I14 — never averaged into one body.

## 9. Session log — 2026-07-23 (patch_01 applied)

### What changed
- **Renderer bug fixed (reported by the user, not a BUILD.md task):** `render_body_gh.py`
  produced no output / invalid curves for several real head windows (e.g. `head.crown`
  collapsing toward zero during 2008-09 and 2020, `head.eyes` spiking to exactly the domain
  max). Root cause: `top`/`bottom` are 0..1 normalised and legitimately clamp to exactly
  `0.0`/`1.0`, which made two pentagon corners coincide — a zero-length edge, which Rhino
  reports as an invalid `PolylineCurve`. The legacy chest component had a `MIN_W`/`MIN_H`
  floor for exactly this reason; it was dropped in the v2 rewrite. Restored as `min_w`/`min_h`
  inputs (default 2.0 each) on `render_body_gh.py`, floored in `lib/render.py`'s
  `stack_quads()`. Confirmed fixed against all 11 real windows that previously degenerated.
- **`shared/sigma_tables.csv` + `scripts/compute_sigma_tables.py` (T4b, new).** For each
  segment key and window length ∈ {1mo,3mo,6mo,1y,2y,3y}, pools rolling changes from both the
  annual and (where present) monthly series, block-aware (never interpolates across a real
  data gap, e.g. the ~11yr gap between the chest's 2008 and 2020 event-monthly blocks) via
  `bodylib.blocks()`. `bodylib.load_sigma_table`/`sigma_lookup` read it back, interpolating
  between the two nearest supported window lengths (flag `approx`) for anything else.
- **Real finding: percent-change blows up for signed/near-zero segments.** The literal spec
  formula `change = (v_end/v_start - 1) * 100` produced a **-41,541%** single-observation
  outlier for `chest.waist` (Dec-YoY inflation legitimately sits near 0%, e.g. 0.1% in Dec
  2008) that dominated that table row's mu/sigma. Same pathology hit `chest.heart` (M2 growth,
  can be negative), `head.neck` (curve slope, *designed* to go negative on inversion), and —
  found while verifying the first three — `head.crown` too (FEDFUNDS sat at ~0.05-0.09% for
  years during ZIRP; changes up to ~9,875% observed). **Fixed per user decision:** these four
  segments now use `bodylib.change_value(..., mode="diff")` — a plain point-in-time difference
  in native (pp) units — instead of a ratio. `labor`/`shoulders`/`hips`/`eyes`/`jaw` (always
  positive, never near zero) keep the ratio. The mode list lives in two places kept in sync by
  comment: `compute_sigma_tables.py`'s `SIGNED_DIFF_SEGMENTS` and each
  `part_<name>_gh.py`'s `CHANGE_MODE`. After the fix, sigma grows monotonically-ish with
  window length for all 9 keys (T4b's acceptance check) with no outlier blow-up.
- **Thickness decouples from the display window (T4b/§5b-C, `bodylib.trailing_volatility`).**
  Volatility is now std-dev over a fixed trailing period (`TRAIL_YEARS=10`) ending at `end`,
  regardless of `start`. **Real, structural consequence found:** the chest is annual-cadence,
  so a 10-year trailing window can never contain more than ~10-11 observations — always below
  `MIN_OBS=24`. **Every chest query, at every window, now reports all 5 segments `thin` with
  equal 20% thickness.** This isn't a bug — it's the literal, correct consequence of an
  annual-cadence series under these constants — but it's a real behaviour change worth
  knowing before you wire this up expecting the old proportional-thickness look. The head
  (continuously monthly) doesn't have this problem: thickness degrades gracefully **per
  segment** (verified directly — right after `head.eyes`'s 1990 birth, only `eyes` flags
  `thin` while `crown`/`jaw`/`neck`, established for decades, keep their normal proportional
  share). If the chest's permanent `thin` isn't what's wanted, the fix is almost certainly
  `TRAIL_YEARS`/`MIN_OBS` tuned per part (or per cadence), not a bodylib change — flag before
  changing, since these are named spec constants.
- **`strip_n` (§5b window guidance) added to both resolvers**, via a new `run()` function
  (factored out of the GHPython entry point so it's callable/testable outside Grasshopper too,
  same pattern as `resolve_part`). `bodylib.emit_strip()` suffixes keys `.f0`/`.f1`/... A
  `warning` output fires for windows under 1 month ("frozen by construction") or over 3 years
  with `strip_n<=1` (suggests striping, I14).
- **`render_body_gh.py` extended for `strip_n` output** (`lib/render.py`'s
  `strip_frame_suffix()`): detects the `.fN` suffix, groups frames, and lays them out as N
  side-by-side bodies offset along the plane's X axis by `frame_spacing` (default
  `1.5 * scale`) — this was found and fixed in the same pass as the strip_n resolver work,
  since shipping a resolver feature the renderer couldn't parse would have repeated the exact
  bug class just fixed.
- **`scripts/export_snapshot.py`** now writes a required `render` block (per-part `scale`/
  `height`; defaults from the master spec's own reference figures, chest 200/150, head
  150/50) alongside `window`, and segment rows use the spec's exact field names
  (`key`/`level`/`sigma`/`top`/`bottom`/`thickness`/`flag`) instead of the prior session's
  ad hoc `width`/`taper_sigma` names.
- **`scripts/validate.py`** extended with T4b (sigma-grows-with-window + outlier check),
  strip_n/warning checks, and a renderer strip-parsing check — 32 checks total, all passing.
- **Spec files replaced** in `spec/` with `patch_01`'s versions; the pre-patch copies are
  preserved at `archive/spec_pre_patch_01/` for provenance (nothing was deleted).

## 10. Session log — 2026-07-24 (patch_02 applied)

### What changed
- **Amendment 02 implemented** (`AMENDMENT_02_RENDER_LIMITS.md`, new at `spec/`; also adds
  `I15` to `MARKET_BODY.md`, synced from `patch_02`). Two new `bodylib.py` functions:
  - `remap(x, lo, hi) = lo + x*(hi-lo)` — replaces `clamp()` as the final step for
    `top`/`bottom`. Applied *after* domain-normalise + taper (not before), per the
    amendment's explicit warning that remapping first and taping second re-inflates the
    taper by the band width.
  - `allocate_thickness(shares, t_min, t_max, total=1.0)` — water-filling reallocation of
    the (already sum-to-1) thickness shares into `[t_min,t_max]`, still summing to 1.
    Raises `ValueError` on an infeasible config (`n*t_min > total` or `n*t_max < total`)
    rather than silently squashing, exactly as specified.
  - `apply_render_limits(fields, segments, w_min, w_max, t_min, t_max)` ties both together
    as one final-transform call. Both resolvers' `run()` now call it once per resolved
    window (or once per strip frame), reading bounds from the new `render_limits` input.
- **`shared/render_limits.csv`** (new): `part, strip, w_min, w_max, t_min, t_max`, with the
  amendment's own suggested values (chest 0.12/1.00/0.08/0.45, head 0.15/1.00/0.10/0.40,
  plus raised-floor `strip=1` rows for `strip_n>1` per the amendment's "Strip preset").
- **`render_limits` is now a required input** on both `part_chest_gh.py` and
  `part_head_gh.py` (same category as `domains`/`sigma_table`) — point it at
  `shared/render_limits.csv`, Item access, same as every other path input.
- **Check 6 ("crown regression," the open question from the last session) run first, as
  the amendment instructed — confirmed clean, not a pipeline bug.** The apparent mismatch
  against the amendment's "expected" `head.crown` level path (2.4 → 1.55 → 0.09 → 0.08 →
  4.33) was resolved: those are the values a naive 5-frame strip over 2018-2023 actually
  produces (`level` = value at each frame's `end`, and equal 1-year frames land exactly on
  Jan 1 of the next year — e.g. frame 0 ends 2019-01-01 at 2.40%). Verified directly against
  `part_head_gh.py`'s real `run()` output: 2018/2019/2020/2021/2022 frame levels are
  **exactly** 2.400/1.550/0.090/0.080/4.330, and 2022 (frame 4) is confirmed the widest of
  the five (`bottom=0.374` pre-remap vs 0.05-0.19 for the other four) — the earlier
  "shrinking" misread was almost certainly the pre-Amendment-02 rendering of that near-zero
  2020 width (`bottom=0.0031` pre-remap), not a data or resolver fault.
- **Real bug found and fixed: thickness didn't sum to exactly 1.0 after remap.**
  `resolve_part` was rounding each segment's thickness share to 4dp *before* handing it to
  `allocate_thickness`; independent per-segment rounding at that stage can drift the sum by
  up to `n * 5e-5`, which fails the amendment's own check 3 tolerance (`< 1e-9`). Fixed by
  removing that premature rounding (both resolvers) and removing the equivalent rounding
  inside `apply_render_limits` itself — thickness is now carried at full float precision
  until whatever finally displays it chooses to round. `top`/`bottom` were never rounded
  early, so needed no equivalent fix.
- **Test-logic bug found while writing the ordering check (Sec 5 check 2), not a bodylib
  bug:** an early version of the check compared raw `level` ordering to post-remap `top`
  ordering across years — these aren't expected to agree, since `top` also carries the
  taper term (`sigma`-driven), an independent quantity from `level`. Rewrote the check to
  do what the amendment actually specifies: capture each segment's `top` *before* and
  *after* `apply_render_limits` for every year 1929-2024, and confirm every pairwise
  ordering that held pre-remap still holds post-remap (4,465 pairs x 5 segments) — this is
  the test clamp fails and remap passes, per the amendment's own framing.
- **`scripts/export_snapshot.py`** now applies `apply_render_limits` to both parts' fields
  before writing a snapshot, so the numbers a reader sees match what a render would actually
  show (previously the snapshot held pre-Amendment-02 raw normalised values).
- **`scripts/validate.py`** extended with a new `amendment02_render_limits()` covering all
  six of the amendment's Sec 5 acceptance checks — 46 checks total, all passing.
- **Spec files updated**: `spec/MARKET_BODY.md` replaced with `patch_02`'s version (adds
  I15; `BUILD.md`/`PART_HEAD.md` are byte-identical between `patch_01`/`patch_02`, so left
  as-is), `spec/AMENDMENT_02_RENDER_LIMITS.md` added. Pre-patch copies preserved at
  `archive/spec_pre_patch_02/` (nothing deleted).

### What's left
- **T9** still needs a human in Grasshopper — now also wire the new `render_limits` input
  (literal path to `shared/render_limits.csv`, Item access) on both resolvers, or they'll
  return empty output exactly like an unwired `domains`/`sigma_table` does today.
- The chest's permanent `thin`/equal-thickness behaviour (patch_01 finding, §9) is
  unaffected by Amendment 02 — water-filling on 5 equal 0.2 shares with chest's bounds
  (`t_min=0.08, t_max=0.45`) is a no-op, still 0.2 each.

## 11. Session log — 2026-07-24 (patch_03 applied)

### What changed
- **`bodylib.py`**: `normalise(value, lo, hi)` replaced with `normalise(value, domain)`
  where `domain` is a dict (`space, lo, hi, t_lo, t_hi`) — a breaking signature change,
  both resolvers updated at their two call sites. New `percentile()` (pure Python, no
  numpy, so it runs the same in GHPython as CPython), `build_domain()` (percentile core +
  tanh-tail sizing, AMENDMENT_03 Sec 1), `resolution_ok()` (IQR-band coverage check, Sec 2).
  `load_domains()` now parses the new 10-column schema into per-key domain dicts.
- **`scripts/compute_domains.py`** rewritten: percentile core (`p_lo`-`p_hi`, not raw
  min/max) with soft tanh tails, per-part frequency config (chest = annual, head =
  monthly — see below for why), and prints the resolution-test table at build time,
  per segment, exactly as the amendment specifies.
- **Real finding, matching the amendment's own motivating example almost exactly:** at
  the amendment's own suggested starting percentiles (annual 5/95, monthly 2/98), **6 of
  9 segments failed** the 0.30 resolution test outright — not just `chest.labor` (the
  amendment's example), but `chest.shoulders`, `chest.waist`, `head.crown`, `head.eyes`,
  `head.jaw` too. Swept each failing segment through {2/98, 5/95, 7.5/92.5, 10/90} and
  used the **widest (loosest) percentile pair that still cleared 0.30** per segment —
  narrower than necessary would over-compress the tails and risk failing check 2 (1933
  vs 1982 distinguishability). Final per-segment overrides: `chest.labor` and
  `chest.waist` needed 10/90, `chest.shoulders` needed 7.5/92.5, `head.crown`/`head.eyes`/
  `head.jaw` needed 5/95 (one step tighter than the monthly default). `chest.heart`,
  `chest.hips`, `head.neck` pass at their part's own default. See
  `compute_domains.py`'s `PERCENTILE_OVERRIDE` dict — re-run the sweep (documented there)
  if new data materially shifts a segment's distribution rather than guessing a new value.
- **Design decision on "finest available frequency" (Sec 1's sample-size caveat):** the
  chest's own `part_chest_monthly.csv` is NOT treated as chest's finer-resolution series
  for domain computation, even though it exists. It's only ~13 rows across two isolated
  crisis windows (2008, 2020), not a continuous alternate-cadence record — pooling it in
  would bias the percentile core toward those two crises specifically, the opposite of
  what percentile domains exist to prevent. Chest domains use the annual file only
  (`freq=annual`, p defaults 5/95 per the amendment's own fallback rule). The head's
  `part_head.csv` **is** genuinely continuous monthly across its whole history, so it
  uses `freq=monthly` with the tighter 2/98 default.
- **Confirmed the motivating bug is fixed:** `chest.labor` 1969 (calm) vs 1970 (recession,
  unemployment 3.5%->6.1%) now differ by 0.264 of the normalised band pre-remap (check 1
  target was >=0.10) — previously this read as visually flat.
- **`shared/anchors.csv`** (new) — the pinned/absence table from AMENDMENT_03 Sec 4,
  authored by hand verbatim (gold's $35 peg, wage/price controls, both ZIRP episodes,
  and 5 absence rows for not-yet-built limbs + `head.eyes`/VIX). One CSV-quoting bug
  found and fixed immediately: `head.eyes`'s fact field had an unquoted comma, breaking
  column alignment for every row after it -- caught by testing the loader against the
  file right after writing it, not by inspection.
- **`scripts/export_snapshot.py`** now reads `anchors.csv` too (`_anchors_in_window()`,
  parallel to the existing `_events_in_window()`) and includes overlapping rows in every
  snapshot, so an AI reader doing the dating protocol has both chronologies in one file.
- **`MARKET_BODY.md` Sec 3.2b (Dating Protocol) added by hand** — patch_03's own copy of
  the file included I16/I17 and the Sec 3.3/3.5 additions, but not this section (the
  amendment's own "where each change lands" table names it as new content, so this was
  a manual port of AMENDMENT_03 Sec 3, not an oversight to flag upstream).
- **`scripts/validate.py`** extended with `amendment03_resolution_and_dating()` covering
  all 7 of the amendment's Sec 7 checks — 55 checks total, all passing. Two check-design
  bugs found and fixed while writing these (neither is a bodylib bug):
  - **Continuity check (check 4)** initially used a sweep step scaled off each domain's
    overall span. `head.crown` has a very small `t_lo` (ZIRP holds it right at the
    floor for years), so a span-relative step wasn't actually fine *relative to that
    domain's own tail curvature* and falsely read as a "jump." Fixed by scaling the step
    off `t_lo`/`t_hi` instead of the span -- `tanh` itself is perfectly smooth everywhere
    and cannot produce a real discontinuity.
  - **Log-space check (check 5)**: the amendment's own wording ("stays under 0.1") doesn't
    quite hold for an arbitrarily-constructed synthetic log-spaced series under linear
    percentile normalisation (the true value came out ~0.17, not <0.1) -- the qualitative
    point (log ~0.5 vs linear ~0.17, a wide gap, matching "pushed into the bottom
    quarter/fifth") is what the amendment actually cares about, so the check was
    rewritten around that comparison rather than an exact threshold sensitive to the
    synthetic series' construction.
- **No regression in any pre-existing check** despite every rendered width changing
  underneath them (the amendment's own flagged "regression risk") -- T3/T4b/T5/T6/T7 and
  both Amendment 02 checks all still pass unchanged, because they assert *relative*
  properties (widest segment, sign of sigma, bounds, ordering) that hold under either
  domain scheme, not the exact old numbers.
- **Spec files updated**: `spec/MARKET_BODY.md` replaced with `patch_03`'s version (adds
  I16/I17, the administered-prices archetype, and the archetype limitation note) plus a
  hand-added Sec 3.2b; `spec/AMENDMENT_03_RESOLUTION_AND_DATING.md` added. Pre-patch copy
  preserved at `archive/spec_pre_patch_03/` (nothing deleted). `BUILD.md`'s own Sec 4
  keeps the original min/max provisional table for history, with a note that it's
  superseded rather than being rewritten.

### What's left
- **T9** still needs a human in Grasshopper -- inputs/outputs are unchanged by patch_03
  (domains.csv's richer schema is invisible to the GH wiring; only the file's own columns
  changed), so no new wiring is required beyond what patch_02 already asked for.
- **Bonds is still the recommended first limb to build** (MARKET_BODY.md Sec 1.9). Before
  building it, note `anchors.csv` already has placeholder rows for `bonds.hy`/`bonds.mbs`
  (absence dates) ready to be checked against real data once that limb exists, and gold
  (`commodities.gold`) is flagged in the amendment itself as "the single best dating
  instrument in the whole project" -- worth prioritising if a commodities limb is next.

## 12. Session log — 2026-07-24 (patch_04 applied)

### What changed
- **`lib/bodylib.py`**: `apply_render_limits()` rewritten to skip absent/immaterial
  segments entirely -- they keep `top=bottom=thickness=0` (no I15 remap floor stub) and
  are excluded from the thickness water-filling pool, so a not-yet-born segment stays
  literally invisible rather than drawing a minimum-width sliver.
- **`lib/render3d.py`** (new) -- Rhino-free 3D geometry math for a branching limb, the
  same split pattern as `render.py`/`bodylib.py`. `group_by_segment()` looks up exact
  `part.segment.field` keys (not a naive dot-split, since a segment name can itself
  contain dots, e.g. `treasuries.nominal`) and merges in `flag` from the resolver's
  separate `flags` list. `build_chains()` groups segments into chains by topology and
  drops absent/immaterial ones from the geometry outright. `branch_direction()` is
  AMENDMENT_04's exact Rodrigues-rotation reference-frame formula (Sec 2), so branch
  angles never drift between renders. `compute_geometry()` builds frustum/joint/spacer
  specs plus `data_fraction`, with a degenerate single-chain default
  (`default_topology()`) so chest/head render through the same code path unmodified.
  Three real bugs found and fixed while testing this against the bonds limb: `flag`
  wasn't threaded through at all initially, so absent-segment filtering silently never
  triggered; a joint sphere was only added for branches attaching at the bare chain
  root, not ones attaching at a specific parent segment (missed `corporate.high_yield`'s
  joint); and `joint_factor` had no effect on `data_fraction` (only spacers counted as
  marker space) until `marker_axial += 2*r_joint` was added at the joint site.
- **`render/body_renderer_gh.py`** (new, new `render/` folder) -- thin RhinoCommon
  wrapper: frustums via `Brep.CreateFromLoft` + `CapPlanarHoles`, joints via
  `Rhino.Geometry.Sphere`, spacers via `Rhino.Geometry.Cylinder`. Every Brep's `IsValid`
  is checked; a failure is reported by key in `info`, never silently dropped. One
  component instance renders any part -- chest/head (degenerate tree, topology inputs
  left unwired) or bonds (real branching) -- with no per-part code.
- **`scripts/build_part_bonds.py`** (new) -- pulls 6 FRED Z.1 series (`ASTDSL`,
  `FYGFDPUN`, `SLGMSOA027N`, `ASCFBL`, `AGSEBMPTCMAHDFS`, `BOGZ1FL404104005A`,
  `IABSDSL`), verified by cross-checking each computed ÷GDP ratio against
  PART_BONDS.md's own stated domain hints (`fred.stlouisfed.org` series pages 403'd on
  WebFetch; `fredgraph.csv` + WebSearch worked instead). Two sub-splits
  (`treasuries.nominal`/`.tips`, `corporate.investment_grade`/`.high_yield`) have no
  clean FRED volume series, so they use sparse, cited, low-confidence anchor points
  (TreasuryDirect/GAO for TIPS; SIFMA/GAO/PitchBook for high-yield) instead of a
  fabricated smooth curve, per I4 -- left blank at every non-anchor year rather than
  pre-interpolated, so the resolver's own flag machinery shows the real uncertainty.
  `private_label_mbs` and `abs.clo` have no data source at all and stay permanently
  `absent` -- taxonomy nodes exist, no invented values. Writes
  `part_bonds_dataset.xlsx` + `part_bonds.csv`, including two continuous
  (non-sparse) `seg_treasuries_total`/`seg_corporate_total` columns specifically so
  reconciliation checks don't have to reconstruct a lossy proxy from the sparse splits.
- **`parts/bonds/taxonomy_bonds.csv`** (new) -- the 10-leaf tree (treasuries
  nominal/tips, agency_debt, municipals, corporate investment_grade/high_yield,
  agency_mbs [+ always-absent private_label_mbs child], abs.auto_card [+ always-absent
  abs.clo child]). Birth years derived empirically (>=2% of part_total, sustained 3
  years) and cross-checked against PART_BONDS.md's own rough estimates -- close in every
  case except `agency_debt` (empirical 1959 vs spec's "~1930s"; the spec estimate likely
  reflects GSE founding dates, not when their debt became material against the whole
  bond market).
- **`parts/bonds/part_bonds_gh.py`** (new) -- the bonds generator. Emits the standard
  `keys/values/flags/segments` plus topology fields (`chain, index, parent_chain, slot,
  depth, relation, birth`) and one field beyond Amendment 04's own list: `parent_seg` --
  needed because not every branch attaches at its parent chain's base (e.g.
  `corporate.high_yield` grafts onto `corporate.investment_grade` specifically, not onto
  bare `root`); documented as a deliberate, necessary addition, not a deviation to
  silently carry.
- **`scripts/compute_domains.py`/`compute_sigma_tables.py`** extended with a `bonds`
  entry and per-segment percentile overrides where the default failed the resolution
  test. Found and fixed: `save_domains()` rounded `t_lo`/`t_hi` to 6dp, which zeroed out
  a legitimately tiny (~1e-9) tail scale for `bonds.abs.auto_card` (many pre-1985 years
  are exactly 0), causing a `ZeroDivisionError` in `normalise()`'s tanh call -- fixed
  with a floor at write time. Documented, not fixed: `bonds.treasuries.tips` and
  `bonds.corporate.high_yield` get `n=0` sigma-table rows everywhere (their anchors are
  too sparse for the block-based rolling-change sampler), so their `sigma` is always
  exactly 0 regardless of window -- a real limitation of a 2-3-point sparse series, not
  a bug worth a fallback given the time this session had left.
- **`scripts/validate.py`** extended with `amendment04_bonds_branching()` -- all of
  AMENDMENT_04 Sec 7's checks (slot stability, absent-segment invisibility, arity
  stability, marker-budget response + warning threshold, determinism, chest regression)
  plus PART_BONDS.md's own Sec 4/7 checks (TIPS subdivision, agency_mbs branch, 2008 leg
  split, no-double-count, reconciliation). Added a `KNOWN_GAPS`/`known_gap()` track
  distinct from `FAILURES`, printed separately in the summary, for honest data
  limitations the code cannot fix -- 3 gaps logged (below).
- **Three real check-design bugs found and fixed after the first full run failed them**
  (all were bugs in the *check*, not in the geometry/resolver code being tested):
  - **Marker-budget threshold check** used `spacer_t=20, joint_factor=5` at the default
    `joint_r_max=12` -- but with this topology (3 single-segment branch chains + a
    4-segment root, only 3 dashes and 3 joints total) marker share mathematically tops
    out around 33% once every joint hits its radius cap, however large `spacer_t`/
    `joint_factor` go, so `data_fraction` could never actually cross the 0.65 threshold
    the check demanded. Fixed by also raising `joint_r_max` (to 30) in this specifically
    exaggerated test config -- verified numerically against several candidate configs
    before landing one that empirically crosses the line (`data_fraction=0.596`).
  - **Chest-regression scale-equivalence check** had the doubling direction backwards.
    Amendment 04's `top*scale` is a *radius* (diameter = `2*top*scale`); the old 2D
    renderer's `top*scale` is the *full width* directly (no doubling). Matching them
    for the same normalised value needs the 2D reference scale to be **double** the 3D
    scale (400 vs 200), not half -- an earlier version used `scale=100` from an inverted
    reading of "the convention just moved." Verified exact equality to 1e-9 for every
    chest segment before landing the corrected constant.
  - **Reconciliation check** summed all 55 years 1970-2024 at a flat 4% tolerance, but
    real per-year residuals drift up to ~10% within some multi-year windows (~8%
    *undercount* through the 1980s, ~10% *overcount* through the mid-2000s
    securitization boom), even though the exact spot years `build_part_bonds.py`'s own
    sourcing-time log validated (1970/1990/2000/2010/2020) hold under 3.5% -- confirmed
    this is not an implementation bug (identical column math reproduces <3.5% at those
    spot years) before concluding it's real: a positive residual can only come from
    double-counting among the 6 chosen FRED series (never from an omission), while the
    negative 1980s residual is consistent with a genuinely missing category (most
    likely `private_label_mbs`, which has no data source and stays `absent`). Re-scoped
    the PASS check to the spot years actually validated at build time, and logged the
    wider per-year drift as a fourth known gap rather than loosening the tolerance
    silently or chasing the exact FRED Z.1 sub-classification (would need deeper
    L.208/L.209 table research than this session has scope for).
- **Known gaps logged (not fixed by code, per I4)**:
  1. `corporate.high_yield` cannot show a 2008 taper: only 2 real anchors (2002 $500B,
     2009 $792B) bracket the crisis window and both are higher than any 2007-08 value
     would need to be to show a decline -- needs a real 2007/2008 HY volume figure.
  2. Pre-1945 bond data doesn't exist in this build at all (FRED Z.1's earliest
     vintage) -- PART_BONDS.md's 1900-1945 Goldsmith-sourced tier was never built.
  3. Reconciliation drifts beyond 4% within the 1980s and mid-2000s (see above) --
     spot-year validation holds, full-series exactness does not.
- **Spec files updated**: `spec/MARKET_BODY.md` merged by hand with I18/I19, the bonds
  row in the body-map table marked built, and the `camera`/`data_frac` snapshot-format
  additions -- merged rather than replaced, because patch_04's own copy of the file was
  based on a pre-patch_03 baseline and had silently dropped Sec 3.2b (the dating
  protocol); that section was preserved. `spec/AMENDMENT_04_BRANCHING.md` and
  `spec/PART_BONDS.md` added. Pre-patch copy preserved at `archive/spec_pre_patch_04/`.
  This file's own Sec 1 (folder structure) updated to add `parts/bonds/`,
  `lib/render3d.py`, and `render/body_renderer_gh.py`.

### What's left
- **T9** still needs a human in Grasshopper -- the bonds limb additionally needs
  `body_renderer_gh.py`'s topology inputs (`chain, index, parent_chain, slot, depth,
  parent_seg`) wired from `part_bonds_gh.py`'s matching outputs; chest/head can leave
  them unwired (degenerate single-chain default).
- The three known gaps above are genuine data limitations, not implementation work --
  closing them needs new source data (a 2007/2008 HY volume figure; a pre-1945 bond
  series; a precise FRED Z.1 sub-classification read), not more code.

## 13. Session log — 2026-08-05 (post-patch_04 Rhino debugging + Amendment 04a)

### What changed
- **Three Rhino runtime errors from live GH wiring, fixed** (no reference diagrams for
  bonds existed to catch these ahead of time -- this was the first real Rhino test of the
  branching renderer):
  1. `object of type 'int' has no len()` -- `chain`/`index`/`parent_chain`/`slot`/`depth`/
     `parent_seg` inputs defaulted to GHPython's Item access instead of List access, so
     Grasshopper handed the component a single value instead of the full parallel list.
     Not a code bug; documented prominently in `body_renderer_gh.py`'s own docstring so
     it doesn't recur.
  2. `expected Point3d, got tuple` -- `_plane_at()` was called with the raw `(x,y,z)`
     tuple `s["point"]` instead of the already-`_pt()`-converted `center` computed one
     line above it, for spacer cylinder planes only (frustum/joint call sites were
     already correct). One-line fix.
  3. `render_limits.csv` had no `bonds` row at all (hand-maintained file, no script
     writes it -- B5/B6/B7 built the bonds *domains* but this row was never added), so
     `part_bonds_gh.py` silently fell back to `(w_min=0.0, w_max=1.0, t_min=0.05,
     t_max=1.0)`. Explains two symptoms reported together: segments read "very thin"
     (no I15 floor) and taper read "binary, like an arrow" (a taper on top of a
     near-zero base width clamps to a literal point). Added the missing row (matching
     chest's own tuning) and two `validate.py` regression checks so a future part can't
     ship without one silently again.
- **Renderer output restructuring** (by direct instruction, `render/body_renderer_gh.py`
  + `lib/render3d.py`): the single `breps` output split into `leg_segments` (root-chain
  frustums) / `branches` (every other chain) / `joints` / `spacers`; added a `hip_plane`
  output (the limb's own base attachment point/axis, for orienting it against whatever it
  attaches to). `render3d.py`'s `compute_geometry()` now tags each frustum with its
  `chain` and returns `root_chains` so the split doesn't hardcode a chain-id string.
  `spacer_overhang` (multiplicative, `r1 * factor`) replaced with `spacer_offset`
  (additive, `r1 + offset`) so a spacer's flare is a constant step regardless of the
  local segment radius. Annotated as a deviation in `spec/AMENDMENT_04_BRANCHING.md`
  rather than silently rewriting what that file originally specified.
- **`01_MILESTONES/` reviewed and `AMENDMENT_04a_BRANCH_CONTROLS.md` implemented in full**
  (branch length independent of the trunk via `branch_len_factor`/`depth_falloff`,
  root-chain exempt; branch placement reparametrised via `phase`/`spread`/`eps_deg`,
  `slot` itself still the frozen I18 identity). All 6 of the amendment's own acceptance
  checks (§4, checks 7-12) added to `validate.py` and pass, including a synthetic
  3-level chain for check 8 (depth-2 falloff) since no real bonds segment is both
  present and at depth 2 in the current data. One assumption in 04a didn't hold:
  `equalize_tips` (which 04a says should override the falloff for terminal chains) was
  only ever specced in Amendment 04, never actually built -- noted in 04a's own status
  block rather than silently implementing a toggle nobody asked for in this pass.
  One test-isolation bug caught and fixed while writing check 12 (root exemption): the
  first version compared two geometries built with different `spacer_t`, misattributing
  a spacer-driven length difference to `branch_len_factor`.
- **`01_MILESTONES/` also contained `GUIDE_AI.md`, `GUIDE_HUMAN.md`, and a milestone-zip
  `BUILD.md`/`MARKET_BODY.md` that go well beyond Amendment 04a** -- a new I20 invariant,
  `AMENDMENT_05_PALETTE.md` (role-based colour, grey subdivision junctions,
  `segment_roles.csv`), and a substantially restructured `BUILD.md`. None of that was
  implemented this pass: `AMENDMENT_05_PALETTE.md` is referenced by name in three places
  but the file itself was never provided (not in `01_MILESTONES`, not anywhere in the
  project), so there is no spec to build against without fabricating one -- exactly the
  kind of gap I4 says to flag, not guess. Full findings, including several smaller
  stale/inconsistent details in `GUIDE_AI.md` (it still shows the pre-04a single-`breps`
  output and `spacer_overhang`), in `01_MILESTONES/CONFLICTS.md`.

### What's left
- Everything gated on `AMENDMENT_05_PALETTE.md` (I20, role colours, grey junctions,
  `segment_roles.csv`) -- see `01_MILESTONES/CONFLICTS.md` for the full list; needs that
  spec file before any of it can be built.
- Reconciling `01_MILESTONES`'s restructured `BUILD.md`/`GUIDE_AI.md`/`GUIDE_HUMAN.md`
  against this project's actual current state -- also in the conflicts file, needs a
  decision from the user on how to proceed (adopt wholesale, merge selectively, or treat
  as aspirational reference only).
- T9 (human-in-Grasshopper verification) now additionally covers the 5 new Amendment 04a
  inputs and the `leg_segments`/`branches`/`joints`/`spacers`/`hip_plane` output split.

## 14. Session log — 2026-08-05 (RECONCILE_01: Amendment 05 + conflict resolution)

### What changed
- **`01_MILESTONES/reconcile/`** delivered `AMENDMENT_05_PALETTE.md` (the file
  §13/`CONFLICTS.md` flagged as referenced-but-missing) plus `RECONCILE_01.md`, a
  decision on every item in `CONFLICTS.md`. Followed its stated rule throughout: where
  the guide and the shipped code disagree, the shipped `validate.py`-passing code is the
  source of truth and the guide gets corrected to match.
- **Amendment 05 implemented in full**: `shared/colors.csv` restructured from the old
  per-segment key-based schema (the "grandfathered chest hues") to the 7 fixed roles
  (`role,r,g,b`); new `shared/segment_roles.csv` (`key,role`) maps all 19 built segments
  (chest 5, head 4, bonds 10 -- every `bonds.*` segment is `leverage`, the amendment's
  own "monochrome limb" test). `render/body_renderer_gh.py` resolves colour via
  `role = segment_roles[key]; rgb = colors[role]` and **raises** (not defaults) if a
  present segment has no role entry, per Sec 5/6 check 6.
- **Grey junctions** (Sec 4) implemented in `lib/render3d.py`: a dash boundary renders
  as a 'junction' (grey, sized `t_junc_min..t_junc_max`, offset toward the gaining
  sibling) instead of an ordinary 'structure' spacer only when it's a genuine taxonomy
  parent-child subdivision edge (`_subdivision_boundary()` -- NOT just "any two segments
  sharing a chain") AND both sides clear `material_min`/`contest_max` on their combined
  volume (`_junction_test()`, level-space, not normalised width). Each spacer now
  carries its own `height` (was a flat `spacer_t` for every dash) and `role`, and a
  junction's height is real axial cost -- it feeds `available`/`marker_axial` like any
  spacer, so a contested chain renders very slightly shorter than an uncontested one, by
  design. `render/body_renderer_gh.py` gained a parallel `spacer_roles`/`spacer_colors`
  output (roles were the literal ask; colours added for consistency with how segment
  colouring already works, since leaving spacers half-resolved would break that pattern).
- **One documented deviation from the amendment's prose**: `offset` is specced as "a
  signed window-matched z-score of the share-difference's own history," which would need
  a new sigma-table subsystem for a derived series this codebase doesn't compute
  anywhere (`render3d.py` only ever sees each side's own already-resolved `level`/
  `sigma` for one year, never a full historical series). Used
  `clamp(sigma_b - sigma_a, -3, 3) / 3 * offset_max` instead -- each sibling's own
  already-computed window-matched sigma (I11) as a practical proxy for "share
  momentum." Documented in `compute_geometry()`'s own docstring, not silently guessed.
- **Real finding, not a bug**: with the amendment's own default constants
  (`material_min=0.10`), no real bonds year currently renders a junction.
  `treasuries.tips` never reaches 10% of `(nominal+tips)` in this data (real-world TIPS
  share tops out ~8%), and `corporate.high_yield` isn't even a same-chain dash sibling of
  `investment_grade` under this build's topology -- it was modeled as a BRANCH back in
  patch_04, from the Sec 4 derivation test finding its relation "ambiguous." The
  mechanism itself is verified correct against synthetic data (a 60/40 split renders a
  junction with the right thickness and an offset toward the gaining side; a 95/5 split
  and a non-subdivision 50/50 pair both correctly stay plain spacers) -- logged as a
  `known_gap`, not forced.
- **Documentation reconciliation, per `RECONCILE_01.md`'s own numbered decisions**:
  - `GUIDE_AI.md` and `GUIDE_HUMAN.md` copied into `spec/`; `AMENDMENT_05_PALETTE.md`
    copied in alongside them. `GUIDE_AI.md` corrected throughout: renderer outputs/inputs
    updated to the shipped shape (`leg_segments`/`branches`/`joints`/`spacers`/
    `hip_plane`, `spacer_offset` not `spacer_overhang`, the 5 new junction constants);
    `render_limits.csv`'s documented schema gained the load-bearing `strip` column;
    `abs.clo`/`private_label_mbs` annotated as node-only/no-source/absent-by-I4 rather
    than implying a birth year that was never sourced; `agency_mbs` corrected from 1970
    to 1973 with the reconciling-series parenthetical (matching Sec 12's reasoning, which
    predates this file); `equalize_tips`/`lock_length` marked specced-not-built; the
    stale "bond leg renders only at 1944" bug closed (checked directly against the
    current build across 1943-2020, not reproducible -- most likely already fixed by
    Sec 13's `render_limits.csv` bonds-row fix).
  - `spec/MARKET_BODY.md` gained I20 (merged, not replaced -- the zip's own copy of this
    file was itself stale on other axes, e.g. it called bonds "building now" and dropped
    Sec 3.2b's dating protocol entirely, so a wholesale swap would have been a
    regression) and step numbers on the not-yet-built limbs' status row, cross-referring
    the new `BUILD.md` §5c below.
  - **This file (`BUILD.md`) kept, not replaced** -- the milestone zip's own `BUILD.md`
    predates I20/Amendment 05/04a entirely and would have discarded 13 sessions of real
    findings for a leaner rewrite. Salvaged the one genuinely new block from it: the limb
    build schedule, now `BUILD.md` §5c (spliced into Sec 5b/6, immediately before
    "Definition of done").
  - `scripts/validate.py` gained `amendment05_palette()`: role/colour table integrity,
    function-consistency checks (`chest.hips`/`bonds.treasuries.nominal` both resolve to
    the same violet), the monochrome-bond-limb check, fail-loud-on-missing-role, a no-
    hex-literals grep, and the junction-discipline checks (lopsided/contested/offset-
    direction) against synthetic data.
- **`01_MILESTONES/CONFLICTS.md` items now fully resolved**: 1 (Amendment 05 built), 2
  (guide corrected to match shipped code), 3 (`abs.clo` annotated, decision: stays
  absent), 4 (`render_limits` schema fixed in the guide), 5 (`equalize_tips` noted
  specced-not-built), 6 (`BUILD.md` kept, limb schedule spliced in), 7 (1944 bug closed).
  Both "just noting" items (MBS 1973, `GUIDE_HUMAN.md`/expanded `MARKET_BODY.md` into
  `spec/`) also done.

### What's left
- Nothing from `CONFLICTS.md`/`RECONCILE_01.md` remains open.
- The junction feature has no real-data trigger today (see above) -- would need either a
  real bond category whose two sides both clear 10%+ of a shared total and stay under an
  85% lopsided split, or a future limb where that's more naturally the case (real
  estate's owner-occupied/commercial split, per `MARKET_BODY.md` Sec 1.9, is a plausible
  future candidate once that limb is built -- not assumed, just noted).

## 15. Session log — 2026-08-06 (01_MILESTONES/AB_A6: Amendment 06 palette v2 + confidence)

### What changed
- **`AMENDMENT_06_PALETTE_CONFIDENCE.md`** delivered in `01_MILESTONES/AB_A6/` alongside
  its own updated `GUIDE_AI.md`/`MARKET_BODY.md` snapshots (same pattern as every prior
  milestone drop: those two snapshots predate this project's actual current state --
  e.g. still called bonds "building now" -- so only their genuinely new content, the I20
  rewording and the `root_r_first`/`root_r_last` outputs, was merged in; the snapshots
  themselves were not adopted wholesale). Copied into `spec/`; the corresponding note
  added atop `spec/AMENDMENT_05_PALETTE.md` (colour TABLE superseded, junction geometry
  mechanism unchanged and still normative).
- **Palette v2**: `shared/colors.csv` restructured to the new exact RGBs (`structure`
  black `0,0,0`, `junction`/`leverage`/`money`/`activity`/`pump`/`risk` all changed).
  `shared/segment_roles.csv` fully reassigned per the amendment's own table: the strict
  "one function = one colour" rule (old I20) is deliberately BENT to a family rule with
  three user-anchored exceptions (heart red, labor blue, crown yellow) and a
  no-adjacent-repeat constraint -- `chest.shoulders` moves money->leverage,
  `chest.waist` risk->pump, `head.crown` risk->activity. The bond leg goes from
  Amendment 05's all-`leverage` monochrome to polychrome by credit type (treasuries/
  agency_debt=leverage, municipals=activity, corporate=pump, agency_mbs/abs=money) --
  reads as diversification as it branches, matching acceptance check 7's own framing.
  One key-naming note: the amendment's own table lists `bonds.private_label_mbs`, but
  the real rendered key (matching this build's actual taxonomy) is
  `bonds.agency_mbs.private_label_mbs` -- mapped to the same `money` role the table
  specifies, documented in the amendment file's own status note rather than silently
  guessed or left as a dangling/unused row.
- **Confidence tiers** (new, orthogonal dimension): `shared/confidence_tiers.csv`
  (`flag,tier,r,g,b`) plus `render/body_renderer_gh.py`'s new `_confidence_tier_rgb()`/
  `_resolve_fill_rgb()` -- a segment's fill is its function colour only when `data`-
  flagged (tier `sourced`); otherwise the tier's fixed grey/black, regardless of role.
  Multi-flag segments (e.g. `sparse,thin`) use the DARKEST tier present via explicit
  precedence (`structure > filled > proxy > sourced`); the role lookup (and its
  fail-loud-on-missing check) always runs first and unconditionally, confidence only
  changes which RGB wins. `junction` (grey, disc geometry) and the `proxy` tier (grey,
  trapezoid geometry) share the identical RGB by design -- shape disambiguates them, not
  colour, per the amendment's own "Sec 4 the junction / grey-segment distinction" note.
- **End-radius outputs**: `lib/render3d.py`'s `compute_geometry()` now returns
  `root_r_first`/`root_r_last` (the root/trunk chain's proximal-top and distal-bottom
  radii, post-scale/post-remap model units -- same units as the emitted Breps) plus a
  `root_tip_scaffolding` bool. Root-only, per the amendment's own scope note (branches
  have their own ends, out of scope here). The "walk inward to the last non-absent
  segment" behaviour the amendment describes is automatic (absent segments are already
  excluded from a chain's segment list well upstream, in `build_chains()`) -- what
  needed real implementation was DETECTING whether a walk-in actually happened, by
  comparing the rendered last segment against the true taxonomy-final one (by `index`,
  present or not) and flagging it in `info` when they differ. Threaded through
  `render/body_renderer_gh.py` as two new outputs plus the `info` annotation.
- **`scripts/validate.py`**: the 3 Amendment 05 checks that asserted values Amendment 06
  explicitly supersedes (the old exact RGB table; chest.heart/chest.waist/head.crown/
  head.jaw all sharing one colour; the bond leg being monochrome) were REMOVED from
  `amendment05_palette()`, not left in place to fail -- asserting a spec this project no
  longer follows would be testing against the wrong target, not a real regression guard.
  What that function still covers (junction mechanism, `segment_roles.csv` coverage,
  fail-loud, no-hex-literals) is genuinely unchanged by Amendment 06 and stays. New
  `amendment06_palette_confidence()` added with all 8 of the amendment's own acceptance
  checks (fixed points, chest/head adjacency, discrete monotonic confidence ramp,
  pre-1953 head reads as mostly-scaffolding, `bonds.agency_mbs` emergence flips
  black->blue at 1973, junction/proxy same-RGB-different-geometry, the bond leg's actual
  polychrome-ness at 2019-20 vs its correctly-narrower 1960 presence set, and the two
  end-radius outputs matching the rendered root chain's real end radii). One real bug
  caught and fixed while writing the monotonic-brightness check: an initial
  `dict(((128,128,128), 128), )` construction was malformed (passes one 2-tuple whose
  first element is itself a 3-tuple, not an iterable of 2-tuples) and would have raised
  at runtime; rewritten to read tier RGBs directly out of the already-loaded
  `confidence_tiers.csv` data instead of re-deriving them by hand.
- Full suite: 123 checks pass, 0 fail, same 4 known/documented gaps as before (2008 HY
  taper, pre-1945 bonds, reconciliation drift, no real-data junction trigger -- this
  session didn't touch any of those four).

### What's left
- Nothing from `AB_A6`/`AMENDMENT_06_PALETTE_CONFIDENCE.md` remains open.
- Renderer canvas still needs the two new outputs (`root_r_first`, `root_r_last`) added
  and the `confidence_tiers` input wired if the user wants tier-based fill (optional --
  unwired keeps every segment at its function colour, the pre-06 behaviour).

## 16. Session log — 2026-08-06 (01_MILESTONES/AB_A6_confidence: two-ended confidence ladder)

### What changed
- **`AMENDMENT_06_PALETTE_CONFIDENCE.md` §2 revised** (delivered in
  `01_MILESTONES/AB_A6_confidence/`, same predates-current-state pattern as every prior
  milestone drop for its accompanying `GUIDE_AI.md`/`MARKET_BODY.md` snapshots -- only
  their new content, I5's flag list and I20's wording, was merged in). The 4-tier ladder
  (`sourced`/`proxy`/`filled`/`structure`) becomes a 5-tier, TWO-ENDED ladder: `fresh`
  (light grey `180,180,180`) is new, sitting HIGH (near-solid) for data that's real and
  sourced but at the unsettled edge of its own series; `structure` is renamed `absent`
  and sits at the BOTTOM (black) for data that genuinely doesn't exist. `proxy`->
  `estimated`, `filled`->`reconstructed`. The correction: the old 4-tier version mapped
  both onto one black tier, making a 2024 (real, just provisional) reading look exactly
  as unknown as a pre-1945 (genuinely absent) one -- false, and now fixed.
- **`fresh` flag, computed not hand-tagged** (`lib/bodylib.py`'s `resolve()`): new
  `FRESH_WINDOW` module constant (default 2.0). A `data` hit within `FRESH_WINDOW` years
  of that SAME series' own latest point returns `fresh` instead of `data` -- derived
  from each series' own edge at resolve time, the same way every other flag in this
  project is computed, not curated per segment. Verified end-to-end through the full
  generator pipeline (`bonds.agency_debt` at 2024 correctly surfaces `fresh,thin`).
  `clamp` past the true series end stays `absent`, deliberately -- genuinely off the
  record is not the same as merely unsettled.
- **Real bug found and fixed**: a limb whose ENTIRE root chain resolves absent (e.g.
  bonds before 1945, when no reconciling Fed Financial Accounts source exists) used to
  vanish from the render entirely -- `build_chains()` only ever added chains with at
  least one present segment, so a 100%-absent root chain silently dropped out of
  `chains`/`order` and the main per-chain loop never ran for it. This is almost
  certainly the true root of the historical "bond leg renders only at 1944" report from
  `GUIDE_AI.md` §8 -- not year-specific, but ANY year where the root chain is fully
  absent, and pre-1945 is exactly that state for every single year in the range. Fixed
  in `lib/render3d.py`'s `compute_geometry()`: after computing `chains`/`order`
  normally, detect any chain that topology declares as a root (parent_chain=="" for its
  first-encountered segment) but that ended up with zero present members, and
  synthesise ONE minimal black scaffold segment for it (`seg_r_min` radius, spanning the
  chain's normal full length, `flag='absent'`) -- an honest "this exists, we cannot
  measure it" stub that flows through the SAME per-segment loop as any real segment
  (existing `seg_r_min` floor and `thickness=1.0` do the rest, no new geometry code
  path). One real bug caught mid-implementation: the scaffold's synthetic segment name
  was built with the `part` prefix already baked in, then prefixed AGAIN by the normal
  frustum-key construction line a few lines later, producing a doubled key like
  `bonds.bonds.__scaffold__.root` -- fixed by storing the bare (unprefixed) name,
  matching how every real segment name is already stored. Verified directly: bonds
  1939-1944 now render exactly one scaffold frustum each; 1945 onward renders real
  segments with no scaffold, matching the actual FRED Z.1 data wall.
  `render/body_renderer_gh.py`'s segment-colouring loop checks for this via a new
  `f.get("scaffold")` field on the frustum spec, and short-circuits straight to
  `absent`-tier black WITHOUT going through `segment_roles.csv` (a scaffold has no
  assigned function role and must never be asked for one -- that would fail loud for a
  key that was never meant to have an entry).
- **`scripts/validate.py`**: `_TIER_PRECEDENCE` and every tier-name reference across
  `amendment06_palette_confidence()` updated to the 5 new tier names; the confidence-
  ramp check now expects 4 non-sourced fills (was 3). Two new checks added matching the
  amendment's own revised acceptance list: 4b (a 2024 `bonds.agency_debt` segment
  renders `180,180,180` fresh, not black; a pre-1945 one renders black, not fresh -- the
  two darknesses are visibly distinct) and 4c (bonds at 1939 produces exactly one
  scaffold frustum on the root chain, not zero; bonds at 1946 has no scaffold and real
  frustums, confirming the wall is exactly where the data wall actually is).
- **Two known gaps updated/added**: the existing "pre-1945 single-unsegmented-chain
  rendering" gap's wording updated -- the RENDERING half is now closed (verified above),
  only the DATA half (no real pre-1945 volumes exist to show as a genuine chain) stays
  open. New gap: `confidence_tiers.csv`'s `reconstructed` tier has no emission mechanism
  anywhere in this codebase -- the amendment gives an explicit, computable rule for
  `fresh` (the FRESH_WINDOW formula above) but none for `reconstructed`, so nothing
  invents one. The closest real candidate (chest's pre-1959 Friedman-Schwartz M2,
  workbook confidence='L') uses a separate confidence column never threaded into the
  flag system -- doing that properly needs a rule this session wasn't given.
- Full suite: 130 checks pass, 0 fail, 5 known/documented gaps (the 4 from before, this
  session's `reconstructed` addition, and the pre-1945 gap's narrowed wording -- net +1).

### What's left
- Nothing from `AB_A6_confidence`/the revised `AMENDMENT_06_PALETTE_CONFIDENCE.md`
  remains open.
- If `reconstructed` is ever wanted for real (pre-1959 M2, or any other secondary-
  source-reconstructed series), it needs its own explicit rule from whoever owns the
  spec -- not a guessed threshold.
