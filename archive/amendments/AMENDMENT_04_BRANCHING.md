# AMENDMENT 04 — branching limbs, and the generator / renderer split

Applies to limbs only. **The chest and head are frozen as built** — they are linear chains,
which is a degenerate tree, so the renderer below handles them unchanged. Do not rebuild them.

Two things here: the topology rules that let a limb branch, and the split of the pipeline into
a **limb generator** (numbers + structure) and a **renderer** (geometry).

---

## 1. Notation → geometry, in one rule

| Notation | Meaning | Geometry |
|---|---|---|
| **dash** — thin disc | subdivision: the child's volume comes *out of* the parent | stays on the **same axis**; a spacer disc between two segments |
| **circle** — sphere | branch: the child's volume is *new to the limb* | a **new axis** starts at the joint |

Which one applies is **derived, not asserted** (see `PART_BONDS.md` §4): if children sum to
the parent's former value it is a subdivision; if the limb total steps up by roughly the new
segment's size it is a branch. The reconciliation check already computes this.

**Anatomy is not a constraint.** Any number of axes may leave one joint. Five forearms from one
elbow is fine and expected — the taxonomy is the topology, and forcing it into human limb
structure would mean discarding segments. The figure being obviously non-anatomical is a
feature: it stops inviting anatomical over-reading.

---

## 2. I18 — frozen angular slots

**Each child is assigned an angular slot at birth, stored in the taxonomy, and never
recomputed.** This is the 3D analogue of I12 (frozen domains) and it exists for the same
reason.

```python
SLOT_COUNT = 12                          # fixed ring of slots, per joint
theta = slot_index * (360.0 / SLOT_COUNT)
```
**The subtle bug this prevents:** if the slot angle were `index * 360 / n_children`, then the
birth of a new child would rotate every existing branch on that frame, and two adjacent years
would be visually incomparable — precisely the failure I12 exists to stop, in a different
channel. `SLOT_COUNT` must be a constant, not a count of current children. Slots may sit empty;
that is correct.

Slot assignment: first child takes slot 0, each later birth takes the next free slot,
distributed to spread load (0, 6, 3, 9, 1, 7, …) rather than sequentially, so early topologies
are not lopsided. Record the assignment in the taxonomy at birth. Never reassign.

**Deterministic reference frame.** A branch direction is the parent axis rotated by
`branch_angle` about a slot-rotated perpendicular. The perpendicular must be derived
deterministically or slots drift between renders:
```python
ref = cross(d, Z) if abs(dot(d, Z)) < 0.9 else cross(d, X)   # d = parent axis, normalised
rot_axis  = rotate(ref, theta, d)
child_dir = rotate(d, branch_angle, rot_axis)
```

---

## 3. Chains, not raw trees

The generator flattens the tree so the renderer never walks a graph. An **axis** is a chain of
segments separated by dashes; a chain ends at a joint from which N new chains radiate.

Per segment the generator emits, alongside the §2.2 value fields:

| Field | Meaning |
|---|---|
| `chain` | chain id this segment belongs to |
| `index` | position within the chain, proximal → distal |
| `parent_chain` | chain this one branches from (`—` for the root chain) |
| `slot` | frozen angular slot (I18) |
| `depth` | branch depth from the root |
| `relation` | `subdivision` \| `branch` |
| `birth` | first material year |

Keys become paths: `bonds.corporate.hy`, not `bonds.hy`.

**Absent segments keep stable arity.** Every key is always emitted. Pre-birth segments carry
`level = None`, flag `absent` (or `immaterial` — existed but below the materiality threshold),
and `top = bottom = thickness = 0`. The I15 minimum-width floor **must not apply to them**, or
the clamp will render nonexistent assets as visible stubs. The thickness allocator's `n` counts
*present* segments only, so as segments are born every existing one gets thinner — correct, and
meaningful: the limb subdivides as the market matures.

---

> **Refined by `AMENDMENT_04a_BRANCH_CONTROLS.md`:** branch length is per-chain with
> `branch_len_factor` and `depth_falloff`; placement gains `phase` and `spread`. Read 04a with
> this section — implement them together. **Implemented** (01_MILESTONES follow-up): see that
> file's own status note for what shipped vs what 04a assumed already existed (`equalize_tips`).

## 4. Length budget

Segment lengths come from the thickness allocation (I13, Amendment 02) applied **per chain**.

`equalize_tips` (toggle, default **off**): when on, each terminal chain is scaled so every
root-to-tip path reaches the same total length and the limb occupies a sphere of fixed radius —
I3 carried into 3D, with the pleasant property that a heavily subdivided path packs more
segments into the same length, so finer taxonomy *looks* finer. When off, tips land at their
natural allocated lengths.

Recommendation: **build with it off, compare, then decide.** Equalisation is elegant but it
distorts the thickness channel on terminal chains, and it is not obvious in advance which
matters more. Do not mandate it before seeing a real bond limb.

---

## 5. The split: generator and renderer

**`parts/bonds/part_bonds_gh.py` — LIMB GENERATOR.** A resolver, exactly as the chest and head
are: emits `keys`, `values`, `flags`, `segments`, plus the §3 topology fields and `json`. No
geometry. Reads `part_bonds.csv`, `domains.csv`, `sigma_tables.csv`, `events.csv`,
`taxonomy_bonds.csv`.

