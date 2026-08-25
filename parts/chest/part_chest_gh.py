# -*- coding: utf-8 -*-
"""
part_chest_gh.py -- Chest resolver, Grasshopper Python component.
Thin: a config block plus a bodylib call (MARKET_BODY.md Sec 2.5). Emits normalised
numbers under stable keys -- builds no geometry (Sec 2.1).

INPUTS (add on the component, matching names & types)
    year         float   optional. TASKS_PRE_REAL_ESTATE.md Fix 4: the canonical
                         check-year window -- when wired (non-None), overrides start/end
                         for this solve with start=year-1.0, end=year (matches
                         export_flags.py/validate.py exactly). Leave unwired for a
                         free-form start/end window.
    start        float   window start, fractional year ok (e.g. 2008.0). Ignored when
                         `year` is wired.
    end          float   window end (e.g. 2008.9167). Ignored when `year` is wired.
    csv          str     full path to part_chest.csv (required, Item access)
    csv_monthly  str     full path to part_chest_monthly.csv (optional, Item access)
    domains      str     full path to shared/domains.csv (required, Item access)
    sigma_table  str     full path to shared/sigma_tables.csv (required, Item access) --
                         window-matched history for sigma (patch_01 amendment A / I11)
    render_limits str    full path to shared/render_limits.csv (required, Item access) --
                         absolute render bounds, applied as a remap not a truncation
                         (patch_02, AMENDMENT_02_RENDER_LIMITS.md / I15)
    events       str     full path to shared/events.csv (reserved -- feeds only a
                         suggested default window; the window is the [start,end] range
                         you pass in, never inferred, per Sec 2.4)
    strip_n      int     default 1. When >1, splits [start,end] into N equal
                         sub-windows and emits N resolutions (keys suffixed .f0/.f1/...)
                         instead of one averaged body -- MARKET_BODY.md I14/Sec 2.3b:
                         beyond ~3 years a single body's net change stops standing in
                         for the path. Also selects render_limits' raised-floor row set.

OUTPUTS
    keys      list of str    '<part>.<segment>.<field>' (or '....<field>.fN' when
                             strip_n>1), canonical order (Sec 2.2). `top`/`bottom` are
                             already remapped into [w_min,w_max]; `thickness` already
                             water-filled into [t_min,t_max] and summing to 1 -- see
                             render_limits.
    values    list of float  parallel to keys
    flags     list of str    one per segment (frame-major if strip_n>1: all of frame 0's
                             segment flags, then frame 1's, ...), comma-joined:
                             data|interp|sparse|clamp, plus 'approx' (window length
                             interpolated in sigma_table) and/or 'thin' (thickness below
                             MIN_OBS, patch_01 amendment D)
    segments  list of str    segment names, proximal -> distal
    json      str            the whole resolution as one object, for export
    warning   str            non-empty if the window is under 1 month (a body frozen by
                             construction, not a faster one) or over 3 years with
                             strip_n<=1 (suggests a strip instead of one averaged body) --
                             MARKET_BODY.md Sec 2.3b

GHPython-compatible: no f-strings, no walrus operator. No RhinoCommon import needed --
this component is pure Python.
"""
import sys
import json as _json

_LIB = r"C:\Users\dodo\Documents\WIEDENSKI\WORK\OWN\AMERICAN_BEAUTIES\01_RESTRUCTURE\lib"
if _LIB not in sys.path:
    sys.path.insert(0, _LIB)
# bodylib is under active development -- GHPython/IronPython caches modules by name
# across a Grasshopper session, so an edit on disk otherwise wouldn't be picked up
# until Rhino restarts. Force a fresh read every solve.
if "bodylib" in sys.modules:
    del sys.modules["bodylib"]
import bodylib as bl

PART = "chest"
SEGMENTS = ["labor", "shoulders", "heart", "waist", "hips"]
SEG_COL = {
    "labor": "seg_labor", "shoulders": "seg_shoulders", "heart": "seg_heart",
    "waist": "seg_waist", "hips": "seg_hips",
}
# waist (inflation) and heart (M2 growth) are signed and cross/approach zero -- a percent
# ratio blows up there (see bodylib.change_value's docstring). Keep in sync with
# scripts/compute_sigma_tables.py's SIGNED_DIFF_SEGMENTS.
CHANGE_MODE = {"waist": "diff", "heart": "diff"}

