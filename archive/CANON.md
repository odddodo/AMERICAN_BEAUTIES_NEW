# MARKET BODY — CANON (SUPERSEDED, ARCHIVED)

> **Retired by `TASK_SPLIT_SPEC.md`.** This file is no longer normative — it grew to 58KB, ~40%
> of it one limb's (bonds') instances, and would have made itself unreadable by limb four while
> helping no one build limb five. Its content was split by level of abstraction, verbatim, not
> rewritten. Kept here in full for archaeology; do not build from it, do not cite it.
>
> | This file's section | Now lives in |
> |---|---|
> | Part 0 (What this is), Part 1 (20 invariants), Part 9 (The discipline) | `spec/PRINCIPLES.md` |
> | Part 2.1–2.3, 3.1–3.4, Part 4 (colour/confidence), 6.1 (rule), 6.3, 6.6, Part 7 | superseded by `spec/CONTRACT.md`'s clean restatement of the same interface — not re-extracted; read here only for the original prose and the "why this exists" narratives (e.g. `chest.labor`'s domain story, the clamp-conflation writeup) |
> | 2.4, 2.5, 2.6, 2.7 (normalisation, domains, thickness, render limits), 3.5, 3.6 (architecture, environment facts), 6.2, 6.4, 6.5 (slots, branch placement, aggregate nodes) | `lib/ENGINE.md` |
> | Part 5 (Reading and dating) entire | `spec/READING.md` |
> | Part 8 — engine-level defects only (`MIN_OBS`, clamp conflation, decorative `relation`, aggregates/no-domains, chest `taper_sens`) | `lib/ENGINE.md`'s own open-items table |
> | Part 8 — everything bonds-specific (build history, Fix 1–5, findings, "the route") | `parts/bonds/STATUS.md` |
>
> `parts/bonds/KNOWN_GAPS.md` and `parts/bonds/GATE_2008_STATUS.md` were written before this
> split and are referenced, not duplicated, by `parts/bonds/STATUS.md`.

---

# MARKET BODY — CANON

The single normative file. Supersedes `MARKET_BODY.md`, `GUIDE_AI.md`, `BUILD.md`, and
amendments 02–06. **If anything anywhere conflicts with this file, this file wins.**

Scope: United States, 1900–present.
Companions: `RECIPE.md` (build a limb) · `PART_BONDS.md`, `PART_HEAD.md` (worked examples) ·
`GUIDE_HUMAN.md` (plain language).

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

# PART 2 — Data model

## 2.1 Files

**Shared, one copy, used by every part:**
- `shared/denominator.csv` — `year, nominal_gdp, cpi, population`. **Every part divides by these
  same numbers. Never re-source GDP per limb.**
- `shared/events.csv` — `event, type, start, end, key_date, source, window`. Consensus
  chronology (NBER dates, Reinhart–Rogoff crises, policy breaks). Retrospective, final vintages.
- `shared/domains.csv` — frozen normalisation domain per segment (I12).
- `shared/colors.csv`, `shared/segment_roles.csv`, `shared/confidence_tiers.csv` — palette.
- `shared/anchors.csv` — timestamp segments (see 5.3).
- `shared/render_limits.csv`, `shared/sigma_tables.csv`.

**Per part** (swap the name):
```
parts/<name>/part_<name>_dataset.xlsx   source of truth: README · Annual · Event_Monthly · Sources · Formulas
parts/<name>/part_<name>.csv            flat annual interface
parts/<name>/part_<name>_monthly.csv    fine resolution inside event windows, fractional-year keyed
parts/<name>/taxonomy_<name>.csv        structure (branching limbs)
parts/<name>/part_<name>_gh.py          Grasshopper resolver — thin, config + call
```

## 2.2 CSV schema (every part)

```
period, part_total, seg_<a>, seg_<b>, …, seg_<a>_share, …, confidence
```

- `period` — integer year, or fractional year for sub-annual rows (`2008.6667` ≈ Sep 2008)
- `part_total` — total part volume ÷ nominal GDP × 100
- `seg_*` — each segment's value: ÷GDP ×100 for limbs, percentage points for the head
- `seg_*_share` — % of the part; the series in which emergence shows
- **Blank = not measured. Never 0.**

`part_total` and `seg_*_share` are meaningful **only for limbs**, whose segments are components
of one quantity and reconcile to a total. Chest and head measure a different *kind* of thing per
segment — labour utilisation plus money-to-GDP plus inflation sums to nothing — so both leave
`part_total` blank and carry no share columns. **Reconciliation skips parts with a blank
`part_total`.**

The workbook keeps each level four ways — nominal · real · ÷GDP · per-capita — so different
studies pull different columns without re-deciding.

> Aggregate columns (e.g. `seg_treasuries_total`) require a matching **aggregate node** in the
> taxonomy or they sit orphaned and unread. See 6.5.

## 2.3 Ratio and statistic definitions

```
ratio            = series ÷ nominal GDP × 100
share            = segment ÷ part total × 100
width input      = level at `end`                    a point, never a window mean (I13)
change           = (v_end / v_start − 1) × 100       across start→end
sigma            = (change − μ_w) / σ_w              μ_w, σ_w from ALL historical changes of
                                                     the SAME window length w (I11)
volatility       = stdev over a FIXED trailing period, default 10 y, NOT the display window
                                                     (I13); < MIN_OBS points → flag `thin`
adaptive window  = clamp(W_MIN + W_K·d, W_MIN, W_MAX),  d = distance to nearest event
labor util       = 100 − unemployment rate
inflation        = December year-over-year           (so intra-year collapses are not masked)
```

