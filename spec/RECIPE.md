# RECIPE — how to build a limb

Read `PRINCIPLES.md` and `CONTRACT.md` first. This file is the ordered procedure, with the
failure each step prevents.

Every rule here was paid for. Where a step looks fussy, the note says what broke without it.

**Build order for the remaining limbs:** real estate → equities → commodities → emergent
fingers. Rationale in §8.

---

## 0. Before you start

Confirm the engine gate: `lib/bodylib.py` is the single engine, no per-part
special cases. A limb built on an unproven engine multiplies the debugging
surface — you will not know whether a wrong render is the new limb or an old bug.

Per-limb acceptance checks belong to their own limb. A blocked check in one limb
does not gate another; see that limb's `STATUS.md`.

Load **only**: `PRINCIPLES.md`, `CONTRACT.md`, this file, and your limb's
`parts/<name>/INIT.md`. Not the whole repo, not the archive.

---

## 1. Write `PART_<NAME>.md` before touching data

The part spec is a design document and it is where the thinking happens. Sections, in this
order:

1. **What the limb is** — the quantity, in one sentence, with its denominator.
2. **Attachment and why** — which limb, and what the placement asserts.
3. **The I7 boundary** — what belongs to *this* limb and what belongs elsewhere. State the
   frequent silent error explicitly and assert it in the build.
4. **Segment tree** — proximal → distal by establishment, marking `○` for expected branches.
   Mark birth years as *provisional*; they get derived in step 4, not asserted here.
5. **Sources and data walls** — a table: series, source, start year, notes. Be honest about
   where the walls are; they become the confidence tiers.
6. **Materiality threshold** — the % of limb total, sustained N years, below which a segment
   aggregates into its parent.
7. **Provisional domains** — to be computed and frozen in step 6.
8. **Build tasks** — B1…Bn.
9. **Acceptance checks** — including the one check that, if it fails, means the limb is wrong.

> **Why write the spec first.** Every structural defect found in the bond limb was a mismatch
> between what the spec claimed and what the data contained. Having the claim written down is
> what made the mismatch findable.

### Name the limb's single decisive check

Bonds has one: the 2008 leg split, where `high_yield` tapers hard negative while `treasuries`
tapers positive. If it doesn't appear, the limb is wrong.

Pick the equivalent for your limb before you build. It is the thing that proves the limb carries
a reading, not just data. Candidates: real estate → the 2007–2009 divergence between REITs and
the mortgage stock; equities → 2000 vs 2008 (a valuation unwind looks different from a credit
event); commodities → 1971, gold's zero-variance-then-explosion.

---

## 2. Pull the data — and check what the columns actually contain

Compute every series ÷ `shared/denominator.csv` GDP. Never re-source GDP.

Then, **before writing any generator**, inventory each column:

```
column, first_year, last_year, n_observations, n_gaps, longest_gap
```

> **The failure this prevents.** In `part_bonds.csv`, `seg_treasuries_nominal` had data for
> 1970–1997 plus exactly two later points (2005, 2017), while an unwired
> `seg_treasuries_total` was continuous 1970–2024. The generator read the fragmentary column
> and ignored the complete one. Roughly half the data in the file never reached the renderer,
> and every `clamp` in the modern renders traced to it. **A column existing is not the same as a
> column being usable.**

Rules that follow:

- **Blank, never 0, before a birth.** A literal `0.0` loads as a real observation the moment a
  birth year moves. This applies to **volume series only** — a signed series (inflation, real
  rates) crossing zero is real information and must not be blanked.
- **If a column has fewer than ~10 observations, it cannot carry a taper.** A windowed z-score
  needs a distribution. Five points produces `sigma = 0` and a segment that can never taper —
  which silently disables any acceptance check that depends on it.
- **Aggregate columns need aggregate nodes.** If the data has a `_total` column, the taxonomy
  needs a node for it to attach to, or it will sit orphaned.

---

## 3. Build the taxonomy with its parents intact

`taxonomy_<name>.csv`: `key, parent, relation, birth, relation_year, birth_basis, slot, depth,
aggregate`.

**Include every parent node from the tree**, even where the data only has leaf columns. A
flattened tree — where a child stands in as its own parent — cannot run the §4 subdivision test,
because there is no parent to reconcile against.

