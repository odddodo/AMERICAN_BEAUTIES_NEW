# -*- coding: utf-8 -*-
"""
bodylib — shared resolver engine for every market-body part (MARKET_BODY.md Sec 2.5).

Config-plus-call: a part supplies segment names/columns/domain keys and calls these
functions. No per-part logic belongs here — a fix made per-part instead of here is in
the wrong file (BUILD.md Sec 1).

GHPython-compatible: no f-strings, no walrus operator.
"""
import csv as _csv
import math as _math
import os as _os

# TASKS_PRE_REAL_ESTATE.md Fix 5 -- one canonical path per generated CSV, defined ONCE,
# not re-joined at every call site (four scripts drifting to two different locations for
# the same four bonds logs is exactly the failure this constant exists to stop). Logs
# live under parts/bonds/logs/; the two Step-2/Task-2 generated inputs live directly
# under parts/bonds/, alongside the hand-built part_bonds.csv they extend.
BONDS_LOG_FILES = ("births_computed.csv", "parent_child_log.csv",
                    "reconciliation_log.csv", "relation_derivation_log.csv")


def bonds_path(root, name):
    """-> the one canonical path for a generated bonds file. `root` is the caller's own
    ROOT (each script/component computes its own; bodylib has no opinion on where the
    tree lives). `name` in BONDS_LOG_FILES resolves under parts/bonds/logs/; anything
    else (part_bonds_reconstructed.csv, part_bonds_monthly.csv, ...) resolves directly
    under parts/bonds/. RECIPE.md Sec 7: a generated file has exactly one canonical path
    and exactly one writer."""
    if name in BONDS_LOG_FILES:
        return _os.path.join(root, "parts", "bonds", "logs", name)
    return _os.path.join(root, "parts", "bonds", name)


def load_series(path, seg_cols, period_col="period"):
    """CSV -> {seg_col: {period(float): value(float)}}. Blank cells are simply absent."""
    data = {c: {} for c in seg_cols}
    f = open(path, "r")
    try:
        for row in _csv.DictReader(f):
            try:
                t = float(row[period_col])
            except (KeyError, ValueError, TypeError):
                continue
            for c in seg_cols:
                v = row.get(c, "")
                if v not in (None, ""):
                    try:
                        data[c][t] = float(v)
                    except ValueError:
                        pass
    finally:
        f.close()
    return data


def blocks(series, gap=0.5):
    """Split a series' keys into contiguous [lo, hi] blocks. Used to detect a monthly
    event window inside csv_monthly so it can override the annual series locally."""
    ts = sorted(series.keys())
    out, cur = [], []
    for t in ts:
        if cur and (t - cur[-1]) > gap:
            out.append((cur[0], cur[-1]))
            cur = []
        cur.append(t)
    if cur:
        out.append((cur[0], cur[-1]))
    return out


def segment_series(key, start, end, data, mdata):
    """-> (series, is_monthly, terminus). TASKS_TO_SECOND_LEG.md Task 3: hoisted from
    part_chest_gh.py's own `_segment_series` (Task E precedent) so bonds gets the same
    monthly-event-window override instead of a second, drifting copy -- RECIPE.md Sec 0
    /I2's "one engine, no per-part special cases." Prefers a monthly block (from `mdata`,
    e.g. part_bonds_monthly.csv's quarterly rows) over the annual `data` series when BOTH
    `start` and `end` fall inside the same contiguous block; otherwise the annual
    series.

    `terminus` (TASKS_PRE_REAL_ESTATE.md Fix 1) is ALWAYS the annual record's own last
    observation (`max(data[key].keys())`), even when a monthly block is returned:
    freshness is a property of the RECORD (has this vintage settled?), not of the VIEW
    (which slice am I looking at?). Handing a truncated block's own max to resolve()'s
    data_or_fresh mislabels an interior high-resolution window as an unsettled edge --
    e.g. every point from 2007.75 onward inside part_bonds_monthly.csv (which ends
    2009.75) read 'fresh' under the old behaviour, desaturating the entire bond leg
    across 2008. `data.get(key)` can be empty/missing -- None then, matching resolve()'s
    own 'no terminus available' default."""
    terminus = max(data[key].keys()) if data.get(key) else None
    if mdata is not None:
        for lo, hi in blocks(mdata[key]):
            if lo <= start <= hi and lo <= end <= hi:
                sub = dict((k, v) for k, v in mdata[key].items() if lo <= k <= hi)
                return sub, True, terminus
    return data[key], False, terminus