# constants live in one block (Sec 2.3)
TAPER_GAIN = 0.06
SIGMA_CLAMP = 3.0
MIN_T = 0.05
TRAIL_YEARS = 10.0   # thickness's fixed trailing period, independent of start/end (I13-C)
MIN_OBS = 24         # fewer trailing observations -> segment flagged 'thin'
# fallback if a key is somehow missing from domains.csv -- shouldn't happen in practice
DEFAULT_DOMAIN = {"space": "linear", "lo": 0.0, "hi": 1.0, "t_lo": 1.0, "t_hi": 1.0}


def resolve_part(start, end, csv_path, csv_monthly_path, domains, sigma_table):
    data = bl.load_series(csv_path, list(SEG_COL.values()))
    mdata = bl.load_series(csv_monthly_path, list(SEG_COL.values())) if csv_monthly_path else None

    fields = {}
    vols = {}
    thin = {}
    for seg in SEGMENTS:
        key = SEG_COL[seg]
        mode = CHANGE_MODE.get(seg, "ratio")
        series, monthly, terminus = bl.segment_series(key, start, end, data, mdata)

        # CANON.md Part 8 step 2: resolve_gated, not resolve() -- a query before this
        # segment's own first observation is honestly 'absent' (zero geometry), never a
        # fabricated backward clamp. No reconstruction source for any chest segment (all
        # five were sourced together, 1928-29); reconstruct=None, pure bugfix here.
        # TASKS_PRE_REAL_ESTATE.md Fix 1: `terminus` is the ANNUAL record's own last
        # point even when `series` is a truncated monthly block -- freshness is a
        # property of the record, not of this window's own slice of it.
        v_end, flag = bl.resolve_gated(series, end, terminus=terminus)
        v_start, _ = bl.resolve_gated(series, start, terminus=terminus)

        change = bl.change_value(v_start, v_end, mode) if (v_start is not None and v_end is not None) else 0.0
        mu, sigma_stat, approx = bl.sigma_lookup(sigma_table, PART + "." + seg, end - start)
        sigma = 0.0 if sigma_stat == 0 else (change - mu) / sigma_stat

        # thickness is a property of the era, not the slice being viewed (I13-C) --
        # always from the annual series' own fixed trailing period, even inside a
        # monthly-override block.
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
        if thin[seg]:
            flag_parts.append("thin")

        fields[seg] = {
            "level": v_end,
            "sigma": round(sigma, 4),
            "top": bl.clamp(w - h, 0.0, 1.0),
            "bottom": bl.clamp(w + h, 0.0, 1.0),
            "flag": ",".join(flag_parts),
            "width": round(w, 4),        # pre-taper normalised width -- metadata, not an emit() key
            "volatility": round(vol, 4), # raw (un-normalised) std over the trailing period -- metadata
        }

    # Thickness: segments with enough trailing observations share proportional to their
    # own volatility; 'thin' segments (or an all-thin part) get an equal floor share
    # instead (patch_01 amendment C) -- graceful per-segment degradation rather than an
    # all-or-nothing collapse, matching I9's emergence principle.
    # Not rounded here: these shares feed straight into apply_render_limits'
    # water-filling allocation (AMENDMENT_02_RENDER_LIMITS.md Sec 3), which is only
    # guaranteed to sum to 1.0 if its input does too -- round once, at the very end,
    # after that allocation, not before it.
    # TASKS_TO_SECOND_LEG.md Task 5.1: present-filtered (post-Step-2, a chest segment can
    # legitimately be 'absent' pre-1929 -- an absent segment must not silently take a
    # floor share that belongs to its present siblings). One shared allocator, not a
    # local copy -- bl.allocate_thin_shares, also used by head/bonds.
    present = [s for s in SEGMENTS if "absent" not in fields[s]["flag"]]
    for seg, t in bl.allocate_thin_shares(vols, thin, present, MIN_T).items():
        fields[seg]["thickness"] = t
    for seg in SEGMENTS:
        if seg not in present:
            fields[seg]["thickness"] = 0.0

    return fields


MIN_WINDOW_YEARS = 1.0 / 12.0   # < 1 month: warn (only market-priced series update daily)
STRIP_WINDOW_YEARS = 3.0        # > 3 years with strip_n<=1: suggest a strip (I14)


