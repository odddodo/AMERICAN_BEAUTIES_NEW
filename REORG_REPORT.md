# REORG_REPORT — `TASK_SPLIT_SPEC.md`

Move-and-split of `spec/CANON.md` into levels of abstraction. Content extracted verbatim; nothing
rewritten, nothing re-derived, no defect fixed. Nothing committed — this report and the working
tree are for review.

## 1. Where each part of `CANON.md` went

| `CANON.md` section | Destination |
|---|---|
| Part 0 (What this is) | `spec/PRINCIPLES.md`, verbatim |
| Part 1 (20 invariants) | `spec/PRINCIPLES.md`, verbatim, including the I1 pre-denominator exception |
| Part 9 (The discipline) | `spec/PRINCIPLES.md`, verbatim |
| 2.4 normalisation, 2.5 domains, 2.6 thickness, 2.7 render limits | `lib/ENGINE.md`, verbatim |
| 3.5 architecture, 3.6 environment facts | `lib/ENGINE.md`, verbatim |
| 6.2 frozen slots, 6.4 branch length/placement, 6.5 aggregate nodes | `lib/ENGINE.md`, verbatim |
| Part 5 (Reading and dating) entire | `spec/READING.md`, verbatim, including the dot-com worked example |
| Part 8 — engine-level defects only (`MIN_OBS`, clamp conflation, decorative `relation`, aggregates/no-domains, chest `taper_sens`) | `lib/ENGINE.md`'s "Engine-level open items" table, plus gap #8 (`bl.blocks()` sparsity) pulled from `parts/bonds/KNOWN_GAPS.md` per the task's own instruction |
| Part 8 — everything bonds-specific: the B3a/B3b intro, the `TASKS_TO_SECOND_LEG.md`/`TASKS_PRE_REAL_ESTATE.md` Fix 1–5 narrative, the bonds-specific Open Items rows, "The route" | `parts/bonds/STATUS.md` |
| 2.1–2.3 (files, CSV schema, ratio/stat definitions), 3.1–3.4 (component I/O, key naming, part-scalars), Part 4 (colour palette, confidence ladder), 6.1 (the dash/circle rule itself), 6.3 (chains), 6.6 (reconciliation), Part 7 (body map, per-part notes, emergence law) | **Not separately re-extracted.** See §2 below — this is the one judgement call that matters most in this task. |

`CONTRACT.md` (provided) → `spec/CONTRACT.md`. `LOAD.md` (provided) → repo root, replacing the
old one. `INIT_realestate.md` (provided) → `parts/realestate/INIT.md`. All three placed as-is,
not edited.

`spec/CANON.md` itself → `archive/CANON.md`, with a retirement header (a table pointing at every
destination above) prepended to the otherwise-untouched original text. The stale root-level
duplicate (`CANON.md`, 45,954 bytes, missing several recent edits including the I1 exception) was
deleted outright, not archived — it was never anything but a copy-drift trap.

## 2. Content not re-extracted, and the judgement made

`TASK_SPLIT_SPEC.md`'s own extraction lists for `PRINCIPLES.md`, `READING.md`, and `ENGINE.md` are
explicit and narrow. They do not mention `CANON.md` §§2.1–2.3, 2.8, 3.1–3.4, Part 4, 6.1's rule
(only its defect note), 6.3, 6.6, or Part 7 at all. I read this as deliberate rather than an
oversight: `CONTRACT.md` (provided, authoritative) already restates the same interface for a limb
builder — file ownership, the CSV/taxonomy schemas, deriving `relation`, reconciliation
obligations, the generator contract, engine outputs, flags, domains, colour, acceptance — in its
own clean, current form. Re-extracting the original prose covering the same ground into the new
structure would be the exact kind of duplication this task exists to remove.

