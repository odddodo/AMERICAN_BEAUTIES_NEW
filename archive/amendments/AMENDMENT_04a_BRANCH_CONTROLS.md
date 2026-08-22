# AMENDMENT 04a — branch length & placement controls

> **Status: implemented** (01_MILESTONES follow-up, this session). All 5 inputs and all 6
> acceptance checks (§4, checks 7-12) landed in `lib/render3d.py` + `render/body_renderer_gh.py`
> and pass in `scripts/validate.py`. One assumption in this file did not hold: §1's
> "Interaction with `equalize_tips`" clause presumes that toggle exists in the renderer — it was
> only ever specced in `AMENDMENT_04_BRANCHING.md` (§4/§5 tables), never actually built. Since it
> is always effectively "off" (doesn't exist), the falloff factors apply unconditionally; there
> is nothing for them to defer to. See `01_MILESTONES/CONFLICTS.md` for this and other findings
> from reviewing the milestone package this amendment shipped alongside.

Edits `render/body_renderer_gh.py` only. Refines two behaviours in Amendment 04 (§2 placement,
§4 length). The generator, the taxonomy, and the frozen slots are unchanged — these are pure
render-time controls. Implement all of it in one pass.

**Two problems being fixed.**
1. Branches render as full-limb-length cylinders — a child chain is inheriting the trunk's
   total `length` instead of computing its own.
2. Branch placement around the joint is hard to control and inconsistent frame to frame.

---

## 1. Branch length — per chain, not inherited

A branch is a **chain**; its length is the sum of its own segments' allocated extents
(Amendment 04 §4), not the trunk's scalar `length`. Compute it per chain, then apply two
authoring knobs.

```python
# per chain, at build time
base_len   = sum(seg.extent for seg in chain.segments)     # its own allocation, not the trunk's
chain_len  = base_len * BRANCH_LEN_FACTOR * (DEPTH_FALLOFF ** chain.depth)
# root chain has depth 0 → unaffected; deeper chains shrink
```
- `BRANCH_LEN_FACTOR` (default **0.6**) — global multiplier so child chains read shorter than
  the trunk without per-branch tuning. The **root chain is exempt** (depth 0, and do not apply
  the factor to it — the trunk keeps its full `length`).
- `DEPTH_FALLOFF` (default **0.85**) — each level deeper multiplies again, so a toe off a finger
  is shorter than the finger. `depth` is the taxonomy field from Amendment 04 §3.

The slight taper you see on a branch is **correct** — it is the segment's `top`/`bottom` radii,
not a length artifact. Only the length was wrong. Do not remove the taper.

Interaction with `equalize_tips` (Amendment 04 §4): when `equalize_tips` is **on**, it overrides
`BRANCH_LEN_FACTOR`/`DEPTH_FALLOFF` for terminal chains (equal root-to-tip path length is the
whole point of that mode). Apply the falloff factors only when `equalize_tips` is off. Document
which is active in the info output.

---

## 2. Branch placement — phase and spread

Replace the fixed `theta = slot * (360 / SLOT_COUNT)` with a two-parameter model. **The frozen
slot integer (I18) stays the branch's identity; `phase` and `spread` are render-time transforms
applied on top.** This is what keeps placement comparable across frames.

```python
theta(child) = PHASE + SPREAD * (child.slot / SLOT_COUNT) * 360.0
```

- `PHASE` (default **0°**) — rotates the entire ring around the limb axis. One global angle;
  turning it turns every branch together, preserving order. Use it to orient the fan toward the
  canonical camera (Amendment 04 §6).
- `SPREAD` (default **0.6**) — interpolates placement, it is **not** a mode:
  - at `0.0`, the slot term multiplies out and every branch collapses onto `PHASE` (clustered at
    one angle);
  - at `1.0`, each branch sits at its full frozen-slot angle (evenly distributed);
  - between, it morphs smoothly — "fan slightly open."

**Why this is safe.** `child.slot` never changes, so all branches are transformed by the *same*
function of a fixed integer. Their order and relative spacing are therefore preserved at every
`PHASE`/`SPREAD` setting — you can open and close the fan across a strip and branches never cross
or renumber. **Do not** compute the angle from the current child count (`slot / n_children`) —
that reshuffles the ring on every birth and breaks frame comparability, the exact failure I18
exists to prevent.

`theta` then feeds the existing deterministic reference-frame math from Amendment 04 §2
unchanged — `branch_angle` is still the tilt away from the parent axis; `theta` is where around
the ring that tilt points:
```python
ref       = cross(d, Z) if abs(dot(d, Z)) < 0.9 else cross(d, X)   # d = parent axis, normalised
rot_axis  = rotate(ref, theta, d)                                  # theta from the model above
child_dir = rotate(d, branch_angle, rot_axis)
```

### Collapse tie-break
At `SPREAD = 0` all branches share one angle and fully occlude. Add a small per-slot epsilon so a
collapsed joint still reveals that it *has* multiple branches:
```python
EPS_DEG = 2.0
theta(child) = PHASE + SPREAD * (child.slot / SLOT_COUNT) * 360.0 + child.slot * EPS_DEG * (1 - SPREAD)
```
The epsilon term fades to zero as `SPREAD → 1` (so it never disturbs the distributed layout) and
is maximal at `SPREAD = 0` (so a clustered joint fans by a couple of degrees rather than becoming
a single occluded stick). `EPS_DEG` default **2.0**, exposed as an input.

---

## 3. New renderer inputs (add to the Amendment 04 §5 table)

| Input | Default | Purpose |
|---|---|---|
| `branch_len_factor` | 0.6 | child-chain length multiplier (root exempt) |
| `depth_falloff` | 0.85 | additional shrink per branch depth |
| `phase` | 0° | rotation of the whole branch ring around the limb axis |
| `spread` | 0.6 | 0 = clustered at `phase`, 1 = evenly distributed |
| `eps_deg` | 2.0 | per-slot separation that only bites near `spread = 0` |

All five are pure render controls — none touch the generator, the CSV, or the taxonomy. Every
one is independently adjustable for visibility, consistent with the rest of the renderer's marker
controls.

---

## 4. Acceptance checks (add to Amendment 04 §7)

7. **Branch length is independent.** A single-segment branch is visibly shorter than the trunk,
   and its length responds to `branch_len_factor`. It must **not** equal the trunk length.
8. **Depth falloff.** A toe (depth 2) is shorter than the finger it hangs off (depth 1), which is
   shorter than the trunk — with `equalize_tips` off.
9. **Slot stability under the new controls.** Render a pre- and post-birth frame at
   `spread = 0.5`. Every pre-existing branch holds its relative angular position. This proves
   `phase`/`spread` did not reintroduce the child-count bug (the strongest test here).
10. **Spread endpoints.** At `spread = 0` all branches cluster near `phase` (fanned only by
    `eps_deg`); at `spread = 1` they are evenly distributed. Sweeping `spread` moves them
    monotonically between, with no crossings.
11. **Phase is rigid rotation.** Changing `phase` rotates all branches by the same angle; their
    order and spacing are unchanged.
12. **Root unaffected.** The trunk chain's length and axis are identical before and after this
    amendment — regression against the current bond render.