def group_series(keys, start, end, data, mdata):
    """-> {key: (series, is_monthly, terminus)} for every key in `keys`, ALL sharing one
    is_monthly decision. TASKS_PRE_REAL_ESTATE.md Fix 2: frequency is a property of a
    parent-child GROUP, not a single segment. Deciding it per-key (plain
    `segment_series`, called independently for a parent and its children) let one column
    resolve from a real quarterly block while its sibling fell back to interpolated
    annual data, so `parent >= children` was being checked across two disagreeing views
    of the same window -- e.g. `treasuries` (has a quarterly column) reading a real Q3
    2009 point while `treasuries.nominal` (blank in the quarterly file) was still
    smeared across the whole calendar year, producing a parent SMALLER than its own
    children.

    Monthly is used for the group only if EVERY key in it has a monthly block covering
    [start, end]; if any one doesn't, EVERY key falls back to annual -- a partial
    monthly block is worse than none, because it silently produces an arithmetic
    contradiction rather than a visible gap. `mdata=None` always means annual for the
    whole group.

    `terminus` stays PER-KEY even under one shared frequency decision (Fix 1): different
    columns in one group can have genuinely different annual record lengths, and
    freshness is a property of each one's own record."""
    def _covers(key):
        series = mdata.get(key) if mdata is not None else None
        if not series:
            return False
        return any(lo <= start <= hi and lo <= end <= hi for lo, hi in blocks(series))

    use_monthly = mdata is not None and all(_covers(k) for k in keys)

    out = {}
    for key in keys:
        terminus = max(data[key].keys()) if data.get(key) else None
        if use_monthly:
            for lo, hi in blocks(mdata[key]):
                if lo <= start <= hi and lo <= end <= hi:
                    sub = dict((k, v) for k, v in mdata[key].items() if lo <= k <= hi)
                    out[key] = (sub, True, terminus)
                    break
        else:
            out[key] = (data[key], False, terminus)
    return out


FRESH_WINDOW = 2.0   # AMENDMENT_06_PALETTE_CONFIDENCE.md Sec 2: a 'data' point within this
                      # many years of the series' OWN latest point is real and sourced, but
                      # at the unsettled edge of the record (many macro series revise their
                      # latest 1-2 vintages) -- computed here, from each series' own max
                      # year, not hand-tagged per segment.


def resolve(series, t, fresh_window=FRESH_WINDOW, terminus=None):
    """-> (value, flag). flag in data|fresh|interp|sparse|clamp|none (I5).

    ENGINE-INTERNAL primitive, not the part-facing API (TASKS_PRE_REAL_ESTATE.md Fix 3).
    Still clamps BACKWARD before a series' own first observation -- a part file must
    call `resolve_gated` instead, which closes that path (honest 'absent', or
    'reconstructed' from a real sourced series, never a fabricated hold-backward). This
    function exists for `resolve_gated`'s own interior/forward delegation and for
    scripts doing historical analysis across a full series on purpose. The engine gate
    (`validate.py`'s `task5_engine_gate`) asserts no `parts/*/part_*_gh.py` file calls
    it directly.

    `fresh` is a refinement of `data`, never of `clamp`: a point querying exactly onto a
    real observation, within `fresh_window` years of that series' own most recent point,
    is fresh (real, sourced, provisional) -- distinct from `clamp` past the true series
    end, which stays `absent`-tier black (genuinely off the record, not merely unsettled).

    `terminus` (TASKS_PRE_REAL_ESTATE.md Fix 1): freshness is a property of the RECORD,
    not of whatever slice of it `series` happens to be. Default None preserves today's
    behaviour exactly (falls back to this series' own `ts[-1]`) -- every caller that
    doesn't opt in is unaffected. A caller resolving a truncated block (e.g.
    bl.segment_series' monthly override) should pass the annual record's own terminus so
    an interior high-resolution window is never mistaken for the record's unsettled edge.
    """
    if not series:
        return None, "none"
    ts = sorted(series.keys())
    record_end = terminus if terminus is not None else ts[-1]

    def data_or_fresh(tt):
        return "fresh" if tt >= record_end - fresh_window else "data"

    if t <= ts[0]:
        return series[ts[0]], (data_or_fresh(ts[0]) if t == ts[0] else "clamp")
    if t >= ts[-1]:
        return series[ts[-1]], (data_or_fresh(ts[-1]) if t == ts[-1] else "clamp")
    if t in series:
        return series[t], data_or_fresh(t)
    lo = max(k for k in ts if k < t)
    hi = min(k for k in ts if k > t)
    frac = (t - lo) / (hi - lo)
    return series[lo] + frac * (series[hi] - series[lo]), ("interp" if (hi - lo) <= 2 else "sparse")


