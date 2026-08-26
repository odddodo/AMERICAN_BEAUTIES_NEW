# READING

For reading a finished body, not building a limb. Builders never open this file — see `LOAD.md`'s
routing table. Read with `PRINCIPLES.md`.

---

# PART 5 — Reading and dating

**You have been handed** this file plus a *snapshot* — one window. Your job is to describe what
the body shows and what it most plausibly means, at the confidence the data supports. You are
reading a **description**, not an explanation.

## 5.1 Snapshot format

```
window      start, end, resolution          REQUIRED — never omit
render      per-part scale and height       REQUIRED whenever an image accompanies this
camera      canonical view direction        REQUIRED for 3D branching limbs
segments    key · level · sigma · top · bottom · thickness · flag · tier
data_frac   coverage share
events      any entries from events.csv overlapping the window
```

If a field is blank it is **not measured**. Say so rather than inferring it.

`window` and `render` are mandatory because neither is recoverable from geometry. A taper means
something entirely different over one month than over one decade; and parts are drawn at
different scales, so widths are not comparable across parts without them.

## 5.2 Reading order

1. **Frame it.** State the window, resolution, and the weakest flag present. If key segments are
   `sparse` or `clamp`, say so before interpreting anything.
2. **Head first.** Rates, curve slope, real rate, stress, sentiment. The head is the discount
   rate that prices every limb.
3. **Chest second.** Liquidity (shoulders), money creation (heart), inflation (waist), leverage
   (hips), labour (top). The medium the limbs move through.
4. **Limbs by width, then by taper.** Width tells you what carries systemic weight; taper what
   changed. A huge taper on a narrow finger is a different sentence from a small taper on a wide
   leg.
5. **Find the divergence.** The single most informative feature is the segment whose taper
   disagrees with the segments it normally accompanies. Name it explicitly.
6. **Match an archetype** (5.4), or state that it matches none cleanly.
7. **Say what you cannot say** (5.5).

## 5.3 Dating protocol — when the window is unknown

**Structure bounds the era; dynamics pick the year within it. Never propose an era from dynamics
alone.** Dynamics repeat every cycle — a sharp easing year looks alike in 1970, 1998 and 2019.

1. **Absence.** Which segments are missing? A null segment is a hard upper bound on the date.
   Strongest single signal in the model.
2. **Pinning.** Which segments show near-zero variance while neighbours move? Administrative
   control, not calm — it brackets a policy regime.
3. **Structural ratios.** Debt/GDP runs ≈ 16 → 106 → 32 → 55 → 105 → 128 across the century, so
   narrow hips exclude most of the post-1980 record before any dynamic reading begins.
4. **Bracket, then and only then read dynamics** to pick the year inside it.
5. **Cross-check** against `shared/events.csv` and `shared/anchors.csv`. **Read `anchors.csv`
   first, before any taper.**

Report the bracket *and* the year, so a wrong year inside a right bracket is visible as such.

`anchors.csv` publishes segments that date a frame absolutely; `type` is `pinned` (variance
suppressed by policy) or `absence` (asset did not exist). Gold fixed at $35 from 1934 to August
1971 is the best dating instrument in the project: literally zero variance for 37 years, then
explosion.

## 5.4 Shape archetypes

| Archetype | Signature |
|---|---|
| **Liquidity rally** | Head easing; shoulders widening and heart flaring; *all* limb tapers positive together, growth/crypto fingers flaring hardest. Everything rising at once implicates liquidity, not fundamentals. |
| **Supply shock** | Commodity arm tapers hard positive **in isolation**; other limbs flat or negative; waist widening with a lag. An isolated limb move implicates the real economy. |
| **Deleveraging / credit event** | The bond leg **splits**: Treasury taper positive (flight to quality) while a private credit segment collapses. Equity arm negative, real-estate leg negative. Head easing hard and late. **This is the 2008 signature.** |
| **Bubble inflation** | One segment's *width* growing fast against its own history while the rest of the body is unremarkable. |
| **Bubble burst** | That segment's taper collapses while its width shrinks; labour narrows with a lag; head eases in response. Note the sequence: the limb moves first, the chest follows. |
| **Stagflation** | Waist wide, labour narrowing, commodity arm wide, bond leg taper negative. Fever with weakness. |
| **Debasement** | Gold, crypto and equities flaring together while shoulders widen — a nominal rise, not a real one. Check whether the real-rate head segment is negative. |
| **Administered prices** | A segment near-zero variance while neighbours are volatile — diagnostically, the heart flares wide while the waist stays narrow and flat. The giveaway is that the two segments *contradict* each other: money growth near 13% with inflation falling is not a real disinflation. Expect violent catch-up when the control ends. **A quiet segment surrounded by loud ones is suspicious, not reassuring.** |

