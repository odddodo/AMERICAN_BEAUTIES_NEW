# -*- coding: utf-8 -*-
"""
part_bonds_gh.py -- Bonds LIMB GENERATOR, Grasshopper Python component.
Thin: a config block plus a bodylib call (MARKET_BODY.md Sec 2.5), extended with the
topology fields AMENDMENT_04_BRANCHING.md Sec 3 requires for a branching limb. Emits
normalised numbers under stable keys -- builds no geometry (Sec 2.1); geometry is
render_body_gh.py's job (a separate, part-agnostic component, Amendment 04 Sec 5).

SEGMENT MODEL (read AMENDMENT_04_BRANCHING.md Sec 3 and taxonomy_bonds.csv before
changing this): "treasuries" and "corporate" are CHAIN names, not rendered segments --
the leaves are treasuries.nominal/treasuries.tips (dash-subdivided) and
corporate.investment_grade/corporate.high_yield (dash-subdivided, high_yield currently
classified `ambiguous` -- Sec 4's derivation test could not cleanly call it a pure
subdivision or a pure branch, matching the spec's own expectation that this is "the
ambiguous case, and that is the point"). agency_mbs and abs.auto_card are BRANCHES (new
axes) off the root chain; agency_mbs.private_label_mbs branches again off agency_mbs.
private_label_mbs and abs.clo have no data source at all (see build_part_bonds.py's
header) -- they are always `absent`, present in the taxonomy for architectural
completeness, never fabricated.

INPUTS (add on the component, matching names & types)
    year          float   optional. TASKS_PRE_REAL_ESTATE.md Fix 4: the canonical
                          check-year window. When wired (non-None), OVERRIDES start/end
                          for this solve with start=year-1.0, end=year -- the same
                          convention export_flags.py and validate.py already use, so a
                          component driven this way reproduces checks/baseline/ exactly.
                          Leave unwired to use start/end directly for a free-form window
                          (event work, strips, etc.).
    start         float   window start, fractional year ok. Ignored when `year` is wired.
    end           float   window end. Ignored when `year` is wired.
    csv           str     full path to part_bonds.csv (required, Item access)
    domains       str     full path to shared/domains.csv (required, Item access)
    sigma_table   str     full path to shared/sigma_tables.csv (required, Item access)
    render_limits str     full path to shared/render_limits.csv (required, Item access)
    taxonomy      str     full path to parts/bonds/taxonomy_bonds.csv (required, Item
                          access) -- key,parent,relation,birth,slot,depth (I18)
    csv_reconstructed str full path to parts/bonds/part_bonds_reconstructed.csv (optional,
                          Item access) -- CANON.md Part 8 step 2: real, sourced pre-record
                          levels (RECON_COL) for segments whose own column starts after
                          the limb's overall data start (bonds.treasuries: FRED
                          FYPUGDA188S, 1945-69). Omit to leave those years honestly
                          'absent' instead.
    csv_monthly   str     full path to parts/bonds/part_bonds_monthly.csv (optional, Item
                          access) -- TASKS_TO_SECOND_LEG.md Task 3: quarterly rows
                          (2007-Q1 .. 2009-Q4, build_bonds_quarterly.py) override the
                          annual series when a window falls entirely inside them, same
                          mechanism part_chest_gh.py already used (bl.segment_series,
                          hoisted here so both parts call one copy). Omit to resolve
                          annual-only, exactly as before this input existed.
    events        str     full path to shared/events.csv (reserved, see part_chest_gh.py)
    strip_n       int     default 1. See part_chest_gh.py -- same window-guidance and
                          strip mechanism, applied per Amendment 04 topology too.

OUTPUTS
    keys       list of str    '<part>.<segment>.<field>', canonical order (Sec 2.2)
    values     list of float  parallel to keys
    flags      list of str    one per segment, comma-joined: data|interp|sparse|clamp,
                              plus 'reconstructed' (CANON.md Part 8 step 2: a real,
                              sourced pre-record level from RECON_COL/csv_reconstructed,
                              never a fabricated backward clamp -- bonds.treasuries only,
                              currently), 'absent' (no data source at all, at or before this
                              window), 'immaterial' (real data exists, but the window
                              ends before the segment's computed/asserted `birth` --
                              TASKS_BONDS_STRUCTURAL.md Task 3, e.g. seg_agency_mbs has
                              continuous data from 1948, 25 years before its 1973 birth;
                              those years are immaterial, not absent), 'approx' (sigma
                              window-length interpolated), 'thin' (thickness below
                              MIN_OBS). 'immaterial' carries a real `level` (never
                              fabricated -- it is the actual recorded value) but zero
                              top/bottom/thickness, same as 'absent' (bl.
                              apply_render_limits treats both identically for geometry).
                              'derived' (TASKS_BONDS_B3b.md Task F2) replaces a segment's
                              own resolve() flag entirely (not comma-joined onto it, since
                              it means "this level is not what resolve() returned") when
                              an aggregate parent's real level requires a different value
                              than the segment's own sparse/interp/clamp interpolation
                              produced -- an accounting identity (parent minus its other
                              real children), not a fabrication. Renders at the
                              'estimated' confidence tier (mid grey), same as interp/
                              sparse -- a derived number is not directly-measured `data`.
    segments   list of str    segment names, proximal -> distal (root chain first, then
                              branches in slot order)
    chain      list of str    chain id per segment, parallel to `segments`
    index      list of int    position within its chain, parallel to `segments`
    parent_chain list of str  chain this one branches from ("" for the root chain)
    parent_seg list of str    the SPECIFIC segment this one attaches to ("" for the bare
                              limb root) -- needed by the renderer because not every
                              branch attaches at its parent chain's base joint (e.g.
                              corporate.high_yield attaches at investment_grade's own
                              position; agency_mbs and abs.auto_card attach at the bare
                              root). Not one of Amendment 04 Sec 3's named fields, but
                              the renderer cannot position a branch without it.
    slot       list of int    frozen angular slot (I18); -1 if never assigned (a branch
                              that never actually births, e.g. private_label_mbs).
                              Walked up a subdivision chain to the nearest ancestor with
                              a real slot when this segment's own is blank (Task 1a --
                              abs.auto_card inherits bonds.abs's slot 3).
    depth      list of int    branch depth from the root
    relation   list of str    subdivision | branch | ambiguous
    birth      list of float  first material year; None if no data source exists at all
    json       str            the whole resolution as one object, for export
    warning    str            window-guidance warning, see part_chest_gh.py
    aggregate  list of bool   True for an organisational node (treasuries/corporate/abs)
                              that participates in resolution/reconciliation but never
                              renders (Task 1c) -- appended at the END of the return
                              tuple/output list, after `warning`, so it doesn't shift
                              any existing positional index
    part_scalars dict         Task 2: {part_total, part_total_flag, data_fraction,
                              seg_sum, residual_pct} -- part_total has no legal 3-level
                              key (Sec 2.2), so it's a separate output, not folded into
                              keys/values. data_fraction is always None here (this
                              component has no geometry); a caller with the renderer's
                              own data_fraction output overwrites it. Appended after
                              `aggregate`, same non-breaking reasoning.

GHPython-compatible: no f-strings, no walrus operator. No RhinoCommon import needed --
this component is pure Python, same as chest/head.
"""
import sys
import json as _json

