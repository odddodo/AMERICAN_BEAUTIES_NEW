# LOAD — what to read for which task

Routing file. Read this first; it is three lines long on purpose.

| Task | Load |
|---|---|
| **Design a new limb** | `spec/CANON.md` + `spec/RECIPE.md` + `spec/PART_BONDS.md` (worked example) |
| **Fix or extend a build** | the above + `lib/` + `scripts/validate.py` + the part's own folder |
| **Read a body / tell a story** | `spec/CANON.md` Part 3 only |
| **Understand the project as a human** | `spec/GUIDE_HUMAN.md` |

`archive/` is superseded. **Do not build from anything in it**, and do not cite it as spec.
It is kept only so decisions can be traced.

`checks/baseline/` is the current reference render — eleven check years, their flag exports,
and their images. Any change that alters geometry must be diffed against it.

---

## Current state, in four lines

- **Frozen:** chest, head. **Built, not signed off:** bonds (right leg).
- **Not built:** real estate, equities, commodities, emergent fingers.
- Bonds passed its structural rebuild (B3a/B3b). It has **not** passed its 2008 acceptance
  check — `parts/bonds/part_bonds_monthly.csv` does not exist yet.
- Next actions, in order, are in `spec/CANON.md` Part 6.
