# AMENDMENT 05 — colour

> **Status: colour TABLE superseded by `AMENDMENT_06_PALETTE_CONFIDENCE.md`** (exact RGBs
> below, and the strict one-function-one-colour rule / all-bonds-is-leverage monochrome
> reading, are no longer what's built). Everything else here — the conditional grey-junction
> geometry (§4), `MATERIAL_MIN`/`CONTEST_MAX`, the separate extent budget, the
> `segment_roles.csv` mechanism itself — is unchanged and still exactly as specified below.
> Read this section for the *mechanism*; read Amendment 06 for the *current* colour
> assignments and RGB values.

Applies to `render/body_renderer_gh.py` and `shared/colors.csv`. Colour is renderer-side; the
generators do not change. Overrides the palette notes in `MARKET_BODY.md` §2.6 and the
grandfathered chest hues.

---

## 1. One rule: colour = economic function, fixed value

A segment's colour is determined by **what economic function it performs**, not by which body
part it lives in. The same function is the same colour on every body. This is what lets seven
colours cover an unbounded number of segments, current and future — you never invent a colour,
you ask what the segment *does*.

**Values are fixed. There is no lighter/darker.** A segment is exactly its function's colour,
full stop. The value-encodes-age idea from Amendment 04 §is withdrawn — emergence is carried
by topology (a new axis, a circle joint), not by shade. Do not tint, fade, or lighten a
segment for any reason.

---

## 2. The palette

Seven roles. Store in `shared/colors.csv` as `role, r, g, b` and resolve every segment through
it — no hex literals anywhere in the renderer.

| Role | Colour | RGB | Function it marks |
|---|---|---|---|
| `activity` | yellow | 237, 185, 60 | real activity — labour, output, commodities as input cost |
| `money` | blue | 59, 139, 212 | money & claims — liquidity, **labour**, equity (residual claim) |
| `pump` | pink | 212, 83, 126 | rate-of-feeling — money creation, sentiment |
| `risk` | red | 226, 75, 74 | price of risk — policy rate, credit stress, inflation, **money creation's heart** |
| `leverage` | violet | 127, 119, 221 | leverage & obligation — every debt claim |
| `junction` | grey | 136, 135, 128 | a live boundary between two subdivisions (§4) |
| `structure` | black | 44, 44, 42 | axis, joints, outlines — carries no value |

**Corrections applied from the draft scheme:** labour is **blue** (`money`), not yellow. The
chest heart is **red** (`risk`), not pink. Everything else stands.

---

## 3. Segment → role assignment (all parts)

The renderer maps each segment key to a role via `shared/segment_roles.csv`
(`key, role`). Build it from this table. Keys use the path form from Amendment 04.

### Built parts (frozen data; colour only)

| Segment | Role | Colour |
|---|---|---|
| `chest.labor` | `money` | blue |
| `chest.shoulders` | `money` | blue |
| `chest.heart` | `risk` | red |
| `chest.waist` | `risk` | red |
| `chest.hips` | `leverage` | violet |
| `head.crown` | `risk` | red |
| `head.eyes` | `pump` | pink |
| `head.jaw` | `risk` | red |
| `head.neck` | `leverage` | violet |

Note the chest now carries two blue segments (labor, shoulders) adjacent, and two red
(heart, waist) adjacent. Position and the junction/spacer between them disambiguate; colour
alone no longer separates every neighbour, and that is fine — colour marks function, geometry
marks identity.

### Bond limb (building)

| Segment | Role | Colour |
|---|---|---|
| `bonds.*` (all) | `leverage` | violet |

The entire bond leg is violet — it *is* leverage. Segments are told apart by axis, position,
and junctions, never by hue. This is the cleanest test of the scheme: a monochrome limb whose
structure is still fully legible proves that colour and identity are correctly separated.

### Not-yet-built parts (assign now so they inherit cleanly)

| Future segment | Role | Colour | Why |
|---|---|---|---|
| `equities.*` | `money` | blue | equity is the residual ownership claim — the most money-like asset |
| `commodities.*` | `activity` | yellow | commodities flow through the body as input cost, not stored wealth — the colour encodes the width caveat |
| `commodities.gold` | `money` | blue | **exception** — gold behaves monetarily, not as an input cost; if it is routed to a limb it is blue, not yellow (open decision in `MARKET_BODY.md` §8) |
| `realestate.*` | `leverage` | violet | real-estate value is dominated by its mortgage claim; it reads as leverage |
| `realestate.reits` | `money` | blue | **exception** — REITs are traded equity claims, not the underlying property |

These are advisory defaults. When each limb is specced, confirm the role per segment; the rule
(ask what function it performs) is what's authoritative, not the row.

---

## 4. Grey junctions — conditional, and a reading

A junction (grey disc/spacer) renders **only when a split is live**. It is not a default
separator. The renderer decides per boundary, per year:

```
render a junction between two sibling subdivisions IFF:
    both siblings are present (not absent/immaterial), AND
    both are material (each ≥ MATERIAL_MIN of the parent, default 0.10), AND
    the boundary is contested (|share_a − share_b| < CONTEST_MAX, default 0.85)
```
A trivial or lopsided split renders **no grey** — the two subdivisions sit directly adjacent.
This keeps grey meaningful: its presence says "there is a real contest here."

When a junction renders, it carries two values (this is why it exists — a valueless separator
would be redundant):

| Channel | Encodes | Geometry |
|---|---|---|
| **thickness** | size of the contested boundary — how much volume sits at this split | disc height, `T_JUNC_MIN … T_JUNC_MAX` |
| **offset** | which sibling is winning — signed share momentum over the window | disc shifts axially toward the growing sibling, `± OFFSET_MAX` |

```
junction_thickness = T_JUNC_MIN + min(share_a, share_b)/0.5 · (T_JUNC_MAX − T_JUNC_MIN)
junction_offset    = clamp(OFFSET_MAX · sigma(share_a − share_b), −OFFSET_MAX, OFFSET_MAX)
```
`sigma(...)` is the window-matched z-score (I11) of the *share difference's* change — so the
junction drifts toward whichever sibling gained share, scaled by how unusual the shift is. A
bond leg in 1960 shows almost no grey; by 1985, high-yield splitting from investment-grade
grows a fat, drifting junction. You watch the market's structure become contested.

Junctions draw from a **separate extent budget** — they must not participate in the segment
thickness allocation (I13), or every junction steals from the data. Track them in
`data_fraction` (Amendment 04 §5) alongside joints and spacers.

`structure` (black) is the one element exempt from "separators must mean something": the axis
and joints are the coordinate system, not a reading.

---

## 5. Config

`shared/colors.csv` — `role, r, g, b` (§2).
`shared/segment_roles.csv` — `key, role` (§3).
Renderer constants: `MATERIAL_MIN 0.10 · CONTEST_MAX 0.85 · T_JUNC_MIN · T_JUNC_MAX ·
OFFSET_MAX`, all adjustable for visibility like every other marker dimension (Amendment 04 §5).

Resolve colour: `role = segment_roles[key]; rgb = colors[role]`. A key with no role entry is a
build error — fail loudly, do not default to black.

---

## 6. Acceptance checks

1. **Fixed values.** Sample any segment's colour across all years — identical RGB every frame.
   No shade variation exists anywhere.
2. **Function consistency.** `chest.shoulders` and `equities.total` return the same blue.
   `chest.heart`, `chest.waist`, `head.crown`, `head.jaw` all return the same red.
3. **Monochrome limb legible.** The all-violet bond leg is fully readable — segments
   distinguished by position and junctions, not colour.
4. **Junction discipline.** In a year with a lopsided split, no grey renders. In a contested
   year, grey renders with non-zero thickness and an offset toward the gaining side.
5. **No hex literals.** Every colour resolves through `colors.csv`; grep the renderer for hex —
   none outside the CSV loader.
6. **Missing role fails loud.** A segment key absent from `segment_roles.csv` raises, not
   defaults.
