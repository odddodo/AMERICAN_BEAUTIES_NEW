# RESTRUCTURE_REPORT

Assembled `01_RESTRUCTURE/` per `TASK_CLAUDE_CODE_RESTRUCTURE.md`, copying from the source
tree at `../market-body` (git HEAD `20d2059`, matching the commit `CANON.md` was written
against). This is a copy-and-organise report; no logic was changed in any `.py` file, no CSV
was recomputed, and nothing was fixed in `CANON.md` Part 8.

> **Update, later session (`00_MILESTONES/TASKS_TO_SECOND_LEG.md`, Step 2 – Task 5):** the
> path-portability defect this report originally led with is **fixed**. Every `scripts/*.py`
> now computes `ROOT` from `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`
> instead of a hardcoded absolute path, so it runs correctly from wherever the folder actually
> lives. The four GHPython-embedded files (`part_bonds_gh.py`, `part_chest_gh.py`,
> `part_head_gh.py`, `render/body_renderer_gh.py`) can't use that trick — GH-pasted code has no
> reliable `__file__` — so their `_LIB` constant is still a hardcoded absolute path, now
> pointing at `01_RESTRUCTURE/lib` instead of `market-body/lib`. `python scripts/validate.py`,
> run from inside `01_RESTRUCTURE/`, now genuinely validates `01_RESTRUCTURE/`'s own data (231
> PASS, 0 FAIL, 9 GAP) instead of secretly reading `market-body`'s. Getting there also surfaced
> two more structural mismatches between this tree's reorganised layout and the scripts'
> assumptions, both fixed: (1) four bonds log files the target tree moved into
> `parts/bonds/logs/` are also needed flat at `parts/bonds/` (several scripts read them
> there directly) — now present in both places; (2) `validate.py` carried a `taxonomy_bonds.csv`
> B3a/B3b regression sentinel that reads two `.bak` snapshots as fixtures, and a `spec/`
> hash sentinel comparing against `market-body`'s original `MARKET_BODY.md`/`PART_BONDS.md` —
> the two `.bak` files are now present here too (and carved out of `.gitignore`'s `*.bak` rule
> by name, or a fresh clone would silently lose them again), and the spec hash sentinel is
> retired (skipped, not deleted) since it was asking whether one specific past session touched
> files that later, sanctioned work has since legitimately rewritten. `market-body/` itself was
> left untouched by this fix — see the git history of that repo, unrelated to this one, for
> the original session's own work.

**Read the last section first if you only read one.** ~~The tree as assembled does not actually
run from its new location — every script and every GH component hardcodes the old absolute
path.~~ Fixed, see the update note above — this was the single most important finding at the
time.

---

## 1. Files copied

