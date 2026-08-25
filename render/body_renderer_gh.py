# -*- coding: utf-8 -*-
"""
body_renderer_gh.py -- part-agnostic RENDERER, Grasshopper Python component
(AMENDMENT_04_BRANCHING.md Sec 5). Decodes ANY resolver's topology into geometry: a
linear chain (chest, head -- frozen, unchanged generators, no topology output at all) is
a degenerate tree, so the SAME component renders them without modification, alongside a
real branching limb (bonds).

lib/render3d.py holds the actual (Rhino-free, testable) geometry math; this file is a
thin RhinoCommon wrapper around it, same split as lib/bodylib.py/part_<name>_gh.py and
lib/render.py/render_body_gh.py (the older 2D-only renderer, kept for reference -- this
component supersedes it for anything with real 3D structure).

INPUTS
    keys, values     from any part_<name>_gh.py resolver's `keys`/`values` output
    segments         the same resolver's `segments` output
    flags            the same resolver's `flags` output (REQUIRED to skip
                     absent/immaterial segments correctly -- omit only for a part that
                     truly never has one, e.g. chest/head)
    chain, index, parent_chain, slot, depth, parent_seg, aggregate
                     optional -- a branching limb's (bonds') topology outputs, all
                     parallel to `segments`. `aggregate` (TASKS_BONDS_STRUCTURAL.md Task
                     1c) marks organisational nodes -- e.g. bonds.treasuries -- that
                     participate in the resolver's own reconciliation but must never be
                     drawn or coloured; wire it whenever `chain` is wired, or an aggregate
                     node reaches the segment_roles.csv lookup below and raises (it has
                     no role by design -- it was never meant to render). Leave unwired
                     for chest/head: the renderer synthesises a single 'root' chain
                     automatically (a linear chain IS
                     a degenerate tree).

    ALL of the above (keys, values, segments, flags, chain, index, parent_chain, slot,
    depth, parent_seg) MUST be set to **List access** (right-click the input param on the
    GHPython component > List access), not Item. GHPython defaults every new input to
    Item access -- left on Item, Grasshopper's automatic data-matching hands the
    component a single value per iteration instead of the full parallel list (e.g. `slot`
    arrives as a plain int), which fails with "object of type 'int' has no len()" inside
    the `_topology` dict comprehension below. This bit a real wiring session; the fix is
    a GH canvas setting, not a code change.
    plane            optional base plane (default World XY)
    scale            float, default 200 (chest 200, head 150 in the reference renders)
    length           float, default 150 (chest 150, head 50)
    branch_angle     float degrees, default 30
    joint_factor     float, default 1.15
    joint_r_min      float, default 1.5
    joint_r_max      float, default 12
    spacer_t         float, default 1.2
    spacer_offset    float, default 3.0 -- ADDITIVE model-unit step-out from the locally
                     adjoining segment's own radius (r_spacer = r1 + spacer_offset), not
                     a multiplier. Same absolute-unit convention as joint_r_min/seg_r_min.
    seg_r_min        float, default 0.8
    seg_r_max        float, optional (no cap if unwired)
    branch_len_factor float, default 0.6 -- AMENDMENT_04a_BRANCH_CONTROLS.md Sec 1: child
                     chains no longer inherit the trunk's full `length`; a branch chain's
                     own axial budget is `length * branch_len_factor * depth_falloff **
                     depth`. The root/trunk chain is exempt (always factor 1.0). Only the
                     DATA length shrinks -- spacer_t/joint sizing stay absolute, unaffected.
    depth_falloff    float, default 0.85 -- additional per-depth-level shrink (a toe off a
                     finger is shorter than the finger itself)
    phase            float degrees, default 0 -- rotates the whole branch ring around the
                     limb axis (Amendment 04a Sec 2)
    spread           float, default 0.6 -- 0 = every branch clusters at `phase`, 1 = each
                     sits at its full frozen-slot angle (the original I18 layout); `slot`
                     itself never changes, only where it maps to on the ring
    eps_deg          float degrees, default 2.0 -- small per-slot fan that only bites near
                     spread=0, so a clustered joint still visibly has multiple branches
    material_min     float, default 0.10 -- AMENDMENT_05_PALETTE.md Sec 4: a sibling-
                     subdivision boundary needs BOTH sides at least this share of their
                     combined total to be a junction candidate at all
    contest_max      float, default 0.85 -- the boundary is "contested" (renders as a
                     junction) only while |share_a - share_b| stays under this; a lopsided
                     split (one side dominant) renders as an ordinary spacer instead
    t_junc_min/t_junc_max float, default 1.0/6.0 -- a junction disc's height range (in
                     place of spacer_t at that one boundary), scaled by how contested
                     the split is (perfectly balanced -> t_junc_max)
    offset_max       float, default 8.0 -- how far a junction disc's centre can shift
                     along the chain axis toward the gaining sibling
    colors           str, optional path to shared/colors.csv -- ROLE-keyed (`role,r,g,b`,
                     7 fixed roles). AMENDMENT_06_PALETTE_CONFIDENCE.md Sec 1 supersedes
                     Amendment 05's exact RGBs and the strict one-role-one-colour rule:
                     colour now marks economic FAMILY (three anchored exceptions --
                     heart red, labor blue, crown yellow -- plus a no-adjacent-repeat
                     rule), not exact function identity. No shade-for-age, no per-segment
                     hex either way.
    segment_roles    str, optional path to shared/segment_roles.csv (`key,role`) -- maps
                     each segment key to its role. If wired, every PRESENT segment must
                     have an entry or the component raises (fail loud, never defaults to
                     a colour -- Sec 5/6 check 6). Leave both `colors` and `segment_roles`
                     unwired to get the prior ungraded-Gray behaviour.
    confidence_tiers str, optional path to shared/confidence_tiers.csv (`flag,tier,r,g,b`).
                     AMENDMENT_06_PALETTE_CONFIDENCE.md Sec 2 (revised, two-ended 5-tier
                     ladder): an orthogonal, DISCRETE dimension on top of role colour --
                     a segment's fill is its function colour only when `sourced` (flag
                     `data`); otherwise it's the tier's fixed grey/black, regardless of
                     role: `fresh` (light grey 180 -- real/sourced but edge-of-record,
                     e.g. this year) > `estimated` (mid grey 128 -- interp/sparse) >
                     `reconstructed` (dark grey 80 -- a distant weak proxy) > `absent`
                     (black -- clamp/absent/immaterial, no data exists at all). `fresh`
                     and `absent` are DIFFERENT darknesses on purpose -- unsettled-but-
                     real is not the same as never-measured. A multi-flag segment (e.g.
                     `sparse,thin`) uses the DARKEST tier present. Leave unwired to
                     always use the function colour (prior behaviour). Independent of
                     `segment_roles`/`colors` -- the role lookup and its fail-loud check
                     still always run (except for a scaffold stub -- see `leg_segments`).
    (all path inputs: Item access, full path including filename)

OUTPUTS
    leg_segments list of Brep -- root-chain ("trunk") segment frustums only (test
                 lib/render3d.py's 'root_chains' membership, not a chain-id string match).
                 If EVERY segment of the root chain is absent this year (e.g. bonds
                 pre-1945), this is a single synthetic black scaffold stub instead of
                 empty -- AMENDMENT_06_PALETTE_CONFIDENCE.md Sec 2 "an all-structure limb
                 still renders." Its key reads `<part>.__scaffold__.<chain>`; it carries
                 no role and always renders 'absent'-tier black, bypassing
                 `segment_roles.csv` entirely (it isn't a real segment).
    branches     list of Brep -- every other (branch-chain) segment frustum
    joints       list of Brep -- one Sphere per branch point
    spacers      list of Brep -- one disc per dash: an ordinary structural spacer, or a
                 grey 'junction' disc at a contested sibling-subdivision boundary
                 (AMENDMENT_05_PALETTE.md Sec 4)
    spacer_roles list of str, parallel to spacers -- 'structure' or 'junction'
    spacer_colors list of colour, parallel to spacers (resolved via `colors`; empty
                 entries fall back to Gray same as the segment `colors` output)
    keys         list of str, parallel to leg_segments + branches CONCATENATED in that
                 order (joints/spacers have no data key -- they are markers, not data)
    colors       list of colour, parallel to leg_segments + branches (Gray if `colors`/
                 `segment_roles` unwired)
    planes       list of Plane, one per entry in leg_segments + branches, at its
                 proximal end -- for labelling
    flags        list of str, parallel to leg_segments + branches
    hip_plane    Plane -- the whole limb's own base attachment point/axis (render3d's
                 base_point/base_dir), for orienting this limb against whatever it
                 attaches to (e.g. a torso). Not a Brep -- no sphere is drawn for it.
    root_r_first float or None -- AMENDMENT_06_PALETTE_CONFIDENCE.md Sec 3: the root/
                 trunk chain's proximal radius (where the limb meets the torso), model
                 units, post-scale and post-I15-remap -- same units as the Breps.
                 None if the root chain has no present segments at all.
    root_r_last  float or None -- the root chain's distal radius (the tip of the main
                 axis, ignoring branches). If the taxonomy-final segment is currently
                 absent, this reflects the last present segment instead, and `info`
                 notes it (Sec 3: "flag it so the caller knows the tip is scaffolding").
    axial_fraction float -- share of total axial extent occupied by data segments rather
                 than markers (joints+spacers+junctions). Warns (via `info`) above ~0.35
                 marker share. TASKS_BONDS_B3b.md Task H: renamed from `data_fraction` --
                 this is a GEOMETRY ratio (axial extent vs joint/spacer overhead), not a
                 coverage/absence measure; it reads 1.0 for a fully pre-1945, all-absent
                 bond leg (a lone scaffold stub has no joints to subtract), which is
                 correct for this quantity but the opposite of "how much of this is real
                 data." scripts/export_flags.py computes a genuinely different coverage
                 fraction for that purpose -- do not read this output as data coverage.
    info         text: axial_fraction, marker-share warning if any, root-tip-scaffolding
                 note if applicable, and any Brep that failed IsValid (reported by key,
                 never silently dropped)

Geometry construction (Amendment 04 Sec 5): a segment is a frustum of revolution built
via Brep.CreateFromLoft between two circles, capped; a joint is a Sphere; a spacer is a
short Cylinder. Degenerate guards: absent/immaterial segments are already excluded by
lib/render3d.py (never even computed here); zero-length or zero-radius geometry is
skipped rather than passed to Rhino; every returned Brep's IsValid is checked and any
failure is reported by key in `info` rather than silently producing a null in the list.

GHPython-compatible: no f-strings, no walrus operator.
"""
import sys