**Constants — all in one config block:**
```
TAPER_GAIN 0.06 · SIGMA_CLAMP 3.0 · MIN_T 0.05 · TRAIL_YEARS 10 · MIN_OBS 24
W_MIN 0.12 · W_MAX 1.00 · T_MIN 0.08 · T_MAX 0.45     (fractions, per part)
```
At the clamp, ±3σ produces ±0.18 of normalised width — visible, never inverting the shape.

## 2.4 Normalisation and the three moments

```python
w      = clamp((level - lo) / (hi - lo), 0.0, 1.0)      # domain normalise (I12)
h      = TAPER_GAIN * clamp(sigma, -SIGMA_CLAMP, SIGMA_CLAMP)
top    = clamp(w - h, 0.0, 1.0)
bottom = clamp(w + h, 0.0, 1.0)
top    = W_MIN + top    * (W_MAX - W_MIN)               # remap (I15)
bottom = W_MIN + bottom * (W_MAX - W_MIN)
```

**Order matters.** Taper is applied in normalised space, *then* remapped. Do not remap `w` first
— that reintroduces overflow and re-inflates the taper by the band width.

`clamp` is correct for keeping `w` in [0,1] before the remap. It is **wrong as the remap
itself**: it maps everything below the floor onto the same stub, so 1% and 11% of domain become
indistinguishable exactly where data is most extreme.

## 2.5 Domains — percentile cores with soft tails

```python
def build_domain(series, space="linear", p_lo=2.0, p_hi=98.0):
    v = [log(x) for x in series if x > 0] if space == "log" else list(series)
    lo, hi    = percentile(v, p_lo), percentile(v, p_hi)
    vmin,vmax = min(v), max(v)
    t_lo = max((lo - vmin) / 1.1, 1e-9)
    t_hi = max((vmax - hi) / 1.1, 1e-9)
    return dict(space=space, lo=lo, hi=hi, t_lo=t_lo, t_hi=t_hi)

def normalise(value, d):
    v = log(value) if d["space"] == "log" and value > 0 else value
    if v <= d["lo"]: return 0.05 * (1.0 + tanh((v - d["lo"]) / d["t_lo"]))
    if v >= d["hi"]: return 0.95 + 0.05 * tanh((v - d["hi"]) / d["t_hi"])
    return 0.05 + 0.90 * (v - d["lo"]) / (d["hi"] - d["lo"])
```

Core band gets 90% of visible range; tails get 5% each and compress asymptotically. Continuous
at both joins, bounded, **never clips** — 1933 stays distinguishable from 1982, it just stops
consuming three-quarters of the scale.

**Sample size.** With ~95 annual observations the 2nd percentile *is* the minimum. Compute on
the **finest available frequency**. Annual-only → use 5/95 and record it.

**Log space** for multiplicative dynamics with wide range — nominal gold ($35 → $2,000+ is 57×),
market cap, bond volumes. Ratios bounded by GDP stay linear.

Schema: `key, space, lo, hi, t_lo, t_hi, p_lo, p_hi, n, freq`. Frozen once computed (I12).

**The resolution test, at build time:** the IQR must occupy **≥ 0.30** of the normalised band.
Fail → tighten percentiles (5/95, then 10/90) and re-test. Anything under 0.30 is decorative.

> **Why this exists.** `chest.labor` had domain 74–100, floor set by 1933 (24.9% unemployment).
> Every post-war recession lives between 90 and 96.5 utilisation — 6 points in a 26-point
> domain. A full recession moved the segment by a tenth of its visible width and read as flat. A
> 1968–72 strip was read as "no recession in these five years." 1970 *was* a recession.
>
> The bug is orthogonal to how many limbs exist and **worsens** with each one: every added
> series brings its own century-scale outlier. A fuller body with broken domains is not more
> legible — it is more segments that all look flat.

## 2.6 Thickness — constrained allocation, not a remap

Thickness must sum to the part's fixed total extent (I3), so it uses water-filling:

```python
def allocate_thickness(shares, n, T_MIN, T_MAX, TOTAL=1.0):
    if n * T_MIN > TOTAL: raise ValueError("T_MIN too large for %d segments" % n)
    if n * T_MAX < TOTAL: raise ValueError("T_MAX too small for %d segments" % n)
    free = TOTAL - n * T_MIN
    t = [T_MIN + s * free for s in shares]
    capped = [False] * n
    for _ in range(n):
        over = [i for i in range(n) if not capped[i] and t[i] > T_MAX]
        if not over: break
        excess = sum(t[i] - T_MAX for i in over)
        for i in over:
            t[i] = T_MAX; capped[i] = True
        free_idx = [i for i in range(n) if not capped[i]]
        if not free_idx: break
        pool = sum(t[i] - T_MIN for i in free_idx)
        for i in free_idx:
            share = (t[i] - T_MIN) / pool if pool > 0 else 1.0 / len(free_idx)
            t[i] += excess * share
    return t
```

**Assert the sum.** An allocation not summing to TOTAL has broken I3.

`MIN_T` (floor on *volatility* before shares form) and `T_MIN` (floor on *rendered extent*) are
different constants doing different jobs. Keep both.

> **KNOWN DEFECT — thickness does not function outside the head.** `MIN_OBS = 24` is unreachable
> for annual data: a 10-year trailing window yields 10 observations. Every chest and bond segment
> falls back to equal thickness (`1/n_present`) in every check year. **One of I2's three moments
> is dead for two of three built parts.** The fix — frequency-aware `MIN_OBS` — touches every
> part and has not been done.

