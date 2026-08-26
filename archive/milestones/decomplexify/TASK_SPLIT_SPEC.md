# TASK — split the spec into levels of abstraction

`spec/CANON.md` is 58KB and roughly 40% of it is bond-limb instances. From **one** limb. Four
limbs would make it unreadable while helping no one build limb five.

**The problem is documentary, not architectural.** Limbs are already independent — domains are
per-segment and frozen, slot rings are per-joint, the denominator is shared data not shared
design. The only real coupling is the engine, and that is one dependency, not N.

**The test this reorganisation must satisfy: the reading load for building limb N is constant in
N.** Right now it is linear.

This is a **move-and-split, not a rewrite.** Content is extracted verbatim except where noted.
Do not improve prose, do not re-derive anything, do not fix any defect.

---

## Provided files — authoritative, place as-is, do not edit

| File | Destination |
|---|---|
| `CONTRACT.md` | `spec/CONTRACT.md` |
| `LOAD.md` | repo root, **replacing** the existing one |
| `INIT_realestate.md` | `parts/realestate/INIT.md` |

## Target structure

```
LOAD.md                        [provided] routing, four levels, two tracks
spec/
  PRINCIPLES.md                [you extract]  ~7K   fixed — never grows
  CONTRACT.md                  [provided]     ~9K   changes only with the engine
  RECIPE.md                    [keep as-is]  ~13K   grows slowly, from lessons
  READING.md                   [you extract]  ~9K   a different job
  PART_BONDS.md                [keep]               worked example
  PART_HEAD.md                 [keep]               worked example
  GUIDE_HUMAN.md               [keep]
lib/
  ENGINE.md                    [you extract]  ~9K   mechanism + engine defects
parts/
  bonds/STATUS.md              [you extract]        this limb's instances
  realestate/INIT.md           [provided]
archive/
  CANON.md                     [move]               superseded by the split
```

---

## 1. `spec/PRINCIPLES.md` — extract

From `spec/CANON.md`, **verbatim**:

- Part 0 (What this is) — entire
- Part 1 (The twenty invariants) — entire, including the I1 pre-denominator exception
- Part 9 (The discipline) — entire

Add a two-line header: what the file is, that it is fixed, that every session reads it.

**Nothing else goes in.** This file's value is that it never changes.

## 2. `spec/READING.md` — extract

From `spec/CANON.md`, **verbatim**: Part 5 entire — snapshot format, reading order, dating
protocol, shape archetypes, guardrails, the dot-com worked example.

Header: this is for reading a finished body, not building a limb; builders never open it.

## 3. `lib/ENGINE.md` — extract

Mechanism and engine-level defects. A limb designer never reads this; an engine session always
does.

