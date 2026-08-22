# MARKET BODY — Master Project Specification (v2)

Self-contained. Supersedes `METHOD.md` and v1. `CLAUDE.md` is now the chest's archival build log.
This file plus a data snapshot should be enough for any reader — human or AI — to build a
body part, or to read one and tell an accurate story about it.

**Scope:** United States, 1900–present.

**v2 change:** components emit **normalised numbers under named keys**, not geometry. See
Part 2.

---

## PART 0 — What this is for

The body is a **relational instrument**, not an accounting one. Its purpose is to make
cross-asset dynamics legible at a glance within a chosen time window: which parts moved,
in which direction, how unusually, and — the real payload — **which parts moved *against*
each other**.

A worked example of the intended reading: equities surging while gold also surges while
crypto falls and oil spikes on a supply event, all read against money growth and rates. Six
separate line charts can show those facts. Only a single body shows the *posture* — and
posture is what distinguishes a liquidity-driven rally from a supply shock from a
deleveraging, even when the headline index move looks identical.

### The reading contract (three questions the body must answer)
1. **What matters here?** — segment *width* = structural weight (size ÷ GDP).
2. **What changed?** — segment *taper* = standardised change over the window.
3. **What disagrees?** — segments whose taper diverges from their historical companions.

### CRITICAL: nothing animates
"Movement," "dynamics," and "change" throughout this document are **encoded in static
geometry** — a taper is a shape, not a motion. The only thing that changes between renders is
the user's window selection. Any implementation that
animates a limb has misread this spec.

---

## PART 1 — Datasets and ratios

### 1.1 Invariants (never reverse these)