**`render/body_renderer_gh.py` — RENDERER.** Part-agnostic; decodes topology into geometry. A
linear chain is a degenerate tree, so the same component renders the chest and head without
modification.

### Renderer inputs

| Input | Default | Purpose |
|---|---|---|
| `keys`, `values`, `topology` | — | generator output |
| `plane` | World XY | base frame |
| `scale` | 200 | radial scale (chest 200, head 150 in the reference renders) |
| `length` | 150 | total axial extent (chest 150, head 50) |
| `branch_angle` | 30° | divergence of a child axis from its parent |
| `joint_factor` | 1.15 | sphere radius as a multiple of the local segment radius |
| `joint_r_min` / `joint_r_max` | 1.5 / 12 | absolute model-unit bounds on sphere radius |
| `spacer_t` | 1.2 | dash thickness (model units) |
| `spacer_overhang` | 1.18 | dash radius as a multiple of the adjacent segment radius |
| `seg_r_min` / `seg_r_max` | 0.8 / — | absolute model-unit floor after scaling |
| `lock_length` | false | rescale segments so markers do not extend total length |
| `equalize_tips` | false | §4 |

Every marker dimension is independently adjustable — that is the point of the split. Tune
visibility without touching the data pipeline.

> **Post-build deviation (patch_04 follow-up, by direct instruction):** the shipped
> `render/body_renderer_gh.py` splits the single `breps` output below into `leg_segments`
> (root-chain frustums) / `branches` (all other frustums) / `joints` / `spacers`, adds a
> `hip_plane` output (the limb's own base attachment point/axis, for orienting it against
> whatever it attaches to), and replaces `spacer_overhang` (multiplicative) with
> `spacer_offset` (additive: `r_spacer = r1 + spacer_offset`) so the spacer's flare is a
> constant step regardless of the local segment radius, not a scale of it. `keys`/
> `colors`/`planes`/`flags` stay parallel to `leg_segments + branches` concatenated in
> that order. Kept here rather than rewritten below so this section still describes what
> the amendment originally specified.

### Renderer outputs

`breps` · `keys` (parallel to `breps`) · `colors` · `planes` (per segment, for labelling) ·
`flags` · **`data_fraction`**.

`data_fraction` is the share of total axial extent occupied by segments rather than by markers.
It must be an output, not a hidden constant: if joints and spacers are turned up for legibility
until they occupy 40 % of the limb, the reader deserves to know the data is compressed into the
remaining 60 %. Warn above ~0.35 marker share.

### Geometry construction

**Segment — a frustum of revolution.** The generator's `top` and `bottom` are half-widths, i.e.
radii. Most robust route in RhinoCommon:
```python
c0 = Rhino.Geometry.Circle(plane_bottom, r_bottom)
c1 = Rhino.Geometry.Circle(plane_top,    r_top)
brep = Rhino.Geometry.Brep.CreateFromLoft(
           [c0.ToNurbsCurve(), c1.ToNurbsCurve()], Point3d.Unset, Point3d.Unset,
           Rhino.Geometry.LoftType.Straight, False)[0]
brep = brep.CapPlanarHoles(tol)
```
Alternative: build the half-trapezoid profile polyline and `RevSurface.Create` about the axis —
equivalent, and preferable if you later want non-linear profiles.

**Joint — sphere.** `Sphere(joint_point, r_joint).ToBrep()`, with
`r_joint = clamp(joint_factor * r_local, joint_r_min, joint_r_max)`.

**Spacer — thin cylinder.** `Cylinder(Circle(plane, r_seg * spacer_overhang), spacer_t)
.ToBrep(True, True)`. The overhang is what makes a dash read as a flange rather than as another
segment.

**Degenerate guards.** Skip any segment whose flag is `absent` or `immaterial`. Skip zero-length
and zero-radius geometry rather than emitting invalid Breps. Assert every returned Brep
`IsValid` and report the key of any that is not — a silent null in a Brep list is very hard to
trace back to a segment later.

---

## 6. Viewpoint dependence — a real new cost

3D introduces occlusion: what is legible now depends on where the camera is. This is the same
class of problem as the per-part scale that caused a misread earlier — information present in
the render but absent from the numbers.

Mitigations, both required:
- **`camera` joins `window` and `render` as mandatory snapshot metadata** (master spec §3.1).
- **Fix a canonical viewing angle per body** and record it, so strips stay comparable frame to
  frame. A strip rendered from drifting viewpoints is not a strip.

---

## 7. Acceptance checks

1. **Slot stability.** Render the limb at a year before and after a branch birth. Every
   pre-existing branch must occupy the *same* angular position in both. This is the I18 test —
   it fails loudly if `SLOT_COUNT` was replaced by a child count.
2. **Absent segments are invisible.** No Brep is produced for a pre-birth segment, and no
   minimum-width stub appears.
3. **Arity is stable.** `len(keys)` is identical for every year; only flags and values change.
4. **Marker budget is honest.** `data_fraction` responds to `spacer_t` and `joint_factor`, and
   the warning fires above 0.35.
5. **Chest regression.** The renderer, fed the existing chest generator output, reproduces the
   current chest render. A degenerate tree must render as it did before this amendment.
6. **Determinism.** Two runs with identical inputs produce identical geometry — no drift from
   the reference-frame derivation in §2.