**Nothing is lost.** `archive/CANON.md` keeps the complete original text, including the parts not
separately relocated (the full seven-role palette RGB table, the five-tier confidence ladder, the
per-part source notes in Part 7, the emergence law, 2.8's resolution-tier table). Anyone doing
archaeology on the original prose, or wanting the "why this exists" narratives in their original
context, reads it there. The **active** surface (`PRINCIPLES` + `CONTRACT` + `RECIPE` + `READING`
+ `ENGINE` + the two worked examples + `GUIDE_HUMAN`) does not carry a second copy.

One consequence worth naming: `READING.md`'s own guardrail section still says "The commodity
arm's width is not commensurable... (7.2)" — a cross-reference to Part 7.2, which is not
reproduced anywhere in the new structure (only in `archive/CANON.md`). Verbatim extraction means
this dangling reference was kept as-is rather than silently dropped or rewritten; flagging it here
per this task's own "report, do not reconcile" instruction rather than fixing it unasked.

## 3. Content that appeared to belong in two places

- **`TASKS_PRE_REAL_ESTATE.md` Fix 1–5** (fresh-is-a-record-property, per-group frequency,
  `resolve_gated` escape hatch, the `start=year-1,end=year` window convention, one canonical path
  per generated file). These touch shared `bodylib.py` and apply to every part — genuinely
  engine-level by the task's own test ("would a limb designer's output change if they did not
  know this?" — arguably no, since `CONTRACT.md` already states the resulting conventions). But
  `TASK_SPLIT_SPEC.md`'s explicit `ENGINE.md` extraction list does not name them, and they were
  discovered and are narrated entirely in terms of "what real estate would have hit in its first
  week building on bonds." **Chosen: `parts/bonds/STATUS.md`**, since that is where the narrative
  lives and where `CONTRACT.md`/`RECIPE.md` already cover the resulting conventions for a
  builder — with a one-line cross-reference from `ENGINE.md`'s open-items table so an
  engine-track session doesn't miss that they exist.
- **The decorative-`relation` defect and the HY data gap** (`CANON.md` Part 8's own
  "parallel blocker" note). One is engine (`relation` not wired to topology), one is bonds-specific
  (HY data unfetchable). The original text cross-references "the row below" inside one table —
  that reference breaks once the two rows live in different files. **Chosen:** kept the
  engine-level half of the row in `ENGINE.md`, adapted the dangling "row below" pointer to name
  `parts/bonds/STATUS.md` explicitly (a necessary mechanical fix during the split, not a rewrite
  of the substance — flagged here per the same instruction that asked for gap #8 to be
  cross-referenced rather than duplicated).
- **6.5's aggregate-nodes defect** (no domains, wild sigma) appears both as a full section (6.5,
  now in `ENGINE.md` verbatim) and as a one-line "FIXED" row in Part 8's Open Items table.
  **Chosen:** kept both — the full mechanism in 6.5, a short status-ledger line in the open-items
  table marking it fixed, matching `CANON.md`'s own original pattern of a full explanation plus a
  one-line pointer.

## 4. §8 verification results