| # | Invariant |
|---|---|
| I1 | **Ratios, never nominal.** $97B (1928) vs $14.7T (2008) is meaningless; their ÷GDP ratios are not. Universal denominator = nominal GDP. Secondary frames: real (deflated), per-capita. *Exception: the head is measured in percentage points — rates are already unit-free and era-comparable.* |
| I2 | **Three moments, one grammar.** width = level · taper = standardised change · thickness/length = volatility. Applies to every segment of every body part. |
| I3 | **Fixed frame.** Total chest height and total limb length are constant. Only proportions move. Sizing the body by nominal GDP destroys cross-era comparability. |
| I4 | **Provenance over completeness.** Never fabricate. A blank cell plus a flag beats a plausible guess. Every value traces to a named source and vintage. |
| I5 | **Flags are data.** Blank = "not measured." Resolution returns one of `data` · `fresh` (sourced but within `FRESH_WINDOW` years of the series' own edge, still unsettled) · `interp` (gap ≤ 2 units) · `sparse` (gap > 2 units) · `reconstructed` (a distant/weak deep-history proxy) · `clamp` (outside series). A part-level `birth` gate adds two more, both rendering zero geometry but meaning different things: `absent` (no data source at all, at or before this point) and `immaterial` (real data exists, but the segment hasn't crossed its materiality threshold yet — TASKS_BONDS_STRUCTURAL.md Sec 5/Task 3; the storytelling protocol, I17, must not report an immaterial segment as nonexistent). Flags are a component output. |
| I6 | **No reciprocals or derived siblings.** No segment may be an algebraic transform of others already encoded. Velocity = 1/(M2/GDP) — excluded. Real rate = crown − chest waist — excluded. Long yield = crown + neck — excluded. These remain *readings*, not segments. |
| I7 | **No double-counting across parts.** Each quantity belongs to exactly one body part. Gross federal debt = chest (fiscal leverage). Publicly-held Treasuries = bond limb (an owned asset). Credit spread sits in the head but **mirrors** the bond limb — flag as mirror, never add to a total. |
| I8 | **Shared adaptive window.** One `events.csv` drives every body part. The body must pinch at the same moments everywhere. |
| I9 | **Emergence is legible.** Null-then-present *is* an asset being born. Never backfill zeros before a birth year. |
| I10 | **Annual is a rollup; finer is the record.** For crisis windows the annual average is actively misleading (2008: annual +3.8% inflation vs December +0.1%). |
| I11 | **Standardise against a window-matched history.** Taper encodes change z-scored against the distribution of that series' *own historical changes of the same window length*. Raw % would make crypto thrash and Treasuries look asleep; a fixed-length σ would make every long window saturate at maximum taper. This is what makes bodies of different window lengths comparable to each other. |
| I13 | **One channel, one question.** `width` = level at `end` (a point — no averaging). `taper` = standardised change across `start`→`end`. `thickness` = volatility over a **fixed trailing period**, independent of the display window. The window then means exactly one thing: over what span do I want to see change. |
| I16 | **Domains must resolve ordinary variation.** A domain set by min/max over the century is dominated by its outlier and goes blind in the normal range — a full recession moved `chest.labor` by a tenth of its visible width under a 74–100 domain. Use percentile cores with soft-compressed tails, and enforce at build time that each series' interquartile range occupies ≥ 0.30 of the normalised band. See `AMENDMENT_03_RESOLUTION_AND_DATING.md`. |
| I17 | **Structure dates, dynamics do not.** When identifying *when* a body is from, read absence, pinning and slow structural ratios first; use tapers only to pick a year inside the bracket those establish. A sharp easing year looks alike in 1970, 1998 and 2019. |
| I15 | **Every segment renders inside absolute bounds, by remap not truncation.** No segment may be too thin to see or wide enough to swamp its neighbours, in either channel. Bounds are applied as a linear remap into the visible band — `x' = MIN + x·(MAX − MIN)` — never as `clamp(x, MIN, MAX)`. Truncation would flatten every value below the floor into one indistinguishable stub and destroy real distinctions at both ends; remapping compresses uniformly and preserves ordering. |
| I14 | **Beyond ~3 years, use a strip, not a body.** Net change stops standing in for the path. A decade renders as a sequence of bodies (small multiples), never one averaged body. Static — this does not reintroduce animation. |
| I12 | **Normalisation domains are frozen, never per-frame.** Widths normalise against fixed historical domains in `domains.csv`. Normalising to the current window's max would destroy the comparability I1 and I3 exist to protect. |
| I18 | **Angular slots are frozen at birth.** In a branching limb each child holds a fixed slot on a ring of `SLOT_COUNT` (a constant, never a count of current children) and never gives it up. Were slot angles `index × 360/n_children`, every birth would rotate all existing branches on that frame and adjacent years would be visually incomparable — the 3D analogue of the failure I12 prevents. Empty slots are correct. See `AMENDMENT_04_BRANCHING.md`. |
| I19 | **Limbs branch freely; anatomy is not a constraint.** Any number of axes may leave one joint. The taxonomy is the topology — forcing market structure into human limb form would discard segments. A dash keeps the same axis (subdivision); a circle starts a new one (branch); which applies is derived from the volume reconciliation, never asserted. |
| I20 | **Colour = economic family, at fixed value; plus a two-ended discrete confidence tier.** Seven roles mark what a segment *does*, in families (heat=red/pink, leverage=purple, claims=blue, policy/activity=yellow) rather than exact identity — three anchored exceptions (heart red, labor blue, crown yellow) and a no-adjacent-repeat rule. Orthogonally, fill encodes data confidence in five discrete tiers, TWO-ENDED: function colour (sourced) → light grey (fresh — real but unsettled, e.g. this year) → mid grey (estimated) → dark grey (reconstructed) → black (absent — never measured). `fresh` and `absent` are different darknesses on purpose; an all-`absent` limb still renders, as a black scaffold, never disappears. No smooth fades. Exact RGBs and mapping in `AMENDMENT_06_PALETTE_CONFIDENCE.md` (supersedes the Amendment 05 colour table; its junction geometry stands). |

### 1.2 Two layers, deliberately different speeds

