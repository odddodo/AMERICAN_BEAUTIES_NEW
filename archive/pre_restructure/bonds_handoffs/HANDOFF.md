# HANDOFF — B3a bond limb structural fixes

Session covering `01_MILESTONES/AB_START_FROM_SCRATCH/TASKS_BONDS_STRUCTURAL.md`, all
four tasks, in order, each gated on the previous passing. `scripts/validate.py` is green
(all checks pass, 8 documented gaps — up from 6 going in, both new ones explained below).
No data-enhancement work, new series, domain recompute, or 2008 acceptance check was
started, per the task file's own explicit gate.

---

## Task 1 — parent nodes + aggregate column wiring

Restored `bonds.treasuries` / `bonds.corporate` / `bonds.abs` as real taxonomy nodes
(`aggregate=1`), wired the two previously-unread continuous columns
(`seg_treasuries_total`, `seg_corporate_total`) to them, made aggregates participate in
resolution/reconciliation but never render, and blanked 41 literal pre-birth `0.0` cells
(`seg_agency_mbs` 1945–47, `seg_abs_auto_card` 1945–82 — that explicit pair only, never a
wildcard).

**Reconciliation** (`reconciliation_log.csv`, all 80 years 1945–2024): the two named
tolerance windows pass exactly as specified (1970–78 within ±1.2%, 2013–24 within
±0.8%). The two named failing eras fail in the predicted direction and rough magnitude
(1984 −8.61%, matching the task doc's own figure exactly; 2007 +10.17%, matching within
0.03pp). Not fixed — both are data questions (`private_label_mbs` never populated;
probable double-count between `corporate_total` and a structured-finance series) for the
enhancement phase.