def resolve_gated(series, t, reconstruct=None, fresh_window=FRESH_WINDOW, terminus=None):
    """-> (value, flag). CANON.md Part 8 step 2 / Sec 4.2's clamp-conflation fix: `resolve()`
    treats a query before a series' own first observation identically to one past its last --
    both return `clamp`, both render `absent`-tier black -- but a backward clamp does NOT skip
    geometry (bl.apply_render_limits only excludes absent/immaterial/aggregate, not clamp), so
    it renders a full-width stub at a fabricated level (the series' own first real value, held
    backward), mislabeled as sourced-adjacent. Confirmed concretely: head.eyes at 1939 rendered
    width 0.5666 -- its 1990 value, held backward 51 years.

    This function is the SAME guard part_bonds_gh.py's own 'immaterial' gate already used
    (`end >= min(series.keys())`), generalised here so every part gets it, not just bonds.
    `clamp` keeps its name but is now forward-only (TASKS_TO_SECOND_LEG.md's own explicit
    decision, not a rename to a new flag) -- interior and forward-past-the-last-observation
    behaviour is untouched, delegated straight to resolve().

    `reconstruct`: optional second {t: value} series of REAL, sourced pre-record levels (e.g.
    bonds.treasuries.nominal 1945-69 from FRED FYPUGDA188S, spliced against the series' own
    1970 start) -- never invented. If `t` is before the main series' first observation AND
    `reconstruct` covers that point (interpolated within `reconstruct` via the same resolve()
    machinery), returns that value flagged 'reconstructed'. Otherwise a pre-record query
    returns (None, 'absent') -- honest, not a fabricated clamp -- matching a segment's own
    birth gate ("doesn't exist yet" rather than "clamped to the first value").

    `terminus` (TASKS_PRE_REAL_ESTATE.md Fix 1): passed straight through to resolve() for
    the interior/forward case -- see resolve()'s own docstring. Not applied to the
    `reconstruct` lookups, which have their own, much older and already-settled record."""
    if not series:
        if reconstruct:
            return resolve(reconstruct, t, fresh_window)
        return None, "absent"
    first = min(series.keys())
    if t < first:
        if reconstruct and t >= min(reconstruct.keys()):
            v, _ = resolve(reconstruct, t, fresh_window)
            return v, "reconstructed"
        return None, "absent"
    return resolve(series, t, fresh_window, terminus)


def window(t, events, w_min=3.0, w_max=13.0, w_k=0.6):
    """Adaptive window (I8): narrows near an event, widens in calm stretches.
    events: list of fractional-year anchors (loaded from events.csv by the caller)."""
    if not events:
        return w_max
    d = min(abs(t - e) for e in events)
    w = w_min + w_k * d
    return w_min if w < w_min else (w_max if w > w_max else w)


def slope_std(series, t, w):
    """-> (slope, std) of `series` over [t-w/2, t+w/2]. w=None uses every point in
    `series` unfiltered (for a pre-scoped block, e.g. a monthly event window)."""
    pts = list(series.items()) if w is None else [(k, v) for k, v in series.items() if abs(k - t) <= w / 2.0]
    if len(pts) < 2:
        return 0.0, 0.0
    n = len(pts)
    sx = sum(p[0] for p in pts)
    sy = sum(p[1] for p in pts)
    sxx = sum(p[0] * p[0] for p in pts)
    sxy = sum(p[0] * p[1] for p in pts)
    den = n * sxx - sx * sx
    slope = 0.0 if den == 0 else (n * sxy - sx * sy) / den
    mean = sy / n
    std = (sum((p[1] - mean) ** 2 for p in pts) / n) ** 0.5
    return slope, std


def change_value(v_start, v_end, mode="ratio"):
    """-> change, in the units `mode` implies. Single source of truth so a live resolve()
    and compute_sigma_tables.py always compute `change` the same way for a given segment.

    mode="ratio": (v_end/v_start - 1) * 100 -- percent change. Correct for segments that
    are always positive and never near zero (e.g. labor util, debt/GDP, VIX).

    mode="diff": v_end - v_start -- a plain difference in the series' own (already
    percentage-point) units. Required for segments that are signed and cross or approach
    zero (chest.waist inflation, chest.heart M2 growth, head.neck curve slope): a ratio
    blows up whenever v_start is near zero (a real value observed here -- e.g. Dec 2008
    inflation at 0.1% turns an ordinary next-month move into a -41,541% "change"), which
    would dominate that segment's sigma-table statistics with a single artifact. This is
    a deliberate, documented deviation from a literal ratio-everywhere formula."""
    if mode == "diff":
        return v_end - v_start
    return (v_end / v_start - 1.0) * 100.0 if v_start else 0.0