## 2.7 Render limits

Bounds are **fractions**, not model units, so they survive downstream scale.
`shared/render_limits.csv`:

```
part,   w_min, w_max, t_min, t_max
chest,  0.12,  1.00,  0.08,  0.45
head,   0.15,  1.00,  0.10,  0.40
```

Head floors sit higher: four segments not five, drawn smaller, so it reaches invisibility
sooner.

**Strip preset.** For `strip_n > 1`, raise floors (suggest `w_min 0.20`, `t_min 0.14`). Small
figures need chunkier minima; a strip's job is trajectory and anomaly, not per-segment
diagnosis.

Do not put model units in the resolver — it has no scale input by design.

**Reference render scales:**
```
head    length  80   scale 100
chest   length 150   scale 150
leg     length 120   scale  60
```
The leg is drawn at scale 60 against the chest's 150 — limb widths sit on a ~0.4× ruler relative
to torso widths. **Nothing is cross-part comparable without that factor.**

## 2.8 Resolution tiers — degrade gracefully

| Tier | Span | Frequency | Notes |
|---|---|---|---|
| Modern | ~1990→ | daily/weekly possible | full body, all segments |
| Mid | 1945–1990 | monthly | full body, coarser segments |
| Long | 1926–1945 | annual + event months | equities from CRSP; limited segments |
| Deep | 1900–1926 | annual, ratios only | prices/returns yes, volumes mostly no |

---

# PART 3 — Components

## 3.1 What the component does — and does not

The Grasshopper component is a **resolver**: given a window, it emits **normalised numbers under
stable named keys**. It builds no geometry. Downstream use — trapezoids, meshes, plots, exports
— is the user's, and the same numbers serve all of them.

Everything geometric in this document (width, taper, thickness) is therefore a **meaning
assigned to a number**, not a shape the component produces.

## 3.2 Key naming

```
<part>.<segment>.<field>
```
`part` ∈ `head` `chest` `bonds` `equities` `commodities` `realestate`
`segment` — the part's own name, ordered **proximal → distal**. Keys become paths for nested
segments: `bonds.corporate.high_yield`.
`field` ∈ `level` `sigma` `top` `bottom` `thickness`

| Field | Meaning | Range |
|---|---|---|
| `level` | raw value, **not** normalised — for labels and readouts | native units |
| `sigma` | standardised change, z-scored vs window-matched history (I11) | ≈ −3 … +3 |
| `top` | normalised width at the **proximal/superior** end | 0 … 1 |
| `bottom` | normalised width at the **distal/inferior** end | 0 … 1 |
| `thickness` | share of the part's total extent | 0 … 1, sums to 1 per part |

**Orientation convention.** Head and chest: `top` = superior. Limbs: `top` = proximal (at the
torso), `bottom` = distal. **Positive `sigma` always means `bottom` wider than `top`** — rising,
growing toward the extremity.

## 3.3 Component I/O

**Inputs:** `start` · `end` (the window is a **range**, not a point; the adaptive-event window
is a default suggestion, not the mechanism) · `csv` · `csv_monthly` · `domains` · `events`.

**Outputs:**

| Output | Type | Contents |
|---|---|---|
| `keys` | list[str] | `<part>.<segment>.<field>`, stable canonical order |
| `values` | list[float] | parallel to `keys` |
| `flags` | list[str] | one per **segment**, comma-joined with modifiers (`approx`, `thin`) |
| `segments` | list[str] | segment names, proximal → distal |
| `part_scalars` | dict | part-level quantities — see 3.4 |
| `json` | str | the whole resolution as one object |

Order is canonical and stable: parts in body order, segments proximal → distal, fields in the
3.2 table order. A consumer can index positionally *or* by key.

**GHPython-compatible: no f-strings.** Confirmed working in Rhino 7 / IronPython 2.7.

## 3.4 Part-level scalars

The key grammar is three-level, so part-level quantities have no legal key. They travel in a
`part_scalars` dict:

```python
part_scalars = {
    "part_total": ..., "part_total_flag": ...,
    "seg_sum": ..., "residual_pct": ..., "data_fraction": ...,
}
```
Parts with no meaningful total emit `None`; reconciliation consumers skip them.

> `data_fraction` must be **coverage** — non-absent segments ÷ total segments. Do not reuse the
> renderer's axial-extent ratio, which is a different quantity with a colliding name.

## 3.5 Architecture

```
lib/bodylib.py    the single engine — ALL parts route through it, no per-part special cases
    load_series(csv)              resolve(series, t) -> (value, flag)
    window(t, events)             slope_std(series, t, w)
    standardise(change, history)  normalise(level, domain)
    emit(part, segments, fields)  -> (keys, values, flags, part_scalars)

lib/render3d.py            geometry math, Rhino-free and testable
render/body_renderer_gh.py part-agnostic renderer, thin RhinoCommon wrapper
parts/<n>/part_<n>_gh.py   config block plus a call — target ~40 lines
scripts/validate.py        every acceptance check, as assertions
```

Each part is **a config block plus a call**. One engine fix repairs every part at once. If a fix
needs a per-part special case, the fix is in the wrong place.

`render_body_gh.py` at the repo root is the **superseded 2D-only renderer** — archived.

## 3.6 Environment facts — each cost a session to rediscover