| Layer | Encodes | Channel | Tempo | Data availability |
|---|---|---|---|---|
| Structural | size ÷ GDP — *how much this matters* | width | decades | scarce; walls at 1926 / 1945 |
| Dynamic | standardised change — *what changed* | taper | days–months | abundant; back to ~1871 |

Read together: a **finger tapering violently** is a small, loud asset (crypto having a bad
week — structurally trivial). A **leg tapering slightly** is the bond market moving 80bp —
visually quiet, systemically large. Neither layer says this alone.

### 1.3 Shared files (one copy, used by every body part)
- `denominator.csv` — `year, nominal_gdp, cpi, population`. **Every part divides by these
  same numbers.** Never re-source GDP per limb.
- `events.csv` — `event, type, start, end, key_date, source, window`. Consensus chronology
  (NBER cycle dates, Reinhart–Rogoff crises, policy breaks). Retrospective, final vintages —
  this project analyses history, it does not forecast.
- `domains.csv` — `key, lo, hi`. Frozen normalisation domain per segment (I12). Derived once
  from each series' full history plus ~5% headroom, then **never recomputed**.
- `colors.csv` — `key, r, g, b`. Reference palette; not a component output.

### 1.3b Folder structure and build order
Repository layout, the migration map from the original chest filenames, shared-file contents,
and the ordered task list live in **`BUILD.md`**. That file is operational; this one is
normative. If they disagree, this file wins and `BUILD.md` is wrong.

### 1.4 Per-part files (identical naming; swap the part name)
```
part_<name>_dataset.xlsx     source of truth: README · Annual · Event_Monthly · Sources · Formulas
part_<name>.csv              flat annual interface
part_<name>_monthly.csv      fine resolution inside event windows, keyed by fractional year
part_<name>_gh.py            Grasshopper resolver component (thin — see Part 2)
```

### 1.5 CSV schema (every part)
```
period, part_total, seg_<a>, seg_<b>, …, seg_<a>_share, …, confidence
```
- `period` — integer year, or fractional year for sub-annual rows (`2008.6667` ≈ Sep 2008).
- `part_total` — total part volume ÷ nominal GDP × 100 → the part's overall scale.
- `seg_*` — each segment's value: ÷GDP ×100 for limbs, percentage points for the head.
- `seg_*_share` — % of the part → composition; the series in which emergence shows.
- Blank = not measured. **Never 0.**

**`part_total` and `seg_*_share` are meaningful only for limbs**, whose segments are
components of one quantity and reconcile to the total. The chest and head measure a different
*kind* of thing per segment — labour utilisation plus money-to-GDP plus inflation sums to
nothing — so both leave `part_total` blank and carry no share columns. Reconciliation checks
skip parts with a blank `part_total`.

Workbook keeps each level four ways — nominal · real · ÷GDP · per-capita — so different
studies pull different columns without re-deciding.

### 1.6 Ratio and statistic definitions
```
ratio            = series ÷ nominal GDP × 100
share            = segment ÷ part total × 100
width input      = level at `end`                              a point, never a window mean (I13)
change           = (v_end / v_start − 1) × 100                across start→end
sigma            = (change − μ_w) / σ_w                       μ_w, σ_w from ALL historical changes
                                                              of the SAME window length w (I11)
volatility       = stdev over a FIXED trailing period          default 10 y, NOT the display window
                                                              (I13); < MIN_OBS points → flag `thin`
adaptive window  = clamp(W_MIN + W_K·d, W_MIN, W_MAX),  d = distance to nearest event
labor util       = 100 − unemployment rate
inflation        = December year-over-year (chosen so intra-year collapses are not masked)
```

### 1.7 Resolution tiers (degrade gracefully)
| Tier | Span | Frequency | Notes |
|---|---|---|---|
| Modern | ~1990→ | daily/weekly possible | full body, all segments |
| Mid | 1945–1990 | monthly | full body, coarser segments |
| Long | 1926–1945 | annual + event months | equities from CRSP; limited segments |
| Deep | 1900–1926 | annual, ratios only | prices/returns yes, volumes mostly no |