def trailing_volatility(series, end, trail_years=10.0):
    """-> (vol, n): std-dev and observation count of `series` over [end-trail_years, end]
    -- independent of the display window (patch_01 amendment C / I13: thickness is a
    property of the era, not of the slice being viewed). A one-month display window would
    otherwise see ~2 points and read a standard deviation off them as if it meant
    something."""
    pts = [v for k, v in series.items() if end - trail_years <= k <= end]
    n = len(pts)
    if n < 2:
        return 0.0, n
    mean = sum(pts) / n
    var = sum((p - mean) ** 2 for p in pts) / n
    return var ** 0.5, n


def standardise(change, history):
    """-> sigma: z-score `change` against `history`, a list of comparable past change
    values (I11 — a 3-sigma Treasury move and a 3-sigma oil move render at equal
    amplitude). 0.0 if history is empty or has zero spread."""
    if not history:
        return 0.0
    n = len(history)
    mean = sum(history) / n
    var = sum((h - mean) ** 2 for h in history) / n
    std = var ** 0.5
    return 0.0 if std == 0 else (change - mean) / std


def load_sigma_table(path):
    """shared/sigma_tables.csv -> {key: {window_years(float): (mu, sigma, n)}} (patch_01
    amendment A / I11: window-matched history, computed once by
    scripts/compute_sigma_tables.py, never at resolve time)."""
    out = {}
    f = open(path, "r")
    try:
        for row in _csv.DictReader(f):
            try:
                key = row["key"]
                w = float(row["window_years"])
                mu = float(row["mu"])
                sigma = float(row["sigma"])
                n = int(row["n"])
            except (KeyError, ValueError):
                continue
            out.setdefault(key, {})[w] = (mu, sigma, n)
    finally:
        f.close()
    return out


def sigma_lookup(table, key, w):
    """-> (mu, sigma_stat, approx). Exact match if `w` equals a supported window length
    (within 1e-6yr); otherwise linearly interpolates mu/sigma between the two nearest
    supported windows for this key (or clamps to the nearest edge if `w` is outside the
    table's range) and returns approx=True. (0.0, 0.0, True) if `key` has no table rows
    at all (e.g. a brand-new segment with no sigma table built yet)."""
    rows = table.get(key)
    if not rows:
        return 0.0, 0.0, True
    windows = sorted(rows.keys())
    for ww in windows:
        if abs(ww - w) < 1e-6:
            mu, sigma, n = rows[ww]
            return mu, sigma, False
    if w <= windows[0]:
        mu, sigma, n = rows[windows[0]]
        return mu, sigma, True
    if w >= windows[-1]:
        mu, sigma, n = rows[windows[-1]]
        return mu, sigma, True
    lo = max(ww for ww in windows if ww < w)
    hi = min(ww for ww in windows if ww > w)
    t = (w - lo) / (hi - lo)
    mu_lo, sigma_lo, _ = rows[lo]
    mu_hi, sigma_hi, _ = rows[hi]
    return mu_lo + t * (mu_hi - mu_lo), sigma_lo + t * (sigma_hi - sigma_lo), True


def percentile(values, p):
    """p in [0,100]. Linear-interpolated percentile (numpy's default 'linear' method) --
    no numpy dependency, so this runs the same in GHPython/IronPython as in CPython."""
    s = sorted(values)
    n = len(s)
    if n == 0:
        return 0.0
    if n == 1:
        return s[0]
    k = (p / 100.0) * (n - 1)
    f = int(k)
    c = min(f + 1, n - 1)
    if f == c:
        return s[f]
    d = k - f
    return s[f] + d * (s[c] - s[f])


def build_domain(values, space="linear", p_lo=2.0, p_hi=98.0):
    """-> domain dict {space, lo, hi, t_lo, t_hi, p_lo, p_hi, n} (AMENDMENT_03 Sec 1 /
    I16). `lo`/`hi` bound the p_lo-p_hi percentile CORE of the series (not the raw
    min/max) so a single century-scale outlier can't dominate the visible range; `t_lo`/
    `t_hi` size the tanh tail compression so the historical extreme still lands near
    0.01/0.99 of the band instead of clipping. `space="log"` for series with
    multiplicative dynamics and a wide range (nominal gold, market cap) -- values <= 0
    are dropped for a log domain, since they have no logarithm."""
    v = [_math.log(x) for x in values if x > 0] if space == "log" else list(values)
    if not v:
        return {"space": space, "lo": 0.0, "hi": 1.0, "t_lo": 1.0, "t_hi": 1.0,
                "p_lo": p_lo, "p_hi": p_hi, "n": 0}
    lo, hi = percentile(v, p_lo), percentile(v, p_hi)
    vmin, vmax = min(v), max(v)
    t_lo = max((lo - vmin) / 1.1, 1e-9)
    t_hi = max((vmax - hi) / 1.1, 1e-9)
    return {"space": space, "lo": lo, "hi": hi, "t_lo": t_lo, "t_hi": t_hi,
            "p_lo": p_lo, "p_hi": p_hi, "n": len(v)}