_LIB = r"C:\Users\dodo\Documents\WIEDENSKI\WORK\OWN\AMERICAN_BEAUTIES\01_RESTRUCTURE\lib"
if _LIB not in sys.path:
    sys.path.insert(0, _LIB)
if "bodylib" in sys.modules:
    del sys.modules["bodylib"]
import bodylib as bl

PART = "bonds"

# TASKS_BONDS_STRUCTURAL.md Task 1: three aggregate/organisational nodes restored
# (treasuries, corporate, abs) matching PART_BONDS.md Sec 2's real tree -- they carry the
# CONTINUOUS columns (seg_treasuries_total, seg_corporate_total) that the fragmentary
# nominal/tips and ig/hy splits were silently shadowing. Aggregates participate in
# resolution/reconciliation (keys/values/flags/topology) but never render (Task 1c;
# render3d.py's build_chains() skips any segment whose topology has aggregate=True) --
# listed here immediately before their own children, matching the tree's read order.
#
# Root chain (proximal -> distal), then branches in slot order (agency_mbs slot 0,
# corporate.high_yield slot 6, abs slot 3 -- see taxonomy_bonds.csv), then each branch's
# own children.
SEGMENTS = [
    "treasuries", "treasuries.nominal", "treasuries.tips",
    "agency_debt", "municipals",
    "corporate", "corporate.investment_grade",
    "agency_mbs", "agency_mbs.private_label_mbs",
    "corporate.high_yield",
    "abs", "abs.auto_card", "abs.clo",
]

