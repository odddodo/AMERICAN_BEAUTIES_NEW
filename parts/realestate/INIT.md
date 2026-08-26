# INIT — real estate (left leg)

Start here. This is the whole brief for the limb.

## Read

- `spec/PRINCIPLES.md` — what the project is, the 20 invariants
- `spec/CONTRACT.md` — what a limb must produce
- `spec/RECIPE.md` — the ordered procedure
- this file

**Do not read:** `parts/bonds/STATUS.md` · `spec/READING.md` · `lib/ENGINE.md` · `archive/` ·
any task or handoff file. If something here is unclear, the answer is in the three files above,
not in the bond limb's history.

**One exception**, and only as a *pattern*: `spec/PART_BONDS.md` is a worked example of a limb
spec. Read it for shape — sections, level of detail — not for content. Bonds' data problems are
not yours.

---

## The limb

**Volume** = household + commercial real-estate value ÷ nominal GDP × 100.
**Source** = three Fed Financial Accounts tables, not one: the **household** (B.101 — owner-
occupied housing, farm houses, mobile homes, unrented second homes, vacant land), **corporate
business**, and **noncorporate business** real-estate tables. **B.101 alone is households and
nonprofits only and contains no commercial real estate** — this was wrong in the original
pre-restructure spec and has been wrong since, silently, because nothing else in the limb's
definition contradicted it out loud. Corrected here at the source so equities and commodities
don't inherit the same mistake by copying this file's pattern.
**Attachment** = left leg. Legs are the grounded, income-bearing limbs.

## Decisions already taken

Three design questions were escalated after the pre-data pass and are now decided
(`TASK_REALESTATE_DECISIONS.md`). Do not re-open them; the limb session records their
consequences, it does not re-derive them.

**D1 — REITs branch, render on their own scale, and are NOT summed into the limb total.** REITs
are a new instrument arriving at a datable moment with volume that did not previously exist in
the limb — a branch, not a subdivision. But REIT market capitalisation is a **market price of
equity claims**, while every other segment here is **appraised property value**: different
quantities, differing by leverage and by premium/discount to net asset value, and they must not
be added together. The project already has this pattern — the credit spread sits in the head and
mirrors the bond limb: it renders, it tapers, it is never added to a total. REITs take the same
treatment. Consequences: `reits` renders and tapers normally against its own frozen domain;
`reits` is **excluded** from the limb total and from any parent-child check; its overlap with
`commercial` is structural and harmless, since it is never summed and so cannot double-count; and
the decisive 2008 check is *strengthened*, not weakened, by this — a fast-moving market price
against a slow appraised stock is exactly the divergence the check needs, and the two segments
now visibly measure different things rather than pretending to be commensurable.

**D2 — The limb total is the sum of the property parts, and is called a sum, not an independent
measurement.** A century of property data is stitched from sources that change definition,
coverage and methodology repeatedly; an independent total would be a second, inconsistent series
generating residuals that cannot be resolved, only chased. Bonds could support an independent
total because the postwar financial accounts are one consistent framework — property over
1900–present is not. **Write it as a sum. Describe it as a sum. Never describe it as a
reconciliation check** — a total computed from the parts and then compared to the parts is a
tautology, always true, telling you nothing; documenting a sum as if it were a check is the one
genuinely bad outcome here, because it gives false confidence. Consequences: the limb-level
reconciliation check **does not apply** to this limb — do not write it, do not assert it, do not
report a residual; the parent–child check **still applies** where a real aggregate has real
children (`commercial` over `corporate`/`noncorporate`); the cross-part boundary check **still
applies** — mortgage debt belongs to bonds, property value belongs here, and that separation must
be asserted numerically.

**D3 — The decisive check is now load-bearing, and must be marked as such.** With the limb-level
sum no longer functioning as a check, this limb's error detection rests almost entirely on the
2007–2009 REIT/property divergence below. In bonds, the equivalent check was one of six; here it
is close to the only one, and bonds' own equivalent check was nearly substituted away when its
data proved unavailable (a different segment pair reported in its place). That must not be
possible here: when `spec/PART_REALESTATE.md` is written, record that this check is load-bearing
and may not be substituted, weakened, or reported against a different segment pair. If it cannot
run, it is marked **blocked** and the limb is not signed off.

**Provisional segment tree** — verify before freezing:

```
realestate                              root chain
├─ owner_occupied_residential   always      household table
├─ commercial                   always      AGGREGATE — corporate + noncorporate
│   ├─ corporate                always      dash
│   └─ noncorporate             always      dash
└─ ○ reits                      1972        BRANCH, MIRROR — not summed
```