_LIB = r"C:\Users\dodo\Documents\WIEDENSKI\WORK\OWN\AMERICAN_BEAUTIES\01_RESTRUCTURE\lib"
if _LIB not in sys.path:
    sys.path.insert(0, _LIB)
if "render3d" in sys.modules:
    del sys.modules["render3d"]
import render3d as r3d

import Rhino.Geometry as rg
from System.Drawing import Color


def _load_role_colors(path):
    """shared/colors.csv (AMENDMENT_05_PALETTE.md Sec 2/5) -> {role: (r,g,b)}. Role-keyed,
    NOT segment-keyed -- colour is a fixed function of economic role, the same across
    every part (bonds.treasuries and chest.hips are both 'leverage', both violet)."""
    import csv as _csv
    out = {}
    f = open(path, "r")
    try:
        for row in _csv.DictReader(f):
            try:
                out[row["role"]] = (int(row["r"]), int(row["g"]), int(row["b"]))
            except (KeyError, ValueError):
                pass
    finally:
        f.close()
    return out


def _load_segment_roles(path):
    """shared/segment_roles.csv -> {'<part>.<segment>': role}."""
    import csv as _csv
    out = {}
    f = open(path, "r")
    try:
        for row in _csv.DictReader(f):
            try:
                out[row["key"]] = row["role"]
            except KeyError:
                pass
    finally:
        f.close()
    return out