SEG_COL = {
    "treasuries": "seg_treasuries_total",
    "treasuries.nominal": "seg_treasuries_nominal", "treasuries.tips": "seg_treasuries_tips",
    "agency_debt": "seg_agency_debt", "municipals": "seg_municipals",
    "corporate": "seg_corporate_total",
    "corporate.investment_grade": "seg_corporate_ig", "corporate.high_yield": "seg_corporate_hy",
    "agency_mbs": "seg_agency_mbs", "agency_mbs.private_label_mbs": "seg_private_label_mbs",
    # Task 1b: no seg_abs_total column exists. bonds.abs reads seg_abs_auto_card as a
    # PROXY (documented, not sourced) rather than resolving absent -- flagged 'approx'
    # below so this is never mistaken for a real aggregate measurement.
    "abs": "seg_abs_auto_card",
    "abs.auto_card": "seg_abs_auto_card", "abs.clo": "seg_abs_clo",
}

# CANON.md Part 8 step 2: segments with a REAL, sourced pre-record reconstruction (never a
# fabricated backward clamp -- see scripts/build_bonds_reconstruction.py). Only treasuries
# has one: its own column starts 1970; FRED FYPUGDA188S covers 1945-69 at the same quantity
# (public-held debt / GDP). Column names match part_bonds_reconstructed.csv.
RECON_COL = {"treasuries": "seg_treasuries_total", "treasuries.nominal": "seg_treasuries_nominal"}

# Aggregate nodes whose SEG_COL is a documented PROXY for a column that doesn't exist
# (as opposed to genuinely being the segment's own real aggregate total) -- always
# flagged 'approx' in addition to whatever bl.resolve() returns, so a reader can never
# mistake bonds.abs's level for a real, independently-measured total.
PROXY_AGGREGATES = set(["abs"])

# Task 2: the 6 top-level categories whose levels sum to (approximately) part_total --
# same set Task 1's own acceptance check reconciles against. Municipals/agency_debt/
# agency_mbs are leaves; treasuries/corporate/abs are the Task 1 aggregate nodes.
RECONCILIATION_SET = ["treasuries", "agency_debt", "municipals", "corporate", "agency_mbs", "abs"]

# TASKS_BONDS_B3b.md Task F: aggregate -> its own dash-children, for the parent >=
# Sigma(children) accounting check and the (at most one) derive-by-subtraction fix.
# abs/abs.auto_card/abs.clo is deliberately excluded: abs is a PROXY reading the exact
# same column as abs.auto_card (Task 1b), so parent_flag == child_flag always -- the
# group can never actually breach (see lib.bodylib.derive_one_child's own parent-must-
# be-real gate), and including it would just be a permanent no-op.
PARENT_CHILD_GROUPS = {
    "treasuries": ["treasuries.nominal", "treasuries.tips"],
    "corporate": ["corporate.investment_grade", "corporate.high_yield"],
}

# Chain topology (Amendment 04 Sec 3) -- derived once, by hand, from taxonomy_bonds.csv's
# parent/relation columns; not re-derived at resolve time (same "frozen, not recomputed"
# spirit as I12/I18). (chain, index-within-chain, parent_chain -- "" for the root).
#
# Aggregate nodes (treasuries/corporate/abs) get placeholder single-segment "chains"
# that never matter: render3d.py's build_chains() drops them before any of this is
# read, per their topology's aggregate=True (Task 1c). Present only so
# CHAIN_INFO.get(seg, ...) never falls through to the generic (seg, 0, "") default for
# them, which would be equally harmless but less explicit about why.
CHAIN_INFO = {
    "treasuries": ("treasuries_agg", 0, ""),
    "treasuries.nominal": ("root", 0, ""),
    "treasuries.tips": ("root", 1, ""),
    "agency_debt": ("root", 2, ""),
    "municipals": ("root", 3, ""),
    "corporate": ("corporate_agg", 0, ""),
    "corporate.investment_grade": ("root", 4, ""),
    "corporate.high_yield": ("corporate_hy", 0, "root"),
    "agency_mbs": ("agency_mbs", 0, "root"),
    "agency_mbs.private_label_mbs": ("private_label_mbs", 0, "agency_mbs"),
    "abs": ("abs_agg", 0, ""),
    "abs.auto_card": ("abs", 0, "root"),
    "abs.clo": ("abs", 1, "root"),
}

# Segments born at/near literal 0 within our data window -- ratio blow-up risk, use a
# plain difference instead (see bodylib.change_value's docstring). Keep in sync with
# scripts/compute_sigma_tables.py's SIGNED_DIFF_SEGMENTS.
CHANGE_MODE = {"treasuries.tips": "diff", "agency_mbs": "diff",
               "abs.auto_card": "diff", "corporate.high_yield": "diff"}

# constants live in one block (Sec 2.3)
TAPER_GAIN = 0.06
SIGMA_CLAMP = 3.0
MIN_T = 0.05
TRAIL_YEARS = 10.0
MIN_OBS = 24
DEFAULT_DOMAIN = {"space": "linear", "lo": 0.0, "hi": 1.0, "t_lo": 1.0, "t_hi": 1.0}

