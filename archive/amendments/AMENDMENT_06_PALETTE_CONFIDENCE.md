# AMENDMENT 06 — palette v2, confidence tiers, end-radius outputs

> **Status: implemented** (01_MILESTONES/AB_A6_confidence revision, this session). Palette
> v2 + `segment_roles.csv` reassignment, the revised 5-tier two-ended confidence ladder
> (`fresh` added, distinct from `absent`; `structure`→`absent`, `proxy`→`estimated`,
> `filled`→`reconstructed`), and `root_r_first`/`root_r_last` all landed in
> `lib/bodylib.py` (the `fresh` detection itself, in `resolve()`) + `lib/render3d.py` +
> `render/body_renderer_gh.py`. All 8 base acceptance checks plus the two new ones this
> revision adds (4b fresh≠absent, 4c all-structure limb renders) pass in
> `scripts/validate.py` (`amendment06_palette_confidence()`). One real, pre-existing bug
> this revision surfaced and fixed: a limb whose entire root chain resolves absent used
> to vanish instead of rendering — almost certainly the true root of the historical
> "bond leg renders only at 1944" report. One flag in this table has no emission path in
> this codebase: `reconstructed` (see `scripts/validate.py`'s own `known_gap()` for why —
> the amendment gives an explicit computable rule for `fresh` but none for
> `reconstructed`, so nothing here invents one).

Supersedes the **colour table** of `AMENDMENT_05_PALETTE.md`. Everything else in Amendment 05 —
the conditional grey-junction *geometry*, the `MATERIAL_MIN`/`CONTEST_MAX` rule, the separate
extent budget, the `segment_roles.csv` mechanism — stays exactly as built. This amendment
changes which colours are assigned, adds a confidence dimension, and adds two renderer outputs.

Three parts: (1) the bent functional palette, (2) the five-tier two-ended confidence ladder, (3) end-radius
outputs. Implement together; all three are renderer/CSV changes, no generator maths change.

---

## 1. Palette v2 — the seven colours (exact RGB)

`shared/colors.csv` — replace the RGBs with these exact values:

```
role,        r,   g,   b
structure,   0,   0,   0        # black — joints, axis, separators, and lowest-confidence tier
junction,    128, 128, 128      # grey — live subdivision boundary (disc geometry)
leverage,    167, 46,  191      # purple — debt / claims on the base
money,       0,   144, 173      # blue — money & ownership claims
activity,    255, 204, 51       # yellow — policy / administered price / real activity
pump,        255, 115, 115      # pink — softer heat: fear, inflation
risk,        255, 0,   0        # red — acute heat: money-growth, credit stress
```

### The deliberate bend
The strict "one function = one colour across all bodies" rule (old I20) is **relaxed** to honour
three fixed points the user set: **heart red, labor blue, crown yellow**, with the added
requirement that **no two adjacent segments share a colour**. The three fixed points make strict
function-colour impossible (crown and heart were both `risk`; labor and shoulders both `money`),
so colour now works in *families* rather than exact identity:

- **reds & pinks = heat/stress** — red is the acute grade (money growth, credit stress), pink the
  softer grade (fear, inflation).
- **purple = leverage** — every debt claim and term-structure.
- **blue = money & claims.**
- **yellow = policy / administered / activity** — the crown (policy rate, the one administered
  price) and, later, commodities-as-activity and government-adjacent munis.

Cross-body reading now holds at the *family* level (all heat is warm, all leverage is purple),
not the exact-hue level. This is a conscious trade: a single body is legible at a glance, in
exchange for slightly looser cross-body strictness. Update I20's wording in `MARKET_BODY.md` and
`GUIDE_AI.md` to "colour = economic **family**, at fixed value; three anchored exceptions
(heart/labor/crown) and an adjacency-distinct rule."

### `segment_roles.csv` — full assignment for built parts

```
key,                 role
# HEAD  (top→down: crown yellow · eyes pink · jaw red · neck purple — all neighbours differ)
head.crown,          activity
head.eyes,           pump
head.jaw,            risk
head.neck,           leverage
# CHEST (top→down: labor blue · shoulders purple · heart red · waist pink · hips purple)
chest.labor,         money
chest.shoulders,     leverage
chest.heart,         risk
chest.waist,         pump
chest.hips,          leverage
# BONDS (by credit type, so the leg reads as diversification as it branches)
bonds.treasuries,    leverage      # purple — sovereign leverage
bonds.treasuries.nominal, leverage
bonds.treasuries.tips,    leverage
bonds.agency_debt,   leverage
bonds.municipals,    activity      # yellow — government-adjacent
bonds.corporate,     pump          # pink
bonds.corporate.investment_grade, pump
bonds.corporate.high_yield,       pump
bonds.agency_mbs,    money         # blue — a claim on a pool of assets
bonds.private_label_mbs, money
bonds.abs,           money         # blue — securitised claims
bonds.abs.auto_card, money
bonds.abs.clo,       money
```

