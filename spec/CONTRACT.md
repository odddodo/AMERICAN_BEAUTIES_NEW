# CONTRACT — what a limb must produce

What the engine expects from a limb, and what it gives back. **This is the whole interface.**
A limb that satisfies this file works; one that does not, does not.

Read with `PRINCIPLES.md`. Follow `RECIPE.md` for the order of work.

This file changes only when the engine changes. It does not grow when limbs are added.

---

## 1. Files a limb owns

```
parts/<name>/part_<name>_dataset.xlsx   source of truth: README · Annual · Event_Monthly · Sources · Formulas
parts/<name>/part_<name>.csv            flat annual interface          REQUIRED
parts/<name>/part_<name>_monthly.csv    fractional-year rows inside event windows
parts/<name>/taxonomy_<name>.csv        structure                      REQUIRED for branching limbs
parts/<name>/part_<name>_gh.py          generator: config block + a bodylib call
parts/<name>/STATUS.md                  this limb's own findings, gaps, decisions
```

Nothing else. A limb never edits `lib/`, `render/`, another limb's folder, or anything in
`shared/` except by adding its own rows.

## 2. Data CSV schema

```
period, part_total, seg_<a>, seg_<b>, …, seg_<a>_share, …, confidence
```

| Column | Meaning |
|---|---|
| `period` | integer year, or fractional year for sub-annual rows (`2008.6667` ≈ Sep 2008) |
| `part_total` | total part volume ÷ nominal GDP × 100 |
| `seg_*` | segment value: ÷GDP ×100 for limbs, percentage points for the head |
| `seg_*_share` | % of the part — the series in which emergence shows |
| `confidence` | per-row source confidence |

**Blank means not measured. Never write 0.** A literal zero loads as a real observation and
becomes wrong the moment a birth year moves.

Exception, and it matters: this rule is for **volume** series. A signed series crossing zero —
inflation, a real rate — is real information. Never blank those.

`part_total` and `seg_*_share` are meaningful **only where segments are components of one
quantity**. Chest and head measure a different kind of thing per segment and leave `part_total`
blank; reconciliation skips them. **If your limb's segments sum to something, populate it.**

**Aggregate columns need aggregate nodes.** A `seg_<x>_total` column with no matching taxonomy
node sits unread. This is not hypothetical — it cost the bond limb half its data for several
sessions.

## 3. Taxonomy schema

```
key, parent, relation, birth, relation_year, birth_basis, slot, depth, aggregate
```

| Column | Values | Notes |
|---|---|---|
| `key` | `<part>.<segment>` or `<part>.<parent>.<child>` | paths, not abbreviations |
| `parent` | key of the parent node, blank for root | **every parent in your tree must exist as a row** |
| `relation` | `subdivision` \| `branch` \| `ambiguous` \| `insufficient_data` | **derived, never asserted** |
| `birth` | year it became material | drives rendering |
| `relation_year` | year it first appeared at all | drives the notation test |
| `birth_basis` | `observed` \| `interpolated` \| `asserted` | I4 — the reader must see which |
| `slot` | integer on the ring, or blank | frozen at birth (I18), never reassigned |
| `depth` | 0 for the root chain | |
| `aggregate` | 0 \| 1 | aggregates reconcile but do not render |

Record `SLOT_COUNT` in `parts/<name>/TAXONOMY_README.md`. It is a constant, never a count of
current children.

**`birth` and `relation_year` are different questions and cannot share a column.** Running the
notation test at a materiality birth makes it vacuous: by then both children exist on either side
of the boundary and there is no undivided parent left to test against.

## 4. Deriving `relation`

```
subdivision  if  Σ(children after) ≈ parent(before)       and  part_total unchanged
branch       if  part_total steps up by ≈ the new segment  and  no parent shrinks
ambiguous    if  neither passes cleanly → renders as a branch with a hollow circle
```

Two conditions, both non-negotiable:

- **Run on nominal levels, pre-denominator.** These are statements about outstanding amounts. On
  ÷GDP ratios a growing denominator makes every segment appear to shrink at once and everything
  falls through to `ambiguous`.
- **Run at `relation_year`.**

Log per birth: `key, relation_year, test, parent_before, children_after, part_total_before,
part_total_after, residual, test_basis, result`. Tolerance is that year's reconciliation
residual, not a fixed constant.

**If the test cannot run, write `insufficient_data` and stop.** Do not interpolate a relation
from sparse points; do not assign one by taxonomy position. "Its parent is the root, so there is
nothing to subdivide from" is circular — a dash on the root chain *is* a subdivision of it.

## 5. Reconciliation obligations