### 1.8 Body map and status

| Part | Content | Status |
|---|---|---|
| Chest | labor · M2/GDP · M2 growth · inflation · gross debt/GDP | **built — frozen, do not rebuild** |
| Head | crown · eyes · jaw · neck | **built — frozen, do not rebuild** |
| Right arm | Equities | to build — step 3 (`BUILD.md` §5c) |
| Left arm | Commodities | to build — step 4, most bespoke |
| Right leg | Bonds | **built** — see `PART_BONDS.md` |
| Left leg | Real estate | to build — step 2, next after bonds |
| Fingers/toes | crypto, HY, MBS, EM, REITs… | emerge inside their limb |

Arms vs legs is **behavioural**: arms = dynamic/risk-on (equities, commodities); legs =
grounded/income-bearing/load-bearing (bonds, real estate).

### 1.9 Per-part source notes

**Chest (built).** Continuous 1929–2021 from BEA / U.S. Treasury / BLS: nominal & real GDP,
gross federal debt, December unemployment, December YoY inflation. M2 from FRED `M2SL`
(1959+) and Friedman–Schwartz pre-1959 (low confidence). Real GDP base = chained 2012$.

**Head (building).** Four segments: crown · eyes · jaw · neck. Full spec, sources, verified
data walls and build tasks in `PART_HEAD.md`.

**Bonds (right leg).** Volume = debt securities outstanding ÷ GDP. Cleanest limb: Fed
Financial Accounts from 1945, SIFMA modern. Segments by establishment order: Treasuries
(public-held only, per I7) → municipals → corporate IG → agency/MBS (born ~1970s) →
corporate HY (born 1980s) → ABS. MBS is a graft between the bond and real-estate limbs —
model it as bonds with a flagged link; that connective tissue is what tore in 2008.