REITs are the structural case this limb proves. The REIT Act (1960) created a tradeable claim on
property that previously sat only on balance sheets — volume arriving from *outside* the limb's
existing market structure. Expect `part_total` to step up without any existing segment shrinking
(subject to D1: `reits` never enters `part_total` at all, so read this as a description of the
segment's own origin story, not of a sum it participates in).

**`relation_year` for `reits` is 1972**, the first Nareit observation — **not 1960**, the REIT
Act's own year. The twelve years between the Act and the first observation have no source.
`shared/anchors.csv` carries a 1960 absence row that will disagree with the derived 1972 value:
**record the disagreement when you get there, do not edit the anchor to make it agree.**
`insufficient_data` is an acceptable outcome for the REIT relation test and is not a failure.

Whether the tree's derived relations match `○ BRANCH`/`dash` as marked above is for the §4 test to
decide, not for you to assert. If a test returns `subdivision` or `ambiguous` where the tree above
expects otherwise, that is a finding — report it.

## The decisive check

**2007–2009: REITs diverge from the appraised property stock.**

**Load-bearing (D3).** With D2 removing the limb-level reconciliation check, this is close to the
only error-detection this limb has. It may not be substituted, weakened, or reported against a
different segment pair — bonds' equivalent check was nearly substituted away this way when its
own data proved unavailable. If it cannot run, mark it **blocked** in `PART_REALESTATE.md` and do
not sign the limb off; do not report a different pair passing instead.

Over the crisis window, REIT value should collapse (a market-priced claim repricing fast) while
owner-occupied residential value declines slowly (an appraised stock that moves with a lag). The
two segments of the same limb moving at different speeds *is* the reading — it separates a
price event from a stock event.

If that divergence does not appear, the limb is wrong.

This check runs on real estate's own data. **It does not depend on the bond limb**, whose
equivalent check is blocked on unpublished data.

## The one new problem this limb introduces

**No true high-frequency print.** Property values are appraised, not traded. B.101 is quarterly
but the underlying valuation is smoothed and lagged.

REITs are the only genuine sub-annual signal, and **they behave partly like equities** — a REIT
index is a market price, not a property valuation. That is exactly why the decisive check works,
and exactly why the data is treacherous.

Rules:
- **Flag every sub-annual value.** A quarterly B.101 print is not the same kind of number as a
  quarterly REIT price.
- **Never use REIT movement as a proxy for property movement.** They diverge; the divergence is
  the finding.
- **State the appraisal lag** wherever the limb is read.

## Materiality threshold — measure it, don't inherit it

Do not carry bonds' 2% threshold over by default. Two unmeasured estimates exist for REITs' share
of this limb — the pre-data pass's ~2–3% of GDP, and a rougher figure near 6% of GDP / ~2.3% of a
~280% limb total — and they disagree. **Neither is measured, and that is the actual problem**: the
only stated justification for moving a threshold away from bonds' 2% is currently an estimate, and
the direction of any such move happens to be the one that keeps `reits` visible. That is
suspicious on its own terms regardless of which estimate is closer.

Compute the actual per-year `reits ÷ limb_total` series during the column inventory (`RECIPE.md`
§2), **before** the threshold is chosen. Set the threshold on what makes a segment structurally
meaningful in this limb — not on what keeps `reits` renderable. Record the arithmetic.

Materiality is per-limb by design (bonds' 2% lives in bonds' own limb spec, not in a shared file),
so a different value here is not a violation. It must simply be justified on measured numbers, not
on which threshold happens to keep a segment on screen.

Because `reits` is a mirror (D1) and is never summed into `part_total`, this threshold governs
**rendering only**. But if `reits` does not render, the decisive check (D3, load-bearing) has
nothing to read — so this measurement gates the limb even though it touches nothing but display.

## Before you compute anything: the sparsity trap

Sigma cannot resolve when a segment's real observations are more than ~2 years apart. The
blocking logic puts each point in its own block and no window ever finds two points to
difference — sigma stays exactly 0.0, `top == bottom`, and the segment can never taper.

**A segment that cannot taper silently disables any check that depends on it.**

So, as step 2 of `RECIPE.md`, before building anything:

```
for each column: first_year, last_year, n_observations, n_gaps, longest_gap
```

**Any segment with real observations more than 2 years apart cannot carry a taper.** Establish
this per segment and record it. Pre-1960 REIT-proxy data is the obvious candidate; check the
commercial series too.

If your decisive check depends on a segment that fails this test, you have a data problem, not a
build problem — and you know it on day one instead of at the acceptance check.

**The thickness moment has the same failure mode, for a related reason, and it is why the
quarterly file is not optional.** The volatility measure needs 24 observations over a 10-year
trailing window (`lib/ENGINE.md`'s known `MIN_OBS` item); annual data yields at most 10, so every
segment falls through to equal-share thickness and one of the three encoded moments — width,
taper, thickness — does nothing. Quarterly data reaches 40 and resolves it. This is a **concrete
reason `part_realestate_monthly.csv` must be wired and populated**, not merely present alongside
the annual file: skip it and the limb loses a third of its own grammar, silently, the same way an
unwired column cost bonds half its data.

## Sequence

Follow `RECIPE.md`. Its §1 asks you to write `spec/PART_REALESTATE.md` **before touching data** —
do that first. Every structural defect found in the bond limb was a mismatch between what the
spec claimed and what the data contained; having the claim written down is what made the
mismatch findable.

Then §2 (column inventory, including the sparsity check above) through §7.

## Definition of done

- `spec/PART_REALESTATE.md` written, decisive check named
- `parts/realestate/` complete per `CONTRACT.md` §1
- Column inventory recorded, sparsity established per segment
- Taxonomy has every parent node; `SLOT_COUNT` recorded; slots assigned at birth
- `birth`, `relation_year`, `birth_basis` populated; relations derived on nominal levels, logged
- Parent–child (`commercial` over `corporate`/`noncorporate`) and cross-part (I7, vs bonds'
  mortgage debt) reconciliation both assert. **The limb-level check does not apply here (D2) —
  do not write it, do not assert it, do not report a residual.** `part_total` is a documented sum
  of the property parts, never compared back against itself as if it were independent.
- Domains computed on finest frequency, resolution test passed, frozen
- Renderer verified unchanged against a frozen part (chest or head must render identically)
- **The decisive check passes, or is marked blocked with the reason — it may not be substituted
  or reported against a different segment pair (D3).**
- `parts/realestate/STATUS.md` written: findings, gaps, engine version built against

Anything raised but not fixed goes in `STATUS.md`. Not in the canon, not in a handoff, not
remembered.
