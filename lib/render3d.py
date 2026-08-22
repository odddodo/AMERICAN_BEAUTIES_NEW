# -*- coding: utf-8 -*-
"""
render3d.py -- shared, part-agnostic 3D geometry math for a branching limb
(AMENDMENT_04_BRANCHING.md Sec 5). Pure Python, no RhinoCommon -- fully testable without
Rhino (see scripts/validate.py), same split as lib/render.py (the old 2D polyline math)
and lib/bodylib.py (the resolver engine). render/body_renderer_gh.py wraps this with
Brep/Sphere/Cylinder construction only.

A linear chain (chest, head -- no topology output at all) is a degenerate tree with one
chain and no branches; this module treats that as the default when `chain`/`slot`/etc
aren't supplied, so the same code path draws chest/head and any future limb.

GHPython-compatible: no f-strings, no walrus operator.
"""
import math as _math

SLOT_COUNT = 12   # fixed ring of slots per joint (I18) -- constant, never n_children


def group_by_segment(keys, values, part, segments, flags=None):
    """keys/values (a resolver's raw output) + explicit `segments` list -> {segment:
    {field: value}}. Looks up exact 'part.segment.field' keys rather than parsing tokens
    off the key string, because a segment name can itself contain dots (e.g.
    'treasuries.nominal'), which a naive split-on-dot parser would mis-slice.

    `flag` is NOT part of keys/values -- a resolver emits it as a separate `flags` list
    parallel to `segments` (one per segment, not one per field), so it has to be merged
    in here explicitly rather than looked up like the other fields. Passing `flags=None`
    (chest/head call sites that don't check for absence) leaves 'flag' unset per segment,
    same as before this was added."""
    kv = dict(zip(keys, values))
    fields = {}
    for i, seg in enumerate(segments):
        f = {}
        for field in ("level", "sigma", "top", "bottom", "thickness"):
            k = part + "." + seg + "." + field
            if k in kv:
                f[field] = kv[k]
        if flags is not None and i < len(flags):
            f["flag"] = flags[i]
        fields[seg] = f
    return fields


def part_of(keys):
    """-> the '<part>' prefix shared by every key (they all start with it)."""
    return keys[0].split(".")[0] if keys else ""


def default_topology(segments):
    """Degenerate single-chain topology for a part with no branching output (chest,
    head): one chain named 'root', segments in the given order, no branches."""
    return dict((seg, {"chain": "root", "index": i, "parent_chain": "", "parent_seg": "",
                        "slot": -1, "depth": 0, "relation": "subdivision"})
                for i, seg in enumerate(segments))


def slot_angle(slot, phase=0.0, spread=0.6, eps_deg=2.0):
    """-> degrees. AMENDMENT_04a_BRANCH_CONTROLS.md Sec 2 (supersedes the old fixed I18
    formula, theta = slot*(360/SLOT_COUNT)):
        theta = phase + spread*(slot/SLOT_COUNT)*360 + slot*eps_deg*(1-spread)
    `slot` is still the FROZEN taxonomy integer (I18) -- never a child count; only how it
    maps to an angle changed. At spread=1, phase=0, eps_deg=0 this reduces exactly to the
    original I18 formula (every branch at its full frozen-slot angle, evenly distributed).
    At spread=0 every branch collapses onto `phase`; the eps_deg term adds a small per-slot
    fan so a collapsed joint still visibly has multiple branches -- it fades to 0 as
    spread->1 (never disturbing the distributed layout) and is maximal at spread=0."""
    s = slot % SLOT_COUNT
    return phase + spread * s * (360.0 / SLOT_COUNT) + s * eps_deg * (1.0 - spread)