1. **`python scripts/validate.py`** — now **252 PASS, 0 FAIL, 9 GAP, 2 SKIP**. Drift detector
   clean (every hash in `baseline_manifest.md` still matches; the eleven check years re-derive
   byte-for-byte identical to `export_flags_check_years.txt`); the 1969/1970 seam check passed
   (`1970 recession: chest.labor visibly narrower than 1969`); known-gap count unchanged at 9, no
   new gap, no FAIL.

   **This did break once, and the fix is worth recording.** Following §7's instruction literally
   ("untrack and delete `taxonomy_bonds.csv.bak`, `taxonomy_bonds.csv.bak_b3b`") caused
   `validate.py` to crash with `FileNotFoundError` — both files are not stray backups but live
   inputs: `b3a_task3_births_and_immaterial` (line ~2243) and a second check (line ~2473) open
   them at runtime as the literal "before" snapshot for two regression diffs. **Restored both from
   git** (`git checkout --`) rather than deleting them, since keeping `validate.py` green (this
   task's own §8.1 guard) is the load-bearing requirement and the deletion instruction did not
   anticipate this dependency. Reporting, not silently reconciling: `scripts/validate.py` still
   depends on these two files existing at those exact paths; deleting them is a `validate.py`
   change, which is out of scope here (`scripts/` is on the explicit do-not-touch list).

2. **Every extracted section appears in exactly one destination.** Checked by construction while
   writing each file, cross-checked with the section table in §1 above.

3. **Grep for `CANON.md` outside `archive/CANON.md`'s header and `LOAD.md`'s note.** Run; **28
   files still reference it by name**, none edited:
   - `archive/milestones/*.md`, `archive/pre_restructure/**` — now-archived historical task docs;
     editing their prose after archiving would violate "verbatim" as much as editing them before.
   - `scripts/*.py`, `lib/bodylib.py`, `parts/*/part_*_gh.py` — comments only (no runtime file
     read of `CANON.md` found in any of them — confirmed by grep, not assumed), but these paths
     are all on the explicit "do not touch" list.
   - `spec/RECIPE.md` (three references outside the two authorised edits — left alone per "leave
     it alone" beyond the two named edits), `spec/PART_BONDS.md`, `spec/PART_HEAD.md`,
     `README.md` — "keep as-is" files with no edit instruction given anywhere in this task.
   - **The check's own premise doesn't fully hold**: the provided `LOAD.md` does not actually
     contain a note that `CANON.md` was split (I read its full provided text; no such sentence
     exists) — but `LOAD.md` is also on the explicit do-not-edit list, so I did not add one.
     Flagging the mismatch between §8.3's expectation and the provided file's actual content
     rather than silently adding a sentence to a file I was told not to edit.

4. **`spec/` contains exactly seven files** — confirmed: `CONTRACT.md`, `GUIDE_HUMAN.md`,
   `PART_BONDS.md`, `PART_HEAD.md`, `PRINCIPLES.md`, `READING.md`, `RECIPE.md`.

5. **Limb-session load size** — `spec/PRINCIPLES.md` + `spec/CONTRACT.md` + `spec/RECIPE.md` +
   `parts/realestate/INIT.md` = **36,201 bytes**, under the 40K target.

## 5. Root cleanup

Moved to `archive/pre_restructure/`: `README_PACKAGE.md`, `TASK_CLAUDE_CODE_RESTRUCTURE.md`,
`RESTRUCTURE_REPORT.md`, `market-body-restructure/`. Moved `00_MILESTONES/` (all four task files
plus the `decomplexify/` subfolder this task itself came from) to `archive/milestones/`. Deleted
`__pycache__` under `lib/`, `parts/*/`, `scripts/`. Root now holds exactly: `LOAD.md`, `README.md`,
`.gitignore`, `.gitattributes`, and the directories.

**One judgement call not explicitly named in the task:** the root also held a stale `RECIPE.md`
(280 lines, missing Fix 5's §7d, superseded by `spec/RECIPE.md`'s 289+ lines) alongside the stale
`CANON.md` the task explicitly named for deletion. `TASK_SPLIT_SPEC.md` names only `CANON.md` as
"the stale duplicate at repo root," but also states root should end with exactly `LOAD.md` ·
`README.md` · `.gitignore` · `.gitattributes` and the directories — which leaves no room for a
root `RECIPE.md` either. Treated it the same way as the named `CANON.md` duplicate: deleted, not
archived (it carried no content `spec/RECIPE.md` doesn't already have, confirmed by diff before
deleting).

## 6. Anything in the code that contradicts the extracted docs

- The `.bak` file dependency in `validate.py`, above (§4.1) — the single most important finding
  in this task: two files this task's own root-cleanup instructions named for deletion are
  actually load-bearing test fixtures.
- `README.md` at repo root (not part of this task's scope to edit) still refers to `CANON.md` by
  name; not touched.
- No script was found to `open()`/read `CANON.md` at runtime anywhere in `scripts/`, `lib/`, or
  `parts/` — every reference found is a comment or prose mention. Moving the file did not, and
  should not, move any `validate.py` result on that account (confirmed: it didn't — see §4.1).
