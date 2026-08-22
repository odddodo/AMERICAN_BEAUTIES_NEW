# TASK — build `01_RESTRUCTURE/`, the clean reference tree

Assemble a complete, self-contained version of the project in a new folder `01_RESTRUCTURE/` at
the repo root. It becomes the seed for a new public repo and the reference from then on.

**This is a copy-and-organise task, not a rewrite.** Do not change logic in any `.py` file. Do
not recompute any CSV. Do not fix any of the defects listed in `CANON.md` Part 8 — those are
later, separately gated sessions.

Three files are provided and are **authoritative**: `CANON.md`, `RECIPE.md`, `LOAD.md`. Place
them; do not edit them.

---

## Target tree

```
01_RESTRUCTURE/
├── LOAD.md                          [provided]
├── README.md                        [you write — see §6]
├── .gitignore                       [you write — see §5]
├── .gitattributes                   [you write — see §5]
│
├── spec/
│   ├── CANON.md                     [provided]
│   ├── RECIPE.md                    [provided]
│   ├── PART_BONDS.md                [copy + reconcile, §3]
│   ├── PART_HEAD.md                 [copy + reconcile, §3]
│   └── GUIDE_HUMAN.md               [copy as-is]
│
├── lib/
│   ├── bodylib.py                   [copy, no .bak]
│   ├── render3d.py                  [copy, no .bak]
│   └── render.py                    [copy]
│
├── render/
│   └── body_renderer_gh.py          [copy, no .bak]
│
├── parts/
│   ├── bonds/     part_bonds.csv · part_bonds_dataset.xlsx · part_bonds_gh.py ·
│   │              taxonomy_bonds.csv · TAXONOMY_README.md · logs/ (§2)
│   ├── chest/     part_chest.csv · part_chest_monthly.csv · part_chest_dataset.xlsx ·
│   │              part_chest_gh.py
│   └── head/      part_head.csv · part_head_dataset.xlsx · part_head_gh.py
│
├── scripts/       all .py from scripts/, no .bak, no __pycache__
│
├── shared/        anchors · colors · confidence_tiers · denominator · domains · events ·
│                  render_limits · segment_roles · sigma_tables · flags_legend.txt
│
├── checks/
│   ├── coverage_summary.csv
│   └── baseline/  export_flags_check_years.txt · export_flags_b3b_verification.txt · images/
│
├── snapshots/     snapshot_dotcom_1999_2002.json
│
└── archive/
    ├── amendments/        AMENDMENT_02 · 03 · 04 · 04a · 05 · 06
    ├── superseded_spec/   MARKET_BODY.md · GUIDE_AI.md
    ├── build_logs/        BUILD.md
    ├── legacy_renderer/   render_body_gh.py
    └── pre_restructure/   the existing archive/ tree, moved wholesale
```

---

## 1. Rules for copying

- **Never copy** `*.bak`, `*.bak_*`, `__pycache__/`, `*.pyc`.
- **Copy, do not move.** The original tree stays untouched until Dominik decides otherwise.
- **Preserve file contents byte-for-byte** except where §3 explicitly says to edit.
- If a file in the target tree is missing from the source, **note it in the report and
  continue** — do not create a placeholder.

## 2. Bond logs

Move these into `parts/bonds/logs/` so the part folder stays readable:
`births_computed.csv` · `parent_child_log.csv` · `reconciliation_log.csv` ·
`relation_derivation_log.csv`

`HANDOFF.md` and `HANDOFF_B3b.md` go to `archive/pre_restructure/bonds_handoffs/`. Their content
is folded into `CANON.md` Part 8 — but read them first for anything raised-not-fixed that Part 8
does **not** mention, and list those in your report.

## 3. Reconcile the two PART files against CANON

Copy `PART_BONDS.md` and `PART_HEAD.md`, then edit **only** where they contradict `CANON.md`.
`CANON.md` wins. Known contradictions in `PART_BONDS.md`:

- **§4** says notation is derived — correct — but predates two refinements. Add: the test runs on
  **nominal levels pre-denominator**, and at **`relation_year`**, not `birth`. Cross-reference
  `CANON.md` 6.1 rather than restating the reasoning.
- **§5** materiality still implies a single `birth`. There are now three columns: `birth`,
  `relation_year`, `birth_basis`. Point at `CANON.md` 6.3.
- **§6** states the limb ran "~35 in the 1970s". `part_bonds.csv` `part_total` says **61.07 in
  1972**. **Do not silently change the number.** Insert a marked note:
  `> UNRESOLVED: this figure conflicts with part_total (61.07 in 1972). The domain bounds below
  were probably set from the same assumption. Resolve before recomputing domains.`
- **§8 check 3** requires `agency_mbs` to resolve `branch`. It currently resolves `ambiguous`
  under the nominal-basis test. Add a note recording the actual result; leave the check as
  written.

For `PART_HEAD.md`: check only for flag-vocabulary drift (`derived`, `immaterial`) and any claim
that contradicts `CANON.md` 4.2 on `clamp`. Add a note at the head clamp issue pointing to Part 8
step 2. Change nothing else — the head is frozen.

**Do not delete anything from either file.** Where superseded, mark it and point to CANON.

## 4. Verify the tree works

After assembly, from inside `01_RESTRUCTURE/`:

1. `python scripts/validate.py` — it must run and produce the same result as from the repo root.
   If it fails on paths, **report the failure; do not fix paths by editing logic.** Path
   portability is a real finding and belongs in the report.
2. Confirm every `shared/*.csv` referenced anywhere in `scripts/` and `lib/` exists in the new
   `shared/`.
3. Confirm no file under `01_RESTRUCTURE/` matches `*.bak*`, `*.pyc`, or `__pycache__`.
4. Confirm `spec/` contains exactly five `.md` files.

## 5. `.gitignore` and `.gitattributes`

```gitignore
*.bak
*.bak_*
__pycache__/
*.pyc
*.pyo
*.3dm
*.3dmbak
~$*
Thumbs.db
desktop.ini
.DS_Store
```

```gitattributes
* text=auto
*.csv text eol=crlf
*.py  text eol=lf
*.md  text eol=lf
```

## 6. `README.md`

Short — a landing page, not documentation. It should say what the project is in one paragraph
(lift from `CANON.md` Part 0), point at `LOAD.md` for routing, state the current build status in
three lines, and note that `archive/` is not normative. **Do not restate the spec.**

## 7. Report back

Write `01_RESTRUCTURE/RESTRUCTURE_REPORT.md`:

- Every file copied, and every file **deliberately not** copied, with the reason.
- Anything expected but missing from the source tree.
- The exact edits made to `PART_BONDS.md` and `PART_HEAD.md`, as a diff.
- The result of each §4 verification, including failures.
- Anything in the handoffs that is raised-not-fixed and **not** already in `CANON.md` Part 8.
- Anything you found that contradicts `CANON.md` and that you did not change because the
  instruction was to copy.

That last item matters most. `CANON.md` was assembled from a full read of the spec but only a
partial read of the code. If the code disagrees with it, the code is the evidence and the canon
is the claim — report the disagreement, do not reconcile it yourself.

---

## Do not, under any circumstances

- Change logic in `bodylib.py`, `render3d.py`, `body_renderer_gh.py`, or any `part_*_gh.py`.
- Recompute, re-sort, or reformat any CSV — including `domains.csv` (frozen, I12) and
  `taxonomy_bonds.csv` (slots frozen, I18).
- Fix any defect in `CANON.md` Part 8. Each is separately gated; the clamp fix in particular
  requires an explicit head unfreeze from Dominik.
- Edit `CANON.md`, `RECIPE.md`, or `LOAD.md`.
- Delete anything from the original tree.
- `git add`, `git commit`, or `git push`. Dominik reviews first.