Note `chest.shoulders` (M2/GDP) moves to **purple**: it is a claim on the monetary base, and
purple separates the blue labor above from the red heart below (adjacency rule). `chest.waist`
(inflation) is **pink** — heat, softer grade — separating the red heart from purple hips.

Future-limb defaults unchanged from Amendment 05 (equities blue, commodities yellow with gold as
blue exception, real estate purple with REITs blue) — confirm per segment when built, and apply
the adjacency-distinct rule within each stack.

---

## 2. Confidence — a five-tier discrete ladder, TWO-ENDED

Colour carries a second, orthogonal dimension: **how real is this segment's value.** Discrete —
fixed values, no smooth fade, no interpolation between tiers. Brightness = realness, readable
without a legend.

**The correction that matters:** the ladder has *two* dark ends that are NOT the same kind of
unreal, and they must not share a colour.
- **Fresh** (2021): the series *does* cover this year, the value is real and sourced — it is just
  not settled yet (preliminary vintage, edge of record). This is **near the top** — almost solid.
- **Absent** (pre-1945 bonds): no data exists at all; the series does not reach here. This is
  **the bottom** — structure only.

Mapping "fresh" and "absent" onto one tier (the old four-tier version) made a 2021 leg look as
unknown as a 1930s leg, which is false. They are now distinct: freshness sits high as light grey,
absence sits at the bottom as black.

Ladder, top (most real) → bottom (least real):

| Tier | Flag(s) | Fill RGB | Meaning |
|---|---|---|---|
| **sourced** | `data` | function colour | measured and settled — a confirmed value |
| **fresh** | `fresh` | light grey `180,180,180` | real, sourced, but provisional (latest year(s), edge of record). **This is 2021.** Near-solid. |
| **estimated** | `interp`, `sparse` | mid grey `128,128,128` | filled/interpolated from surrounding real points |
| **reconstructed** | `reconstructed` | dark grey `80,80,80` | a distant stand-in / weak deep-history proxy |
| **absent** | `absent`, `clamp`, `immaterial` | black `0,0,0` | no data exists — structure only. **This is pre-1945 bonds.** |

`shared/confidence_tiers.csv`:
```
flag,          tier,          r,   g,   b
data,          sourced,       -1,  -1,  -1     # -1 = use the segment's function colour
fresh,         fresh,         180, 180, 180
interp,        estimated,     128, 128, 128
sparse,        estimated,     128, 128, 128
reconstructed, reconstructed, 80,  80,  80
clamp,         absent,        0,   0,   0
absent,        absent,        0,   0,   0
immaterial,    absent,        0,   0,   0
```

### The `fresh` flag — defined by a rule, not hand-tagged
A value is `fresh` when it is sourced but at the unsettled edge of its series:
```
fresh  iff  flag == data  AND  year >= series_max_year − FRESH_WINDOW   (FRESH_WINDOW default 2)
            for series whose latest vintages revise (GDP, Financial Accounts, most FRED macro)
```
Computed at build time from each series' own edge — nobody hand-flags it. This also fixes the
edge-of-record volatility case: a latest-year one-year window that cannot fill its trailing
statistics is `fresh` (real data at the boundary), **not** `sparse` (missing data in the middle).
`clamp` past the true series end remains `absent`/black — that is genuinely off the record, not
merely fresh.

**Resolution rule in the renderer:**
```
tier = confidence_tiers[segment.flag]
fill = segment_function_colour if tier == 'sourced' else tier.rgb
```
The segment keeps its width, taper and thickness in every tier — **only the fill changes.** A
low-confidence segment is still a full trapezoid of the right shape; it just stops claiming its
value is real.

### Why black-as-structure is correct, not a hack
The lowest tier and the structural role are the *same thing*: geometry carrying no data claim. A
segment before its birth year is `absent` → black, then at birth gains its function colour as real
data arrives. Emergence and confidence reinforce each other; do not special-case emergence.

### An all-structure limb STILL RENDERS (bug fix — the pre-1943 disappearance)
If **every** segment of a limb resolves `absent`, the limb must still be drawn — as a short black
scaffold-limb at minimum widths — **not skipped.** The renderer currently drops a limb with no
coloured segments, which is why the bond leg vanishes before 1945 (Fed Financial Accounts start
1945; earlier years have no reconciling source → all `absent`). That disappearance re-creates the
exact dishonesty black-as-structure exists to prevent: it implies bonds *did not exist* before
1943, when they existed and we simply lack a clean series.

Rule: a limb whose root chain is entirely `absent` renders its root chain in black at
`w_min`/`t_min`, so it reads as an honest black stub that gains colour in 1945 when data arrives.
This is almost certainly the true root of the historical "1944-only render" bug — it was never
about 1944 specifically, but about the pre-1945 wall; the earlier `render_limits` fix made 1945+
work while genuinely-empty pre-1945 years still collapsed.

