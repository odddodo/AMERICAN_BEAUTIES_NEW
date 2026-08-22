# MARKET BODY — Method Spec

Compressed principles for the whole project. This supersedes `CLAUDE.md` as the
*carried* document; `CLAUDE.md` is now the chest's archival build log. Anything not in
here is a detail we agreed we don't need to remember.

Scope: **US, 1900–present.** One body. Chest = built. Limbs = to build, one at a time.

---

## 0. The model in one paragraph

The economy is drawn as a body. The **chest** is the macro reference frame (not tradeable
— it's what everything else is normalised *against*). The **four limbs** are the tradeable
asset classes. **Fingers/toes** are emergent sub-assets growing at each limb's extremity.
The **head** (rates, policy, sentiment) is reserved, not yet built. Any date renders one
body; scrubbing a date slider animates a century.

| Part | Content | Status |
|---|---|---|
| Chest | labor · M2/GDP · M2 growth · inflation · debt/GDP | **built** |
| Right arm | Equities | to build |
| Left arm | Commodities | to build |
| Right leg | Bonds | to build |
| Left leg | Real estate | to build |
| Fingers | crypto, HY, EM, MBS… | emerge inside their limb |
| Head | rates, curve, VIX | reserved |

**Arms vs legs is behavioural, not alphabetical.** Arms = dynamic/risk-on (equities,
commodities). Legs = grounded/income-bearing, load-bearing (bonds, real estate).

---

## 1. Invariants (never change these, in any limb)

**I1 — Ratios, never nominal.** $97B (1928) vs $14.7T (2008) is meaningless. Everything
drawn is a ratio or a rate. The universal denominator is **nominal GDP**; secondary frames
are per-capita and real (deflated).

**I2 — Three moments, one grammar.** Every segment of every body part encodes:
- **WIDTH = level** (the value at that date)
- **TAPER = tendency** (least-squares slope over the window; wider toward the *distal* end
  = rising)
- **THICKNESS/LENGTH = volatility** (std-dev over the window), apportioned inside a
  **fixed total extent** so bodies stay comparable across eras.

**I3 — Fixed frame.** Total chest height and total limb length are constant. Only
proportions move. The moment you size the body by nominal GDP, 1928 vanishes and the
comparison dies.

**I4 — Provenance over completeness.** Never fabricate. A blank cell + a flag beats a
plausible guess. Every value traces to a named source and vintage.

**I5 — Flags are data.** Blank = "not measured." The component resolves any query to one
of: `data` (exact) · `interp` (gap ≤ 2 yr) · `sparse` (gap > 2 yr) · `clamp` (outside the
series). Flags are a component output so geometry can be dimmed/dashed by reliability.

**I6 — No reciprocals as siblings.** Before giving two segments their own encoding, check
they aren't algebraic transforms of each other. Velocity = GDP/M2 = 1/(M2/GDP) — reference
only, never its own segment. Same test applies to every limb (e.g. price × quantity vs
market cap; yield vs price).

**I7 — No double-counting across parts.** A quantity belongs to exactly one body part.
Gross federal debt = chest (fiscal leverage). Publicly-held Treasuries = bond limb (an
asset someone owns). Credit spreads mirror the bond limb — if used elsewhere, flag as a
mirror, never add to a total.

**I8 — Adaptive window.** Tendency and volatility are computed over
`w = clamp(W_MIN + W_K·d, W_MIN, W_MAX)`, `d` = distance to the nearest event. Narrow at
events, wide in calm. One **shared** `events.csv` drives every body part — the body must
pinch at the same moments everywhere.

**I9 — Emergence is legible.** A segment that is null-then-present *is* an asset being
born. Never backfill a segment with zeros before its birth year — blank means "did not
exist," and the limb should visibly grow the new part.

**I10 — Annual is a rollup, monthly is the record.** For crisis dates the annual average
is actively misleading (2008: annual +3.8% inflation vs Dec +0.1%). Event windows carry
monthly rows; the component overrides annual data inside them.

---

## 2. The universal dataset schema

Every body part — chest and each limb — produces the same shape. Learn it once.

**Shared files (one copy, used by all limbs):**
- `denominator.csv` — `year, nominal_gdp, cpi, population`. **Every limb divides by these
  same numbers.** Never re-source GDP per limb.
- `events.csv` — `event, type, start, end, key_date, source, window_mo`. Drives I8.

**Per-limb files (identical naming, swap the limb name):**
- `limb_<name>_dataset.xlsx` — source of truth. Sheets: `README`, `Annual`,
  `Event_Monthly`, `Sources`, `Formulas`. Raw inputs in yellow, guarded ratio formulas in
  blue. (`Events` lives in the shared file, not per limb.)
- `limb_<name>.csv` + `limb_<name>_monthly.csv` — flat interface the component reads.
- `limb_<name>_gh.py` — the Grasshopper component (thin; see §4).

**CSV columns, every limb:**
```
year, limb_gdp, seg_<a>_gdp, seg_<b>_gdp, …, seg_<a>_share, …, confidence
```
- `limb_gdp` = total limb volume ÷ nominal GDP × 100 → the limb's overall scale.
- `seg_*_gdp` = each segment's volume ÷ GDP → segment **widths**. These should sum to
  ≈ `limb_gdp`; a reconciliation check belongs in the workbook.
- `seg_*_share` = % of the limb → **composition**, the series that shows emergence.
- Blank = not measured. Never 0.

**Four-way storage rule (workbook):** keep each level as nominal · real · ÷GDP ·
per-capita. Four columns, one underlying number. Different studies pull different columns;
you never have to re-decide.

---

## 3. Limb geometry (extends the chest grammar)

A limb is a **chain of trapezoids from proximal to distal**, same three moments as the
chest.

- **Position along the limb = establishment order.** Oldest/most established segment sits
  proximal (at the shoulder/hip); newest/most speculative sits distal. Fingers are the
  emergent tip. This makes "new assets are born at the fingertips" structural, not
  decorative.
- **Width** = segment ÷ GDP. **Taper** = its tendency. **Segment length** = its volatility.
  Total limb length fixed (I3).
- **Colour: hue = limb, value = age.** Arms warm (equities/commodities coral family), legs
  cool-green (bonds/real estate). Within a limb, established segments darker → emergent
  segments lighter. So a new finger reads as new *before* you read the label.
- **Emergent segments are null before their birth year** (I9) — the limb literally grows a
  finger at 1977 (MBS), 1980s (HY), 2009 (crypto).

---

## 4. Component architecture — factor the core out

The chest component already contains the whole engine: CSV load, `_interp` with flags,
least-squares slope, std-dev, adaptive window, monthly override, trapezoid build.

**Do not copy it four more times.** Extract into a shared `bodylib.py`:
```
load_series(csv)          resolve(series, t) -> (value, flag)
slope_std(series, t, w)   window(t, events)
trapezoid(plane, w_top, w_bot, length, scale) -> (curve, brep)
```
Then each limb component is a **config block + a call**: segment names, colours, width
functions, taper sensitivities, order. Target ~40 lines per limb, not 250. A fix to the
engine then fixes all five body parts at once.

Component I/O stays identical across limbs: inputs `date` (float), `csv`, `csv_monthly`,
`scale`, `plane`; outputs `srf`, `crv`, `col`, `info`, `flags`.

---

## 5. The four limbs — what each one needs

Per limb, three questions decide everything: **what is its volume series, where is its
data wall, what are its segments (and when were they born)?**

**Equities (right arm).** Volume = total US market capitalisation ÷ GDP. Data wall ~1926
(CRSP) for real cap; modern from Fed Financial Accounts / SIFMA. Segments by
establishment: large-cap core → small-cap → foreign/EM listings → venture-adjacent.
Fingers: crypto's equity-like leg (platform tokens). *Note the whole-limb ratio is the
"Buffett indicator" — a well-trodden series, good for validation.*

**Bonds (right leg).** Volume = debt securities outstanding ÷ GDP. Cleanest limb: Fed
Financial Accounts from 1945, SIFMA modern. Segments: Treasuries (public-held only — I7) →
municipals → corporate IG → agency/MBS (born ~1970s) → corporate HY (born 1980s) → ABS.
Toes: HY, MBS. *MBS is a graft between the bond and real-estate limbs — that connective
tissue is exactly what tore in 2008; model it as belonging to bonds with a flagged link.*

**Real estate (left leg).** Volume = household + commercial real-estate value ÷ GDP; Fed
Financial Accounts B.101 from 1945. Segments: owner-occupied residential → commercial →
REITs (born 1960). **Known weakness:** no true daily/monthly print — REITs are the only
high-frequency proxy and they behave partly like equities. Flag every sub-annual value.

**Commodities (left arm).** The hard one — **flag this before starting**: commodities have
no outstanding *stock* comparable to the other limbs (a barrel is consumed, not held). Pick
the definition deliberately: annual production value ÷ GDP, or futures open interest, or
above-ground stock (works for gold only). Whatever is chosen, it is **not** the same
quantity as the other three limbs — record that in the workbook README, don't silently
compare. Segments: energy → industrial metals → agriculture → precious. *Gold is misfiled
as a commodity; it behaves monetarily. Decide whether it routes to the chest/head — and
document the decision either way.*

**Emergence law (applies to all).** New assets appear at the speculative fingertip attached
to the nearest familiar limb, then either differentiate into their own structure or stay a
permanent toe. HY stayed a toe. Crypto currently fails the independence test (trades as
high-beta risk-on) so it stays a long finger on the equities arm — until the data shows it
decoupling, which the dataset should be able to *test*, not assume.

---

## 6. Environment facts (carry these; they cost a session to rediscover)

- **`recalc.py` / LibreOffice is unusable on the target machine** (LibreOffice absent;
  default Python 3.7 vs the skill's 3.9+ type hints). Never depend on Excel formula
  evaluation. Read raw literal cells with `openpyxl` and compute ratios **in Python** —
  the workbook's blue formulas are for humans opening the file, not for scripts.
- **`openpyxl.save()` can corrupt `xl/styles.xml`** on these workbooks (`cellStyles`
  `xfId`s pointing past a compacted `cellStyleXfs`), which makes *every* later
  `load_workbook()` throw `IndexError`. Fix = zip-level remap of those `xfId`s down to the
  real entries. Don't rebuild the file, and don't go down the "the data is corrupted"
  path — it's cosmetic.
- **Grasshopper wiring:** `csv`/`csv_monthly` must be literal paths *including the
  filename*, set to **Item** access. A Panel holding CSV *text* fails by trying to open the
  header row as a filename; a folder path fails with an access-denied IOException.
  Confirmed working in Rhino 7.
- **FRED is the workhorse fetch:** `https://fred.stlouisfed.org/graph/fredgraph.csv?id=<SERIES>`
  returns clean CSV. Known IDs used: `M2SL`, `GFDEBTN`, `GDP`, `CPIAUCSL`, `POPTHM`.

---

## 7. Working rhythm (the token discipline)

**One limb per session.** Never two.

- **In chat:** design decisions, defining the segments and their birth years, judgment
  calls (what counts as this limb's "volume"), source hunting, reviewing shapes. This is
  where the thinking that can't be scripted happens.
- **In Claude Code:** building the workbook, parsing/fetching, computing, writing the CSV,
  the component, testing in Rhino. Iteration there edits in place instead of re-emitting
  files.
- **Handoff artefact:** each limb gets a short `LIMB_<name>.md` — the §2 schema, its
  segments + birth years, its sources, its data wall, and its open questions. It should
  point *here* for the invariants rather than restating them.
- **Carry into a new chat:** this file + the limb's own MD + the shared CSVs. Not the
  history.

**Definition of done, per limb:** volume series ÷ GDP populated back to its data wall ·
segments summing to the limb total (reconciled) · birth years recorded as blanks not zeros
· CSV exported · component rendering with flags · one crisis date visually checked against
a known-good reference (e.g. bonds at 2008 should show the HY toe collapsing).

---

## 8. Open questions (decide when the relevant limb comes up)

1. Commodities: which quantity is "volume"? (§5) — blocks that limb.
2. Gold: commodity arm, or route to the monetary chest/head?
3. Crypto: finger on the equities arm (current call) — what decoupling test promotes it?
4. Head: build it after the limbs, or before, since rates price every limb?
5. Cross-limb total: do the four limbs sum to a meaningful "total marketable assets ÷ GDP",
   and if so, what's deliberately excluded (private equity, collectibles, FX)?
