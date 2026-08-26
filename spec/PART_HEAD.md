# PART: HEAD — specification

Read `MARKET_BODY.md` first; its invariants (I1–I12) govern everything here and are not
restated. This file covers only what is head-specific.

---

## 1. What the head is

The head prices everything else. The chest is the medium the limbs move through; the head is
the **discount rate applied to every future cash flow in every limb**, plus the market's own
expression while it does so. In the reading order it comes first — the head usually sets up
whatever the limbs did.

The head separates the Fed's two functions, which the chest deliberately did not:
- **Head = decides.** The policy rate, the term structure it propagates into, the market's
  fear while it happens.
- **Chest heart = pumps.** The actual rate of money creation.

Brain decides, heart pumps. Watching them **diverge** — a head tightening while the heart
still races, or the reverse — is one of the most informative readings the body offers.

### Units exception
Head segments are **percentage points**, not ÷GDP ratios (I1's stated exception). Rates are
already unit-free and era-comparable: 5% in 1955 and 5% in 2005 mean the same thing. No
denominator is applied. `part_total` for the head is therefore **not** a sum of segments and
should be left blank.

---

## 2. Segments (superior → inferior)

| Key | Name | Metric | Colour (red family) |
|---|---|---|---|
| `head.crown` | Crown | policy rate, nominal % | 121,31,31 |
| `head.eyes` | Eyes | sentiment / implied volatility | 163,45,45 |
| `head.jaw` | Jaw | credit stress, Baa − Aaa (pp) | 226,75,74 |
| `head.neck` | Neck | yield-curve slope, 10y − 3m (pp) | 240,149,149 |

Ordering is by *depth of determination*: the policy decision at the crown, the market's
reaction beneath it, and the term structure at the neck where the head joins the torso.

**The neck is load-bearing, literally and diagrammatically.** The yield curve is the
mechanism by which a policy decision at the crown is transmitted into the body. A narrow or
inverted neck — a negative slope — is the single most-watched recession signal in
macroeconomics, and it renders here as the head's connection to the torso pinching shut.

### 2.1 Crown — policy rate
The decision itself. Nominal, not real (see exclusions).

### 2.2 Eyes — sentiment / implied volatility
The expression on the face: how frightened the market is, independent of what rates are
doing. This is the only head segment that is a *market* variable rather than a policy or
term-structure one, and it is the one that spikes first in a panic.

### 2.3 Jaw — credit stress
The Baa−Aaa quality spread: what lenders charge for taking risk. **Flagged as a mirror of the
bond limb (I7)** — it is derived from corporate bond yields, so it must never be added to any
bond-limb total. It sits in the head because it reads as *stress*, a state of the pricing
organ, not as an owned asset.

This is the head's deepest segment (1919) and the only one that covers 1929 directly.

### 2.4 Neck — yield-curve slope
10-year minus 3-month. Transmission, and the recession signal.

---

## 3. Deliberate exclusions (each is an I6 application)

| Excluded | Why | How to read it instead |
|---|---|---|
| **Real policy rate** | = crown − chest waist (inflation). Fully determined by two quantities already encoded, in two different parts. | A *relation*: compare `head.crown.level` against `chest.waist.level`. Negative real rates are a key input to the debasement archetype. |
| **Long-bond yield level** | = crown + neck (approximately — the neck's short leg is the 3-month bill, not the policy rate). Encoding crown, neck **and** the long yield would be a redundant third channel. | Recover as crown + neck, noting the approximation. |
| **Term premium / expectations decomposition** | Model-dependent (ACM, Kim-Wright), not observed data, and would introduce a modelling vintage into an otherwise measured dataset. | Out of scope. If ever added, flag as `model`, a fifth flag value. |

Documenting these exclusions matters as much as the inclusions: a future reader will ask
"why isn't the real rate here?" and the answer must be findable.

---

## 4. Sources and data walls

Verified via FRED release metadata. **The head's usable depth is set by its shallowest
segment, not its deepest.**

| Segment | Series | Starts | Notes |
|---|---|---|---|
| Crown | `FEDFUNDS` (monthly effective) | **Jul 1954** | primary |
| Crown (extension) | FRED daily federal funds, 1928–1954 | 1928 | secondary source referenced from the FEDFUNDS page; verify exact ID before use |
| Crown (deep) | NY Fed discount rate | ~1914 | regime differs — the discount rate is not the same instrument as the funds rate; splice with an explicit flag |
| Eyes | `VIXCLS` | 1990 | primary |
| Eyes (extension) | `VXO` | 1986 | old-methodology VIX |
| Eyes (deep) | realised volatility of a daily equity index | ~1928 | computed, not published — mark `L` confidence and document the window used |
| Jaw | `AAA` and `BAA` (Moody's, monthly) | **Jan 1919** | spread = BAA − AAA; the head's deepest segment |
| Neck (long leg) | `GS10` | **Apr 1953** | 10-year constant maturity |
| Neck (short leg) | `TB3MS` | **Jan 1934** | 3-month bill, secondary market |
| Neck (deep) | NBER Macrohistory / Homer & Sylla long-term US government bond yields | ~1900 | reconstruction; `M`/`L` confidence |

> **[RESTRUCTURE note]** `lib/ENGINE.md`'s open-items table documents a known defect (now marked
> FIXED there): `clamp` conflated a data wall (before a series' first observation) with a stale
> feed (after its last), sharing one flag and one colour. `head.eyes` is the named example — it
> held its 1990 first observation backward 51 years at a fabricated full-computed width. See
> `lib/ENGINE.md` for the fix (`resolve_gated`; an explicit head unfreeze from Dominik was
> required before it could be applied — done). For the original defect narrative in full, see
> `archive/CANON.md` §4.2. The head is frozen; nothing here changes as a result of this note.

### Resulting tiers for the head
- **1990 → present:** all four segments at `data` confidence. Full head.
- **1953 → 1990:** crown, jaw, neck at `data`; eyes only via computed realised volatility.
- **1934 → 1953:** jaw at `data`; crown via the 1928–54 extension; neck needs a
  reconstructed long yield; eyes computed.
- **1919 → 1934:** jaw only, at `data`. Everything else reconstructed or absent.
- **Before 1919:** nothing at `data` confidence. Leave blank (I4) rather than reconstruct.

**Consequence worth stating plainly:** the head cannot honestly be drawn at full fidelity
before 1953, and can barely be drawn before 1934. For the 1929 crash the head shows one
segment — the jaw — and that is the correct, honest rendering. Do not manufacture a full head
for the Depression.

---

## 5. Domains (provisional — freeze after the first pull)

Per I12, widths normalise against **frozen** domains. Derive `lo`/`hi` from each series' full
history plus ~5% headroom, write to `domains.csv`, then never recompute.

Provisional values, to be replaced by computed ones:
```
head.crown    lo  0.0   hi 20.0     # 1981 peak near 19%
head.eyes     lo  8.0   hi 85.0     # 2008 and 2020 peaks near 80
head.jaw      lo  0.3   hi  6.0     # 1932 peak above 5
head.neck     lo −4.0   hi  5.0     # signed: inversions are genuinely negative
```
**The neck's domain must stay signed** — do not shift it to make everything positive. An
inverted curve is a real negative value and the zero crossing is the whole point of the
segment.

---

## 6. Build tasks (for a Claude Code session)

Work in this order. Each step is independently testable.

**A. Pull the four series from FRED.** `FEDFUNDS`, `VIXCLS`, `AAA`, `BAA`, `GS10`, `TB3MS`
via `https://fred.stlouisfed.org/graph/fredgraph.csv?id=<ID>`. Monthly. Compute
`jaw = BAA − AAA` and `neck = GS10 − TB3MS` in Python. Do **not** attempt the pre-1954 crown
extension or the deep neck reconstruction in this pass — get the modern head correct first.

**B. Build `part_head_dataset.xlsx`** on the established sheet pattern (README · Annual ·
Event_Monthly · Sources · Formulas). Raw inputs as literal values; ratios computed in Python,
not by Excel formulas (see the environment facts in the master spec — do not depend on
`recalc.py`).

**C. Export `part_head.csv`** on the §1.5 schema: `period, part_total, seg_crown, seg_eyes,
seg_jaw, seg_neck, confidence`. Leave `part_total` blank (§1 units exception). Blank, never
zero, for unmeasured cells.

**D. Compute and freeze `domains.csv`** for the four head keys from the pulled history. Log
the computed values against the provisional ones in §5; large disagreements mean a units or
parsing error, not a surprising economy.

**E. Extract `bodylib.py`** from the existing chest component — `load_series`, `resolve`,
`window`, `slope_std`, `standardise`, `normalise`, `emit` — and write `part_head_gh.py` as a
config block plus a call, per §2.5 of the master spec. Verify the chest still resolves
identically after the extraction before touching the head.

**F. Acceptance checks.** The resolver should show, at these windows:
- **1980–1982:** crown near its domain maximum; neck strongly negative (deep inversion).
- **2008-09 → 2009-03:** eyes near maximum; jaw wide; crown collapsing toward zero.
- **2020-02 → 2020-04:** eyes spiking to maximum in weeks; crown to zero.
- **2019:** neck crossing below zero while eyes stay low — inversion *without* panic, the
  head's most characteristic quiet warning.

That last one is the best single test that the head is working: it is a signal no other body
part can produce.

---

## 7. Reading the head (extends the storytelling protocol)

Head-specific archetypes, to be added to §3.3 of the master spec once verified against data:

| Head posture | Signature | Typical meaning |
|---|---|---|
| **Tightening into inversion** | crown high and rising, neck negative, eyes still low | policy leaning against the cycle; the classic late-cycle head, and it usually precedes trouble in the limbs by quarters, not weeks |
| **Panic** | eyes at maximum, jaw wide, crown collapsing | crisis in progress; expect the bond leg to split (flight to quality) |
| **Easing into steepening** | crown falling, neck widening positive, eyes settling | recovery configuration; usually accompanies broad positive limb tapers |
| **Repression** | crown low, chest waist wide → the real-rate *reading* deeply negative | the debasement setup; check gold and crypto |
| **Quiet warning** | neck negative, eyes low, jaw narrow | the head is signalling while nothing else is — the most valuable divergence the model can show, and the reason the head is built before the limbs |

**Reading discipline.** The head is a leading part: its segments typically move before the
limbs do. That makes it tempting to narrate the head as *causing* the limbs. Do not — the
guardrails in §3.5 of the master spec apply with full force here. Lead-lag in a retrospective
dataset is a description of sequence, not a demonstration of cause.