def _resolve_role_rgb(seg_key, role_map, role_colors):
    """-> (r,g,b) or None (roles unwired entirely -- keep the prior graceful Gray
    fallback). AMENDMENT_05_PALETTE.md Sec 5/6 check 6: a segment PRESENT in the render
    with no `segment_roles.csv` entry is a build error -- fail loudly, never default to
    black/gray. A role that resolves to nothing in colors.csv (a typo, or colors.csv
    unwired while segment_roles is) is the same class of error."""
    if not role_map:
        return None
    if seg_key not in role_map:
        raise ValueError("segment_roles.csv has no role for '%s' (AMENDMENT_05_PALETTE.md "
                          "Sec 5/6: a missing role is a build error, never a default colour)" % seg_key)
    role = role_map[seg_key]
    if not role_colors:
        return None
    if role not in role_colors:
        raise ValueError("segment_roles.csv assigns '%s' role '%s', but colors.csv has no "
                          "such role" % (seg_key, role))
    return role_colors[role]


_TIER_PRECEDENCE = {"absent": 0, "reconstructed": 1, "estimated": 2, "fresh": 3, "sourced": 4}
# lower = darker/wins. AMENDMENT_06_PALETTE_CONFIDENCE.md Sec 2, revised (two-ended ladder):
# 'absent' (no data exists) and 'fresh' (real, sourced, but edge-of-record) are DIFFERENT
# darknesses that must not collide -- a 2021 sourced value reads as unsettled-but-real
# (light grey, near the top), a pre-1945 gap reads as genuinely unmeasured (black, the
# bottom). The old 4-tier version's 'structure' is renamed 'absent' here to match.


