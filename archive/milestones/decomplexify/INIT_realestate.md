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
**Source** = Fed Financial Accounts B.101, from 1945.
**Attachment** = left leg. Legs are the grounded, income-bearing limbs.

**Provisional segment tree** — verify before freezing:

```
realestate                              root chain
├─ owner_occupied_residential   always
├─ commercial                   always
└─ ○ reits                      1960     BRANCH  ← the clean branch test
```

REITs are the structural case this limb proves. The REIT Act (1960) created a tradeable claim on
property that previously sat only on balance sheets — volume arriving from *outside* the limb's
existing market structure. Expect `part_total` to step up without any existing segment shrinking.

Whether that is what the data says is for the §4 test to decide, not for you to assert. If it
returns `subdivision` or `ambiguous`, that is a finding — report it.

## The decisive check

**2007–2009: REITs diverge from the mortgage stock.**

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
- All three reconciliation checks assert
- Domains computed on finest frequency, resolution test passed, frozen
- Renderer verified unchanged against a frozen part (chest or head must render identically)
- **The decisive check passes**, or is marked blocked with the reason
- `parts/realestate/STATUS.md` written: findings, gaps, engine version built against

Anything raised but not fixed goes in `STATUS.md`. Not in the canon, not in a handoff, not
remembered.
