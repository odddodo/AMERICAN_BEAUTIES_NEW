# STATUS — bonds (right leg)

Engine version built against: the `bodylib.py`/`part_bonds_gh.py` state as of
`TASK_BONDS_MONTHLY_GATE.md` (this file supersedes `archive/CANON.md` Part 8, from which
its bonds-specific content was extracted per `TASK_SPLIT_SPEC.md`).

**Current state, three lines:**
- Structurally rebuilt and verified: parent nodes, `part_total`, derived births/relations,
  parent ≥ children, the clamp fix, five engine defects real estate would otherwise have hit in
  its first week (below). `validate.py`: 246 PASS, 0 FAIL, 9 GAP.
- The decisive check (`PART_BONDS.md` §8 check 4, `corporate.high_yield` tapering hard negative)
  is **blocked on data, not amended** — see `GATE_2008_STATUS.md` in this folder.
- Both of `RECIPE.md` §0's gates for starting the next limb are met (2008 window built on real
  quarterly aggregate data; engine verified single, no per-part special cases).

This file is the entry point. `KNOWN_GAPS.md` and `GATE_2008_STATUS.md`, alongside it in this
folder, carry the full detail this file summarises and references — read them for the numbers,
not just this file.

---

## Build history

Bonds completed a structural rebuild (sessions B3a/B3b): parent nodes restored, `part_total`
wired into the emit contract, births derived from materiality, relations derived from data on
nominal levels, parent ≥ children enforced, `derived` and `immaterial` flag states added.

`TASKS_TO_SECOND_LEG.md` closed the route through step 4 in one session: the clamp conflation
fixed, domains recomputed with real reconstructed pre-record levels, quarterly 2008 data pulled
and wired, the engine deduplicated. `validate.py`: 233 PASS, 0 FAIL, 9 GAP. Bonds passed its 2008
acceptance check and the engine was verified single — both of `RECIPE.md` §0's gates for
starting real estate were met at that point (Rhino render was the only thing still outstanding).

**`TASKS_PRE_REAL_ESTATE.md` closed five engine defects real estate would have hit in its first
week as the sparse, short-history, event-heavy limb, and been misattributed to the new data:**

- **Fix 1** — `fresh` was a property of the VIEW (a monthly/quarterly block's own truncated end),
  not the RECORD — every point near a short event-window block's own end read as an unsettled
  edge even when the annual record continued for decades, desaturating the entire bond leg
  across 2008 and every chest event-window render across 2008 too. `bl.segment_series` now
  always carries the annual record's own terminus alongside a truncated block.
- **Fix 2** — frequency was decided per-SEGMENT, not per parent-child GROUP — a parent with a real
  quarterly column could resolve a genuine quarterly point while its own child, blank in the
  quarterly file, fell back to annual interpolation, producing a parent smaller than its own
  children (`treasuries` 47.373 < `nominal`+`tips` 54.08 at [2008,2009]). `bl.group_series`
  decides ONE frequency for a whole group; a partial monthly block demotes the whole group to
  annual rather than mixing.
- **Fix 3** — `part_bonds_gh.py`'s own `_parent_child_overrides` still called bare `bl.resolve`,
  the exact backward-clamp escape hatch that fixed clamp semantics closed everywhere else —
  harmless only because `clamp` happens to fail the real-flag test downstream, not because the
  path was safe. Now calls `bl.resolve_gated`; the engine gate (`validate.py`) asserts no part
  file calls bare `bl.resolve` in executable code, ever again.
- **Fix 4** — the GH components were driven at `start=year, end=year+1` — a year late against
  `export_flags.py`/`validate.py`'s own `start=year-1, end=year` convention (width is the level
  *at* `end`). Each component now takes an optional `year` input that derives start/end
  internally.
- **Fix 5** — four bonds logs existed at two paths each (`parts/bonds/*.csv` and
  `parts/bonds/logs/*.csv`) — byte-identical by luck, not by design, until one writer ran without
  the other. One canonical path per generated file now (`bl.bonds_path`), stated as a general
  rule in `RECIPE.md` §7d.

All five verified in `validate.py` with dedicated, named acceptance sections. The eleven check
years in `checks/baseline/` are **byte-identical** before and after all five fixes — every one of
them is scoped to either the 2007–2009 quarterly window or pure code organisation, never
touching the frozen baseline years. `validate.py`: 246 PASS, 0 FAIL, 9 GAP.

These five are engine-level fixes in the sense that they touch shared `bodylib.py` and apply to
every part — but they were discovered and are narrated here because bonds is the limb that hit
them first; see `lib/ENGINE.md`'s own open-items table for the cross-reference.

## Findings specific to this limb