From `spec/CANON.md`, verbatim:
- 2.4 normalisation math, 2.5 domain functions, 2.6 thickness allocation, 2.7 render limits
- 3.5 architecture, 3.6 environment facts
- 6.2 frozen slots (reference frame math), 6.4 branch length and placement, 6.5 aggregate nodes
- From Part 8, **only the engine-level defects**: `MIN_OBS` unreachable · `clamp` conflation ·
  decorative `relation` · `bl.blocks()` sparsity (gap #8 from `parts/bonds/KNOWN_GAPS.md`) ·
  aggregates having no domains and wild sigma · the chest's five hand-tuned `taper_sens` values

Add a short header: these are engine-track items, versioned independently of limbs; a limb
declares which engine version it was built against.

**Judgement call, and the one that matters most in this task.** `CONTRACT.md` §4 already states
the *principle* of dash-vs-circle in four lines. `ENGINE.md` gets the *mechanism* — the
deterministic reference frame cross product, `PHASE`/`SPREAD`/`EPS_DEG`, chain flattening,
`BRANCH_LEN_FACTOR`, the `equalize_tips` note. If you find yourself unsure which side a paragraph
belongs on, ask: **would a limb designer's output change if they did not know this?** If no, it
is engine.

## 4. `parts/bonds/STATUS.md` — extract and consolidate

Merge into one file, per `CONTRACT.md` §1:
- The bonds-specific rows of `spec/CANON.md` Part 8
- `parts/bonds/KNOWN_GAPS.md` (all nine, keeping the engine/bonds classification)
- `parts/bonds/GATE_2008_STATUS.md`

Head it with: engine version built against, current state in three lines, then findings.

**Do not delete the source files** — move `KNOWN_GAPS.md` and `GATE_2008_STATUS.md` into
`parts/bonds/` unchanged alongside `STATUS.md`, which references them. `STATUS.md` is the entry
point; they are the detail.

**Gap #8 must also appear in `ENGINE.md`** — it is the one gap that will recur on any limb with
sparse observations, and real estate is likely to hit it. Cross-reference, do not duplicate the
full text.

## 5. `spec/RECIPE.md` — two small edits only

Otherwise leave it alone.

1. §0 currently says to load `CANON.md`. Change to `PRINCIPLES.md` + `CONTRACT.md`.
2. Add to §10 (failure modes), as item 15:
   > **A segment whose real observations are more than ~2 years apart cannot carry a taper.**
   > `bl.blocks()` places each point in its own block and no window finds two points to
   > difference; sigma stays 0.0 and `top == bottom`. A segment that cannot taper silently
   > disables any check depending on it. Establish observation spacing per segment during the
   > §2 column inventory, before building.

## 6. Retire `CANON.md`

Once 1–4 are extracted and verified, move `spec/CANON.md` → `archive/CANON.md` with a header
noting it was split, and where each part went.

**Also delete the stale duplicate at repo root.** Root `CANON.md` is 45,954 bytes; `spec/CANON.md`
is 57,977 — the root copy is an older version and a live trap.

## 7. Clean the root

The repo root currently holds restructure leftovers. Move to `archive/pre_restructure/`:
`README_PACKAGE.md` · `TASK_CLAUDE_CODE_RESTRUCTURE.md` · `RESTRUCTURE_REPORT.md` · the entire
`market-body-restructure/` directory (a stale duplicate of files now in `spec/`).

Move `00_MILESTONES/` → `archive/milestones/`. Those tasks are complete; their outcomes are in
the spec and in `parts/bonds/STATUS.md`.

Untrack and delete: `parts/bonds/taxonomy_bonds.csv.bak`, `taxonomy_bonds.csv.bak_b3b`, and any
`__pycache__`. Git history is what `.bak` files are for.

Root should end with: `LOAD.md` · `README.md` · `.gitignore` · `.gitattributes` and the
directories.

## 8. Verify

1. `python scripts/validate.py` — `check_baseline_drift()` clean, eleven check years
   byte-identical, 1969/1970 seam unchanged (27.3286 / 27.1428), known-gap count still **9**, no
   new gap. **Moving documentation must not move any of these.** If it does, something reads a
   spec file at runtime — a bigger finding than this task.
2. Every extracted section appears in exactly one destination file. Nothing lost, nothing
   duplicated across two files.
3. No file references `CANON.md` except `archive/CANON.md`'s own header and `LOAD.md`'s note that
   it was split. Grep for it.
4. `spec/` contains exactly seven files.
5. A limb-session load — `PRINCIPLES.md` + `CONTRACT.md` + `RECIPE.md` + `parts/realestate/INIT.md`
   — totals under 40K. Report the actual number.

## 9. Report

`REORG_REPORT.md` at root:
- Where each part of `CANON.md` went, section by section
- Anything you could not place cleanly, and the judgement you made
- Any content that appeared to belong in two places, and which you chose
- The §8 verification results, including the limb-session load size
- Anything in the code that contradicts the extracted docs — **report, do not reconcile**

---

## Do not

- Rewrite, condense, or improve any extracted prose. Verbatim.
- Fix any defect listed anywhere. Every one is separately gated.
- Touch `lib/*.py`, `render/`, `scripts/`, any CSV, `shared/domains.csv`, `taxonomy_bonds.csv`,
  or anything under `checks/baseline/`.
- Edit `CONTRACT.md`, `LOAD.md`, or `INIT_realestate.md`.
- Delete anything outside the `.bak`/`__pycache__` list in §7.
- Start the real estate limb. That is the next session, and it begins at
  `parts/realestate/INIT.md`.
- `git add`, `commit`, or `push`. Dominik reviews first.

## One thing worth protecting

The **"why this exists"** notes — the `chest.labor` domain story, the 1973 denominator case, the
parent–child overshoot in 2000. They read as detail but they are what stops the mistake being
re-made. A version that reads clean by dropping them would be shorter and would repeat the domain
bug.

Keep every one. Put it at the level where the mistake would recur: the domain story belongs with
whoever computes domains, the denominator case with whoever derives relations.