- **`recalc.py` / LibreOffice is unusable on the target machine** (LibreOffice absent; default
  Python 3.7 vs the skill's 3.9+ type hints). Never depend on Excel formula evaluation — read
  raw literal cells with `openpyxl`, compute in Python.
- **`openpyxl.save()` can corrupt `xl/styles.xml`** (`cellStyles` `xfId`s pointing past a
  compacted `cellStyleXfs`), making every later `load_workbook()` throw `IndexError`. Fix = a
  zip-level remap of those `xfId`s. Cosmetic — **do not conclude the data is corrupt.**
- **Grasshopper wiring:** path inputs must be literal paths *including the filename*, set to
  **Item** access. A Panel holding CSV *text* fails by opening the header row as a filename; a
  folder path fails with an access-denied IOException.
- **FRED fetch:** `https://fred.stlouisfed.org/graph/fredgraph.csv?id=<SERIES>` returns clean
  CSV. Used: `M2SL`, `GFDEBTN`, `GDP`, `CPIAUCSL`, `POPTHM`, plus the head series.
- **IronPython 2.7 in GHPython:** no f-strings, no 3.6+ syntax, in `part_*_gh.py` and
  `bodylib.py`. Scripts under `scripts/` target Python 3.7 — no 3.9+ type hints.

---

# PART 4 — Colour and confidence

## 4.1 Palette v2 — seven roles, exact RGB

`shared/colors.csv`:
```
role,        r,   g,   b
structure,   0,   0,   0        # black — joints, axis, separators, lowest confidence tier
junction,    128, 128, 128      # grey — live subdivision boundary (disc geometry)
leverage,    167, 46,  191      # purple — debt / claims on the base
money,       0,   144, 173      # blue — money & ownership claims
activity,    255, 204, 51       # yellow — policy / administered price / real activity
pump,        255, 115, 115      # pink — softer heat: fear, inflation
risk,        255, 0,   0        # red — acute heat: money growth, credit stress
```

**The deliberate bend.** Strict "one function = one colour" is relaxed to honour three fixed
points — **heart red, labor blue, crown yellow** — plus a **no-adjacent-repeat** rule. Colour
works in *families*:

- **reds & pinks = heat/stress** — red acute, pink softer
- **purple = leverage** — every debt claim and term structure
- **blue = money & claims**
- **yellow = policy / administered / activity**

Cross-body reading holds at the **family** level, not the exact hue. A single body is legible at
a glance in exchange for looser cross-body strictness.

> A multi-coloured limb is **correct**, not a defect — the alternation is the adjacency rule
> working. Any text claiming "one hue family per part, legs cool-green" is the superseded rule.

Assignments live in `shared/segment_roles.csv`. Future-limb defaults: equities blue, commodities
yellow with gold as a blue exception, real estate purple with REITs blue — confirm per segment
when built and apply the adjacency rule within each stack.

## 4.2 The confidence ladder — five tiers, two-ended

Orthogonal to function colour. Discrete — fixed values, no fade, no interpolation.

| Tier | Flags | Fill RGB | Meaning |
|---|---|---|---|
| **sourced** | `data` | function colour | measured and settled |
| **fresh** | `fresh` | `180,180,180` | real and sourced but provisional — edge of record |
| **estimated** | `interp`, `sparse`, `derived` | `128,128,128` | filled from surrounding real points |
| **reconstructed** | `reconstructed` | `80,80,80` | distant stand-in / weak deep-history proxy |
| **absent** | `absent`, `clamp`, `immaterial` | `0,0,0` | no data exists — structure only |

**Two-ended by design.** `fresh` and `absent` are different kinds of unreal and must not share a
colour. A 2021 leg is not as unknown as a 1930s leg. Mapping them onto one tier was the old
four-tier bug.

**An all-`absent` limb still renders** — as a black scaffold. It never disappears.

> **FIXED — Part 8 step 2 (`clamp` no longer conflates two opposite conditions).**
> Clamp-*before* a series' first observation (a data wall) and clamp-*after* its last (a stale
> feed) used to share one flag and one tier. Both rendered **black**, which was honest as
> colour — but at the segment's full computed width, on a fabricated level: the colour said
> absent while the geometry asserted a real structural weight. `head.eyes` held its 1990 first
> observation backward 51 years at width 0.5666; `bonds.treasuries` clamped backward 1945–69,
> producing a −59% reconciliation residual. This was the largest single correctness issue in
> the project.
>
> Fix: `lib/bodylib.py`'s `resolve_gated(series, t, reconstruct=None)` — the same
> `min(series.keys())` guard `part_bonds_gh.py`'s own `immaterial` gate already used,
> generalised so every part gets it. A query strictly before a series' own first observation
> now returns `(None, "absent")` — zero geometry, honestly — unless a `reconstruct` series (a
> second, real, sourced `{t: value}` series, never fabricated) covers that point, in which case
> it returns that value flagged `reconstructed`. `clamp` is now **forward-only** (a stale feed
> past the last observation; unchanged behaviour). Every part's `resolve_part()` calls
> `resolve_gated` instead of `resolve` in its already-material path.
>
> **Head (frozen) is affected, deliberately, with Dominik's sign-off.** `head.eyes`/`crown`/
> `neck` now render honestly `absent` (zero width) before their own first real observation,
> instead of the old fabricated backward-clamp stub — a real, visible geometry change for
> roughly 1919–1990 depending on the segment. This is the explicit head-unfreeze this section
> asked for.
>
> **Bonds gets a real reconstruction for `treasuries`/`treasuries.nominal`.** Its own column
> (FRED `FYGFDPUN`) starts 1970; `agency_debt`/`municipals`/`corporate.investment_grade` already
> had real 1945 data, so treasuries was the one segment with a genuine 1945–69 gap.
> `scripts/build_bonds_reconstruction.py` fetches FRED **`FYPUGDA188S`** ("Federal Debt Held by
> the Public as Percent of GDP," 1939–present — the same quantity `treasuries.nominal`
> measures, not a proxy) into `parts/bonds/part_bonds_reconstructed.csv`, wired as the optional
> `csv_reconstructed` input on `part_bonds_gh.py`. Splice check at 1970 (the boundary): FRED's
> own ratio reads 26.39 against this project's locally-computed 27.14 — a ~0.8pp basis
> difference from separately-sourced GDP vintages, logged, not smoothed away. No other bonds
> segment or head/chest segment has a reconstruction source yet; they get the honest `absent`
> behaviour only.
>
> **A necessary side effect: `apply_render_limits` now renormalises `shares` before
> water-filling.** Its docstring assumed the caller's raw per-segment thickness shares already
> summed to 1.0 across the *present* set — true only because, before this fix, nothing was ever
> genuinely absent while siblings stayed present. `part_chest_gh.py`/`part_head_gh.py`'s own
> thickness blocks compute raw shares over *every* segment, absent ones included (unlike
> `part_bonds_gh.py`, which already self-filters) — so the moment a real absent/present split
> could occur within one window (e.g. head.eyes absent while crown/jaw/neck are real), the raw
> shares no longer summed to 1.0 among the present set alone. Renormalising once, at the engine
> level, fixes this for every part uniformly. The root cause — three near-identical,
> inconsistently-filtered thickness blocks — is Part 8's own next item; see the "next" list
> below.
>
> **Also necessary: `shared/render_limits.csv`'s `t_max` raised to 1.00 for all three parts.**
> The old ceilings (chest/bonds 0.45, head 0.40) were sized assuming enough segments are always
> present to share the load. Post-fix, a legitimately low-arity year (head 1919–1952: jaw is
> the *only* real segment; bonds ~1946–1969 without reconstruction wired: as few as 2) needs a
> single segment able to occupy the full extent — `allocate_thickness` correctly *raises*
> rather than silently squashing when `n × t_max < 1` (an explicit, asserted invariant,
> `AMENDMENT_02_RENDER_LIMITS.md` §5 check 4), so the ceiling had to move, not the raise
> behaviour. `w_max` was already 1.00; `t_max` now matches it. This does not change how thick
> any segment renders in a normally-populated year — it only removes a ceiling that was
> unreachable there anyway.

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