### `spec/`
- `CANON.md`, `RECIPE.md` — copied from the two files already dropped at `01_RESTRUCTURE/`
  root (per `README_PACKAGE.md`'s handoff process) into `spec/`. Unedited.
- `GUIDE_HUMAN.md` — copied as-is from `market-body/spec/`.
- `PART_BONDS.md`, `PART_HEAD.md` — copied from `market-body/spec/`, then edited per §3 of
  the task (diff in §3 below).

### `lib/`
`bodylib.py`, `render3d.py`, `render.py` — copied from `market-body/lib/`, `.bak`/`.bak_b3b`
variants excluded, `__pycache__` excluded.

### `render/`
`body_renderer_gh.py` — copied, `.bak`/`.bak_b3b` excluded.

### `parts/bonds/`
`part_bonds.csv`, `part_bonds_dataset.xlsx`, `part_bonds_gh.py`, `taxonomy_bonds.csv`,
`TAXONOMY_README.md` copied (all `.bak*` variants excluded). `logs/` holds
`births_computed.csv`, `parent_child_log.csv`, `reconciliation_log.csv`,
`relation_derivation_log.csv` (per §2). `HANDOFF.md`/`HANDOFF_B3b.md` went to
`archive/pre_restructure/bonds_handoffs/`, not `parts/bonds/`, per §2.

**Missing from source, noted per §1:** `part_bonds_monthly.csv` does not exist anywhere in
`market-body` — `LOAD.md` already says this ("bonds has not passed its 2008 acceptance
check"). Not created here; `csv_monthly`-style wiring for bonds simply has nothing to point at
yet.

### `parts/chest/`, `parts/head/`
All four listed files per part, copied directly — no `.bak` variants exist for the chest/head
CSVs or workbooks; `part_chest_gh.py.bak` and `part_head_gh.py.bak` were excluded.

### `scripts/`
All 11 non-`.bak` `.py` files from `market-body/scripts/` copied; `compute_sigma_tables.py.bak`,
`export_snapshot.py.bak`, `validate.py.bak`, `validate.py.bak_b3b` excluded; `__pycache__`
excluded.

### `shared/`
`anchors.csv`, `colors.csv`, `confidence_tiers.csv`, `denominator.csv`, `domains.csv`,
`events.csv`, `render_limits.csv`, `segment_roles.csv`, `sigma_tables.csv` copied (`.bak`
variants of `confidence_tiers.csv`/`sigma_tables.csv` excluded). `flags_legend.txt` copied here
from `market-body/`'s repo root, per the target tree's placement — it lived outside `shared/`
in the source.

### `checks/`
`coverage_summary.csv` copied from `market-body/` root. `baseline/` holds
`export_flags_check_years.txt` and `export_flags_b3b_verification.txt`, also from
`market-body/` root. **`baseline/images/` is empty** — no check-year images exist anywhere in
the source tree. This matches `HANDOFF.md`'s own note: this environment has no Rhino/Grasshopper
access, so only the text half of the eleven-check-year export was ever produced; the visual half
needs a Rhino session.

### `snapshots/`
`snapshot_dotcom_1999_2002.json` copied from `market-body/snapshots/`.

### `archive/`
- `amendments/` — all six `AMENDMENT_0{2,3,4,4a,5,6}_*.md` copied from `market-body/spec/`.
- `superseded_spec/` — `MARKET_BODY.md`, `GUIDE_AI.md` copied from `market-body/spec/`.
- `build_logs/` — `BUILD.md` copied from `market-body/spec/`.
- `legacy_renderer/` — `render_body_gh.py` copied from `market-body/`'s root (the old,
  self-identified-superseded 2D-only renderer — distinct from `render/body_renderer_gh.py`).
- `pre_restructure/` — the entirety of `market-body/archive/` copied wholesale (`CLAUDE.md`,
  `CLAUDE_PATCH.md`, `METHOD.md`, `claude_code_input_snapshot/`, `legacy/`,
  `spec_pre_patch_01`–`04/`), no `.bak`/`__pycache__` present there to exclude. `bonds_handoffs/`
  (containing the two bonds `HANDOFF*.md` files, per §2) sits alongside it in the same
  `pre_restructure/` directory.

### Root
`LOAD.md` was already in place. Wrote `README.md` (short landing page, per §6),
`.gitignore`, `.gitattributes` (both verbatim from §5's blocks).

### Deliberately not copied
- `.git/` (market-body's own history) — the target tree gets fresh `.gitignore`/
  `.gitattributes` as a new repo seed; carrying over the old repo's history was never in the
  brief.
- Every `*.bak`, `*.bak_*`, `__pycache__/`, `*.pyc` — per §1's rule. Full list encountered:
  `lib/bodylib.py.bak`, `lib/bodylib.py.bak_b3b`, `lib/render3d.py.bak`,
  `lib/render3d.py.bak_b3b`, `render/body_renderer_gh.py.bak`,
  `render/body_renderer_gh.py.bak_b3b`, `render_body_gh.py.bak` (n/a — no such file existed;
  only the live one did), `scripts/compute_sigma_tables.py.bak`, `scripts/export_snapshot.py.bak`,
  `scripts/validate.py.bak`, `scripts/validate.py.bak_b3b`, `shared/confidence_tiers.csv.bak`,
  `shared/sigma_tables.csv.bak`, `parts/bonds/part_bonds.csv.bak`,
  `parts/bonds/part_bonds_gh.py.bak`, `parts/bonds/part_bonds_gh.py.bak_b3b`,
  `parts/bonds/taxonomy_bonds.csv.bak`, `parts/bonds/taxonomy_bonds.csv.bak_b3b`,
  `parts/bonds/taxonomy_bonds.csv.bak_task4`, `parts/bonds/TAXONOMY_README.md.bak_b3b`,
  `parts/bonds/relation_derivation_log.csv.bak_b3b`, `parts/chest/part_chest_gh.py.bak`,
  `parts/head/part_head_gh.py.bak`, plus five `__pycache__/` directories
  (`lib/`, `render/`, `scripts/`, `parts/bonds/`, `parts/chest/`, `parts/head/`).

---

## 2. Pre-existing debris found in `01_RESTRUCTURE/` — not part of this build, left alone

Before starting, `01_RESTRUCTURE/` already contained a `market-body-restructure/` subfolder:
duplicate copies of `LOAD.md`, `README_PACKAGE.md`, `TASK_CLAUDE_CODE_RESTRUCTURE.md`,
`spec/CANON.md`, `spec/RECIPE.md`, plus a directory literally named
`{spec,checks/baseline,scripts_new}` (and a shorter `{spec,checks` variant) — the debris of a
`mkdir` brace-expansion that ran in a shell without bash-style brace support, from what looks
like an earlier, abandoned attempt at this same task. It holds no actual part/lib/script
content. **Not deleted** — it isn't part of the target tree and isn't user data I could
confirm is safe to remove, so it's left in place for Dominik to clear. It does not appear
anywhere in the tree built above.

---

## 3. Edits to `PART_BONDS.md` and `PART_HEAD.md`, as a diff

### `PART_BONDS.md`

**§4** — after the subdivision/branch/ambiguous test block, before "The three test cases":
```diff
+ > **[RESTRUCTURE reconciliation note]** Two refinements postdate this section; see
+ > `CANON.md` §6.1 rather than restating the reasoning here. First, **the test runs on
+ > nominal levels, pre-denominator** — on ÷GDP ratios a growing denominator can masquerade
+ > as every segment shrinking at once. Second, **the test runs at `relation_year` (first
+ > appearance), not `birth` (materiality)** — those are now two separate columns (§5
+ > below); running the test at a materiality birth years after first issuance makes it
+ > vacuous, since both children already exist on either side of the boundary by then.
```

**§5** — after "`birth` means *became material*... must not report an immaterial segment as
nonexistent":
```diff
+ > **[RESTRUCTURE reconciliation note]** This section still implies a single `birth`.
+ > There are now three columns — `birth` (materiality), `relation_year` (first
+ > appearance), and `birth_basis` (`observed`/`interpolated`/`asserted`/`no_data`) — see
+ > `CANON.md` §6.3 rather than restating the schema here.
```

**§6** — after the `bonds.total` domain line:
```diff
+ > UNRESOLVED: this figure conflicts with `part_bonds.csv`'s own `part_total` (61.07 in
+ > 1972). The domain bounds above were probably set from the same assumption. Resolve
+ > before recomputing domains.
```
(The number in the task instructions and in `HANDOFF.md`'s own out-of-scope item 7 differ —
61.07 in 1972 vs. 63.3 in 1970 — both cited here verbatim from their sources; neither changes
the substance of the note.)

**§8 check 3** — inline, not a separate note, since the check is one line:
```diff
- 3. **MBS 1970.** `part_total` steps up; no existing segment shrinks. Notation resolves to
-    `branch`. A new axis appears in the render, and every pre-existing branch holds its slot
+ 3. **MBS 1970.** `part_total` steps up; no existing segment shrinks. Notation resolves to
+    `branch` [RESTRUCTURE note: as built, `agency_mbs` resolves `ambiguous` under the
+    nominal-basis test, on both the ratio and nominal bases — see `CANON.md` Part 8. Check
+    left as written]. A new axis appears in the render, and every pre-existing branch holds
+    its slot
```
Nothing was deleted from the file.

### `PART_HEAD.md`

Checked for flag-vocabulary drift (`derived`, `immaterial`) — none found; the file's one use
of "derived" is prose ("derived from corporate bond yields"), not a flag-vocabulary claim.
Added the required clamp note, pointing at Part 8 step 2, before "### Resulting tiers for the
head":
```diff
+ > **[RESTRUCTURE note]** `CANON.md` §4.2 documents a known defect: `clamp` conflates a
+ > data wall (before a series' first observation) with a stale feed (after its last),
+ > sharing one flag and one colour. `head.eyes` is the named example — it holds its 1990
+ > first observation backward 51 years at a fabricated full-computed width. See
+ > `CANON.md` Part 8 step 2 for the fix (an explicit head unfreeze from Dominik is
+ > required before it can be applied). The head is frozen; nothing here changes as a
+ > result of this note.
```
Nothing else was changed.

---

## 4. §4 verification results

**1. `python scripts/validate.py`, run from inside `01_RESTRUCTURE/`.**
It ran and printed `ALL CHECKS PASS (with 9 known, documented data gaps)` — **but this result
is not meaningful**, and is the most important finding in this report:

`scripts/validate.py` (and, on inspection, **every other file in `scripts/`** —
`derive_relations.py`, `export_snapshot.py`, `check_parent_child.py`, `compute_domains.py`,
`build_part_head.py`, `export_flags.py`, `compute_sigma_tables.py`, `compute_births.py`,
`blank_pre_birth_zeros.py`, `build_part_bonds.py`) opens with a hardcoded absolute path:
```python
ROOT = r"C:\Users\dodo\Documents\WIEDENSKI\WORK\OWN\AMERICAN_BEAUTIES\market-body"
```
Running it from `01_RESTRUCTURE/` does not validate `01_RESTRUCTURE/`'s copied data at all —
`cwd` is never consulted; every read and write goes straight to the original `market-body`
tree regardless of where the script is invoked from (confirmed directly: the run above wrote
`market-body/snapshots/snapshot__b3a_task2_check.json`, not anywhere under `01_RESTRUCTURE/`).
The "same result as the repo root" bar is trivially met, because both invocations are secretly
the same invocation.

The same hardcoded-path pattern also appears in the three GH component files and the
renderer — **not just the batch scripts**:
```python
_LIB = r"C:\Users\dodo\Documents\WIEDENSKI\WORK\OWN\AMERICAN_BEAUTIES\market-body\lib"
```
in `parts/bonds/part_bonds_gh.py`, `parts/chest/part_chest_gh.py`, `parts/head/part_head_gh.py`,
and `render/body_renderer_gh.py`. Loaded from their new location in `01_RESTRUCTURE/`, all four
would still import `bodylib` from the old `market-body/lib`, not the copy that now sits two
directories up from each of them.

**Per the task's own instruction, this is reported, not fixed.** Nothing in `scripts/` or the
GH files was edited. `01_RESTRUCTURE/` is not yet a runnable, self-contained tree — it is a
correctly-organised copy of one that still secretly depends on the old location existing at
its old absolute path. Repointing this is a path/portability task, not a restructure task, and
touches logic (however trivially) in every one of these files.

**2. `shared/*.csv` reference check.** Grepped `scripts/`, `lib/`, `parts/`, `render/` for every
`shared/*.csv` literal; all 9 referenced files (`anchors`, `colors`, `confidence_tiers`,
`denominator`, `domains`, `events`, `render_limits`, `segment_roles`, `sigma_tables`) exist in
the new `shared/`. **Pass.**

**3. No `*.bak*`, `*.pyc`, `__pycache__` anywhere under `01_RESTRUCTURE/`.** Confirmed by
recursive search — zero matches. **Pass.**

**4. `spec/` contains exactly five `.md` files.** `CANON.md`, `RECIPE.md`, `PART_BONDS.md`,
`PART_HEAD.md`, `GUIDE_HUMAN.md`. **Pass.**

---

## 5. Raised-in-the-handoffs, not fixed, and not already in `CANON.md` Part 8

Read both `HANDOFF.md` and `HANDOFF_B3b.md` in full. Part 8's Open Items table already covers
`MIN_OBS=24`, the `clamp` conflation, `relation` being decorative, the missing
`part_bonds_monthly.csv`, the two absent segments (`abs.clo`, `agency_mbs.private_label_mbs`),
the 2001–2010 over-sum, the `bonds.abs`/`seg_abs_auto_card` proxy, aggregate domains/sigma, the
chest's hand-tuned `taper_sens`, and frozen domains over clamped plateaus. **Not** already in
Part 8:

- **`fresh` renders the best-sourced year (2021) as grey**, which may be the wrong choice for
  a final-vintage retrospective dataset rather than a live one (`HANDOFF.md`, out-of-scope
  item 3).
- **A 2010 GSE accounting break** (`agency_mbs` 37.21→7.65, `agency_debt` 18.74→42.93) needs a
  `shared/anchors.csv` entry that doesn't exist yet (`HANDOFF.md`, out-of-scope item 5).
- **`agency_debt`'s data-derived `branch` conflicts with `PART_BONDS.md` §2's own diagram**
  (no `○` marker there, implying subdivision) — flagged for Dominik in `HANDOFF_B3b.md`,
  unresolved either direction. Note this is a *second*, distinct contradiction in
  `PART_BONDS.md` §2 beyond the four the task named for §3's edit pass; per the task's own
  scope (§3 names only §4/§5/§6/§8-check-3), it was left untouched here.
- **`bonds.treasuries`'s asserted `birth` (1945) disagrees with its own computed materiality
  year (1970)** — now visible via `birth_basis=asserted` rather than silently presented as
  `observed`, but not changed.
- **None of the three named §4 test cases (TIPS, `agency_mbs`, `high_yield`) currently prove
  their doc-predicted mechanism**, on any basis (ratio or nominal) tried across both handoff
  sessions — `HANDOFF_B3b.md` names this explicitly as worth a session of its own before the
  branching mechanism can be treated as validated.
- **The §4 hollow-circle marker for `ambiguous` has no implementation anywhere** — confirmed
  by grep, zero hits for `hollow`/`ambiguous` in any renderer file. Four segments currently
  resolve `ambiguous` and none of them is visually distinguishable from a resolved `branch`.
- **`MARKET_BODY.md` §2.6** (the old "one hue family per part" rule) **reads as normative but
  is superseded by I20** — a draft supersession note exists in `HANDOFF_B3b.md` but was never
  applied to the spec file itself.

---

## 6. Found, not changed, because the instruction was to copy

- The pervasive hardcoded absolute paths in §4 above are the headline item — every script and
  every GH-facing component silently assumes it lives at
  `C:\Users\dodo\...\AMERICAN_BEAUTIES\market-body`. This is a code fact, not a CANON
  disagreement, but it's the reason the assembled tree is a faithful *copy* rather than yet a
  working *seed*.
- Everything listed in §5 above that isn't already in `CANON.md` Part 8.
- `PART_BONDS.md` §2's diagram vs. the data-derived `agency_debt` relation (§5 above) — a
  CANON-adjacent contradiction the task's edit scope didn't reach.