Three checks, all as `validate.py` assertions:

1. **Limb-level:** `Σ(aggregate-level segments) ≈ part_total`, every year. Investigate over ~3%.
2. **Parent–child:** `parent >= Σ(live children)`, every year, per aggregate.
3. **Cross-part (I7):** your limb's boundary against every other part, as a numeric assertion —
   not a note in prose.

Check 2 exists because check 1 cannot see inside an aggregate. A child interpolated across a gap
can exceed its own parent while the limb-level sum still balances.

**When a child is unreal and its parent is real, derive rather than interpolate:**
`child = parent − Σ(other real children)`, flagged `derived`, tier `estimated`. Only when the
other children are themselves real. Two unreal children in one group is underdetermined — leave
both, log it, do not guess.

**Residual eras are findings, not bugs.** Log them and stop. Closing a residual without new data
means something got fabricated.

## 6. Generator contract

`parts/<name>/part_<name>_gh.py` is **a config block plus a call to `bodylib`.** Target ~40
lines.

It must not: build geometry · import Rhino · take a scale input · contain resolution logic ·
special-case anything. If your limb seems to need engine changes, that is a finding for the
engine track — not a per-part branch.

**IronPython 2.7.** No f-strings, no 3.6+ syntax, in `part_*_gh.py` and anything under `lib/`.
Scripts in `scripts/` target Python 3.7 — no 3.9+ type hints.

## 7. What the engine returns

Keys are three-level: `<part>.<segment>.<field>`, segments ordered **proximal → distal**.

| Field | Meaning | Range |
|---|---|---|
| `level` | raw value, not normalised | native units |
| `sigma` | standardised change, z-scored vs window-matched history | ≈ −3 … +3 |
| `top` | normalised width, proximal/superior end | 0 … 1 |
| `bottom` | normalised width, distal/inferior end | 0 … 1 |
| `thickness` | share of the part's total extent | sums to 1 per part |

**Positive `sigma` always means `bottom` wider than `top`** — growing toward the extremity.

Outputs: `keys` · `values` · `flags` (one per segment) · `segments` · `part_scalars` · `json`.

Part-level quantities have no legal three-level key, so they travel in `part_scalars`:
`part_total` · `part_total_flag` · `seg_sum` · `residual_pct` · `data_fraction`. Parts without a
meaningful total emit `None`.

`data_fraction` is **coverage** — non-absent segments ÷ total segments. Not the renderer's
axial-extent ratio, which is a different quantity that once shared the name.

## 8. Flags

Resolution returns one of: `data` · `fresh` · `interp` · `sparse` · `reconstructed` · `clamp` ·
`derived`. The birth gate adds `absent` (no source at all) and `immaterial` (data exists, below
threshold).

`absent` and `immaterial` both render zero geometry and **mean different things.** Never report
an immaterial segment as nonexistent.

Confidence tiers are fixed and two-ended — function colour → `fresh` 180 grey → `estimated` 128
→ `reconstructed` 80 → `absent` black. A recent unsettled value and a century-old absence are
different kinds of unreal.

## 9. Domains

Percentile cores with soft tails, computed on the **finest available frequency**, then frozen
(I12). Schema: `key, space, lo, hi, t_lo, t_hi, p_lo, p_hi, n, freq`.

Use `log` space where the range is multiplicative and wide; ratios bounded by GDP stay linear.
Check the limb total separately from its children — a total spanning 8× may need log where the
children do not.

**The resolution test is mandatory: each segment's IQR must occupy ≥ 0.30 of the normalised
band.** Fail → tighten percentiles (5/95, then 10/90) and re-test. Anything under 0.30 is
decorative — it will render flat through events that actually moved it.

With ~95 annual observations the 2nd percentile *is* the minimum. Annual-only data → use 5/95
and record it.

## 10. Colour

Assign each segment a role in `shared/segment_roles.csv`. Seven roles, in families:

- **red / pink** — heat and stress (red acute, pink softer)
- **purple** — leverage, debt claims, term structure
- **blue** — money and ownership claims
- **yellow** — policy, administered prices, real activity

Apply **no-adjacent-repeat** within each stack. A multi-coloured limb is correct — the
alternation is the rule working, not a defect.

## 11. Acceptance

Every limb declares **one decisive check** in its `PART_<NAME>.md`: the thing that, if it fails,
means the limb is wrong. Not a coverage statistic — a reading the limb exists to produce.

Every acceptance check becomes a `validate.py` assertion.

**Never rewrite an assertion to match a new result.** If a check that passed now fails, that is
information. If a check cannot run, mark it **blocked** and say why — do not substitute a
different segment pair that happens to pass.