def _load_confidence_tiers(path):
    """shared/confidence_tiers.csv (AMENDMENT_06_PALETTE_CONFIDENCE.md Sec 2) ->
    {flag: (tier, rgb-or-None)}. rgb is None for the 'sourced' tier -- AMENDMENT_06's own
    `-1,-1,-1` sentinel means "use the segment's function colour", not a literal colour."""
    import csv as _csv
    out = {}
    f = open(path, "r")
    try:
        for row in _csv.DictReader(f):
            try:
                r, g, b = int(row["r"]), int(row["g"]), int(row["b"])
                rgb = None if r < 0 else (r, g, b)
                out[row["flag"]] = (row["tier"], rgb)
            except (KeyError, ValueError):
                pass
    finally:
        f.close()
    return out


def _confidence_tier_rgb(flag_str, tier_map):
    """-> (tier_name, rgb_or_None) for a (possibly comma-joined, multi-flag) segment flag
    string. AMENDMENT_06_PALETTE_CONFIDENCE.md Sec 2 "Multi-flag segments": decided by
    the LOWEST (darkest) confidence flag present, precedence
    absent>reconstructed>estimated>fresh>sourced (darkest wins). `thin` (and any flag
    absent from confidence_tiers.csv) doesn't affect colour -- a thickness warning,
    handled elsewhere -- so an unrecognised token is simply skipped, not an error. An
    empty/all-unrecognised flag string, or `tier_map` unwired entirely, defaults to
    ('sourced', None) -- the prior behaviour: colour from the segment's own function role."""
    if not tier_map:
        return "sourced", None
    hits = [tier_map[tok] for tok in flag_str.split(",") if tok in tier_map]
    if not hits:
        return "sourced", None
    return min(hits, key=lambda h: _TIER_PRECEDENCE.get(h[0], 3))


def _resolve_fill_rgb(seg_key, flag_str, role_map, role_colors, tier_map):
    """-> (r,g,b) or None. AMENDMENT_06_PALETTE_CONFIDENCE.md Sec 2's resolution rule:
    `tier = confidence_tiers[flag]; fill = function_colour if tier=='sourced' else
    tier.rgb`. The role lookup (and its fail-loud-on-missing behaviour) always runs
    first, unconditionally -- confidence only changes which RGB gets used, it doesn't
    exempt a segment from needing an assigned role/identity."""
    role_rgb = _resolve_role_rgb(seg_key, role_map, role_colors)
    if role_rgb is None:
        return None   # roles unwired entirely; unaffected by confidence tiers
    tier, tier_rgb = _confidence_tier_rgb(flag_str, tier_map)
    return role_rgb if tier == "sourced" else tier_rgb


def _pt(bp, p):
    return bp.PointAt(0, 0) + bp.XAxis * p[0] + bp.YAxis * p[1] + bp.ZAxis * p[2]


def _plane_at(bp, point, axis):
    ax = bp.XAxis * axis[0] + bp.YAxis * axis[1] + bp.ZAxis * axis[2]
    ax.Unitize()
    return rg.Plane(point, ax)