---

# PART 6 — Topology and branching

## 6.1 Notation → geometry, in one rule

| Notation | Meaning | Geometry |
|---|---|---|
| **dash** — thin disc | subdivision: child's volume comes *out of* the parent | same **axis**, spacer disc |
| **circle** — sphere | branch: child's volume is *new to the limb* | a **new axis** at the joint |

Derived, not asserted:
```
subdivision  if  Σ(children after) ≈ parent(before)       and  part_total unchanged
branch       if  part_total steps up by ≈ the new segment  and  no parent shrinks
ambiguous    if  neither passes cleanly → render as branch with a hollow circle
```

> **The test runs on NOMINAL levels, pre-denominator.** "Steps up", "unchanged" and "shrinks"
> are statements about outstanding amounts. On ÷GDP ratios a growing denominator masquerades as
> every segment shrinking at once — in 1973, nominal GDP grew ~11.5% and swamped agency MBS's
> entire first-year contribution, producing a false `ambiguous`.

> **The test runs at `relation_year` (first appearance), not `birth` (materiality).** Different
> questions, separate columns. Running the TIPS subdivision test at its materiality birth (2011)
> instead of first issuance (1997) makes it vacuous — by 2011 both children exist on either side
> of the boundary and there is no undivided parent to test against.

> **KNOWN DEFECT — `relation` is currently decorative.** Topology comes from the `chain` and
> `slot` columns, not from `relation`. A segment marked `branch` with `chain: root` still renders
> inline. I19 requires the notation to do real work; right now it labels.

**Anatomy is not a constraint.** Any number of axes may leave one joint. Five forearms from one
elbow is fine and expected. The figure being obviously non-anatomical is a feature — it stops
inviting anatomical over-reading.

## 6.2 Frozen slots (I18)

```python
SLOT_COUNT = 12                          # fixed ring per joint, a constant
theta = slot_index * (360.0 / SLOT_COUNT)
```

**The bug this prevents:** if the angle were `index * 360 / n_children`, every birth would rotate
all existing branches and adjacent years would be visually incomparable — the 3D analogue of the
failure I12 stops.

Assignment: first child slot 0, later births take the next free slot **distributed to spread
load** (0, 6, 3, 9, 1, 7, …), not sequentially, so early topologies are not lopsided. Record at
birth. Never reassign.

Deterministic reference frame — or slots drift between renders:
```python
ref       = cross(d, Z) if abs(dot(d, Z)) < 0.9 else cross(d, X)   # d = parent axis, normalised
rot_axis  = rotate(ref, theta, d)
child_dir = rotate(d, branch_angle, rot_axis)
```

## 6.3 Chains, not raw trees

The generator flattens the tree so the renderer never walks a graph. An **axis** is a chain of
segments separated by dashes; a chain ends at a joint from which N new chains radiate.

Topology fields per segment: `chain` · `index` · `parent_chain` · `slot` · `depth` · `relation` ·
`birth` · `relation_year` · `birth_basis` · `aggregate`.