def normalise(value, domain):
    """-> 0..1 against a FROZEN percentile domain with soft-compressed tails (I12, I16,
    AMENDMENT_03 Sec 1). `domain` is one entry from load_domains() -- a dict with
    space/lo/hi/t_lo/t_hi. None if value is unmeasured.

    The core [lo,hi] (the domain's own p_lo-p_hi percentile band) maps linearly onto
    [0.05,0.95] -- 90% of the visible range for the *ordinary* variation the reading
    protocol actually needs to see. Below lo or above hi, a tanh tail asymptotically
    approaches 0/1 without ever reaching it: a Depression-era outlier stays
    distinguishable from a merely-unusual year instead of consuming three-quarters of
    the scale (the bug this replaces: chest.labor's old 74-100 min/max domain put a full
    recession's IQR at roughly 0.05 of the band)."""
    if value is None:
        return None
    space = domain.get("space", "linear")
    v = _math.log(value) if (space == "log" and value > 0) else value
    lo, hi, t_lo, t_hi = domain["lo"], domain["hi"], domain["t_lo"], domain["t_hi"]
    if v <= lo:
        return 0.05 * (1.0 + _math.tanh((v - lo) / t_lo))
    if v >= hi:
        return 0.95 + 0.05 * _math.tanh((v - hi) / t_hi)
    if hi == lo:
        return 0.5
    return 0.05 + 0.90 * (v - lo) / (hi - lo)


def resolution_ok(series, domain, threshold=0.30):
    """-> (ok, iqr_band): True if the series' interquartile range occupies at least
    `threshold` of the normalised [0,1] band under `domain` (AMENDMENT_03 Sec 2). A
    domain that fails this is too wide for its own data -- ordinary variation reads as
    flat -- and should be tightened (try 5/95, then 10/90) and re-tested, not shipped."""
    values = list(series.values()) if isinstance(series, dict) else list(series)
    if len(values) < 4:
        return True, None   # too few points to have a meaningful IQR at all
    q1, q3 = percentile(values, 25), percentile(values, 75)
    iqr_band = normalise(q3, domain) - normalise(q1, domain)
    return iqr_band >= threshold, iqr_band


def clamp(v, a, b):
    return a if v < a else (b if v > b else v)


def remap(x, lo, hi):
    """-> lo + x*(hi-lo): linear remap of a normalised x (already clamped to [0,1]) into
    the visible render band [lo, hi] (AMENDMENT_02_RENDER_LIMITS.md / I15). Never
    truncates -- unlike clamp(), every distinct input maps to a distinct output, so a
    segment at 1% of its domain and one at 11% stay visually distinguishable instead of
    both flattening onto the same floor stub."""
    return lo + x * (hi - lo)


def allocate_thickness(shares, t_min, t_max, total=1.0):
    """Water-filling allocation (AMENDMENT_02_RENDER_LIMITS.md Sec 3): remaps volatility
    `shares` (already normalised to sum to `total`) into per-segment thickness bounded by
    [t_min, t_max], still summing to `total`. Unlike a plain remap, thickness can't just
    be rescaled independently per segment -- the part's total extent is fixed (I3) -- so
    segments over t_max give up their excess to the segments with headroom, in
    proportion to that headroom, repeating until nothing is left to redistribute.
    Raises ValueError on an infeasible config (n*t_min > total or n*t_max < total)
    rather than silently squashing -- that is a config error, not a runtime one."""
    n = len(shares)
    if n * t_min > total:
        raise ValueError("t_min too large for %d segments" % n)
    if n * t_max < total:
        raise ValueError("t_max too small for %d segments" % n)

    free = total - n * t_min
    t = [t_min + s * free for s in shares]

    capped = [False] * n
    for _ in range(n):   # terminates: at least one more segment gets capped per pass
        over = [i for i in range(n) if not capped[i] and t[i] > t_max]
        if not over:
            break
        excess = sum(t[i] - t_max for i in over)
        for i in over:
            t[i] = t_max
            capped[i] = True
        free_idx = [i for i in range(n) if not capped[i]]
        if not free_idx:
            break
        pool = sum(t[i] - t_min for i in free_idx)
        for i in free_idx:
            share = (t[i] - t_min) / pool if pool > 0 else 1.0 / len(free_idx)
            t[i] += excess * share
    return t


