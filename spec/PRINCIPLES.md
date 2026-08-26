# PRINCIPLES

What this project is, and the twenty invariants that never reverse. Fixed — this file does not
grow as limbs are added. Every session reads it.

---

# PART 0 — What this is

The US economy drawn as one anatomical figure — head, chest, four limbs — in static
Rhino/Grasshopper geometry.

A **relational instrument**, not an accounting one. Its purpose is to make cross-asset dynamics
legible at a glance within a chosen window: which parts moved, in which direction, how
unusually, and — the real payload — **which parts moved against each other**.

Six line charts show the same facts. Only a body shows the *posture*, and posture distinguishes
a liquidity rally from a supply shock from a deleveraging when the headline move looks
identical.

**The reading contract — three questions:**
1. **What matters here?** — width = structural weight (level ÷ GDP)
2. **What changed?** — taper = standardised change over the window
3. **What disagrees?** — segments whose taper diverges from their historical companions

**Nothing animates.** "Movement," "dynamics" and "change" are **encoded in static geometry** — a
taper is a shape, not a motion. The only thing that changes between renders is the window. Any
implementation that animates a limb has misread this document.

The body shows co-movement, never causation, and never predicts.

**Two layers, deliberately different speeds:**

| Layer | Encodes | Channel | Tempo | Availability |
|---|---|---|---|---|
| Structural | size ÷ GDP — *how much this matters* | width | decades | scarce; walls at 1926 / 1945 |
| Dynamic | standardised change — *what changed* | taper | days–months | abundant, back to ~1871 |

A **finger tapering violently** is a small, loud asset. A **leg tapering slightly** is the bond
market moving 80bp — visually quiet, systemically large. Neither layer says this alone.

---

# PART 1 — The twenty invariants

Never reverse these.

| # | Invariant |
|---|---|
| **I1** | **Ratios, never nominal.** $97B (1928) vs $14.7T (2008) is meaningless; their ÷GDP ratios are not. Universal denominator = nominal GDP. *Exception: the head is in percentage points. Exception: the notation reconciliation test (6.1) runs pre-denominator — I1 governs rendering, not that test.* |
| **I2** | **Three moments, one grammar.** width = level · taper = standardised change · thickness/length = volatility. Every segment of every part. |
| **I3** | **Fixed frame.** Total chest height and limb length are constant. Only proportions move. Sizing the body by nominal GDP destroys cross-era comparability. |
| **I4** | **Provenance over completeness.** Never fabricate. A blank cell plus a flag beats a plausible guess. Every value traces to a named source and vintage. |
| **I5** | **Flags are data.** Blank = not measured. Resolution returns `data` · `fresh` · `interp` · `sparse` · `reconstructed` · `clamp` · `derived`. A part-level birth gate adds `absent` (no source at all) and `immaterial` (data exists, below materiality threshold). Both render zero geometry and **mean different things** — I17 must not report an immaterial segment as nonexistent. |
| **I6** | **No reciprocals or derived siblings.** No segment may be an algebraic transform of others already encoded. Velocity = 1/(M2/GDP), real rate = crown − waist, long yield = crown + neck — excluded. These are *readings*, not segments. |
| **I7** | **No double-counting across parts.** Each quantity belongs to exactly one part. Gross federal debt = `chest.hips`. Publicly-held Treasuries = bond limb. Credit spread sits in the head but **mirrors** the bond limb — flag as mirror, never add to a total. |
| **I8** | **Shared adaptive window.** One `events.csv` drives every part. The body pinches at the same moments everywhere. |
| **I9** | **Emergence is legible.** Null-then-present *is* an asset being born. Never backfill zeros before a birth year. |
| **I10** | **Annual is a rollup; finer is the record.** For crisis windows the annual average is actively misleading (2008: annual +3.8% inflation vs December +0.1%). |
| **I11** | **Standardise against a window-matched history.** Taper z-scores change against that series' *own historical changes of the same window length*. Raw % would make crypto thrash and Treasuries look asleep; a fixed-length σ would saturate every long window. |
| **I12** | **Domains are frozen, never per-frame.** Widths normalise against `shared/domains.csv`. Normalising to the current window's max would destroy the comparability I1 and I3 protect. |
| **I13** | **One channel, one question.** `width` = level at `end` (a point, no averaging). `taper` = standardised change `start`→`end`. `thickness` = volatility over a **fixed trailing period**, independent of the display window. |
| **I14** | **Beyond ~3 years, use a strip, not a body.** Net change stops standing in for the path. A decade is a sequence of bodies, never one averaged body. Still static. |
| **I15** | **Every segment renders inside absolute bounds, by remap not truncation.** `x' = MIN + x·(MAX − MIN)`, never `clamp(x, MIN, MAX)`. Truncation flattens everything below the floor into one indistinguishable stub. |
| **I16** | **Domains must resolve ordinary variation.** A min/max domain is dominated by its outlier and goes blind in the normal range. Percentile cores with soft tails; each series' IQR must occupy ≥ 0.30 of the normalised band. |
| **I17** | **Structure dates, dynamics do not.** Read absence, pinning and slow structural ratios first; use tapers only to pick a year inside the bracket those establish. |
| **I18** | **Angular slots are frozen at birth.** Each child holds a fixed slot on a ring of `SLOT_COUNT` (a constant, never a count of current children) and never gives it up. Empty slots are correct. |
| **I19** | **Limbs branch freely; anatomy is not a constraint.** Any number of axes may leave one joint. The taxonomy is the topology. A dash keeps the same axis (subdivision); a circle starts a new one (branch); **which applies is derived from volume reconciliation, never asserted.** |
| **I20** | **Colour = economic family at fixed value, plus a two-ended discrete confidence tier.** Seven roles in families, three anchored exceptions, no-adjacent-repeat. Orthogonally, fill encodes confidence in five discrete tiers, two-ended: function colour → light grey (fresh) → mid grey (estimated) → dark grey (reconstructed) → black (absent). No smooth fades. |

---

# PART 9 — The discipline

- **One limb per session.** Design in chat, build in Claude Code.
- **Provenance over completeness (I4).** Blank + flag beats a guess. Derivation from an
  internally consistent total is allowed and must be flagged `derived`.
- **Derive, never assert.** Relations, births and notation come from tests on data, logged with
  residuals. If a test cannot run, return `insufficient_data` and stop.
- **Frozen things stay frozen.** Domains (I12), slots (I18), built parts. Unfreezing is an
  explicit decision, never a side effect.
- **Every acceptance check becomes a `validate.py` assertion.** **Never rewrite an assertion to
  match a new result** — that is how a regression looks green.
- **When a check is wrong, the fix usually belongs in the spec**, not just in the reading. That
  is how every amendment folded into this file was born.