MIN_WINDOW_YEARS = 1.0 / 12.0
STRIP_WINDOW_YEARS = 3.0


def load_taxonomy(path):
    """taxonomy_bonds.csv -> {key(without 'bonds.' prefix): {parent, relation, birth,
    slot, depth, aggregate}}. `birth` is None (never material / no data source) or a
    float year. `parent` is stripped of the 'bonds.' prefix too (or "" for the bare
    root) -- the renderer needs this specific-segment pointer, not just `parent_chain`,
    to know WHERE along the parent chain a branch attaches (e.g. corporate.high_yield
    attaches at investment_grade's own position, not at the limb's base joint, unlike
    agency_mbs and abs.auto_card which both attach at the bare root).

    TASKS_BONDS_STRUCTURAL.md Task 1a: `slot` is walked up the `parent` chain when a
    segment's own slot is blank -- restoring the `bonds.treasuries`/`bonds.corporate`/
    `bonds.abs` aggregate nodes moved the branch identity for `abs.auto_card` onto its
    new parent `bonds.abs` (which now holds slot 3; `abs.auto_card` itself surrendered
    it, per TAXONOMY_README.md). Without the walk-up, the renderer would see a blank
    slot for the chain's own first segment and silently fall back to slot 0, rotating
    the branch to the wrong angle. The walk-up returns the EFFECTIVE slot (own slot if
    set, else the nearest non-blank ancestor's), which is what every downstream
    consumer (render3d.py, this generator's own `slot` output) actually needs -- there
    is no remaining use for the pre-walk-up raw value once resolved."""
    import csv as _csv
    out = {}
    f = open(path, "r")
    try:
        for row in _csv.DictReader(f):
            key = row["key"]
            seg = key[len(PART) + 1:] if key.startswith(PART + ".") else key
            parent_raw = row["parent"]
            parent_seg = "" if parent_raw == PART else \
                (parent_raw[len(PART) + 1:] if parent_raw.startswith(PART + ".") else parent_raw)
            out[seg] = {
                "parent": row["parent"],
                "parent_seg": parent_seg,
                "relation": row["relation"],
                "birth": float(row["birth"]) if row["birth"] else None,
                "slot": int(row["slot"]) if row["slot"] else -1,
                "depth": int(row["depth"]) if row["depth"] else 0,
                "aggregate": row.get("aggregate", "0") in ("1", "true", "True"),
                # TASKS_BONDS_STRUCTURAL.md Task 3: free-text provenance -- e.g.
                # treasuries.tips carries "first_issuance=1997" once its `birth` moves to
                # the later, computed materiality year. Not read by any resolution logic.
                "comment": row.get("comment", ""),
                # TASKS_BONDS_B3b_REVIEW.md Task C: birth (materiality, drives rendering)
                # and relation_year (first appearance, drives the Sec 4 notation test) can
                # differ -- e.g. treasuries.tips birth=2011 but relation_year=1997. Neither
                # is read by any resolution/rendering logic; both are pure provenance.
                "birth_basis": row.get("birth_basis", ""),
                "relation_year": float(row["relation_year"]) if row.get("relation_year") else None,
            }
    finally:
        f.close()

    def effective_slot(seg, seen):
        if seg not in out or seg in seen:
            return -1
        seen.add(seg)
        own = out[seg]["slot"]
        if own != -1:
            return own
        parent_seg = out[seg]["parent_seg"]
        return effective_slot(parent_seg, seen) if parent_seg else -1

    for seg in out:
        out[seg]["slot"] = effective_slot(seg, set())

    return out