def allocate_thin_shares(vols, thin, present, min_t):
    """-> {seg: raw_thickness_share} for every seg in `present`, summing to 1.0.
    TASKS_TO_SECOND_LEG.md Task 5.1: hoisted out of THREE near-identical per-part copies
    (part_chest_gh.py, part_head_gh.py, part_bonds_gh.py's own resolve_part blocks) --
    the duplication that caused two of them (chest, head) to get it wrong (no
    present-filter, so an absent segment's own floor share silently ate into what its
    present siblings should have gotten -- Step 2's engine-level renormalisation in
    apply_render_limits patched the SYMPTOM; this is the root-cause fix) while bonds got
    it right. One copy, called by all three -- RECIPE.md Sec 0 / MARKET_BODY.md Sec 2.5.

    `vols`: {seg: raw trailing volatility}, ANY segment, present or not (indexed, not
    filtered, by the caller). `thin`: {seg: bool}, `n_obs < MIN_OBS` for that segment.
    `present`: the caller's own already-filtered list (present-and-material, not
    absent/immaterial/aggregate -- callers differ on exactly what "present" excludes, so
    this function trusts the list rather than re-deriving it from flags it has no access
    to). `min_t`: the floor a 'thin' segment gets instead of a volatility-proportional
    share.

    A segment not in `present` gets no entry here -- the caller sets its own thickness to
    0.0 separately (bl.apply_render_limits already does this for its own absent/aggregate
    list; this function only ever computes shares for the segments that will actually
    render)."""
    if not present:
        return {}
    valid_vols = dict((s, vols[s]) for s in present if not thin.get(s))
    sv = sum(valid_vols.values())
    if not valid_vols or sv <= 0:
        return dict((s, 1.0 / len(present)) for s in present)
    n_thin = len(present) - len(valid_vols)
    remaining = max(0.0, 1.0 - min_t * n_thin)
    return dict((s, min_t if thin.get(s) else remaining * (vols[s] / sv)) for s in present)


def load_render_limits(path):
    """shared/render_limits.csv -> {(part, strip_bool): (w_min, w_max, t_min, t_max)}
    (AMENDMENT_02_RENDER_LIMITS.md Sec 4). `strip_bool` selects the raised-floor row set
    used when strip_n>1 (small multiples need chunkier minima to stay readable)."""
    out = {}
    f = open(path, "r")
    try:
        for row in _csv.DictReader(f):
            try:
                key = (row["part"], row["strip"] in ("1", "true", "True"))
                out[key] = (float(row["w_min"]), float(row["w_max"]),
                            float(row["t_min"]), float(row["t_max"]))
            except (KeyError, ValueError):
                pass
    finally:
        f.close()
    return out


def apply_render_limits(fields, segments, w_min, w_max, t_min, t_max):
    """Final transform on already-correct numbers (AMENDMENT_02_RENDER_LIMITS.md) --
    call this AFTER a part's normal resolve, never as part of computing level/sigma/w.
    Remaps each segment's top/bottom from [0,1] into [w_min,w_max] (I15, never
    truncates), and reallocates the thickness shares (already summing to 1) into
    [t_min,t_max] via water-filling, still summing to 1. Mutates and returns `fields`.

    Deliberately NOT rounded: AMENDMENT_02_RENDER_LIMITS.md Sec 5 check 3 requires
    abs(sum(thickness) - 1.0) < 1e-9, and rounding each segment's share independently
    (e.g. to 4dp) can drift the sum by up to ~n*5e-5 -- past that tolerance even though
    each individual value looks fine. Round only for display, never before/during a
    sum-to-1 check.

    AMENDMENT_04_BRANCHING.md Sec 3: a segment flagged 'absent' or 'immaterial' is
    skipped entirely here -- its top/bottom stay at literal 0 (the I15 floor must NOT
    apply to a segment that doesn't exist yet, or the clamp renders a nonexistent asset
    as a visible stub), and it is excluded from the thickness allocator's `n` (present
    segments only) rather than being given a hidden floor share -- every OTHER present
    segment gets thinner as new ones are born, which is the correct, meaningful reading
    (the limb subdivides as the market matures).

    TASKS_BONDS_STRUCTURAL.md Task 1c: a segment whose `fields[seg]['aggregate']` is
    True (an organisational node like bonds.treasuries -- present for resolution and
    reconciliation, but never drawn) is excluded the same way as absent/immaterial, so
    it never competes for thickness share against the real segments that actually
    render. Engine-level, not bonds-specific: any future part with aggregate nodes gets
    this for free."""
    present = [s for s in segments if "absent" not in fields[s].get("flag", "") and
               "immaterial" not in fields[s].get("flag", "") and
               not fields[s].get("aggregate", False)]
    absent = [s for s in segments if s not in present]

    for seg in present:
        f = fields[seg]
        f["top"] = remap(f["top"], w_min, w_max)
        f["bottom"] = remap(f["bottom"], w_min, w_max)
    for seg in absent:
        fields[seg]["top"] = 0.0
        fields[seg]["bottom"] = 0.0

    if present:
        # TASKS_TO_SECOND_LEG.md Step 2: renormalise BEFORE water-filling, defensively --
        # allocate_thickness's own docstring assumes `shares` already sum to `total`, which
        # held for every caller only because every segment was always "present" (the
        # clamp-before-first-observation bug kept nothing genuinely absent). Now that
        # resolve_gated can legitimately drop a segment to 'absent' while its siblings stay
        # present (e.g. head.eyes pre-1990 while crown/jaw/neck are real), a part's own raw
        # per-segment thickness share (computed over ALL segments, absent ones included --
        # chest/head's own resolve_part blocks do this; bonds already self-filters) no
        # longer sums to 1.0 across just `present`. Renormalising here, once, at the engine
        # level, fixes the symptom for every part uniformly -- the root cause (three
        # near-identical, inconsistently-filtered thickness blocks) is Task 5's own dedup.
        shares = [fields[seg]["thickness"] for seg in present]
        ssum = sum(shares)
        if ssum > 0:
            shares = [s / ssum for s in shares]
        else:
            shares = [1.0 / len(present)] * len(present)
        allocated = allocate_thickness(shares, t_min, t_max, total=1.0)
        for seg, t in zip(present, allocated):
            fields[seg]["thickness"] = t
    for seg in absent:
        fields[seg]["thickness"] = 0.0
    return fields