**Absent segments keep stable arity.** Every key is always emitted. Pre-birth segments carry
`level = None`, flag `absent` or `immaterial`, and `top = bottom = thickness = 0`. **The I15
minimum-width floor must not apply to them**, or the clamp renders nonexistent assets as visible
stubs. The thickness allocator's `n` counts *present* segments only — so as segments are born,
every existing one gets thinner. Correct and meaningful: the limb subdivides as the market
matures.

## 6.4 Branch length and placement

Length is **per chain**, never inherited from the trunk:
```python
base_len  = sum(seg.extent for seg in chain.segments)
chain_len = base_len * BRANCH_LEN_FACTOR * (DEPTH_FALLOFF ** chain.depth)
```
Root chain is depth 0 and **exempt**. The slight taper on a branch is the segment's `top`/`bottom`
radii and is **correct** — do not remove it.

Placement replaces the fixed slot angle with a render-time transform; the frozen slot integer
stays the branch's identity:
```python
theta(child) = PHASE + SPREAD * (child.slot / SLOT_COUNT) * 360.0
             + child.slot * EPS_DEG * (1 - SPREAD)
```
- `PHASE` (0°) — rotates the whole ring rigidly; orient the fan toward the camera
- `SPREAD` (0.6) — 0 = clustered at PHASE, 1 = full frozen-slot angles, morphing smoothly
- `EPS_DEG` (2.0) — per-slot separation fading to zero as SPREAD → 1, so a collapsed joint still
  reveals it has multiple branches

**Why safe:** `child.slot` never changes, so all branches are transformed by the same function of
a fixed integer. Order and spacing are preserved at every setting. **Never** compute the angle
from current child count.

Renderer inputs: `branch_len_factor` 0.6 · `depth_falloff` 0.85 · `phase` 0 · `spread` 0.6 ·
`eps_deg` 2.0. All pure render controls — none touch the generator, CSV, or taxonomy.

`equalize_tips` appears in the amendment text but **was never built**; falloff factors apply
unconditionally.

**Viewpoint dependence is a real new cost.** Slot positions depend on camera. Record the camera
with every snapshot.

## 6.5 Aggregate nodes

Nodes with `aggregate: true` participate in resolution and reconciliation but are **excluded from
geometry** — otherwise a parent and its child both draw and the limb doubles its apparent volume.

> **Prerequisites before any aggregate is ever rendered:** aggregates have no `domains.csv`
> entries (width saturates at 1.0) and produce wild sigma (`bonds.abs` = 9.75 in 1987, a
> newborn-segment z-score against near-zero historical sigma). Both are invisible while
> suppressed and both fire the moment an aggregate renders.

## 6.6 Reconciliation — three tests

**Limb-level:** `Σ(aggregate-level segments) ≈ part_total`, every year. Investigate over ~3%.
**Parent–child:** `parent >= Σ(live children)`, every year, per aggregate.
**Cross-part:** the I7 boundary as a numeric assertion, every year — not a note.

When a child is unreal and its parent is real, **derive rather than interpolate**:
`child = parent − Σ(other real children)`, flagged `derived`. Only when the other children are
themselves real; if two in a group are unreal the subtraction is underdetermined — leave both,
log it, do not guess.

---

# PART 7 — The body map

## 7.1 Parts and status

| Part | Content | Status |
|---|---|---|
| Chest | labor · M2/GDP · M2 growth · inflation · gross debt/GDP | **built — frozen** |
| Head | crown · eyes · jaw · neck | **built — frozen** |
| Right leg | Bonds | **built, not signed off** — `PART_BONDS.md` |
| Left leg | Real estate | next |
| Right arm | Equities | after real estate |
| Left arm | Commodities | last, most bespoke |
| Fingers/toes | crypto, HY, MBS, EM, REITs… | emerge inside their limb |

**Arms vs legs is behavioural:** arms = dynamic/risk-on (equities, commodities); legs =
grounded/income-bearing/load-bearing (bonds, real estate).

## 7.2 Per-part source notes

**Chest (built).** 1929–2021 from BEA / Treasury / BLS: nominal & real GDP, gross federal debt,
December unemployment, December YoY inflation. M2 from FRED `M2SL` (1959+) and
Friedman–Schwartz pre-1959 (low confidence). Real GDP base = chained 2012$.

**Head (built).** crown · eyes · jaw · neck. Sources and walls in `PART_HEAD.md`. Measured in
percentage points, not ÷GDP (I1 exception).

**Bonds (right leg, built).** Volume = debt securities outstanding ÷ GDP. Fed Financial Accounts
from 1945, SIFMA modern. **Public-held Treasuries only** (I7 — gross federal debt is
`chest.hips`). MBS is a graft between the bond and real-estate limbs — model as bonds with a
flagged link; that connective tissue is what tore in 2008.

**Real estate (left leg, next).** Volume = household + commercial real-estate value ÷ GDP; Fed
Financial Accounts B.101 from 1945. Segments: owner-occupied residential → commercial → REITs
(born 1960). **Known weakness: no true high-frequency print.** REITs are the only sub-annual
proxy and they behave partly like equities. Flag every sub-annual value.

**Equities (right arm).** Volume = total US market capitalisation ÷ GDP (the "Buffett indicator"
— well-trodden, good for validation). Wall ~1926 (CRSP); modern from Fed Financial Accounts /
SIFMA. Segments: large-cap core → small-cap → foreign/EM listings → growth/tech →
venture-adjacent. Crypto's equity-like leg attaches here.

**Commodities (left arm). *Special case — read before building.*** Commodities have no
outstanding stock comparable to the other limbs (a barrel is consumed, not held). Stock ÷ flow
yields **years**; flow ÷ flow yields a **dimensionless share** — the two cannot share an axis.