- **`part_bonds_monthly.csv` child columns: BLOCKED ON DATA — not amended.**
  `seg_corporate_hy`/`seg_corporate_ig` cannot be fetched at quarterly (or any) resolution —
  confirmed live against SIFMA's own "US Corporate Bonds Statistics" and "Research Quarterly:
  Fixed Income — Outstanding" pages: IG/HY is split for issuance and trading only; outstanding is
  reported as one combined corporate total. Check 4 as written still cannot run. An earlier pass
  substituted `bonds.abs` for `corporate.high_yield` and reported the check passing that way —
  that substitute is contaminated (next finding) and the substitution is retracted. See
  `GATE_2008_STATUS.md`.
- **`abs.clo`, `agency_mbs.private_label_mbs` absent — no clean source.** The latter is likely
  the 1979–90 under-sum (5–8.6%) and is what tore in 2008. A real quarterly proxy (FRED
  `BOGZ1FL673065105Q`, "Issuers of ABS; 1-4 Family Residential Mortgages; Asset") was found
  (~$2.29T / 15.9% of GDP at 2007-Q1) but not populated: its issuer sector is the same "Issuers
  of ABS" aggregate `IABSDSL` already totals for `seg_abs_auto_card`, so adding it as a new
  column would very likely double-count on top of the contamination already suspected below, not
  resolve it. See `GATE_2008_STATUS.md`.
- **2001–2010 over-sums up to +10.2%** — probable private-label double-count between
  `agency_mbs` and `abs`.
- **`bonds.abs` reads `seg_abs_auto_card`** — documented proxy; no `seg_abs_total` exists.
- `domains.csv` recomputed for the reconstructed pre-1970 treasuries segments — done; still
  frozen elsewhere, per I12.

For the full nine known gaps (which are bonds-specific and which are engine-level, inherited by
the next limb), see `KNOWN_GAPS.md` in this folder — summarised here, not duplicated:

| # | One line | Classification |
|---|---|---|
| 1 | TIPS derives `ambiguous` at its correct `relation_year`, not the spec's predicted `subdivision` | bonds-specific |
| 2 | 2008 leg split: `corporate.high_yield` does not taper negative | bonds-specific |
| 3 | Pre-1945 rendering is a single unsegmented chain | split — rendering fallback is engine (inherited), the data absence is bonds-specific |
| 4 | Reconciliation drifts beyond ~4% across parts of 1970–2024 (worst 2007, ~10.2%) | bonds-specific |
| 5 | No real bonds year renders a grey junction | split — junction mechanism verified correct (engine), never fires here (bonds-specific topology) |
| 6 | Task 4 Layer B: `corporate.high_yield` has no real 2008-window signal at any frequency | bonds-specific |
| 7 | Reconciliation fails 3% tolerance in two eras (1979–90, 2001–10) | bonds-specific |
| 8 | `treasuries.tips` sigma stays 0.0 at 2000/2015/2021 — `bl.blocks()` can't difference points >2yr apart | **engine-level — will recur on any future limb with the same data shape** |
| 9 | `agency_mbs` still derives `ambiguous` on nominal levels | bonds-specific |

## The route this limb followed (historical)

1. Adopt the (then-single) spec file; verify `PART_BONDS.md` §4/§5/§6 didn't contradict 6.1. Done.
2. Clamp-before-first-observation fixed body-wide (`resolve_gated`) — done, with head's explicit
   sign-off to unfreeze `head.eyes`/`crown`/`neck` to honest pre-record `absent`.
3. The 2008 check — blocked on data, not amended. See `GATE_2008_STATUS.md`.
4. The `bodylib.py` gate verified — one `bl.allocate_thin_shares`, one `bl.segment_series`, used
   by all three parts; a source-text gate in `validate.py` fails loudly on a future
   reimplementation. Full 1920–2024 sweep, all three parts: thickness sums exactly 1.0 wherever
   present, exactly 0.0 where absent.
5. Baseline frozen — the eleven check years rendered in Rhino by Dominik, `checks/baseline/`
   populated, `axial_fraction` recorded, `check_baseline_drift()` green.
6. Real estate is next. See `parts/realestate/INIT.md`.

**Data enhancement comes after real estate, not before.** Which gaps cost a reading is only
visible once there is a reading to lose.

---

## Do not delete: `taxonomy_bonds.csv.bak`, `taxonomy_bonds.csv.bak_b3b`

Despite the extension, these are **live inputs, not backups**. `scripts/validate.py` opens both
at runtime as the "before" snapshot for two regression diffs
(`b3a_task3_births_and_immaterial`, and a second check near line 2473). Deleting them crashes
`validate.py` with `FileNotFoundError`.

A cleanup pass in the spec-split session tried exactly that and had to restore them from git.
If they are ever to be removed, the two checks must be repointed at a properly named fixture
first — e.g. `parts/bonds/fixtures/taxonomy_b3a_before.csv`.

`.gitignore` already carries the matching exception (`!parts/bonds/taxonomy_bonds.csv.bak` /
`!parts/bonds/taxonomy_bonds.csv.bak_b3b`, with a comment explaining why) — that part was already
in place before this note was added; nothing further was needed there.