> **The failure this prevents.** The bond taxonomy shipped without `bonds.treasuries`,
> `bonds.corporate` or `bonds.abs`. Three of the tree's parent nodes did not exist, which
> orphaned two complete data columns *and* made the notation derivation untestable. Restoring
> them fixed both at once.

Record `SLOT_COUNT` explicitly in a `TAXONOMY_README.md`. It is a constant the ring depends on
and it must not be inferred from the current child count.

Slots: first child slot 0, later births take the next free slot **distributed** (0, 6, 3, 9, 1,
7, …). Assign at birth, never reassign.

---

## 4. Derive births and relations — never assert them

Two separate dates, two separate columns:

| Column | Question | Drives |
|---|---|---|
| `birth` | when did it become material? (§ threshold, sustained N years) | rendering |
| `relation_year` | when did it first appear at all? | the notation test |

### Births

```
first year where seg_value / part_total >= THRESHOLD, sustained N consecutive years
```

Record `birth_basis`: `observed` (computed from continuous data) · `interpolated` (computed
across a gap) · `asserted` (could not be computed).

> **Why the basis column matters.** TIPS's computed birth of 2011 falls inside a twelve-year gap
> between real observations at 2005 and 2017. It is a defensible number and it is *not the same
> kind of number* as agency MBS's 1973, computed from continuous annual data. Under I4 that
> difference has to be visible in the file, not buried in a log.

**Validate the deriver against known-good cases.** If the script doesn't reproduce the segments
you already trust, the script is wrong, not the taxonomy.

### Relations

Run the `CONTRACT.md` §4 test at `relation_year`, **on nominal levels, pre-denominator**.

Log per birth: `key, relation_year, test, parent_before, children_after, part_total_before,
part_total_after, residual, test_basis, result`.

Tolerance is that year's reconciliation residual, not a fixed constant.

**If a test cannot run, log `insufficient_data` and leave the value alone.** Do not interpolate a
relation out of sparse points, and do not assign one by taxonomy position — assigning `branch`
because "its parent is the root, so there's nothing to subdivide from" is judgement wearing a
derivation's clothes, and it is circular: a dash on the root chain *is* a subdivision of the root
chain.

---

## 5. Reconcile — three tests, not one

**5a. Limb-level.** `Σ(aggregate-level segments) ≈ part_total` for every year. Log the residual;
investigate anything over ~3%.

**5b. Parent–child.** For every aggregate: `parent >= Σ(live children)`, every year.

> **The failure this prevents.** In 2000, `treasuries` (32.07) was *smaller than its own child*
> `treasuries.nominal` (39.43). The child was interpolated across a gap and overshot the real
> parent. The limb-level check could not see it, because the aggregate summed correctly against
> `part_total` while its internals were impossible.

**5c. No double-count against other parts.** The I7 boundary from §1.3, as a numeric assertion,
every year — not a note.

### When a child is unreal and its parent is real, derive it

```
child = parent - Σ(other real children)
```

Flag `derived`, tier `estimated`. **Only when the other children in the group are themselves
real.** If two children in a group are both unreal, the subtraction is underdetermined — leave
both, log it, do not guess.

### Expect residual eras, and log rather than fix them

The bond limb under-sums 5–8.6% across 1979–1990 (a segment that was never populated) and
over-sums up to 10.2% across 2001–2010 (a probable double-count). Both are *data* questions.
Closing a residual without new data means something got fabricated.

---

## 6. Domains — compute, test, freeze

Percentile cores with soft tails (`CONTRACT.md` §9), computed on the **finest available
frequency**.

Run the resolution test on every segment: IQR ≥ 0.30 of the normalised band. Anything under is
decorative — tighten percentiles and retest, don't accept it.

Use `log` space where the range is multiplicative and wide. Check the limb total separately from
its sub-segments; a total spanning 8× may need log where the children don't.

**Then freeze (I12).** And check the frozen domains aren't derived from clamped plateaus — if a
series is stale at either end, its domain ceiling is fiction.

---

## 7. Generator, renderer, validation

**7a. Generator** `parts/<name>/part_<name>_gh.py` — config block plus a `bodylib` call. No
geometry, no Rhino import, no scale input. Emits value fields, topology fields, and
`part_scalars`.