def run(start, end, csv_path, csv_monthly_path, domains_map, sigma_map, render_limits_map, strip_n=1):
    """Orchestrates resolve_part over 1 or (strip_n>1) N equal sub-windows, applies the
    render-limits remap/water-filling (AMENDMENT_02_RENDER_LIMITS.md -- a final transform
    on already-correct numbers, done here rather than inside resolve_part), and builds the
    window-guidance warning (Sec 2.3b). Factored out of the GHPython entry point so it's
    callable/testable the same way in and out of Grasshopper.
    -> (keys, values, flags, json_str, warning)."""
    strip_n = int(strip_n) if strip_n and strip_n > 1 else 1
    span = end - start
    is_strip = strip_n > 1
    w_min, w_max, t_min, t_max = render_limits_map.get((PART, is_strip), (0.0, 1.0, MIN_T, 1.0))

    warn_parts = []
    if span < MIN_WINDOW_YEARS:
        warn_parts.append("window under 1 month: only market-priced series update "
                           "daily (CPI/unemployment/M2/spreads are monthly, GDP "
                           "quarterly) -- this renders a body frozen by "
                           "construction, not a faster one")
    if span > STRIP_WINDOW_YEARS and strip_n <= 1:
        warn_parts.append("window over 3 years with strip_n=1: a single body's net "
                           "change no longer stands in for the path (I14) -- "
                           "consider strip_n>1 to render a strip instead")
    warning = " | ".join(warn_parts)

    if strip_n <= 1:
        fields = resolve_part(start, end, csv_path, csv_monthly_path, domains_map, sigma_map)
        bl.apply_render_limits(fields, SEGMENTS, w_min, w_max, t_min, t_max)
        keys, values, flags = bl.emit(PART, SEGMENTS, fields)
        json_str = _json.dumps({"part": PART, "start": start, "end": end,
                                 "segments": SEGMENTS, "fields": fields})
    else:
        frame_span = span / strip_n
        frames_fields = []
        for i in range(strip_n):
            fs, fe = start + i * frame_span, start + (i + 1) * frame_span
            f = resolve_part(fs, fe, csv_path, csv_monthly_path, domains_map, sigma_map)
            bl.apply_render_limits(f, SEGMENTS, w_min, w_max, t_min, t_max)
            frames_fields.append(f)
        keys, values, flags = bl.emit_strip(PART, SEGMENTS, frames_fields)
        json_str = _json.dumps({"part": PART, "start": start, "end": end, "strip_n": strip_n,
                                 "segments": SEGMENTS, "frames": frames_fields})

    # TASKS_BONDS_STRUCTURAL.md Task 2: chest has no part_total column at all (Sec 1.5 --
    # its segments measure unrelated things, not components of one summable quantity), so
    # part_scalars is always the all-None shape. Every reconciliation consumer must skip a
    # None part_total rather than treat it as zero -- this makes that explicit in code,
    # not just implicit in the CSV being blank.
    part_scalars = bl.build_part_scalars(None, "absent")
    json_str = _json.dumps(dict(_json.loads(json_str), part_scalars=part_scalars))

    return keys, values, flags, json_str, warning, part_scalars


# ---------------- main (GHPython entry point) ----------------
# Grasshopper injects start/end/csv/csv_monthly/domains/sigma_table/render_limits/events/
# strip_n as module globals; guard with globals() so this file can also be `import`ed by
# scripts/validate.py.
segments = SEGMENTS
if "start" in globals():
    # TASKS_PRE_REAL_ESTATE.md Fix 4: the canonical check-year window is
    # start=year-1.0, end=year -- see part_bonds_gh.py's own comment at the same point
    # for the full rationale. `year` (optional) overrides start/end when wired.
    if "year" in globals() and year is not None:
        start, end = float(year) - 1.0, float(year)
    if start is None or end is None or not csv or not domains or not sigma_table or not render_limits:
        keys, values, flags, json, warning = [], [], [], "{}", ""
        part_scalars = bl.build_part_scalars(None, "absent")
    else:
        domains_map = bl.load_domains(domains)
        sigma_map = bl.load_sigma_table(sigma_table)
        render_limits_map = bl.load_render_limits(render_limits)
        _csv_monthly_in = csv_monthly if ("csv_monthly" in globals() and csv_monthly) else None
        _strip_n = strip_n if ("strip_n" in globals() and strip_n) else 1
        keys, values, flags, json, warning, part_scalars = run(start, end, csv, _csv_monthly_in, domains_map,
                                                                 sigma_map, render_limits_map, _strip_n)