def build(keys, values, segments, flags, topology, plane, scale, length, branch_angle,
          joint_factor, joint_r_min, joint_r_max, spacer_t, spacer_offset,
          seg_r_min, seg_r_max, branch_len_factor, depth_falloff, phase, spread,
          eps_deg, material_min, contest_max, t_junc_min, t_junc_max, offset_max,
          colors_path, segment_roles_path, confidence_tiers_path):
    bp = plane if plane else rg.Plane.WorldXY
    tol = 0.001
    try:
        tol = __import__("Rhino").RhinoDoc.ActiveDoc.ModelAbsoluteTolerance
    except Exception:
        pass

    geo = r3d.compute_geometry(keys, values, segments, flags=flags, topology=topology,
                                scale=scale, length=length, branch_angle=branch_angle,
                                joint_factor=joint_factor, joint_r_min=joint_r_min,
                                joint_r_max=joint_r_max, spacer_t=spacer_t,
                                spacer_offset=spacer_offset, seg_r_min=seg_r_min,
                                seg_r_max=seg_r_max, branch_len_factor=branch_len_factor,
                                depth_falloff=depth_falloff, phase=phase, spread=spread,
                                eps_deg=eps_deg, material_min=material_min,
                                contest_max=contest_max, t_junc_min=t_junc_min,
                                t_junc_max=t_junc_max, offset_max=offset_max)

    role_colors = _load_role_colors(colors_path) if colors_path else {}
    role_map = _load_segment_roles(segment_roles_path) if segment_roles_path else {}
    tier_map = _load_confidence_tiers(confidence_tiers_path) if confidence_tiers_path else {}
    part = r3d.part_of(keys)
    root_chains = geo["root_chains"]

    leg_segments, branches = [], []
    out_keys, out_colors, out_planes, out_flags, lines = [], [], [], [], []
    flag_by_seg = dict(zip(segments, flags)) if flags else {}

    for f in geo["segments"]:
        p0 = _pt(bp, f["p0"])
        p1 = _pt(bp, f["p1"])
        if p0.DistanceTo(p1) < 1e-9 or (f["r0"] < 1e-9 and f["r1"] < 1e-9):
            lines.append(f["key"] + " : skipped (zero-length or zero-radius)")
            continue
        axis = p1 - p0
        axis_unit = rg.Vector3d(axis)
        axis_unit.Unitize()
        plane0 = rg.Plane(p0, axis_unit)
        plane1 = rg.Plane(p1, axis_unit)
        c0 = rg.Circle(plane0, f["r0"]).ToNurbsCurve()
        c1 = rg.Circle(plane1, f["r1"]).ToNurbsCurve()
        brep = None
        try:
            lofted = rg.Brep.CreateFromLoft(
                [c0, c1], rg.Point3d.Unset, rg.Point3d.Unset, rg.LoftType.Straight, False)
            if lofted:
                brep = lofted[0].CapPlanarHoles(tol)
        except Exception:
            brep = None
        if brep is None or not brep.IsValid:
            lines.append(f["key"] + " : INVALID BREP, skipped (not silently dropped)")
            continue

        if f["chain"] in root_chains:
            leg_segments.append(brep)
        else:
            branches.append(brep)
        out_keys.append(f["key"])
        if f.get("scaffold"):
            # AMENDMENT_06_PALETTE_CONFIDENCE.md Sec 2 "all-structure limb still renders":
            # a synthetic stub for a fully-absent root chain -- not a real segment, has no
            # assigned function role, so it never goes through segment_roles.csv (that
            # would raise fail-loud for a key that was never meant to have one). Always
            # renders as the 'absent' tier's colour directly, or plain black if colors/
            # tier_map are unwired.
            seg_flag = "absent"
            tier_rgb = tier_map.get("absent", (None, (0, 0, 0)))[1] if tier_map else (0, 0, 0)
            rgb = tier_rgb if tier_rgb is not None else (0, 0, 0)
        else:
            seg_name = f["key"][len(part) + 1:] if f["key"].startswith(part + ".") else f["key"]
            seg_flag = flag_by_seg.get(seg_name, "")
            rgb = _resolve_fill_rgb(f["key"], seg_flag, role_map, role_colors, tier_map)
        out_colors.append(Color.FromArgb(rgb[0], rgb[1], rgb[2]) if rgb else Color.Gray)
        out_planes.append(plane0)
        out_flags.append(seg_flag)
        lines.append("%-32s r0=%6.2f r1=%6.2f%s" % (f["key"], f["r0"], f["r1"],
                      "  [SCAFFOLD: fully-absent root chain, no real data]" if f.get("scaffold") else ""))

    joints = []
    for j in geo["joints"]:
        center = _pt(bp, j["point"])
        sph = rg.Sphere(center, j["radius"])
        brep = sph.ToBrep()
        if brep and brep.IsValid:
            joints.append(brep)

    # AMENDMENT_05_PALETTE.md Sec 4: each spacer now carries its own 'role' ('structure'
    # or 'junction', decided in render3d.py) and 'height' (spacer_t for an ordinary dash,
    # t_junc_min..t_junc_max for a contested one) -- both used here instead of the flat
    # spacer_t/structure-only construction this loop used before.
    spacers, spacer_roles, spacer_colors = [], [], []
    for s in geo["spacers"]:
        center = _pt(bp, s["point"])
        pl = _plane_at(bp, center, s["axis"])
        cyl = rg.Cylinder(rg.Circle(pl, s["radius"]), s["height"])
        brep = cyl.ToBrep(True, True)
        if brep and brep.IsValid:
            spacers.append(brep)
            spacer_roles.append(s["role"])
            rgb = role_colors.get(s["role"]) if role_colors else None
            spacer_colors.append(Color.FromArgb(rgb[0], rgb[1], rgb[2]) if rgb else Color.Gray)

    hip_point = _pt(bp, geo["base_point"])
    hip_plane = _plane_at(bp, hip_point, geo["base_dir"])

    # AMENDMENT_06_PALETTE_CONFIDENCE.md Sec 3: root/trunk chain end radii, model units,
    # post-scale and post-I15-remap -- same units as the emitted Breps.
    root_r_first = geo["root_r_first"]
    root_r_last = geo["root_r_last"]
    if geo["root_tip_scaffolding"]:
        lines.append("NOTE: root_r_last reflects the last NON-ABSENT segment, not the "
                      "taxonomy-final one -- the true tip is currently scaffolding")

    axial_fraction = geo["axial_fraction"]
    if axial_fraction < 0.65:
        lines.append("WARNING: marker share is %.1f%% (>35%%) -- data is compressed into "
                      "the remaining %.1f%%" % ((1 - axial_fraction) * 100, axial_fraction * 100))
    lines.append("axial_fraction = %.4f" % axial_fraction)

    return (leg_segments, branches, joints, spacers, spacer_roles, spacer_colors, out_keys,
            out_colors, out_planes, out_flags, hip_plane, root_r_first, root_r_last,
            axial_fraction, "\n".join(lines))