Resolution: the commodity arm's **width** encodes a real (inflation-adjusted) price level — deep
history, and honest to commodities' actual role as an *input cost flowing through the body*
rather than a store of wealth — with **investable commodity AUM as an emergent finger** (index
funds ~1991, physical ETFs ~2004) measured in the same stock÷GDP units as the other limbs.

**The commodity arm's width is therefore not commensurable with the other three limbs' widths,
and this must be stated wherever the body is read.** Its *taper* is fully comparable.

Segments: energy → industrial metals → agriculture → precious. Gold behaves monetarily rather
than industrially — decide explicitly whether it routes to the head/chest, and record the
decision either way.

## 7.3 The emergence law

New assets appear at the speculative fingertip attached to the nearest familiar limb, then
either differentiate into their own structure or remain a permanent toe. High-yield stayed a
toe. Crypto currently fails the independence test (trades as high-beta risk-on), so it stays a
long finger on the equities arm — **until the data shows decoupling, which this dataset should
be able to test, not assume.**

---

# PART 8 — Current state and what happens next

Bonds completed a structural rebuild (sessions B3a/B3b): parent nodes restored, `part_total`
wired into the emit contract, births derived from materiality, relations derived from data on
nominal levels, parent ≥ children enforced, `derived` and `immaterial` flag states added.