def _parent_child_overrides(data, taxonomy, year, mdata=None, recon_data=None):
    """TASKS_BONDS_B3b.md Task F2: -> {child_seg: (derived_level, 'derived')} for every
    PARENT_CHILD_GROUPS child that needs correcting at `year`, computed on each group's
    own RAW resolved values (never birth-gated -- an accounting identity cares about real
    dollars, not about whether a segment is material enough to render yet). See
    lib.bodylib.derive_one_child's own docstring for exactly which cases qualify.

    TASKS_PRE_REAL_ESTATE.md Fix 2: parent and children are resolved through
    bl.group_series (one shared frequency decision per group -- a single point query
    here, `year` as both start and end), not independently, for the same reason the main
    SEGMENTS loop does it: a mismatched frequency between a parent and its own child
    produces an internally inconsistent accounting-identity input.

    Fix 3: bl.resolve_gated, not bare bl.resolve -- the escape hatch this function used
    to be (e.g. 1947 treasuries returning a fabricated 1970-value backward clamp,
    flagged 'clamp', harmless only because 'clamp' happens to fail the real-flag test
    downstream, not because the path was safe). `recon_data` threads the same real,
    sourced reconstruction the main loop uses for RECON_COL segments (treasuries/
    treasuries.nominal) -- None here just means no reconstruction contributes, same as
    an unwired csv_reconstructed everywhere else."""
    overrides = {}
    for agg, children in PARENT_CHILD_GROUPS.items():
        keys = [SEG_COL[agg]] + [SEG_COL[c] for c in children]
        resolved = bl.group_series(keys, year, year, data, mdata)
        agg_series, _, agg_terminus = resolved[SEG_COL[agg]]
        agg_recon = (recon_data or {}).get(RECON_COL.get(agg))
        p_level, p_flag = bl.resolve_gated(agg_series, year, reconstruct=agg_recon,
                                            terminus=agg_terminus)
        child_tuples = []
        for c in children:
            birth = taxonomy.get(c, {}).get("birth")
            is_live = birth is not None and year >= birth
            c_series, _, c_terminus = resolved[SEG_COL[c]]
            c_recon = (recon_data or {}).get(RECON_COL.get(c))
            v, f = bl.resolve_gated(c_series, year, reconstruct=c_recon, terminus=c_terminus)
            child_tuples.append((c, v, f, is_live))
        overrides.update(bl.derive_one_child(p_level, p_flag, child_tuples))
    return overrides


