# TASK — patch `RECIPE.md` §0 and three stale pointers

Small, surgical. Four edits to one file, two notes to two others, one optional fix.

The reorganisation was structurally correct — limb-session load is 36,201 bytes, `spec/` has
exactly seven files, the root is clean, gap count unchanged at 9. **The stale-duplicate `RECIPE.md`
catch at the root was good work and was not in the task list.** So was refusing the `.bak`
deletion (see §3).

But one authorised edit did not land, and it is in the file a limb session actually reads.

---

## 1. `spec/RECIPE.md` §0 — replace the gate block

This is the blocking fix. §0 currently reads:

```
## 0. Before you start

Confirm the two gates:

- Bonds has passed its 2008 leg-split check (`CANON.md` Part 6 step 3).
- `lib/bodylib.py` is the single engine, no per-part special cases (step 4).

If either is open, fix it first. A new limb built on an unproven engine multiplies the debugging
surface, and you will not know whether a wrong-looking render is the new limb or the old bug.

Load **only**: `CANON.md`, this file, `PART_BONDS.md`. Not the whole repo, not the archive.
```

**Two things are wrong with it, both inside the 36K a limb session loads.**

First, it points at `CANON.md`, which now exists only in `archive/` — and `LOAD.md` says never to
read the archive. A session following both instructions has nowhere to go.

Second, it states a gate that **can never be met**. The 2008 leg-split check is blocked on data no
published source contains (`parts/bonds/GATE_2008_STATUS.md`). A literal reading stops real estate
before it starts — and it contradicts `parts/realestate/INIT.md`, which correctly says that check
does not gate this limb. Both files are in the same load.

**Replace the whole block above with:**

```markdown
## 0. Before you start

Confirm the engine gate: `lib/bodylib.py` is the single engine, no per-part
special cases. A limb built on an unproven engine multiplies the debugging
surface — you will not know whether a wrong render is the new limb or an old bug.

Per-limb acceptance checks belong to their own limb. A blocked check in one limb
does not gate another; see that limb's `STATUS.md`.

Load **only**: `PRINCIPLES.md`, `CONTRACT.md`, this file, and your limb's
`parts/<name>/INIT.md`. Not the whole repo, not the archive.
```

Note the load list drops `PART_BONDS.md`. It stays available as a *shape* reference —
`parts/realestate/INIT.md` names it as such, with the explicit caveat that it is read for
structure, not content. It does not belong in the default load.

## 2. `spec/RECIPE.md` — repoint three stale section references

Non-blocking; the content moved rather than disappeared. Change the pointer, not the surrounding
prose.

| Current | Change to |
|---|---|
| §4, "Run the `CANON.md` Part 4.1 test at `relation_year`" | `CONTRACT.md` §4 |
| §6, "Percentile cores with soft tails (`CANON.md` Part 2.2)" | `CONTRACT.md` §9 |
| any other `CANON.md` reference in this file | the matching `CONTRACT.md` or `PRINCIPLES.md` section |

Then grep `spec/RECIPE.md` for `CANON` and confirm zero hits.

## 3. `parts/bonds/STATUS.md` — record that the `.bak` files are inputs

`TASK_SPLIT_SPEC.md` §7 told you to delete `taxonomy_bonds.csv.bak` and
`taxonomy_bonds.csv.bak_b3b`. You tried, `validate.py` crashed with `FileNotFoundError`, you found
both are opened at runtime as the "before" snapshot for two regression diffs, and you restored
them from git.

**That was correct. The instruction was wrong.** But nothing in the repo records it, so the next
cleanup pass will make the same mistake.

Add to `parts/bonds/STATUS.md`:

```markdown
## Do not delete: `taxonomy_bonds.csv.bak`, `taxonomy_bonds.csv.bak_b3b`

Despite the extension, these are **live inputs, not backups**. `scripts/validate.py` opens both
at runtime as the "before" snapshot for two regression diffs
(`b3a_task3_births_and_immaterial`, and a second check near line 2473). Deleting them crashes
`validate.py` with `FileNotFoundError`.

A cleanup pass in the spec-split session tried exactly that and had to restore them from git.
If they are ever to be removed, the two checks must be repointed at a properly named fixture
first — e.g. `parts/bonds/fixtures/taxonomy_b3a_before.csv`.
```

Also add them to `.gitignore`'s exception list if the ignore rules would otherwise catch them
(`!parts/bonds/taxonomy_bonds.csv.bak*`), so they cannot be silently dropped later.

## 4. `spec/PART_BONDS.md` and `spec/PART_HEAD.md` — repoint

Both still reference `CANON.md`. `PART_BONDS.md` is read by limb sessions as a shape example, so
its dangling pointers are visible.

Repoint to `PRINCIPLES.md` / `CONTRACT.md` / `lib/ENGINE.md` as the content dictates. Where a
reference is to something that genuinely only lives in the archived `CANON.md`, say so explicitly
rather than leaving a bare filename:

> (superseded — see `archive/CANON.md` §X for the original wording)

## 5. Optional, non-blocking — make `check_baseline_drift()` line-ending agnostic

`check_baseline_drift()` FAILs on a fresh Linux clone, reporting drift in
`parts/bonds/taxonomy_bonds.csv`, `shared/render_limits.csv` and `shared/confidence_tiers.csv`.

**This is not real drift.** `git status` is clean, and those three are exactly the files carrying
`text eol=crlf` in `.gitattributes`, while `checks/baseline/export_flags_check_years.txt` — which
passes — carries `text=auto`. On a Windows checkout they hash to the frozen values.

So the project's core regression guard **false-alarms on any clone whose line-ending handling
differs from the machine that froze the baseline.** That will bite whenever the repo is checked
out somewhere else, including by a reviewer.

Fix, if you take it: normalise newlines before hashing — read bytes, `replace(b"\r\n", b"\n")`,
then hash. Re-freeze `checks/baseline/baseline_manifest.md` with the normalised values **in the
same commit**, and record in the manifest header that hashes are newline-normalised.

**Do not take this fix if it cannot be completed and verified in one pass.** A half-migrated
manifest is worse than a false alarm you understand. If you skip it, add a line to the manifest
header saying the hashes are line-ending-dependent and a Linux clone will report false drift.

---

## Verify

1. `grep -rn "CANON" spec/` returns **zero hits**. (`archive/` and `REORG_REPORT.md` may keep
   theirs.)
2. `python scripts/validate.py` — gap count still **9**, no new gap, no new FAIL. If §5 was taken,
   `check_baseline_drift()` passes; if not, it fails only on the three EOL files and only off
   Windows.
3. Limb-session load — `PRINCIPLES.md` + `CONTRACT.md` + `RECIPE.md` +
   `parts/realestate/INIT.md` — still under 40K. Report the number.
4. `spec/RECIPE.md` §0 no longer names any per-limb acceptance check as a gate.

## Do not

- Touch anything else in `RECIPE.md`. The failure-mode list, the procedure, §1–§10 stay as they
  are.
- Change `CONTRACT.md`, `PRINCIPLES.md`, `LOAD.md`, or `parts/realestate/INIT.md`.
- Delete the two `.bak` files. See §3.
- Touch any `.py` except `scripts/validate.py`, and that only if §5 is taken.
- Touch any CSV except `baseline_manifest.md`, and that only if §5 is taken.
- Start the real estate limb. That is the next session, beginning at
  `parts/realestate/INIT.md`.
- `git add`, `commit`, or `push`. Dominik reviews first.

## Report

Short. What changed, the §5 decision and why, the verification numbers, and anything you found
that contradicts these instructions — report it rather than working around it. The `.bak` finding
in the last pass is the model: the instruction was wrong, you caught it, and saying so was the
right outcome.