**New finding, not in the task doc:** 1945–1969 residuals are much larger still (e.g.
1945: seg_sum 44.67 vs part_total 109.13, a −59% residual) — not examined by the task's
own named windows. Root cause: `bonds.treasuries`'s own column (`seg_treasuries_total`)
starts in 1970, but its asserted `birth` is 1945 (matching the limb's overall data start,
not this specific column's). For 1945–1969 it's past its own birth gate, so it takes the
*normal* resolve path — which clamps **backward** to 1970's value for every one of those
25 years. This is the same root cause as out-of-scope item 2 below (clamp conflates
before/after), now with a second, larger, previously-unmeasured example. Not fixed here.

## Task 2 — `part_total` in the emit contract

New `part_scalars` output (`part_total`, `part_total_flag`, `data_fraction`, `seg_sum`,
`residual_pct`), resolved through `bl.resolve` exactly like a segment. Chest and head now
explicitly emit `part_total: None` / `flag: absent` (previously implicit). Both are
carried into `export_snapshot.py`'s output, plus `MARKET_BODY.md` §3.1's `data_frac`
field (honestly `None` there — that script builds no geometry, so it has nothing to
compute a coverage fraction from; see Task 4/deliverables section below for where a real
one now exists).

Exact levels verified: 1945 = 109.1289, 2021 = 234.2297. 2015 `residual_pct` within
±0.5%. 1939 correctly emits `None`/`absent` (before `part_total` has any data at all).

## Task 3 — one birth-year rule + the `immaterial` flag

`scripts/compute_births.py`: materiality test (first year `seg/part_total >= 2%`,
sustained 3 years), computed two different ways depending on data shape —

- **Dense** (continuous annual real data): reproduces `agency_debt`=1959,
  `agency_mbs`=1973, `abs.auto_card`=1987 **exactly**, matching the task doc's own
  reference table to 4 decimal places on share-at-birth.
- **Sparse** (real observations years apart, e.g. `treasuries.tips`'s 3 points): only
  trusted if the real observations are monotonically non-decreasing (no observed
  reversal) — interpolates a crossing year and confirms it's sustained to the dataset's
  end. `treasuries.tips` computes to **2011** (predicted range: "somewhere in the
  2010s" ✓). `corporate.high_yield`'s 5 points **do** reverse (2.99% in 1988 → 2.39% in
  1992 — a real, observed drop) — logged `insufficient_data`, left asserted at 1983, per
  the task's own explicit "do not interpolate a birth year out of five points."

`treasuries.tips`'s taxonomy birth moved 1997 → 2011; 1997 is preserved verbatim as
`first_issuance=1997` in a new `comment` column, not lost.

**`immaterial` flag**: `part_bonds_gh.py`'s birth gate now queries the real series
regardless of the birth test. If real data exists before birth (e.g. `seg_agency_mbs`
from 1948, 25 years before its 1973 birth), the segment reports its real, measured level
with flag `immaterial` — distinct from `absent` (no data source at all). Verified:
`agency_mbs` is `immaterial` 1948–1972, `absent` 1945–1947 (its own column starts 1948).
Both still render zero geometry (`bl.apply_render_limits` treats them identically) — only
the flag differs, so the storytelling protocol (I17) can distinguish "doesn't exist yet"
from "exists, not material yet."

**Bug caught and fixed during this task, not in the doc**: naively trusting
`bl.resolve()`'s return value to decide `immaterial` vs `absent` is wrong — `bl.resolve`
clamps **backward** before a series' first point the same way it clamps forward after the
last one (the documented, out-of-scope clamp-conflation issue, item 2 below). Querying
`bonds.agency_debt` at 1930 (its own column starts 1945) would have clamped backward to
1945's value and been misread as real "immaterial" data. Fixed by gating on the series'
own real first year (`min(series.keys())`) instead of trusting the resolve flag. This
also silently fixed a second contamination: `bonds.abs`'s proxy column
(`seg_abs_auto_card`, real data only from 1983) was being clamp-backward-filled into the
1970s reconciliation sum before this fix — the 1970–78 window numbers in this document
are *after* the fix.

## Task 4 — derive `relation` from the data (B3)

**Prerequisite**: `shared/sigma_tables.csv` had rows for `treasuries.tips` /
`corporate.high_yield` (not literally absent) but `sigma=0`/`n=0` for every window, **and
zero rows at all** for the three new Task 1 aggregate keys. Ran
`scripts/compute_sigma_tables.py` with `treasuries`/`corporate`/`abs` added to the bonds
map (reading `seg_treasuries_total`/`seg_corporate_total`/`seg_abs_auto_card`, the last a
documented proxy) — all three now have real, non-zero sigma. `treasuries.tips` and
`corporate.high_yield` remain `sigma=0`/`n=0` — confirmed genuine, not a missing-row bug:
see finding below.

`scripts/derive_relations.py` implements the exact §4 test (subdivision / branch /
ambiguous) at each segment's own birth year, tolerance = that year's own Task 1
reconciliation residual. Results (`relation_derivation_log.csv`):

| Segment | Test | Result | vs. doc's prediction |
|---|---|---|---|
| `treasuries.tips` | subdivision | **subdivision** | ✓ matches |
| `agency_mbs` | branch | **ambiguous** | ✗ diverges — investigated below |
| `corporate.high_yield` | none | **insufficient_data** | ✓ matches (doc's own prediction) |
| `agency_debt` | branch | **branch** | reclassified from asserted `subdivision` — see below |
| `treasuries.nominal`, `municipals`, `corporate.investment_grade` | none | `left_censored` | born at the dataset's own 1945 edge, no "before" state exists to test |

**New finding 1 — `agency_mbs` derives `ambiguous`, not the doc's predicted `branch`.**
`part_total`'s own 1972→1973 change is **−1.8866** (it *fell*), while `agency_mbs` itself
only contributed **+1.266** that year — the branch test's "part_total steps up by ≈ the
new segment" fails by 3.15, far outside 1973's own (unusually tight) 0.13 reconciliation
tolerance. Root cause, confirmed by direct inspection: `seg_treasuries_total` dropped
−2.10 that same year — broad macro/GDP-ratio noise, unrelated to `agency_mbs`, that
happens to dominate a newborn segment's small initial contribution. This is not a code
fault; it's a real property of testing a single-year `part_total` delta against real,
noisy annual data. Written back as the honestly-derived `ambiguous` — forcing it to
`branch` to match the doc's prediction would be exactly the "assign the notation by
judgement" this task exists to stop.

**New finding 2 — `treasuries.tips` sigma is still 0 after the sigma-table fix, contrary
to the task's own acceptance check 4 prediction.** Root cause: `seg_treasuries_tips` has
exactly 3 real observations (1997, 2005, 2017); every consecutive pair is more than
`compute_sigma_tables.py`'s 2-year block gap, so `bl.blocks()` places each point in its
own 1-observation block and no window length ever finds 2 real points to difference —
`n=0` for every row, identical before and after this task's sigma-table run.
`corporate.high_yield` is the same shape (5 points, gaps up to 11 years) for the same
reason. This directly reconfirms the task's own separately-flagged consequence: **the
2008 leg split (`PART_BONDS.md` §8 check 4) cannot pass in principle** until real
intra-gap observations exist (`part_bonds_monthly.csv`, out-of-scope item 4) — not
something this pass can fix without inventing data.

**`agency_debt` reclassified `subdivision` → `branch`.** Its taxonomy `parent` is the
bare limb root (`bonds`), not any aggregate — there was never anything for it to
subdivide *from*. The old `subdivision` label appears to have been an unchecked
assertion; the derivation (branch is the only test its taxonomy position even supports)
now matches its actual structure. Not one of the task's 3 named test cases, but the same
"do not assign by judgement" principle applied consistently.

**`abs.auto_card` derives `ambiguous`.** Its parent, `bonds.abs`, is a documented *proxy*
for the exact same `seg_abs_auto_card` column (Task 1b — there is no independent
`seg_abs_total`). The subdivision test therefore compares `abs.auto_card`'s own 1986
value against its own 1987 value under a different name — both tests pass trivially
because they're not independent measurements. Logged as genuinely ambiguous, with the
proxy relationship noted in the log; not investigated further, since the real fix (a
dedicated `seg_abs_total` source) is a data-enhancement question.

---

## Out of scope — raised, not fixed (task doc's own 7 items)

1. **`MIN_OBS=24` unreachable for annual data.** Every chest/bond segment is `thin` in
   all eleven check years; thickness is the equal-share fallback everywhere.
2. **`clamp` conflates two opposite conditions** (data wall vs. stale feed), sharing one
   flag/colour. **This session found a second, larger example**: `bonds.treasuries`'s
   1945–1969 reconciliation residuals (up to −59%) trace directly to this, on top of the
   already-known 2021 clamp-forward and head clamp-backward cases. Still the single
   largest correctness issue in the project; still needs Dominik's decision.
3. **`fresh` renders the best-sourced year (2021) as grey.** May be wrong for a
   final-vintage retrospective dataset.
4. **No `part_bonds_monthly.csv` exists.** Blocks the 2008 acceptance check — and, per
   this session's Task 4 finding, blocks `treasuries.tips`/`corporate.high_yield` from
   ever getting a real sigma without it.
5. **2010 GSE accounting break** (`agency_mbs` 37.21→7.65, `agency_debt` 18.74→42.93) —
   needs a `shared/anchors.csv` entry.
6. **`domains.csv` frozen over clamped plateaus** (`bonds.treasuries` hits width 0.99 at
   level 69.7) — needs a deliberate unfreeze, Dominik's call, after these fixes.
7. **`PART_BONDS.md` §6 says "~35 in the 1970s"; `part_total` says 63.3 in 1970.**
   Documentation/scaling discrepancy, not resolved.

## Out of scope — the head clamps to first observation (task doc's own callout)

`head.eyes` repeats 23.3473 at 1939/1944/1946/1956/1965/1972/1983/1987 (VIXCLS starts
1990); `head.crown` does the same (0.80 until 1954), `head.neck` too (0.64 until 1953).
Same root cause as item 2 above, but reads as *sourced* data rather than *missing* —
more damaging than the bond-side clamp because it defeats I17 (absence-first dating) for
three of the head's four segments across half the century. Not fixed: the head is "built
and frozen," needs an explicit unfreeze from Dominik, not a change made inside a bonds
task.

## New finding — `render3d.py`'s `data_fraction` is not a coverage metric

While building the eleven-year export (below), found that `lib/render3d.py`'s own
`data_fraction` output (axial data vs. joints/spacers) reads **1.0** for a fully
pre-1945, all-`absent` bonds leg — correct for what it actually measures (a lone
scaffold stub has no internal joints to subtract), but the opposite of what
`MARKET_BODY.md` §3.1 ("share of extent that is data") and `EXPORT_FLAGS.md`'s own worked
example (`bonds data_frac 0.00` for that exact case) both want. The two are genuinely
different quantities that happen to share a name. `scripts/export_flags.py` defines its
own explicit coverage fraction (non-`absent`-tier segment share) for all three parts
instead of reusing `render3d.py`'s value for bonds — documented in that script's header.
Not fixed at the source (`render3d.py`'s quantity is still correct and used elsewhere,
e.g. the Amendment 02 marker-budget checks) — just flagged as a naming collision worth
resolving deliberately, not silently, if `data_frac` is ever wired into `export_snapshot.py`
for real.

---

## Deliverables in this session

- `parts/bonds/taxonomy_bonds.csv` — 3 aggregate nodes, `aggregate` + `comment` columns,
  `treasuries.tips` birth/relation corrected, `agency_debt` relation corrected
- `parts/bonds/part_bonds.csv` — 41 pre-birth zeros blanked (Task 1d)
- `parts/bonds/part_bonds_gh.py` — aggregates, `part_scalars`, `immaterial` gate
- `lib/bodylib.py` — `resolve_part_total`, `build_part_scalars`, aggregate/immaterial
  exclusion in `apply_render_limits`
- `lib/render3d.py` — aggregate-skip in `build_chains`, scaffold-fix interaction guard
- `parts/chest/part_chest_gh.py`, `parts/head/part_head_gh.py` — `part_scalars: None`
- `scripts/export_snapshot.py` — carries `part_scalars` (all 3 parts) + `data_frac`
- `scripts/compute_births.py` (new), `parts/bonds/births_computed.csv` (new)
- `scripts/derive_relations.py` (new), `parts/bonds/relation_derivation_log.csv` (new)
- `scripts/compute_sigma_tables.py` — 3 new aggregate keys added to the bonds map
- `scripts/blank_pre_birth_zeros.py` (new, Task 1d, already run)
- `scripts/export_flags.py` (new) — per `EXPORT_FLAGS.md`
- `scripts/validate.py` — checks 1–4 as assertions (`b3a_task1_aggregate_nodes` through
  `b3a_task4_derive_relations`), plus fixes to pre-existing checks whose assumptions Task
  3/4 correctly overturned (the old hardcoded `agency_mbs -> branch` check, the 1960/2020
  present-segment sets, the pre-1945 `agency_debt` fresh/absent check)
- `parts/bonds/reconciliation_log.csv`, `births_computed.csv`,
  `relation_derivation_log.csv` — all populated and cross-checked above
- `spec/MARKET_BODY.md` — I5 and the `flags` output row updated to include
  `absent`/`immaterial` (previously undocumented despite being implemented)
- This file

## Eleven check years — re-rendered, text only

`scripts/export_flags.py` regenerates (from disk, this session):

- `export_flags_check_years.txt` — all eleven years (1939, 1944, 1946, 1956, 1965, 1972,
  1983, 1987, 2000, 2015, 2021), `key · level · flag · tier`, plus per-part `data_frac`
  per `EXPORT_FLAGS.md`'s format
- `coverage_summary.csv` — every head/chest/bonds key, `first_data_year` /
  `last_data_year` / `n_absent_years` / `n_recon_years`, resolved 1900–2024
- `flags_legend.txt` — the flag→tier mapping actually in use

**Images were not produced.** This environment has no Rhino/Grasshopper access — 3D
rendering and colour verification is user-side (per this project's established division
of labour; see `CLAUDE.md` §6/§8, Task F/T9). The text blocks above are a complete
substitute for the *data* half of `EXPORT_FLAGS.md`'s request; the *visual* half needs a
Rhino session with the updated `part_bonds_gh.py`/`taxonomy_bonds.csv`/`part_bonds.csv`
wired in, scrubbing the same eleven years.