def resolve_part(start, end, csv_path, domains, sigma_table, taxonomy, csv_reconstructed=None,
                  csv_monthly_path=None):
    data = bl.load_series(csv_path, list(SEG_COL.values()))
    # TASKS_TO_SECOND_LEG.md Task 3: same monthly-event-window override chest already
    # used (bl.segment_series, hoisted from part_chest_gh.py's own former
    # _segment_series -- one engine, RECIPE.md Sec 0). None when csv_monthly_path isn't
    # wired, matching chest's own optional-input pattern exactly.
    mdata = bl.load_series(csv_monthly_path, list(SEG_COL.values())) if csv_monthly_path else None
    # CANON.md Part 8 step 2: real, sourced pre-record levels for the segments in RECON_COL
    # (see build_bonds_reconstruction.py) -- {} when csv_reconstructed isn't wired, so
    # bl.resolve_gated falls back to its honest 'absent' behaviour, never a fabricated one.
    recon_data = bl.load_series(csv_reconstructed, list(RECON_COL.values())) if csv_reconstructed else {}
    # TASKS_PRE_REAL_ESTATE.md Fix 2: frequency is a property of a parent-child GROUP,
    # not a single segment -- decide it ONCE per group, for this window, and use that
    # decision for every member below instead of letting each column pick its own
    # (segment_series would have let `treasuries`, which HAS a quarterly column, resolve
    # a real Q3 point while `treasuries.nominal`, blank in the quarterly file, fell back
    # to annual interpolation -- an internally inconsistent parent-vs-children compare).
    group_col_resolved = {}
    for agg, children in PARENT_CHILD_GROUPS.items():
        keys = [SEG_COL[agg]] + [SEG_COL[c] for c in children]
        group_col_resolved.update(bl.group_series(keys, start, end, data, mdata))
    # TASKS_BONDS_B3b.md Task F2: computed once per window, at both ends -- `end` decides
    # this window's level/flag, `start` feeds the same correction into the change/taper
    # computation below, so a derived segment's own sigma isn't comparing a corrected
    # level against an uncorrected one.
    overrides_end = _parent_child_overrides(data, taxonomy, end, mdata, recon_data)
    overrides_start = _parent_child_overrides(data, taxonomy, start, mdata, recon_data)

    fields = {}
    vols = {}
    thin = {}
    for seg in SEGMENTS:
        tax = taxonomy.get(seg, {})
        birth = tax.get("birth")
        chain, index, parent_chain = CHAIN_INFO.get(seg, (seg, 0, ""))
        topo = {
            "chain": chain, "index": index, "parent_chain": parent_chain,
            "slot": tax.get("slot", -1), "depth": tax.get("depth", 0),
            "relation": tax.get("relation", ""), "birth": birth,
            "parent_seg": tax.get("parent_seg", ""),
            # Task 1c: aggregate nodes (treasuries/corporate/abs) participate in
            # resolution/reconciliation but never draw -- render3d.py's build_chains()
            # skips any segment where this is true.
            "aggregate": tax.get("aggregate", False),
        }

        key = SEG_COL[seg]
        mode = CHANGE_MODE.get(seg, "ratio")
        if key in group_col_resolved:
            # TASKS_PRE_REAL_ESTATE.md Fix 2: this column belongs to a parent-child
            # group (PARENT_CHILD_GROUPS) -- use the group's ONE shared frequency
            # decision, not an independent per-column one. When the group falls back to
            # annual (e.g. treasuries.nominal has no quarterly column, so treasuries
            # itself is held to annual too, even though its own column has one), that is
            # visible right here: this segment's own flag below will read the ordinary
            # annual interp/data/sparse vocabulary instead of a quarterly-real hit.
            series, monthly, terminus = group_col_resolved[key]
        else:
            # TASKS_PRE_REAL_ESTATE.md Fix 1: `terminus` is the annual record's own last
            # point even when `series` is a truncated quarterly block from part_bonds_
            # monthly.csv -- freshness is a property of the record, not of this window's
            # own slice of it.
            series, monthly, terminus = bl.segment_series(key, start, end, data, mdata)

        # No data source at all (never material, e.g. private_label_mbs/abs.clo): always
        # absent, independent of the window -- stable arity, no fabricated width.
        if birth is None:
            fields[seg] = dict(topo, level=None, sigma=0.0, top=0.0, bottom=0.0,
                                thickness=0.0, flag="absent", width=0.0, volatility=0.0)
            vols[seg] = 0.0
            thin[seg] = True
            continue

        if end < birth:
            # TASKS_BONDS_STRUCTURAL.md Task 3: query the real series regardless of the
            # birth gate, so a segment with genuine pre-birth data (e.g. seg_agency_mbs
            # from 1948, 25 years before its 1973 birth) reads 'immaterial' -- not
            # 'absent' -- distinguishing "existed, below the 2% materiality threshold"
            # from "no data source at all". Both still render zero geometry (bl.
            # apply_render_limits treats them identically); only the flag differs, so a
            # reader (or the storytelling protocol, I17) is never told a real, measured
            # segment simply didn't exist.
            #
            # CANON.md Part 8 step 2: bl.resolve_gated (not bl.resolve) already gates on
            # the series' own real first year -- a query before it returns (None,
            # 'absent') rather than a fabricated backward clamp, so bonds.agency_debt at
            # 1930 (series starts 1945) reads genuinely absent, not clamp-held-immaterial.
            # No reconstruction source for any bonds segment's pre-birth column start
            # (RECON only covers the post-birth treasuries path below).
            v_end, resolve_flag = bl.resolve_gated(series, end, terminus=terminus)
            if v_end is None:
                fields[seg] = dict(topo, level=None, sigma=0.0, top=0.0, bottom=0.0,
                                    thickness=0.0, flag="absent", width=0.0, volatility=0.0)
                vols[seg] = 0.0
                thin[seg] = True
            else:
                domain = domains.get(PART + "." + seg, DEFAULT_DOMAIN)
                w = bl.normalise(v_end, domain)
                w = 0.0 if w is None else w
                # I13-C: thickness is a property of the era, not the slice being viewed
                # -- always from the annual series' own fixed trailing period, even
                # inside a monthly-override block (chest's own established precedent).
                vol, n_obs = bl.trailing_volatility(data[key], end, TRAIL_YEARS)
                vols[seg] = vol
                thin[seg] = True
                fields[seg] = dict(topo, level=v_end, sigma=0.0, top=0.0, bottom=0.0,
                                    thickness=0.0, flag=resolve_flag + ",immaterial",
                                    width=round(w, 4), volatility=round(vol, 4))
            continue

        # CANON.md Part 8 step 2: resolve_gated, not resolve() -- a query before this
        # segment's own first observation is 'reconstructed' (a real, sourced level, see
        # RECON_COL/build_bonds_reconstruction.py) where one exists, else honestly
        # 'absent', never a fabricated backward clamp.
        recon = recon_data.get(RECON_COL[seg]) if seg in RECON_COL else None
        v_end, flag = bl.resolve_gated(series, end, reconstruct=recon, terminus=terminus)
        v_start, _ = bl.resolve_gated(series, start, reconstruct=recon, terminus=terminus)
        # TASKS_BONDS_B3b.md Task F2: an aggregate's own level can never be smaller than
        # its live children's sum (F1); where that breaks because THIS child (not its
        # sibling) is the unreliable one, its resolved level/flag are replaced by an
        # accounting-identity subtraction -- see _parent_child_overrides / lib.bodylib.
        # derive_one_child. Applied at both ends of the window so `change`/`sigma` below
        # compare two consistently-derived (or two consistently-raw) points, never a mix.
        if seg in overrides_end:
            v_end, flag = overrides_end[seg]
        if seg in overrides_start:
            v_start, _ = overrides_start[seg]

        change = bl.change_value(v_start, v_end, mode) if (v_start is not None and v_end is not None) else 0.0
        mu, sigma_stat, approx = bl.sigma_lookup(sigma_table, PART + "." + seg, end - start)
        sigma = 0.0 if sigma_stat == 0 else (change - mu) / sigma_stat

        # I13-C: thickness is a property of the era, not the slice being viewed -- always
        # from the annual series' own fixed trailing period, even inside a monthly-
        # override block (chest's own established precedent, Task 3).
        vol, n_obs = bl.trailing_volatility(data[key], end, TRAIL_YEARS)
        vols[seg] = vol
        thin[seg] = n_obs < MIN_OBS

        domain = domains.get(PART + "." + seg, DEFAULT_DOMAIN)
        w = bl.normalise(v_end, domain)
        w = 0.0 if w is None else w
        h = TAPER_GAIN * bl.clamp(sigma, -SIGMA_CLAMP, SIGMA_CLAMP)

        flag_parts = [flag]
        if approx:
            flag_parts.append("approx")
        if seg in PROXY_AGGREGATES and "approx" not in flag_parts:
            # Task 1b: bonds.abs has no seg_abs_total column -- it stands in on
            # seg_abs_auto_card, a real column but not this node's own real total.
            # Always flagged approx, independent of bl.sigma_lookup's own approx flag.
            flag_parts.append("approx")
        if thin[seg]:
            flag_parts.append("thin")

        fields[seg] = dict(topo,
                            level=v_end, sigma=round(sigma, 4),
                            top=bl.clamp(w - h, 0.0, 1.0), bottom=bl.clamp(w + h, 0.0, 1.0),
                            flag=",".join(flag_parts),
                            width=round(w, 4), volatility=round(vol, 4))

    # Thickness: present, non-aggregate segments only (Amendment 04 Sec 3 -- the
    # allocator's n counts present segments; absent ones are excluded entirely, not
    # given a hidden floor). Task 1c: aggregate nodes never draw, so they must not
    # compete for thickness share against the real segments that do -- bl.
    # apply_render_limits (called by run(), not here) applies the same aggregate
    # exclusion at the water-filling step; this block only builds the raw shares.
    # Task 3: 'immaterial' is excluded here too, same as 'absent' -- otherwise its real
    # (non-zero) volatility would dilute the vols/sv share every genuinely-present
    # segment gets below, and bl.apply_render_limits (called later, in run()) would then
    # read an already-wrong set of raw shares for the segments it DOES treat as present.
    # TASKS_TO_SECOND_LEG.md Task 5.1: one shared allocator (bl.allocate_thin_shares),
    # not a local copy -- this block used to be bonds' own (already-correct) version;
    # chest/head now call the same function with their own present-filter.
    present = [s for s in SEGMENTS if "absent" not in fields[s]["flag"] and
               "immaterial" not in fields[s]["flag"] and not fields[s]["aggregate"]]
    for seg, t in bl.allocate_thin_shares(vols, thin, present, MIN_T).items():
        fields[seg]["thickness"] = t

    return fields