def _norm(v):
    n = _math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    return (v[0] / n, v[1] / n, v[2] / n) if n > 1e-12 else (0.0, 0.0, 1.0)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def _scale(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def _rotate(v, degrees, axis):
    """Rotate 3-vector `v` by `degrees` about unit `axis` (Rodrigues' formula)."""
    axis = _norm(axis)
    t = _math.radians(degrees)
    c, s = _math.cos(t), _math.sin(t)
    kxv = _cross(axis, v)
    kdv = _dot(axis, v)
    return _add(_add(_scale(v, c), _scale(kxv, s)), _scale(axis, kdv * (1 - c)))


def branch_direction(parent_dir, slot, branch_angle, phase=0.0, spread=0.6, eps_deg=2.0):
    """AMENDMENT_04_BRANCHING.md Sec 2's deterministic reference frame -- the exact
    formula, so slots never drift between renders:
        ref = cross(d, Z) if abs(dot(d, Z)) < 0.9 else cross(d, X)
        rot_axis  = rotate(ref, theta, d)
        child_dir = rotate(d, branch_angle, rot_axis)
    `theta` comes from slot_angle() (AMENDMENT_04a_BRANCH_CONTROLS.md Sec 2) -- phase
    rotates the whole ring, spread interpolates between clustered (0) and the original
    fully-distributed I18 layout (1). `slot` itself never changes; only where it maps to
    stays deterministic per (slot, phase, spread, eps_deg), so re-rendering the same
    inputs never drifts.
    """
    d = _norm(parent_dir)
    Z, X = (0.0, 0.0, 1.0), (1.0, 0.0, 0.0)
    ref = _cross(d, Z) if abs(_dot(d, Z)) < 0.9 else _cross(d, X)
    theta = slot_angle(slot, phase, spread, eps_deg)
    rot_axis = _rotate(_norm(ref), theta, d)
    return _norm(_rotate(d, branch_angle, rot_axis))


def build_chains(fields, topology, segments):
    """-> {chain_id: [seg, seg, ...]} each ordered by `index`, PRESENT, NON-AGGREGATE
    segments only (absent/immaterial segments are dropped from the geometry entirely --
    Sec 3's "skip any segment whose flag is absent or immaterial", Sec 7 check 2).

    TASKS_BONDS_STRUCTURAL.md Task 1c: a segment whose topology carries `aggregate:
    True` (an organisational node like bonds.treasuries -- present for resolution and
    reconciliation, but not a rendered leaf) is skipped here too, regardless of its
    flag. Otherwise an aggregate and its own children would both draw, double-counting
    the limb's apparent volume."""
    chains = {}
    for seg in segments:
        f = fields.get(seg, {})
        flag = f.get("flag", "")
        if "absent" in flag or "immaterial" in flag:
            continue
        t = topology.get(seg, {"chain": "root", "index": 0})
        if t.get("aggregate"):
            continue
        chains.setdefault(t["chain"], []).append((t.get("index", 0), seg))
    for cid in chains:
        chains[cid].sort()
        chains[cid] = [seg for _, seg in chains[cid]]
    return chains


def _chain_order(chains, topology):
    """Topological order: a chain before any chain that branches from it. Root(s) --
    parent_chain=="" or missing -- first."""
    parent_of_chain = {}
    for seg, t in topology.items():
        c = t.get("chain")
        if c not in parent_of_chain:
            parent_of_chain[c] = t.get("parent_chain", "")
    order = []
    seen = set()

    def visit(cid):
        if cid in seen or cid not in chains:
            return
        p = parent_of_chain.get(cid, "")
        if p and p not in seen:
            visit(p)
        seen.add(cid)
        order.append(cid)

    for cid in chains:
        visit(cid)
    return order


def _subdivision_boundary(topo, prev_seg, seg):
    """AMENDMENT_05_PALETTE.md Sec 4: a "sibling subdivision" boundary is a genuine
    taxonomy parent-child split -- `seg`'s own `parent_seg` is specifically the segment
    immediately before it in the same chain (e.g. treasuries.tips's parent_seg is
    treasuries.nominal) -- NOT just "any two segments that happen to be dash-adjacent in
    the same chain" (e.g. agency_debt/municipals share a chain but neither is the other's
    taxonomy parent; no shared total to split, so no junction candidate there)."""
    return topo.get(seg, {}).get("parent_seg", "") == prev_seg


def _junction_test(fields, prev_seg, seg, material_min, contest_max):
    """-> (is_junction, share_a, share_b) from each sibling's raw `level` (volume), not
    its normalised top/bottom width -- Sec 4's share is about "how much volume sits at
    this split", which is a level-space question. Requires both levels present and their
    sum positive (a subdivision pair with either side unresolved cannot be judged
    material/contested, so it's never a junction -- ordinary spacer instead)."""
    level_a = fields.get(prev_seg, {}).get("level")
    level_b = fields.get(seg, {}).get("level")
    if level_a is None or level_b is None or (level_a + level_b) <= 0:
        return False, None, None
    share_a = level_a / (level_a + level_b)
    share_b = 1.0 - share_a
    material_ok = share_a >= material_min and share_b >= material_min
    contest_ok = abs(share_a - share_b) < contest_max
    return (material_ok and contest_ok), share_a, share_b


def compute_geometry(keys, values, segments, flags=None, topology=None, scale=200.0, length=150.0,
                      branch_angle=30.0, joint_factor=1.15, joint_r_min=1.5, joint_r_max=12.0,
                      spacer_t=1.2, spacer_offset=3.0, seg_r_min=0.8, seg_r_max=None,
                      branch_len_factor=0.6, depth_falloff=0.85, phase=0.0, spread=0.6,
                      eps_deg=2.0, material_min=0.10, contest_max=0.85, t_junc_min=1.0,
                      t_junc_max=6.0, offset_max=8.0, base_point=(0.0, 0.0, 0.0),
                      base_dir=(0.0, 0.0, 1.0)):
    """-> dict with 'segments' (list of frustum specs), 'joints' (list of sphere specs),
    'spacers' (list of cylinder specs), 'axial_fraction' (float), 'root_chains' (set of
    chain ids with no parent_chain -- the trunk/"leg" chain(s), so a caller can split
    trunk segments from branch segments without hardcoding a chain-id string), and
    'base_point'/'base_dir' (the whole limb's own attachment point and axis -- e.g. for a
    caller to build a "hip joint" orientation plane one level up the tree; this module
    has no opinion on what it attaches to).

    A frustum spec: {'key','chain','p0','r0','p1','r1'} (bottom point+radius, top
    point+radius -- 'bottom'/'top' here meaning proximal/distal along the chain, matching
    the generator's own top=proximal/bottom=distal convention. NOT vertical up/down as in
    the chest/head 2D renderer.) 'chain' is the segment's own chain id -- test membership
    in 'root_chains' to split trunk vs branch segments.
    A joint spec: {'point','radius'}. A spacer spec: {'point','radius','axis','height',
    'role'} -- 'role' is 'structure' (an ordinary dash) or 'junction' (AMENDMENT_05_
    PALETTE.md Sec 4: a contested, material sibling-subdivision boundary). A junction's
    'height' is `t_junc_min..t_junc_max` (not the plain `spacer_t`) and its 'point' is
    shifted along the chain axis by a signed offset toward the gaining sibling -- see
    `_junction_test()`. This changes that boundary's actual axial cost (its dash height
    feeds `available`/`marker_axial` same as any spacer), so a contested split can make
    its chain's segments render very slightly shorter than an uncontested one, by design
    (the junction disc is real axial "space", exactly like an ordinary spacer).

    `spacer_offset` is ADDITIVE, not multiplicative: r_spacer = max(r1, seg_r_min) +
    spacer_offset, a fixed model-unit step-out from the locally adjoining segment's own
    radius (same absolute-unit convention as joint_r_min/seg_r_min). An earlier version
    used a multiplicative `spacer_overhang` (r1 * factor), which made the spacer's flare
    grow or shrink with the local segment radius -- inconsistent across segments of very
    different width. A fixed additive offset stays a constant, deliberate "step" size
    regardless of the local radius.

    `flags`: a resolver's `flags` output, parallel to `segments` -- REQUIRED to skip
    absent/immaterial segments correctly (Sec 3/Sec 7 check 2). Without it every segment
    is treated as present, which is wrong for any part with emergence (bonds; chest/head
    never have an absent segment, so omitting it there is harmless, not just convenient).

    AMENDMENT_04a_BRANCH_CONTROLS.md: `branch_len_factor`/`depth_falloff` shrink a
    branch chain's own length budget (NOT its spacers/joints, which stay absolute-size
    markers) so a branch no longer inherits the trunk's full `length` -- the root chain
    (in `root_chains`) is exempt, always at factor 1.0. `phase`/`spread`/`eps_deg`
    reparametrise the branch ring angle (see `slot_angle()`) -- `child.slot` itself is
    still the frozen I18 identity; these only change where it maps to on the ring.
    `equalize_tips`/`lock_length` (AMENDMENT_04_BRANCHING.md Sec 4/5) were only ever
    specced, never implemented in this renderer, so there is nothing here for the
    falloff to defer to -- it always applies.

    AMENDMENT_05_PALETTE.md Sec 4: `material_min`/`contest_max` gate whether a genuine
    taxonomy subdivision boundary (see `_subdivision_boundary()`) renders as a 'junction'
    (contested) or an ordinary 'structure' spacer (lopsided or not a subdivision
    boundary at all -- e.g. agency_debt/municipals are dash-adjacent but neither is the
    other's taxonomy parent, so that boundary can never be a junction candidate).
    `t_junc_min`/`t_junc_max` bound a junction's disc height (in place of `spacer_t`
    at that one boundary); `offset_max` bounds how far its centre shifts toward the
    gaining sibling. The offset direction/magnitude uses each sibling's OWN already-
    computed window-matched `sigma` (I11) as a practical proxy for "share momentum" --
    `clamp(sigma_b - sigma_a, -3, 3) / 3 * offset_max` -- rather than computing a new,
    separate sigma table for the share-difference series itself (which the amendment's
    prose describes but which this generator's data pipeline has no ready access to at
    render time: only the two already-resolved per-segment sigmas are available here,
    not each side's full historical series). Documented deviation, not silently guessed.

    Everything here is plain-Python and pure -- no Rhino calls, no side effects, so it is
    exactly as testable as bodylib.py's resolver math."""
    part = part_of(keys)
    fields = group_by_segment(keys, values, part, segments, flags)
    topo = topology if topology else default_topology(segments)

    chains = build_chains(fields, topo, segments)
    order = _chain_order(chains, topo)

    # AMENDMENT_06_PALETTE_CONFIDENCE.md Sec 2 "An all-structure limb STILL RENDERS": if
    # every segment that would belong to a root/trunk chain is absent this year,
    # build_chains() drops that chain entirely -- the whole limb vanishes rather than
    # reading as "exists, unmeasured." This is the real root of the historical
    # "bond leg renders only at 1944" report: not year-specific, but any year where the
    # root chain is 100% absent (pre-1945, before any reconciling bond source exists).
    # Fix: synthesise ONE minimal black scaffold segment per missing root chain, at
    # seg_r_min, spanning that chain's normal full length, flagged 'absent' -- an honest
    # "this exists, we cannot measure it" stub, not a fabricated data value (no `level`,
    # no real width/taper; the existing seg_r_min floor and thickness=1.0 do the rest via
    # the SAME per-segment loop below, unmodified). It flows through exactly like a real
    # segment except `flags=None`-free code below, which is why the caller checks for
    # `f.get("scaffold")` (see render/body_renderer_gh.py) before doing a segment_roles.csv
    # lookup -- a scaffold has no assigned function role and must not be asked for one.
    # TASKS_BONDS_STRUCTURAL.md Task 1c: an aggregate node (bonds.treasuries etc.) can
    # own its own placeholder chain id that no rendered segment ever shares (see
    # part_bonds_gh.py's CHAIN_INFO) -- such a chain must NOT be scaffolded just because
    # it has zero present segments; it was never meant to render at all. Only a chain
    # that contains at least one genuine (non-aggregate) segment is a scaffold candidate.
    chain_parent = {}
    chain_has_real_segment = {}
    for seg in segments:
        t = topo.get(seg, {})
        cid = t.get("chain")
        if cid and cid not in chain_parent:
            chain_parent[cid] = t.get("parent_chain", "")
        if cid and not t.get("aggregate"):
            chain_has_real_segment[cid] = True
    declared_root_ids = set(cid for cid, p in chain_parent.items()
                             if not p and chain_has_real_segment.get(cid))
    for cid in declared_root_ids - set(chains.keys()):
        scaffold_seg = "__scaffold__." + cid   # part prefix added below, same as any real seg
        chains[cid] = [scaffold_seg]
        fields[scaffold_seg] = {"top": 0.0, "bottom": 0.0, "thickness": 1.0, "flag": "absent"}
        topo[scaffold_seg] = {"chain": cid, "index": 0, "parent_chain": "", "parent_seg": "",
                               "slot": -1, "depth": 0}
        order.append(cid)

    # Length budget per chain (Amendment 04 Sec 4): thickness shares renormalise WITHIN
    # each chain (present segments only), so a 1-segment branch still gets the full
    # `length` budget rather than competing globally against a 5-segment root chain.
    chain_length_share = {}
    for cid, segs in chains.items():
        total_t = sum(fields[s].get("thickness", 0.0) for s in segs)
        if total_t <= 0:
            share = dict((s, 1.0 / len(segs)) for s in segs)
        else:
            share = dict((s, fields[s].get("thickness", 0.0) / total_t) for s in segs)
        chain_length_share[cid] = share

    chain_start_point = {}
    chain_start_dir = {}
    seg_end_point = {}    # seg -> 3D point at its distal end (for children to attach to)
    seg_end_radius = {}   # seg -> radius at its distal end

    frustums, joints, spacers = [], [], []
    root_chains = set()
    total_axial = 0.0
    marker_axial = 0.0

    for cid in order:
        segs = chains[cid]
        first_seg = segs[0]
        t0 = topo.get(first_seg, {})
        parent_seg = t0.get("parent_seg", "")
        parent_chain = t0.get("parent_chain", "")

        if not parent_chain:
            root_chains.add(cid)
            start_point, start_dir = base_point, base_dir
        else:
            # A branch: either attaches at a SPECIFIC parent segment's distal end
            # (parent_seg set, e.g. corporate.high_yield -> investment_grade), or at the
            # bare limb root (parent_seg=="", e.g. agency_mbs/abs.auto_card -> same start
            # point as the root chain itself). Either way it's a new axis, so it ALWAYS
            # gets a joint sphere -- this was missed for the specific-parent-segment case
            # in an earlier version of this function; fixed after the bonds test showed
            # only 2 joints instead of 3 for a window with all three branches present.
            if parent_seg and parent_seg in seg_end_point:
                start_point = seg_end_point[parent_seg]
            else:
                start_point = chain_start_point.get(parent_chain, base_point)
            start_dir = branch_direction(chain_start_dir.get(parent_chain, base_dir),
                                          t0.get("slot", 0), branch_angle, phase, spread, eps_deg)
            r_local = max(seg_r_min, fields[first_seg].get("top", 0.0) * scale)
            r_joint = min(max(joint_factor * r_local, joint_r_min), joint_r_max)
            joints.append({"point": start_point, "radius": r_joint})
            # A joint's own diameter counts as marker space too (Sec 5 check 4 requires
            # axial_fraction to respond to joint_factor, not just spacer_t) -- a bigger
            # sphere visually eats into the reader's sense of "where the data trace is,"
            # even though it doesn't literally shorten any chain's segment lengths here.
            marker_axial += 2.0 * r_joint

        chain_start_point[cid] = start_point
        chain_start_dir[cid] = start_dir

        # AMENDMENT_04a_BRANCH_CONTROLS.md Sec 1: a branch chain's length is its OWN
        # allocation, not the trunk's -- without this, a single-segment branch inherited
        # the full `length` budget just like the 4-segment root chain, so it rendered as
        # long as the entire trunk. The root chain (in root_chains, depth 0) is exempt
        # and always keeps factor 1.0. Only the DATA length shrinks -- spacer_t/joints
        # stay absolute-size markers regardless of depth, same as everywhere else in this
        # module (a joint sphere's radius doesn't scale with the chain it sits on either).
        chain_depth = t0.get("depth", 0)
        chain_len_factor = 1.0 if cid in root_chains else \
            branch_len_factor * (depth_falloff ** chain_depth)

        # AMENDMENT_05_PALETTE.md Sec 4: each dash boundary's height is spacer_t UNLESS
        # it's a contested, material sibling-subdivision boundary, in which case it's a
        # 'junction' at t_junc_min..t_junc_max instead. Decided up front, per boundary,
        # so the chain's actual axial budget (available) accounts for it correctly --
        # a junction is real "space", same as any spacer.
        dash_info = []
        for i in range(len(segs) - 1):
            prev_seg, seg = segs[i], segs[i + 1]
            is_boundary = _subdivision_boundary(topo, prev_seg, seg)
            is_junction, share_a, share_b = (
                _junction_test(fields, prev_seg, seg, material_min, contest_max)
                if is_boundary else (False, None, None))
            if is_junction:
                contested = min(share_a, share_b) / 0.5   # 0..1, 1 = perfectly balanced
                height = t_junc_min + contested * (t_junc_max - t_junc_min)
                sigma_a = fields.get(prev_seg, {}).get("sigma", 0.0) or 0.0
                sigma_b = fields.get(seg, {}).get("sigma", 0.0) or 0.0
                z = max(-3.0, min(3.0, sigma_b - sigma_a))   # see docstring: proxy, not a
                offset = offset_max * (z / 3.0)              # dedicated share-diff sigma table
                dash_info.append({"height": height, "role": "junction", "offset": offset})
            else:
                dash_info.append({"height": spacer_t, "role": "structure", "offset": 0.0})

        spacer_total = sum(d["height"] for d in dash_info)
        available = max(0.0, length * chain_len_factor - spacer_total)

        cursor = start_point
        for i, seg in enumerate(segs):
            f = fields[seg]
            r0 = f.get("top", 0.0) * scale       # proximal radius
            r1 = f.get("bottom", 0.0) * scale     # distal radius
            if seg_r_max is not None:
                r0, r1 = min(r0, seg_r_max), min(r1, seg_r_max)
            r0, r1 = max(r0, seg_r_min), max(r1, seg_r_min)

            seg_len = available * chain_length_share[cid].get(seg, 0.0)
            p1 = _add(cursor, _scale(start_dir, seg_len))

            frustums.append({"key": part + "." + seg, "chain": cid, "p0": cursor, "r0": r0,
                              "p1": p1, "r1": r1, "scaffold": seg.startswith("__scaffold__.")})
            total_axial += seg_len
            seg_end_point[seg] = p1
            seg_end_radius[seg] = r1

            if i < len(segs) - 1:
                d = dash_info[i]
                r_spacer = max(r1, seg_r_min) + spacer_offset
                spacer_point = _add(p1, _scale(start_dir, d["offset"]))
                spacers.append({"point": spacer_point, "radius": r_spacer, "axis": start_dir,
                                 "height": d["height"], "role": d["role"]})
                p1 = _add(p1, _scale(start_dir, d["height"]))
                marker_axial += d["height"]
            cursor = p1

    joint_axial_estimate = len(joints) * (joint_r_min)   # rough, for axial_fraction only
    total_extent = total_axial + marker_axial
    # TASKS_BONDS_B3b.md Task H: renamed from `data_fraction` -- this is axial extent
    # given to real segment geometry vs joints/spacers, meaningful only for a part with
    # branching structure to divide against. It is NOT a coverage/absence metric (a fully
    # pre-1945, all-absent bond leg reads 1.0 here -- correct for THIS quantity, since a
    # lone scaffold stub has no internal joints to subtract, but the opposite of what a
    # reader means by "data coverage"). scripts/export_flags.py computes its own,
    # genuinely different, coverage fraction for that purpose -- do not conflate the two.
    axial_fraction = (total_axial / total_extent) if total_extent > 0 else 1.0

    # AMENDMENT_06_PALETTE_CONFIDENCE.md Sec 3: end-radii of the root/trunk chain only
    # (branches have their own ends -- out of scope here, per that section). Post-scale,
    # post-I15-remap model units -- the same r0/r1 already on the frustum specs, not the
    # normalised 0..1 values, so a caller can use these directly against the emitted Breps.
    root_r_first, root_r_last, root_tip_scaffolding = None, None, False
    root_frustums = [f for f in frustums if f["chain"] in root_chains]
    if root_frustums:
        root_r_first = root_frustums[0]["r0"]
        root_r_last = root_frustums[-1]["r1"]
        # Sec 3: "if the distal segment is absent/black-structure, walk inward to the
        # last non-absent segment and flag it" -- absent segments are already excluded
        # from `chains` (build_chains), so root_frustums[-1] IS already that walked-in
        # segment; detect whether a walk actually happened by comparing it against the
        # true taxonomy-last segment of this chain (present or not).
        all_root_by_index = [(topo.get(seg, {}).get("index", 0), seg) for seg in segments
                              if topo.get(seg, {}).get("chain") in root_chains]
        if all_root_by_index:
            taxonomy_last_seg = max(all_root_by_index)[1]
            rendered_last_seg = None
            for cid in root_chains:
                if chains.get(cid):
                    rendered_last_seg = chains[cid][-1]
            root_tip_scaffolding = (rendered_last_seg != taxonomy_last_seg)

    return {"segments": frustums, "joints": joints, "spacers": spacers,
            "axial_fraction": axial_fraction, "root_chains": root_chains,
            "base_point": base_point, "base_dir": base_dir,
            "root_r_first": root_r_first, "root_r_last": root_r_last,
            "root_tip_scaffolding": root_tip_scaffolding}