# ---------------- main (GHPython entry point) ----------------
if "keys" in globals():
    if not keys or not values or not segments:
        leg_segments, branches, joints, spacers, spacer_roles, spacer_colors = [], [], [], [], [], []
        out_keys, out_colors, out_planes, out_flags = [], [], [], []
        hip_plane, root_r_first, root_r_last, axial_fraction, info = None, None, None, 0.0, "no input"
    else:
        _flags = flags if ("flags" in globals() and flags) else None
        _topology = None
        if ("chain" in globals() and chain):
            _topology = dict((seg, {
                "chain": chain[i] if i < len(chain) else "root",
                "index": index[i] if ("index" in globals() and index and i < len(index)) else i,
                "parent_chain": parent_chain[i] if ("parent_chain" in globals() and parent_chain and i < len(parent_chain)) else "",
                "parent_seg": parent_seg[i] if ("parent_seg" in globals() and parent_seg and i < len(parent_seg)) else "",
                "slot": slot[i] if ("slot" in globals() and slot and i < len(slot)) else -1,
                "depth": depth[i] if ("depth" in globals() and depth and i < len(depth)) else 0,
                # TASKS_BONDS_STRUCTURAL.md Task 1c: without this, an aggregate node
                # (e.g. bonds.treasuries) silently defaults to "not aggregate" and
                # reaches the segment_roles.csv lookup below, which raises -- aggregates
                # were deliberately never given a role, since they were never meant to
                # render at all (lib/render3d.py's build_chains() is the actual skip
                # point, but only if this flag reaches it).
                "aggregate": bool(aggregate[i]) if ("aggregate" in globals() and aggregate and i < len(aggregate)) else False,
            }) for i, seg in enumerate(segments))
        _plane = plane if ("plane" in globals() and plane) else None
        _scale = scale if ("scale" in globals() and scale) else 200.0
        _length = length if ("length" in globals() and length) else 150.0
        _branch_angle = branch_angle if ("branch_angle" in globals() and branch_angle) else 30.0
        _joint_factor = joint_factor if ("joint_factor" in globals() and joint_factor) else 1.15
        _joint_r_min = joint_r_min if ("joint_r_min" in globals() and joint_r_min) else 1.5
        _joint_r_max = joint_r_max if ("joint_r_max" in globals() and joint_r_max) else 12.0
        _spacer_t = spacer_t if ("spacer_t" in globals() and spacer_t) else 1.2
        _spacer_offset = spacer_offset if ("spacer_offset" in globals() and spacer_offset) else 3.0
        _seg_r_min = seg_r_min if ("seg_r_min" in globals() and seg_r_min) else 0.8
        _seg_r_max = seg_r_max if ("seg_r_max" in globals() and seg_r_max) else None
        # branch_len_factor/depth_falloff/phase/spread/eps_deg use "is not None" (not the
        # truthy check the older params above use) because 0.0 is a real, meaningful,
        # explicitly-named value for several of them (phase=0 is the default itself;
        # spread=0 is AMENDMENT_04a_BRANCH_CONTROLS.md's own "cluster at phase" acceptance
        # case, check 10) -- a truthy check would silently discard a deliberately-wired 0.0
        # and fall back to the default instead.
        _branch_len_factor = branch_len_factor if ("branch_len_factor" in globals() and
            branch_len_factor is not None) else 0.6
        _depth_falloff = depth_falloff if ("depth_falloff" in globals() and
            depth_falloff is not None) else 0.85
        _phase = phase if ("phase" in globals() and phase is not None) else 0.0
        _spread = spread if ("spread" in globals() and spread is not None) else 0.6
        _eps_deg = eps_deg if ("eps_deg" in globals() and eps_deg is not None) else 2.0
        # AMENDMENT_05_PALETTE.md Sec 5 junction constants -- same "is not None" reasoning
        # as above (material_min/contest_max/t_junc_min/offset_max could all meaningfully
        # be wired to 0.0).
        _material_min = material_min if ("material_min" in globals() and material_min is not None) else 0.10
        _contest_max = contest_max if ("contest_max" in globals() and contest_max is not None) else 0.85
        _t_junc_min = t_junc_min if ("t_junc_min" in globals() and t_junc_min is not None) else 1.0
        _t_junc_max = t_junc_max if ("t_junc_max" in globals() and t_junc_max is not None) else 6.0
        _offset_max = offset_max if ("offset_max" in globals() and offset_max is not None) else 8.0
        _colors_path = colors if ("colors" in globals() and colors) else None
        _segment_roles_path = segment_roles if ("segment_roles" in globals() and segment_roles) else None
        _confidence_tiers_path = confidence_tiers if ("confidence_tiers" in globals() and confidence_tiers) else None

        (leg_segments, branches, joints, spacers, spacer_roles, spacer_colors, out_keys,
         out_colors, out_planes, out_flags, hip_plane, root_r_first, root_r_last,
         axial_fraction, info) = build(
            keys, values, segments, _flags, _topology, _plane, _scale, _length,
            _branch_angle, _joint_factor, _joint_r_min, _joint_r_max, _spacer_t,
            _spacer_offset, _seg_r_min, _seg_r_max, _branch_len_factor, _depth_falloff,
            _phase, _spread, _eps_deg, _material_min, _contest_max, _t_junc_min,
            _t_junc_max, _offset_max, _colors_path, _segment_roles_path,
            _confidence_tiers_path)

    keys = out_keys
    colors = out_colors
    planes = out_planes
    flags = out_flags