def run(start, end, csv_path, domains_map, sigma_map, render_limits_map, taxonomy, strip_n=1,
        csv_reconstructed=None, csv_monthly_path=None):
    """Same orchestration pattern as part_chest_gh.py/part_head_gh.py's run() --
    window-guidance warning, optional strip_n, then the render-limits final transform
    (which now also handles absent/immaterial segments -- see bodylib.apply_render_limits).
    -> (keys, values, flags, segments, chain, index, parent_chain, slot, depth, relation,
        birth, json_str, warning)."""
    strip_n = int(strip_n) if strip_n and strip_n > 1 else 1
    span = end - start
    is_strip = strip_n > 1
    w_min, w_max, t_min, t_max = render_limits_map.get((PART, is_strip), (0.0, 1.0, MIN_T, 1.0))

    warn_parts = []
    if span < MIN_WINDOW_YEARS:
        warn_parts.append("window under 1 month: only market-priced series update daily -- "
                           "this renders a body frozen by construction, not a faster one")
    if span > STRIP_WINDOW_YEARS and strip_n <= 1:
        warn_parts.append("window over 3 years with strip_n=1: consider strip_n>1 (I14)")
    warning = " | ".join(warn_parts)

    def one(s, e):
        f = resolve_part(s, e, csv_path, domains_map, sigma_map, taxonomy, csv_reconstructed,
                          csv_monthly_path)
        bl.apply_render_limits(f, SEGMENTS, w_min, w_max, t_min, t_max)
        return f

    if strip_n <= 1:
        fields = one(start, end)
        keys, values, flags = bl.emit(PART, SEGMENTS, fields)
        json_str = _json.dumps({"part": PART, "start": start, "end": end,
                                 "segments": SEGMENTS, "fields": fields})
    else:
        frame_span = span / strip_n
        frames_fields = [one(start + i * frame_span, start + (i + 1) * frame_span) for i in range(strip_n)]
        keys, values, flags = bl.emit_strip(PART, SEGMENTS, frames_fields)
        json_str = _json.dumps({"part": PART, "start": start, "end": end, "strip_n": strip_n,
                                 "segments": SEGMENTS, "frames": frames_fields})
        fields = frames_fields[-1]   # topology columns below use the last frame (topology is static anyway)

    chain = [fields[s]["chain"] for s in SEGMENTS]
    index = [fields[s]["index"] for s in SEGMENTS]
    parent_chain = [fields[s]["parent_chain"] for s in SEGMENTS]
    slot = [fields[s]["slot"] for s in SEGMENTS]
    depth = [fields[s]["depth"] for s in SEGMENTS]
    relation = [fields[s]["relation"] for s in SEGMENTS]
    birth = [fields[s]["birth"] for s in SEGMENTS]
    parent_seg = [fields[s]["parent_seg"] for s in SEGMENTS]
    aggregate = [fields[s]["aggregate"] for s in SEGMENTS]

    # Task 2: part_total resolved through the same level-at-`end` machinery as any
    # segment (bl.resolve_part_total), and seg_sum from the SAME 6-category
    # reconciliation set Task 1's acceptance check uses. data_fraction stays None here
    # -- this component has no geometry (Sec 2.1); the renderer fills it in downstream.
    part_total, part_total_flag = bl.resolve_part_total(csv_path, end)
    seg_sum = sum((fields[s].get("level") or 0.0) for s in RECONCILIATION_SET if s in fields)
    part_scalars = bl.build_part_scalars(part_total, part_total_flag, seg_sum)
    json_str = _json.dumps(dict(_json.loads(json_str), part_scalars=part_scalars))

    # `aggregate` and `part_scalars` are appended at the END of the tuple, not inserted
    # alongside the other topology fields above -- every existing positional caller
    # (scripts/validate.py) unpacks this tuple by fixed index; inserting them earlier
    # would silently shift every index after them. Appending is the non-breaking option.
    return (keys, values, flags, list(SEGMENTS), chain, index, parent_chain, slot, depth,
            relation, birth, parent_seg, json_str, warning, aggregate, part_scalars)