def load_domains(path):
    """shared/domains.csv -> {key: domain_dict}. Frozen (I12) -- never recomputed at
    render time. domain_dict = {space, lo, hi, t_lo, t_hi} (AMENDMENT_03 Sec 1); the
    csv's p_lo/p_hi/n/freq columns are provenance, not needed to resolve, so they're not
    carried into the returned dict."""
    out = {}
    f = open(path, "r")
    try:
        for row in _csv.DictReader(f):
            try:
                out[row["key"]] = {
                    "space": row.get("space") or "linear",
                    "lo": float(row["lo"]), "hi": float(row["hi"]),
                    "t_lo": float(row["t_lo"]), "t_hi": float(row["t_hi"]),
                }
            except (KeyError, ValueError):
                pass
    finally:
        f.close()
    return out


def load_events(path):
    """shared/events.csv -> sorted list of fractional-year anchors (start/end/key_date,
    each converted separately -- an event with both a start and end contributes two
    anchors). Mid-month (day 15) assumed when no day is given (I8)."""
    def to_frac(datestr):
        parts = datestr.split("-")
        y = int(parts[0])
        m = int(parts[1])
        d = int(parts[2]) if len(parts) > 2 else 15
        return y + (m - 1) / 12.0 + (d / 30.0) / 12.0

    anchors = []
    f = open(path, "r")
    try:
        for row in _csv.DictReader(f):
            for field in ("key_date", "start", "end"):
                v = row.get(field, "")
                if v:
                    anchors.append(to_frac(v))
    finally:
        f.close()
    return sorted(anchors)


def resolve_part_total(csv_path, end, col="part_total"):
    """-> (value, flag). TASKS_BONDS_STRUCTURAL.md Task 2: `part_total` resolved through
    the SAME machinery as an ordinary segment -- the level at `end` (I13), not a window
    mean -- so it inherits the same data|fresh|interp|sparse|clamp flag vocabulary.
    (None, 'absent') if the column has no data at all yet, matching a segment's own
    birth gate (a query before the column's own first populated year is "doesn't exist
    yet", not "clamped to the first value"). Chest and head never call this -- they
    carry no `part_total` column at all (Sec 1.5: meaningful only for limbs, whose
    segments are components of one summable quantity)."""
    series = load_series(csv_path, [col], "period")[col]
    if not series or end < min(series.keys()):
        return None, "absent"
    return resolve(series, end)