> **The 2008 leg-split check, run on real data (`TASKS_TO_SECOND_LEG.md` Task 4).** The bond
> leg genuinely splits across 2007-Q4→2009-Q2 (`bl.sigma`, quarterly data): treasuries tapers
> hard positive (σ = +3.53, flight to quality) while `bonds.abs` — asset-backed/structured
> finance, not `corporate.high_yield` — tapers hard negative (σ = −4.99). This is **not** the
> row above's original wording. `corporate.high_yield` cannot taper at all (σ = 0.0, five
> annual anchors, no quarterly split exists at any frequency — SIFMA splits IG/HY for
> issuance and trading only, never outstanding) and never will without a new data source; the
> "HY toe collapses" framing described a quantity (market value/spread stress) this volume-only
> measure cannot show. `bonds.agency_mbs` — government-guaranteed, unlike private-label
> MBS/ABS — stays mildly *positive* (σ = +1.29): insulated by the implicit federal backstop
> while private structured credit is where 2008's stress actually shows up in outstanding
> volume. The decisive check (`PART_BONDS.md` §8 check 4) now passes on this basis.

## 5.5 Guardrails

- **Describe, then interpret, and keep them separable.** "The bond leg tapered positive while the
  equity arm tapered negative" is observation. "Capital rotated to safety" is interpretation.
  Never blend them into one sentence.
- **Co-movement is not causation.** Where a causal claim is well documented historically,
  attribute it to that record, not to the shape.
- **No prediction.** The dataset is retrospective and uses final vintages. NBER dates are
  as-revised, not as-known-at-the-time.
- **Respect the flags.** Never build an argument on a `sparse` or `clamp` segment without naming
  its status in the same breath.
- **The commodity arm's width is not commensurable** with the other limbs' widths (7.2). Compare
  its *taper* freely; never compare its width to the equity arm's.
- **Do not over-read a narrow segment.** A violent taper on a structurally trivial finger is a
  small event rendered loudly. Say so.
- **Absence is information.** A missing segment before its birth year is a finding, not a gap.
- **No window, no taper.** Given a render without window metadata, interpret **levels only**.
  Reading a taper without knowing the window is invention, not cautious inference.
- **Do not compare widths across parts without the render scales.**
- **Never let one new parameter trigger wholesale revision.** If a single correction moves a
  reading by more than about a quarter of a domain, the original reading rested on the wrong
  thing.
- **The body cannot distinguish administered prices from genuine disinflation.** It can only show
  the contradiction. Say so rather than narrating a disinflation that did not happen.

### Worked example — the dot-com burst (1999–2002)

*Shape narrative, not data; fill every figure from the snapshot.*

**Setup.** Equity arm *width* near its historical maximum, growth/tech segment swollen far
beyond its own history — bubble inflation, one segment engorged while the rest is unremarkable.
Head tightening. Labour near full utilisation.

**Break.** Equity width collapses; tech shrinks fastest and tapers hardest negative. Bond leg
taper positive as rates are cut and capital rotates to Treasuries. Labour narrows with a lag —
the limb moved first, the chest followed.

**The diagnostic divergence.** Equity down *with* bonds up is a **rotation**, not a systemic
break. Compare 2008, where the *legs also broke*: real estate collapsed and the HY toe went with
it. In 2000 the legs held. That single structural difference — did the legs break, or only the
arm? — separates an asset-price correction from a credit crisis, and it is invisible on any
single index chart. **This is the model's core claim to usefulness.**