# ---------------- main (GHPython entry point) ----------------
if "start" in globals():
    # TASKS_PRE_REAL_ESTATE.md Fix 4: the canonical check-year window is
    # start=year-1.0, end=year (I13: width=level at `end`; export_flags.py's own
    # `start, end = float(year) - 1.0, float(year)`; validate.py's every call site) --
    # a component driven at start=year, end=year+1 resolves a year late and its
    # filenames disagree with checks/baseline/ by one. `year` derives start/end
    # internally so that offset can't be misremembered; wiring `start`/`end` directly
    # still works for a free-form event window when `year` is left unwired.
    if "year" in globals() and year is not None:
        start, end = float(year) - 1.0, float(year)
    if start is None or end is None or not csv or not domains or not sigma_table or \
       not render_limits or not taxonomy:
        keys, values, flags, segments = [], [], [], []
        chain, index, parent_chain, slot, depth, relation, birth, parent_seg, aggregate = \
            [], [], [], [], [], [], [], [], []
        json, warning = "{}", ""
        part_scalars = bl.build_part_scalars(None, "absent")
    else:
        domains_map = bl.load_domains(domains)
        sigma_map = bl.load_sigma_table(sigma_table)
        render_limits_map = bl.load_render_limits(render_limits)
        taxonomy_map = load_taxonomy(taxonomy)
        _strip_n = strip_n if ("strip_n" in globals() and strip_n) else 1
        _csv_reconstructed = csv_reconstructed if ("csv_reconstructed" in globals() and csv_reconstructed) else None
        _csv_monthly_in = csv_monthly if ("csv_monthly" in globals() and csv_monthly) else None
        (keys, values, flags, segments, chain, index, parent_chain, slot, depth, relation,
         birth, parent_seg, json, warning, aggregate, part_scalars) = run(
            start, end, csv, domains_map, sigma_map, render_limits_map, taxonomy_map, _strip_n,
            _csv_reconstructed, _csv_monthly_in)