def build_part_scalars(part_total, part_total_flag, seg_sum=None, data_fraction=None):
    """-> the `part_scalars` dict (TASKS_BONDS_STRUCTURAL.md Task 2): `part_total` has no
    legal `<part>.<segment>.<field>` key (MARKET_BODY.md Sec 2.2 is three-level;
    `part_total` is a two-level, part-wide scalar) so it does not belong in emit()'s
    keys/values -- it is a SEPARATE component output, alongside `keys`/`values`/`flags`/
    `segments`, not folded into them.

    `residual_pct` = (seg_sum - part_total) / part_total * 100, the SAME formula every
    reconciliation check in this project already uses -- computed once here so a part's
    own run() never re-derives it slightly differently. None when `part_total` is None
    (chest/head, or a bonds query before 1945) -- every reconciliation consumer must
    skip a None `part_total`, not treat it as zero.

    `data_fraction` is None here: this function runs at GENERATOR time, which has no
    geometry (Sec 2.1) and therefore cannot know it -- render/body_renderer_gh.py
    computes the real value from lib/render3d.py's compute_geometry() output. A caller
    that has both (e.g. a snapshot exporter run after the renderer) overwrites this
    field; a generator running alone leaves it None, honestly."""
    residual_pct = None
    if part_total is not None and part_total != 0 and seg_sum is not None:
        residual_pct = round((seg_sum - part_total) / part_total * 100.0, 4)
    return {
        "part_total": part_total,
        "part_total_flag": part_total_flag,
        "data_fraction": data_fraction,
        "seg_sum": round(seg_sum, 4) if seg_sum is not None else None,
        "residual_pct": residual_pct,
    }


REAL_FLAGS = ("data", "fresh")   # I5: the only two flags meaning "genuinely measured here"


def derive_one_child(parent_level, parent_flag, children):
    """TASKS_BONDS_B3b.md Task F2: a parent's level can never be smaller than the sum of
    its own live children (Task F1's own assertion) -- when it is, and exactly one live
    child is at fault, that child is corrected by subtraction rather than left on its own
    (often interpolated, sometimes wildly wrong) resolved value. This is an accounting
    identity (parent = sum of parts), not a fabrication (I4): the number comes entirely
    from already-measured quantities, just recombined.

    `children`: list of (name, level, flag, is_live) -- `level`/`flag` are each child's
    OWN raw resolved value, independent of birth-gating (accounting doesn't care whether
    a child is material enough to render yet; a real dollar is a real dollar either way).
    `is_live` marks whether that child is past its own birth (i.e. whether it could ever
    be the ONE segment this function solves for -- a not-yet-born child is always treated
    as a known, subtracted quantity, never as the unknown).

    -> {name: (derived_level, "derived")} for at most one child, or {} if nothing
    qualifies:
      - parent must itself be real (`data`/`fresh`) -- deriving a child from an already-
        uncertain parent would compound one estimate on top of another.
      - among the LIVE children, EXACTLY ONE may be non-real (not `data`/`fresh`). Every
        OTHER live child must itself be real, so it can be trusted as a known quantity in
        the subtraction. Two or more simultaneously non-real live children make the group
        UNDERDETERMINED -- one total, multiple unknowns, no way to tell which one moved --
        and this function derives nothing; the caller must log that, never guess.
    """
    if parent_level is None or parent_flag not in REAL_FLAGS:
        return {}
    live = [c for c in children if c[3]]
    non_real_live = [c for c in live if c[2] not in REAL_FLAGS]
    if len(non_real_live) != 1:
        return {}
    target = non_real_live[0][0]
    known_sum = sum(c[1] for c in children if c[0] != target and c[1] is not None)
    return {target: (parent_level - known_sum, "derived")}


def emit(part, segments, fields):
    """Assemble canonical keys/values/flags.
    segments: ordered list of segment names, proximal -> distal.
    fields:   {segment_name: {field_name: value, ...,  'flag': str}}
              field_name in level|sigma|top|bottom|thickness (Sec 2.2).
    -> (keys, values, flags): keys = '<part>.<segment>.<field>' in canonical order;
       flags has one entry per segment, parallel to `segments`."""
    field_order = ("level", "sigma", "top", "bottom", "thickness")
    keys, values, flags = [], [], []
    for seg in segments:
        seg_fields = fields.get(seg, {})
        for f in field_order:
            if f in seg_fields:
                keys.append(part + "." + seg + "." + f)
                values.append(seg_fields[f])
        flags.append(seg_fields.get("flag", "none"))
    return keys, values, flags


def emit_strip(part, segments, frames_fields):
    """Like emit(), but for a list of per-frame fields dicts -- patch_01's strip_n>1
    (I14: beyond ~3yr, a sequence of small bodies replaces one averaged body; net change
    over a decade stops standing in for the path). Keys are suffixed '.f0', '.f1', ... one
    per frame; flags are frame-major (all of frame 0's per-segment flags, then frame 1's,
    ...), so len(flags) == len(segments) * len(frames_fields)."""
    keys, values, flags = [], [], []
    for i, fields in enumerate(frames_fields):
        fk, fv, ff = emit(part, segments, fields)
        keys.extend([k + ".f" + str(i) for k in fk])
        values.extend(fv)
        flags.extend(ff)
    return keys, values, flags