**7b. Renderer** — nothing to write. `render/body_renderer_gh.py` is part-agnostic. **Verify it
against a frozen part first**: a degenerate (unbranched) tree must render chest and head
unchanged. If it doesn't, the renderer changed and the frozen parts are no longer frozen.

**7c. Every acceptance check becomes a `validate.py` assertion.** This is what makes review
mechanical instead of visual.

> **Never rewrite an existing assertion to match a new result.** If a check that used to pass now
> fails, that is information. Show the assertion before and after, and name the spec clause
> authorising the change. This is the single move that makes a regression look green.

**7d. A generated file has exactly one canonical path and exactly one writer.**
(`TASKS_PRE_REAL_ESTATE.md` Fix 5.) Anything else means two answers to the same question with no
way to tell which is current — the bond limb had four logs sitting at two paths each
(`parts/bonds/*.csv` and `parts/bonds/logs/*.csv`), byte-identical only by luck, until one writer
ran without the other. Define the path once — `lib/bodylib.py`'s `bonds_path(root, name)` for the
bond limb, the equivalent for the next one — and have every reader and writer import it, not
re-join it per call site. Real estate will generate its own logs on day one; get the convention
right before there are two limbs' worth of them to reconcile.

---

## 8. Limb order, and what each one brings

| Limb | Attachment | The new problem it introduces |
|---|---|---|
| bonds | right leg | branching itself — done |
| **real estate** | left leg | low-frequency data; REIT proxy for pre-1960 |
| equities | arm | valuation vs volume; the 2000/2008 distinction |
| commodities | arm | pinned series (gold 1934–71); log-space domains |
| fingers | emergent | very short histories; crypto as new in both senses |

Real estate is next because it pairs with bonds: two legs make a **2007–2009 cross-leg read**
possible, which is the first reading the body can produce that no single limb could. REITs are
the clean 1960 branch — the same role TIPS played for subdivision.

**Data enhancement waits until both legs exist.** Which gaps actually cost you a reading is only
visible once there is a reading to lose.

---

## 9. The checklist

Before calling a limb done:

- [ ] `PART_<NAME>.md` written, with its one decisive check named
- [ ] Column inventory done; every usable column wired; no fragmentary column preferred over a complete one
- [ ] Zeros before birth blanked (volume series only)
- [ ] Taxonomy has every parent node; `SLOT_COUNT` recorded; slots assigned at birth
- [ ] `birth` and `relation_year` are separate columns; `birth_basis` populated
- [ ] Relations derived on nominal levels, at `relation_year`, logged with residuals
- [ ] Limb-level, parent–child, and cross-part reconciliation all assert
- [ ] Domains computed on finest frequency, resolution test passed, frozen
- [ ] Renderer verified unchanged against a frozen part
- [ ] Every acceptance check is a `validate.py` assertion
- [ ] The decisive check **passes**
- [ ] Anything raised but not fixed is written down, not remembered

---

## 10. Failure modes, collected

The short list. Each cost at least one session.

1. **A column exists but isn't wired.** Inventory before building.
2. **A fragmentary column is preferred over a complete one.** Same fix.
3. **The tree is flattened**, so parents don't exist and reconciliation can't run.
4. **Relations asserted rather than derived** — including asserted-by-taxonomy-position.
5. **The notation test run on ÷GDP**, where the denominator swamps the signal.
6. **The notation test run at the wrong year**, where it becomes vacuous.
7. **An interpolated value overshoots its parent**, invisible to a limb-level check.
8. **Interpolation preferred over derivation** when a real parent was available.
9. **A birth year interpolated across a gap** and recorded as if observed.
10. **Zeros before birth** loaded as real observations.
11. **A domain frozen over a clamped plateau** — a ceiling derived from a stale series.
12. **An assertion rewritten to match a new result.**
13. **A segment with too few observations** silently disabling a check that depends on it.
14. **Thickness falling back to equal shares** because `MIN_OBS` is unreachable at that
    frequency — check it, don't assume it.
15. **A segment whose real observations are more than ~2 years apart cannot carry a taper.**
    `bl.blocks()` places each point in its own block and no window finds two points to
    difference; sigma stays 0.0 and `top == bottom`. A segment that cannot taper silently
    disables any check depending on it. Establish observation spacing per segment during the
    §2 column inventory, before building.
