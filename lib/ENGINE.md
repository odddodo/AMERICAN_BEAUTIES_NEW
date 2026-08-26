# ENGINE

Mechanism and engine-level defects. A limb designer never reads this; an engine session always
does. A limb declares which engine version it was built against, in its own `parts/<name>/STATUS.md`.

Read with `PRINCIPLES.md` and `CONTRACT.md`. This file grows only when the engine changes — not
when a limb is added.

---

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
>
> **FIXED** — real `domains.csv` rows now exist for `bonds.treasuries`/`corporate`/`abs` (and the
> equivalent for any future limb's aggregates); see the engine-level open item below.

---

## Engine-level open items

Extracted from `archive/CANON.md` Part 8's "Open items" table — **only** the rows that are
engine mechanism, not a specific limb's data finding. A limb's own data findings live in that
limb's own `parts/<name>/STATUS.md`.

| Item | Where | Status |
|---|---|---|
| `MIN_OBS = 24` unreachable for annual data — thickness dead outside the head | 2.6 above | **Open.** Fix is frequency-aware `MIN_OBS`; touches every part. |
| `clamp` conflated a data wall (pre-first-observation) with a stale feed (post-last-observation); both rendered black at full computed width on a fabricated level | 4.2 (archived) | **FIXED.** `lib/bodylib.py`'s `resolve_gated(series, t, reconstruct=None)` — `clamp` is now forward-only; a pre-first-observation query returns `(None, "absent")` unless a real, sourced `reconstruct` series covers the gap, in which case it returns `reconstructed`. |
| `relation` is decorative — topology comes from `chain`/`slot`, not `relation`; a segment marked `branch` can still render inline | 6.1 (archived) | **Open. Parallel blocker with a bonds-specific finding**: `PART_BONDS.md` §4 nominates high yield as the case proving notation does real work, not just labelling — that proof needs the dash→circle transition to be *visible*. Even with perfect HY data (blocked, see `parts/bonds/STATUS.md`), unwired notation means the test case cannot deliver its stated payload. Two blockers, one claim. |
| A segment whose real observations are more than ~2 years apart cannot carry a taper — `bl.blocks()` places each point in its own block and no window finds two points to difference; sigma stays 0.0, `top == bottom` | gap #8, `parts/bonds/KNOWN_GAPS.md` (full text there, not duplicated here) | **Open — will recur on any future limb with the same data shape.** Real estate's `INIT.md` names this explicitly as the first thing to check, per-segment, before building anything. |
| Aggregate nodes (`aggregate: true`) had no `domains.csv` rows and produced wild sigma the moment one rendered | 6.5 above | **FIXED** — real domain rows now computed for aggregate nodes. |
| Chest's five hand-tuned `taper_sens` values, thought to still need migrating onto frozen `domains.csv` | — | **Stale, not a live defect.** `part_chest_gh.py` already resolves through frozen `domains.csv` + a window-matched sigma table, the same engine path as head/bonds, with one shared `TAPER_GAIN`. Verified directly against 1928/1934/1980/2008: 1928 reads full employment (labor 96.7), 1934 the Depression trough (labor 79.7, ~23.7% unemployment), both directionally correct. This line predated the actual code. |
| Per-limb generated-file path resolution is hard-coded per limb, not parameterised — `lib/bodylib.py`'s `bonds_path(root, name)` (6.5/`RECIPE.md` §7d's "one canonical path" rule) literally joins `"parts", "bonds", ...`; there is no `<limb>_path` a new part can call without either editing shared `bodylib.py` (not a limb session's to touch) or duplicating the join logic locally (exactly the per-part special-casing `CONTRACT.md` §6 forbids) | `bodylib.py`'s `bonds_path` | **Open — filed by the real-estate pre-data pass** (`TASK_REALESTATE_DECISIONS.md`), the two-track split's first real contact: a limb hit an engine limitation and filed upstream instead of hacking around it locally, the expected pattern. Real estate is blocked on this for generator work (`part_realestate_gh.py`'s own log/output paths) but **not** for spec work — `RECIPE.md` §1's `PART_REALESTATE.md` and the taxonomy/column-inventory steps do not need it. Fix: generalise `bonds_path` to take the limb name as a parameter (e.g. `part_path(root, part, name)`), update its one caller convention accordingly; touches `bodylib.py` and is therefore engine-track, not per-limb. |

Engine-level fixes discovered while building the bonds limb (fresh-is-a-record-property, one
frequency decided per parent–child group not per segment, the `resolve_gated` escape-hatch
pattern, the `start=year-1, end=year` window convention, one canonical path per generated file)
are documented in `parts/bonds/STATUS.md`, where they were introduced — cross-referenced here,
not duplicated, since they are also part of that limb's own build story.