**`TASKS_TO_SECOND_LEG.md` (this session) closed the route below through step 4**: the clamp
conflation is fixed, domains recomputed with real reconstructed pre-record levels, quarterly
2008 data pulled and wired, the engine deduplicated. `validate.py`: 233 PASS, 0 FAIL, 9 GAP.
Bonds has now passed its 2008 acceptance check (`RECIPE.md` §0's first gate) and the engine is
verified single (§0's second gate) — **both of `RECIPE.md` §0's gates for starting real estate
are met.** Step 5 (Rhino render) is what remains before real estate.

**`TASKS_PRE_REAL_ESTATE.md` (this session) closed five engine defects that RECIPE.md §0's gates
did not catch — all real estate would have hit in its first week as the sparse, short-history,
event-heavy limb, and been misattributed to the new data:**
- **Fix 1**: `fresh` was a property of the VIEW (a monthly/quarterly block's own truncated end),
  not the RECORD — every point near a short event-window block's own end read as an unsettled
  edge even when the annual record continued for decades, desaturating the entire bond leg
  across 2008 and every chest event-window render across 2008 too. `bl.segment_series` now
  always carries the annual record's own terminus alongside a truncated block.
- **Fix 2**: frequency was decided per-SEGMENT, not per parent-child GROUP — a parent with a real
  quarterly column could resolve a genuine quarterly point while its own child, blank in the
  quarterly file, fell back to annual interpolation, producing a parent smaller than its own
  children (`treasuries` 47.373 < `nominal`+`tips` 54.08 at [2008,2009]). `bl.group_series`
  decides ONE frequency for a whole group; a partial monthly block demotes the whole group to
  annual rather than mixing.
- **Fix 3**: `part_bonds_gh.py`'s own `_parent_child_overrides` still called bare `bl.resolve`,
  the exact backward-clamp escape hatch Step 2 closed everywhere else — harmless only because
  `clamp` happens to fail the real-flag test downstream, not because the path was safe. Now
  calls `bl.resolve_gated`; the engine gate (`validate.py`) asserts no part file calls bare
  `bl.resolve` in executable code, ever again.
- **Fix 4**: the GH components were driven at `start=year, end=year+1` — a year late against
  `export_flags.py`/`validate.py`'s own `start=year-1, end=year` convention (I13: width is the
  level *at* `end`). Each component now takes an optional `year` input that derives start/end
  internally.
- **Fix 5**: four bonds logs existed at two paths each (`parts/bonds/*.csv` and
  `parts/bonds/logs/*.csv`) — byte-identical by luck, not by design, until one writer ran without
  the other. One canonical path per generated file now (`bl.bonds_path`), stated as a general
  rule in `RECIPE.md` §7d.

All five verified in `validate.py` with dedicated, named acceptance sections
(`fix1_fresh_is_record_property` through `fix4_year_window_convention`, plus Fix 5's own path
canonicalisation). The eleven check years in `checks/baseline/` are **byte-identical** before and
after all five fixes — every one of them is scoped to either the 2007–2009 quarterly window or
pure code organisation, never touching the frozen baseline years. `validate.py`: 246 PASS, 0
FAIL, 9 GAP.

## Open items

| Item | Where |
|---|---|
| `MIN_OBS = 24` unreachable for annual data — **thickness dead outside the head** | 2.6 |
| ~~`clamp` conflates data wall with stale feed~~ — **FIXED**, `resolve_gated` + real `reconstructed` sourcing for bonds.treasuries | 4.2 |
| `relation` decorative, not wired to topology | 6.1. **Parallel blocker with the row below**: `PART_BONDS.md` §4 nominates high yield as the case proving notation does real work, not just labelling — that proof needs the dash→circle transition to be *visible*. Even with perfect HY data, unwired notation means the test case cannot deliver its stated payload. Two rows, one blocked claim. |
| **`part_bonds_monthly.csv` child columns: BLOCKED ON DATA — not amended.** `TASK_BONDS_MONTHLY_GATE.md`: `seg_corporate_hy`/`seg_corporate_ig` cannot be fetched at quarterly (or any) resolution — confirmed live this session against SIFMA's own "US Corporate Bonds Statistics" and "Research Quarterly: Fixed Income — Outstanding" pages: IG/HY is split for issuance and trading only; outstanding is reported as one combined corporate total. Check 4 as written (§8) still cannot run. The earlier "passes, not as worded" note below (step 3) used `abs` as a substitute for `corporate.high_yield` — that substitute is contaminated (see the over-sum row two below) and is retracted, not extended. See `parts/bonds/GATE_2008_STATUS.md`. | step 3 below |
| `abs.clo`, `agency_mbs.private_label_mbs` absent — no clean source | the latter is likely the 1979–90 under-sum (5–8.6%) and is what tore in 2008. A real quarterly proxy (FRED `BOGZ1FL673065105Q`, "Issuers of ABS; 1-4 Family Residential Mortgages; Asset") was found this session (~$2.29T / 15.9% of GDP at 2007-Q1) but not populated: its issuer sector is the same "Issuers of ABS" aggregate `IABSDSL` already totals for `seg_abs_auto_card`, so adding it as a new column would very likely double-count on top of the contamination already suspected below, not resolve it. See `parts/bonds/GATE_2008_STATUS.md`. |
| 2001–2010 over-sums up to +10.2% | probable private-label double-count between `agency_mbs` and `abs` |
| `bonds.abs` reads `seg_abs_auto_card` | documented proxy; no `seg_abs_total` exists |
| ~~Aggregates have no domains, wild sigma~~ — **FIXED**, real rows for `bonds.treasuries`/`corporate`/`abs` | 6.5 |
| ~~Chest still uses five hand-tuned `taper_sens` values~~ — **stale**: `part_chest_gh.py` already resolves through frozen `domains.csv` + `bl.sigma_lookup`'s window-matched sigma table, same engine as head/bonds, one shared `TAPER_GAIN`. Verified directly against 1928/1934/1980/2008 (`TASKS_TO_SECOND_LEG.md` Task 1.3) — 1928 reads full employment (labor 96.7), 1934 the Depression trough (labor 79.7, ~23.7% unemployment), both directionally correct. No migration needed; this line predated the actual code. | — |
| `domains.csv` recomputed for the reconstructed segments (Task 1.1) — **DONE**; still frozen elsewhere, per I12 | — |

## The route

**1. Adopt this file.** Verify `PART_BONDS.md` §4/§5/§6 no longer contradict 6.1.

**2. Clamp-before-first-observation — body-wide. DONE (`TASKS_TO_SECOND_LEG.md` Step 2).**
`bl.resolve_gated` applies the same `min(series.keys())` guard B3a's `immaterial` gate already
used, generalised to every part's normal resolve path. `clamp` is forward-only now; a
pre-first-observation query is `absent`, or `reconstructed` where a real sourced series (bonds
treasuries only, so far, via FRED `FYPUGDA188S`) covers the gap. Done with the explicit head
unfreeze this step names — head.eyes/crown/neck now render honestly absent pre-record instead
of a fabricated backward-clamp stub. Unblocks the `domains.csv` recompute (Task 1, next).

**3. The 2008 check — the actual gate. BLOCKED ON DATA — not amended (`TASK_BONDS_MONTHLY_GATE.md`).**
Quarterly aggregate data was fetched into `parts/bonds/part_bonds_monthly.csv` (five of six FRED
series were already natively quarterly under their existing IDs; only `municipals`/`agency_debt`
needed a real counterpart ID, `SLGMSOQ027S`/`GSEIL`) — but only at the aggregate level. Check 4 as
written requires `corporate.high_yield` tapering hard negative against `treasuries`; that column
(and `seg_corporate_ig`) is empty and — confirmed this session via a live fetch, not assumed —
cannot be filled at any frequency: SIFMA splits investment-grade/high-yield for issuance and
trading only, never for outstanding. An earlier pass substituted `bonds.abs` for
`corporate.high_yield` and reported the check passing that way (`treasuries` σ = +3.53, `abs`
σ = −4.99) — that substitute is now known to be contaminated by an unmodelled private-label MBS
component (see the `abs.clo`/`private_label_mbs` row above) and the substitution is retracted.
Check 4 as written is correct and has not run. The aggregates remain *consistent* with the
expected split (`treasuries` +50.0%, `corporate_total` +0.2%, 2007→2009-Q4) but consistency is not
demonstration. Real estate proceeds anyway — see `parts/bonds/GATE_2008_STATUS.md` for the full
reasoning and what would unblock this.

**4. Verify the `bodylib.py` gate. DONE (Task 5).** One `bl.allocate_thin_shares` (thickness)
and one `bl.segment_series` (monthly override) now used by all three parts; three near-identical
per-part copies deleted. A source-text gate in `validate.py` fails loudly if a future part
reimplements either instead of calling `bodylib`. Full 1920–2024 sweep, all three parts: no
exception, thickness sums exactly 1.0 wherever present, exactly 0.0 where absent.

**5. Freeze the baseline.** Re-render the eleven check years (1939, 1944, 1946, 1956, 1965, 1972,
1983, 1987, 2000, 2015, 2021) with `tier` and a real `data_frac` → `checks/baseline/`. Still
Dominik's step — needs Rhino/Grasshopper; `validate.py` and `export_flags.py` are green and the
text-only eleven-year export is current, but no image has been rendered.

**6. Then real estate.** See `RECIPE.md`. Fresh session carrying only this file, `RECIPE.md` and
`PART_BONDS.md`.

**Data enhancement comes after real estate, not before.** Which gaps cost a reading is only
visible once there is a reading to lose.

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