**Equities (right arm).** Volume = total US market capitalisation ÷ GDP (the "Buffett
indicator" — well-trodden, good for validation). Wall ~1926 (CRSP); modern from Fed
Financial Accounts / SIFMA. Segments: large-cap core → small-cap → foreign/EM listings →
growth/tech → venture-adjacent. Crypto's equity-like leg (platform tokens) attaches here.

**Real estate (left leg).** Volume = household + commercial real-estate value ÷ GDP; Fed
Financial Accounts B.101 from 1945. Segments: owner-occupied residential → commercial →
REITs (born 1960). **Known weakness:** no true high-frequency print; REITs are the only
sub-annual proxy and they behave partly like equities. Flag every sub-annual value.

**Commodities (left arm).** *Special case — read before building.* Commodities have no
outstanding stock comparable to the other limbs (a barrel is consumed, not held). Stock ÷
flow yields **years**; flow ÷ flow yields a **dimensionless share** — the two cannot share
an axis. Resolution: the commodity arm's **width** encodes a real (inflation-adjusted)
price level — deep history, and honest to commodities' actual role as an *input cost
flowing through the body* rather than a store of wealth — with **investable commodity AUM
as an emergent finger** (index funds ~1991, physical ETFs ~2004) measured in the same
stock÷GDP units as the other limbs. **The commodity arm's width is therefore not
commensurable with the other three limbs' widths; this must be stated wherever the body is
read.** Its *taper* is fully comparable. Segments: energy → industrial metals →
agriculture → precious. Gold behaves monetarily rather than industrially — decide
explicitly whether it routes to the head/chest, and record the decision either way.

**Emergence law.** New assets appear at the speculative fingertip attached to the nearest
familiar limb, then either differentiate into their own structure or remain a permanent
toe. High-yield stayed a toe. Crypto currently fails the independence test (trades as
high-beta risk-on), so it stays a long finger on the equities arm — until the data shows
decoupling, which this dataset should be able to **test**, not assume.

---

## PART 2 — Components: numeric resolvers

### 2.1 What the component does — and does not

The Grasshopper component is a **resolver**: given a window, it emits **normalised numbers
under stable named keys**. It builds no geometry. Downstream use — trapezoids, meshes, plots,
exports, anything — is the user's, and the same numbers serve all of them.

Everything geometric in this spec (width, taper, thickness) is therefore a **meaning assigned
to a number**, not a shape the component produces.

### 2.2 Key naming

```
<part>.<segment>.<field>
```
`part` ∈ `head` `chest` `bonds` `equities` `commodities` `realestate`
`segment` — the part's own segment name, ordered **proximal → distal**
`field` ∈ `level` `sigma` `top` `bottom` `thickness`

| Field | Meaning | Range |
|---|---|---|
| `level` | raw value, **not** normalised — for labels and readouts | native units |
| `sigma` | standardised change across the window, z-scored vs window-matched history (I11) | ≈ −3 … +3 |
| `top` | normalised width at the **proximal/superior** end | 0 … 1 |
| `bottom` | normalised width at the **distal/inferior** end | 0 … 1 |
| `thickness` | share of the part's total extent | 0 … 1, sums to 1 per part |

**Orientation convention.** For head and chest, `top` = superior (toward the crown), `bottom`
= inferior. For limbs, `top` = proximal (at the torso), `bottom` = distal (toward the
fingertip). Positive `sigma` always means **`bottom` wider than `top`** — rising, growing
toward the extremity.

Examples: `chest.shoulders.top` · `chest.shoulders.bottom` · `chest.heart.top` ·
`head.neck.sigma` · `bonds.hy.thickness`

### 2.3 Normalisation math

```
domain          lo, hi from domains.csv        FROZEN, never per-frame (I12)
level           value at `end` — a point, not a window mean (I13)
width           w = clamp((level − lo) / (hi − lo), 0, 1)
half_taper      h = TAPER_GAIN × clamp(sigma, −SIGMA_CLAMP, +SIGMA_CLAMP)
top             clamp(w − h, 0, 1)
bottom          clamp(w + h, 0, 1)
thickness       vol_i over the FIXED trailing period (I13), NOT the display window
                max(MIN_T, vol_i) / Σ over the part, renormalised to sum 1
                Σvol = 0 or n < MIN_OBS → equal thickness, segments flagged `thin`
render limits   AFTER the above, remap into the visible band (I15):
                x_out = W_MIN + x·(W_MAX − W_MIN)     applied to top and bottom
                thickness uses constrained allocation, not a plain remap — see
                `AMENDMENT_02_RENDER_LIMITS.md`
constants       TAPER_GAIN 0.06 · SIGMA_CLAMP 3.0 · MIN_T 0.05
                TRAIL_YEARS 10 · MIN_OBS 24
                W_MIN 0.12 · W_MAX 1.00 · T_MIN 0.08 · T_MAX 0.45   (fractions, per part)
```
At the clamp, ±3σ produces ±0.18 of normalised width — visible, never inverting the shape.
All constants live in one config block.

**Note on the chest's legacy constants.** The built chest uses five hand-tuned `taper_sens`
values (`[3.0, 6.0, 2.0, 2.0, 2.0]`) and per-series linear width functions. These are a crude
proxy for exactly what §2.3 does principledly. Migrating the chest to frozen domains plus
z-scored sigma removes five magic numbers and puts it on the same footing as every other
part. **Do this deliberately and verify against the reference years (1928, 1934, 1980, 2008
and the 2008 pre/post split); do not slip it in silently.**

### 2.3b Window guidance

| Window | Use | Notes |
|---|---|---|
| < 1 month | **avoid** | Only market-priced series update daily. CPI, unemployment, M2 and spreads are monthly; GDP quarterly. A daily window renders a body frozen by construction — a partial body, not a fast one. |
| 1–6 months | event windows | The resolution at which a crisis is legible. Requires `csv_monthly`. |
| **1 year** | **default** | Enough observations for a real taper; short enough that regime is usually stable. |
| 2–3 years | regime characterisation | Upper bound for a single body. |
| > 3 years | **strip** (I14) | A single 1970–79 body shows the stagflation archetype truthfully but describes no actual moment in a decade holding four regimes. Render four bodies, not one. |

### 2.4 Component I/O

**Inputs:** `start` (float) · `end` (float) — the window is a **range**, not a point; the
adaptive-event window is a default suggestion, not the mechanism · `csv` · `csv_monthly` ·
`domains` (path to `domains.csv`) · `events` (path to `events.csv`).

**Outputs:**

| Output | Type | Contents |
|---|---|---|
| `keys` | list of str | `<part>.<segment>.<field>`, stable canonical order |
| `values` | list of float | parallel to `keys` |
| `flags` | list of str | one per **segment** (`data`\|`interp`\|`sparse`\|`clamp`\|`absent`\|`immaterial`, comma-joined with modifiers like `approx`/`thin`) |
| `segments` | list of str | segment names, proximal → distal |
| `json` | str | the whole resolution as one object, for export |

Order is canonical and stable: parts in body order, segments proximal → distal, fields in the
§2.2 table order. A consumer can index positionally *or* by key.

GHPython-compatible: no f-strings. Confirmed working in Rhino 7.

### 2.5 Architecture

Extract the engine into a shared `bodylib.py` — do not copy it per part:
```
load_series(csv)                     resolve(series, t)       -> (value, flag)
window(t, events)                    slope_std(series, t, w)
standardise(change, history)         -> sigma
normalise(level, lo, hi)             -> 0..1
emit(part, segments, fields)         -> (keys, values, flags)
```
Each part becomes a **config block plus a call** — segment names, order, domain keys —
targeting ~40 lines. One engine fix repairs every part at once.

### 2.6 Colour (reference metadata, not an output)

Rule: **one hue family per part; within a part, value distinguishes segments** — established/
fundamental darker, emergent/derived lighter. Arms warm (coral), legs cool-green, head red
family. *The chest is grandfathered as an exception:* built with five distinct hues (labor
teal 87,196,163 · shoulders blue 107,163,224 · heart pink 232,119,162 · waist amber
239,159,39 · hips purple 140,132,224). Lookups live in `colors.csv`.

### 2.7 Environment facts (each cost a session to rediscover)
- **`recalc.py` / LibreOffice is unusable on the target machine** (LibreOffice absent;
  default Python 3.7 vs the skill's 3.9+ type hints). Never depend on Excel formula
  evaluation — read raw literal cells with `openpyxl`, compute in Python.
- **`openpyxl.save()` can corrupt `xl/styles.xml`** (`cellStyles` `xfId`s pointing past a
  compacted `cellStyleXfs`), making every later `load_workbook()` throw `IndexError`. Fix =
  zip-level remap of those `xfId`s. Cosmetic — do not conclude the data is corrupt.
- **Grasshopper wiring:** path inputs must be literal paths *including the filename*, set to
  **Item** access. A Panel holding CSV *text* fails by opening the header row as a filename;
  a folder path fails with an access-denied IOException.
- **FRED fetch:** `https://fred.stlouisfed.org/graph/fredgraph.csv?id=<SERIES>` returns clean
  CSV. Used: `M2SL`, `GFDEBTN`, `GDP`, `CPIAUCSL`, `POPTHM`, plus head series in
  `PART_HEAD.md`.

---

## PART 3 — Storytelling protocol (for an AI reading a body)

**You have been handed:** this file, plus a *snapshot* — one window of the dataset. Your job
is to describe what the body shows and what it most plausibly means, at the confidence the
data supports. You are reading a **description**, not an explanation; the body shows
co-movement, never causation.

### 3.1 Snapshot format
```
window      start, end, resolution          REQUIRED — never omit
render      per-part scale and height        REQUIRED whenever an image accompanies this
camera      canonical view direction         REQUIRED for 3D branching limbs
segments    key · level · sigma · top · bottom · thickness · flag
data_frac   share of extent that is data     joints and spacers occupy the rest
events      any entries from events.csv overlapping the window
```
If a field is blank, it is **not measured**. Say so rather than inferring it.

`window` and `render` are mandatory because neither is recoverable from the geometry. A taper
means something entirely different over one month than over one decade; and parts are drawn at
different scale and height (head s:150/h:50 vs chest s:200/h:150 in the reference renders), so
widths are not comparable across parts without them.

### 3.2 Reading order
1. **Frame it.** State the window, resolution, and the weakest flag present. If key
   segments are `sparse` or `clamp`, say so before interpreting anything.
2. **Head first.** Rates, curve slope, real rate, stress, sentiment. The head is the
   discount rate that prices every limb — it usually sets up whatever the limbs did.
3. **Chest second.** Liquidity (shoulders), money creation (heart), inflation (waist),
   leverage (hips), labour (top). This is the medium the limbs move through.
4. **Limbs by width, then by taper.** Width tells you what carries systemic weight; taper
   tells you what actually changed. Report both — a huge taper on a narrow finger is a
   different sentence from a small taper on a wide leg.
5. **Find the divergence.** The single most informative feature is the segment whose taper
   disagrees with the segments it normally accompanies. Name it explicitly.
6. **Match an archetype** (§3.3), or state that it matches none cleanly.
7. **Say what you cannot say** (§3.5).

### 3.2b Dating protocol (new — AMENDMENT_03_RESOLUTION_AND_DATING.md, I17)

Distinct from §3.2, which assumes the window is already known. Use this when asked *when*
a body is from.

**Rule: structure bounds the era, dynamics pick the year within it. Never propose an era
from dynamics alone.** Dynamics repeat every cycle and can date nothing on their own — a
sharp easing year looks alike in 1970, 1998 and 2019.

1. **Absence.** Which segments are missing? A null segment is a hard upper bound on the
   date — the asset did not exist yet. This is the strongest single signal in the model.
2. **Pinning.** Which segments show near-zero variance while their neighbours move? That
   is administrative control, not calm (§3.3's administered-prices archetype), and it
   brackets a specific policy regime.
3. **Structural ratios.** Read the slow monotone channels — debt/GDP, bond-leg ÷GDP,
   market-cap ÷GDP. Debt/GDP alone runs ≈ 16 → 106 → 32 → 55 → 105 → 128 across the
   century, so narrow hips exclude most of the post-1980 record before any dynamic
   reading begins.
4. **Bracket, then and only then read dynamics** to pick the year inside the bracket.
5. **Cross-check** the candidate against `events.csv` (consensus chronology) and
   `shared/anchors.csv` (timestamp segments — fixed prices, policy pins, birth years).
   The dating protocol reads `anchors.csv` first, before any taper.

Report the bracket *and* the year, so a wrong year inside a right bracket is visible as
such.

### 3.3 Shape archetypes

| Archetype | Signature on the body |
|---|---|
| **Liquidity rally** | Head easing; chest shoulders widening and heart flaring (money growth up); *all* limb tapers positive together, growth/crypto fingers flaring hardest. Everything rising at once implicates liquidity, not fundamentals. |
| **Supply shock** | Commodity arm tapers hard positive **in isolation**; other limbs flat or negative; chest waist widening with a lag. An isolated limb move implicates the real economy. |
| **Deleveraging / credit event** | The bond leg **splits**: Treasury segment taper positive (flight to quality) while the HY toe collapses. Equity arm negative, real-estate leg negative. Head easing hard and late. This is the 2008 signature. |
| **Bubble inflation** | One segment's *width* growing fast against its own history while the rest of the body is unremarkable — a single finger or segment swelling. |
| **Bubble burst** | That same segment's taper collapses while its width shrinks; chest labour narrows with a lag; head eases in response. Note the sequence: the limb moves first, the chest follows. |
| **Stagflation** | Chest waist wide, labour narrowing, commodity arm wide, bond leg taper negative. Fever with weakness. |
| **Debasement** | Gold, crypto and equities all flaring together while the chest shoulders widen — a nominal rise, not a real one. Check whether the real-rate head segment is negative. |
| **Administered prices** | A segment shows near-zero variance while its neighbours are volatile — diagnostically, the chest heart flares wide while the waist stays narrow and flat. Price formation suppressed by policy, not by conditions; the giveaway is that the two segments *contradict* each other (money growth near 13 % with inflation falling is not a real disinflation). Expect violent catch-up when the control ends — 1971–74 controls, then 1973–74. **A quiet segment surrounded by loud ones is suspicious, not reassuring.** |

### 3.4 Worked template — the dot-com burst (1999–2002)

*Fill every figure from the snapshot; the shape narrative below is the template, not data.*

**Setup (1999–early 2000).** The equity arm's *width* near its historical maximum (market
cap ÷ GDP at a record), with the growth/tech segment swollen far beyond its own history —
the bubble-inflation archetype: one segment engorged while the rest of the body is
unremarkable. Head tightening through 1999–2000. Chest labour near full utilisation.

**Break (2000–2002).** Equity arm width collapses; the tech segment shrinks fastest and
tapers hardest negative. Bond leg taper positive as rates are cut aggressively and capital
rotates to Treasuries. Chest labour narrows with a lag — the limb moved first, the chest
followed.

**The diagnostic divergence.** Equity down *with* bonds up is a **rotation**, not a systemic
break. Compare 2008, where the *legs also broke*: the real-estate leg collapsed and the HY
toe went with it. In 2000 the legs held. That single structural difference — did the legs
break, or only the arm? — separates an asset-price correction from a credit crisis, and it
is invisible on any single index chart. **This is the model's core claim to usefulness.**

### 3.5 Guardrails
- **Describe, then interpret, and keep them separable.** "The bond leg tapered positive
  while the equity arm tapered negative" is observation. "Capital rotated to safety" is
  interpretation. Never blend them into one sentence.
- **Co-movement is not causation.** The body cannot establish direction of causation. Where
  a causal claim is well documented historically, attribute it to that record, not to the
  shape.
- **No prediction.** The dataset is retrospective and uses final vintages. It cannot say
  what happens next, and NBER dates are as-revised, not as-known-at-the-time.
- **Respect the flags.** Never build an argument on a `sparse` or `clamp` segment without
  naming its status in the same breath.
- **The commodity arm's width is not commensurable** with the other limbs' widths (§1.9).
  Compare its *taper* freely; never compare its width to the equity arm's.
- **Do not over-read a narrow segment.** A violent taper on a structurally trivial finger is
  a small event rendered loudly. Say so.
- **Absence is information.** A missing segment before its birth year means the asset did
  not exist. Report that as a finding, not a gap.
- **No window, no taper.** Given a render without its window metadata, interpret **levels
  only**. Width is window-independent; taper and thickness are not. Reading a taper without
  knowing the window is invention, not cautious inference: a shape meaning "decelerating for
  years" over a long window means "moved slightly last month" over a short one.
- **Do not compare widths across parts without the render scales.** Parts are drawn at
  different scale and height; a head segment at s:150 and a chest segment at s:200 are not on
  the same ruler.
- **Never let one new parameter trigger wholesale revision.** If a single correction moves a
  reading by more than about a quarter of a domain, the original reading rested on the wrong
  evidence — re-derive from the most legible part rather than inverting the conclusion.
- **The body cannot distinguish administered prices from genuine disinflation.** It can only
  show the contradiction between a suppressed segment and its neighbours. Say so rather than
  narrating a disinflation that did not happen; check `shared/anchors.csv` for a `pinned`
  entry covering the window.
- **Respect the `thin` flag.** A thickness from fewer than MIN_OBS observations is noise; do
  not read segment thickness at all when it is present.