### Two-ended by design — state it, don't smooth it
Deep history and the bleeding edge both drain away from full colour, for opposite reasons, and now
render differently. Early-century bodies are dark at the *limbs* (assets absent/untracked → black
at the bottom); present-day bodies are light-grey at the *edges* (assets tracked but unsettled →
`fresh` near the top). Across a century strip you see darkness migrate from structural-absence in
the limbs toward fresh-provisional near full colour. That is the model honestly showing it knows
the past's *existence* but not its detail, and the present's *values* but not their finality. Not
a defect to fix.

### The junction / grey-segment distinction
`junction` discs are `128,128,128` — the same value as the **estimated** tier. No collision: a
junction is *disc* geometry at a boundary; an estimated segment is a *trapezoid*. Shape
disambiguates. Keep junctions as-is.

### Multi-flag segments
A segment may carry more than one flag (e.g. `fresh,thin` or `sparse,thin`). Confidence tier is decided by the
**lowest** (darkest) confidence flag present, using precedence
`absent > reconstructed > estimated > fresh > sourced` (darkest wins). `thin` does not affect
colour (it is a thickness warning, handled elsewhere).

---

## 3. End-radius outputs (new)

Add two renderer outputs, per limb: the radius of the **first (proximal)** and **last (distal)**
segment of the limb's root chain.

| Output | Contents |
|---|---|
| `root_r_first` | radius (post-scale, model units) at the proximal end of the root chain's first segment — i.e. where the limb meets the torso |
| `root_r_last` | radius at the distal end of the root chain's last segment — the tip of the main axis (ignoring branches) |

Definition, to avoid ambiguity:
- these are **model-unit radii after `scale` and the I15 remap**, not the normalised 0–1 values —
  they are for downstream geometry (aligning a limb to a hip/shoulder socket, capping a tip), so
  they must be in the same units as the emitted Breps;
- **root chain only.** Branches have their own ends; if per-branch ends are needed later, add
  `branch_r_first`/`branch_r_last` as parallel lists keyed by `chain`. For now the request is the
  main axis, so emit just the two scalars.
- `root_r_first` uses the proximal segment's `top` radius (proximal = superior/at-torso per the
  orientation convention); `root_r_last` uses the distal segment's `bottom` radius. If the distal
  segment is `absent`/black-structure, walk inward to the last non-absent segment and flag it in
  `info` so the caller knows the tip is scaffolding.

These are pure outputs — nothing else consumes them inside the renderer.

---

## 4. Config summary

- `shared/colors.csv` — seven roles, RGBs from §1.
- `shared/segment_roles.csv` — assignments from §1.
- `shared/confidence_tiers.csv` — flag→tier→RGB from §2 (new file).
- No new renderer *inputs*; two new renderer *outputs* (`root_r_first`, `root_r_last`).

---

## 5. Acceptance checks

1. **Fixed points honoured.** `chest.heart` renders red `255,0,0`, `chest.labor` blue
   `0,144,173`, `head.crown` yellow `255,204,51` — when their flag is `data`.
2. **Adjacency.** In both the chest stack and the head stack, no two vertically adjacent segments
   share a function colour. Assert programmatically from `segment_roles.csv`.
3. **Confidence ramp is discrete and monotonic.** Exactly four fills ever appear
   (colour/128/80/0); no intermediate greys. Brighter = higher confidence.
4. **Pre-1953 head.** Resolve the head for 1948: `jaw` renders solid red (`data` from 1919),
   while `crown` and `neck` render black/structure (`clamp`/absent pre-1953/54) and `eyes` black
   (pre-1990). The deep-history body is visibly mostly-scaffolding — this is the whole point.
5. **Emergence turns colour on.** Render `bonds.agency_mbs` at 1969 (black, absent) and at a year
   well after its 1973 birth (blue, `data`). The finger goes from structure to colour.
6. **Junction vs proxy.** A `128,128,128` junction disc and a `128,128,128` proxy segment both
   render; confirm they are distinguishable by geometry (disc vs trapezoid) and both appear in the
   correct streams.
7. **Bond leg is now polychrome.** A modern bond leg shows purple/pink/yellow/blue by credit type,
   not monochrome — and a 1960 leg shows only the colours of the segments that then existed.
4b. **Fresh ≠ absent (the two darknesses).** A 2021 sourced-but-recent segment renders light
   grey `180,180,180` (`fresh`), NOT black. Pre-1945 bonds render black (`absent`). The two are
   visibly distinct — a reader can tell "unsettled recent" from "never existed."
4c. **All-structure limb renders.** The bond leg at 1939/1942 draws as a short black scaffold-limb
   at minimum widths — it does NOT disappear. At 1945 it gains colour. (Closes the pre-1943
   vanish and the historical 1944-only bug.)
8. **End radii.** `root_r_first` and `root_r_last` are positive model-unit values matching the
   proximal `top` and distal `bottom` radii of the rendered root chain; if the tip segment is
   absent, they reflect the last real segment and `info` says so.
