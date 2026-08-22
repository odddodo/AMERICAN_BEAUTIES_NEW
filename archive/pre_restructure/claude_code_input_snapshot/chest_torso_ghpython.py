# -*- coding: utf-8 -*-
"""
CHEST TORSO  ·  Grasshopper Python component
Builds the 5-segment economic "torso" for any year from chest_data.csv.

INPUTS (add on the component, matching names & types)
    year         float   e.g. 1980.0   (fractional ok: 2008.75 ~= Oct 2008)
    csv          str     full path to chest_data.csv (annual)
    csv_monthly  str     full path to chest_data_monthly.csv (optional; event-window
                         fine resolution). When `year` falls inside a monthly block's
                         own [min,max], that block's points are used in place of the
                         annual series (both for level and for slope/vol), so
                         pre/post-event torsos are exact rather than smoothed.
    scale        float   size multiplier (default 1.0)
    plane        Plane   base plane (optional; default World XY)

OUTPUTS
    srf    5 segment surfaces, top->bottom: labor, shoulders, heart, waist, hips
    crv    5 segment outline curves
    col    5 colours parallel to srf  (wire into a Custom Preview 'C' input)
    info   text: value, source-flag, width, taper, volatility per segment
    flags  5 reliability flags parallel to srf/col: data|interp|sparse|clamp|none

ENCODING (identical to the generated diagrams)
    WIDTH     = level      (util, M2/GDP, M2 growth, inflation, debt/GDP)
    TAPER     = tendency   (slope over an adaptive window; wider-downward = rising)
    THICKNESS = volatility (spread over the window; relative, fixed total height)
The window narrows near events and widens in calm stretches.

FLAGS in `info`:  data = exact year present · interp = between adjacent years
                  sparse = interpolated across a gap >2 yr (e.g. M2 today) · clamp = past series end
"""
import Rhino
import Rhino.Geometry as rg
from System.Drawing import Color
import csv as _csv

# ---- tunables (edit to taste; these reproduce the drawn diagrams) ----
MIN_H, TOTAL_H = 20.0, 170.0     # segment min thickness & fixed total height
TAPER_MAX      = 16.0            # max taper each side
W_MIN, W_MAX, W_K = 3.0, 13.0, 0.6   # adaptive window (yr): w = clamp(W_MIN+W_K*d, W_MIN, W_MAX)
MIN_W          = 2.0            # floor on any width

# key event anchors (fractional years) from the Events sheet
EVENTS = [1907.8,1920.0,1929.8,1933.2,1937.4,1945.0,1948.9,1953.5,1957.6,1960.3,
          1969.9,1973.9,1980.0,1981.5,1987.8,1990.5,2001.2,2007.95,2020.15]

# name, csv key, (r,g,b), width(level)->px, min_width, taper_sensitivity
SEG = [
 ("labor",     "labor_util",        (87,196,163),  lambda v:(v-70.0)*3.6, 8.0, 3.0),
 ("shoulders", "m2_gdp",            (107,163,224), lambda v:34.0+v*1.05, 10.0, 6.0),
 ("heart",     "m2_growth",         (232,119,162), lambda v:20.0+v*4.0,  12.0, 2.0),
 ("waist",     "inflation_dec_yoy", (239,159,39),  lambda v:30.0+v*4.0,  14.0, 2.0),
 ("hips",      "debt_gdp",          (140,132,224), lambda v:22.0+v*1.05, 12.0, 2.0),
]

def _load(path, year_col="year"):
    data = {s[1]: {} for s in SEG}
    f = open(path, "r")
    try:
        for row in _csv.DictReader(f):
            try: yr = float(row[year_col])
            except: continue
            for s in SEG:
                v = row.get(s[1], "")
                if v not in (None, ""):
                    try: data[s[1]][yr] = float(v)
                    except: pass
    finally:
        f.close()
    return data

def _blocks(series, gap=0.5):
    """Split a monthly series' keys into contiguous [min,max] blocks (event windows)."""
    yrs = sorted(series.keys())
    blocks, cur = [], []
    for y in yrs:
        if cur and (y - cur[-1]) > gap:
            blocks.append((cur[0], cur[-1])); cur = []
        cur.append(y)
    if cur: blocks.append((cur[0], cur[-1]))
    return blocks

def _interp(series, y):
    if not series: return None, "none"
    yrs = sorted(series.keys())
    if y <= yrs[0]:  return series[yrs[0]],  ("data" if y == yrs[0] else "clamp")
    if y >= yrs[-1]: return series[yrs[-1]], ("data" if y == yrs[-1] else "clamp")
    if y in series:  return series[y], "data"
    lo = max(k for k in yrs if k < y); hi = min(k for k in yrs if k > y)
    t = (y - lo) / (hi - lo)
    return series[lo] + t * (series[hi] - series[lo]), ("interp" if (hi - lo) <= 2 else "sparse")

def _slope_std(series, y, w):
    """w=None uses every point in `series` unfiltered (for a pre-scoped block)."""
    pts = list(series.items()) if w is None else [(k, series[k]) for k in series if abs(k - y) <= w / 2.0]
    if len(pts) < 2: return 0.0, 0.0
    n = len(pts); sx = sum(p[0] for p in pts); sy = sum(p[1] for p in pts)
    sxx = sum(p[0]*p[0] for p in pts); sxy = sum(p[0]*p[1] for p in pts)
    den = n*sxx - sx*sx
    slope = 0.0 if den == 0 else (n*sxy - sx*sy) / den
    mean = sy / n
    std = (sum((p[1]-mean)**2 for p in pts) / n) ** 0.5
    return slope, std

def _clamp(v, a, b): return a if v < a else (b if v > b else v)

# ---------------- main ----------------
srf, crv, col, info, flags = [], [], [], "", []
if not csv:
    info = "Set 'csv' to the path of chest_data.csv"
elif year is None:
    info = "Set 'year'"
else:
    if scale is None or scale <= 0: scale = 1.0
    bp = plane if plane else rg.Plane.WorldXY
    try: tol = Rhino.RhinoDoc.ActiveDoc.ModelAbsoluteTolerance
    except: tol = 0.001

    data = _load(csv)
    d = min(abs(year - e) for e in EVENTS)
    w = _clamp(W_MIN + W_K * d, W_MIN, W_MAX)

    mdata = _load(csv_monthly, "year_frac") if csv_monthly else None

    lvl, flg, slp, vol = [], [], [], []
    for name, key, rgb, wf, mw, ts in SEG:
        block = None
        if mdata is not None:
            for lo, hi in _blocks(mdata[key]):
                if lo <= year <= hi: block = (lo, hi); break
        if block:
            series = {k: v for k, v in mdata[key].items() if block[0] <= k <= block[1]}
            v, fl = _interp(series, year)
            s, st = _slope_std(series, year, None)
        else:
            v, fl = _interp(data[key], year)
            s, st = _slope_std(data[key], year, w)
        lvl.append(v); flg.append(fl); slp.append(s); vol.append(st)
    flags = flg

    sv = sum(vol)
    if sv <= 0: hts = [TOTAL_H / len(SEG)] * len(SEG)
    else:       hts = [MIN_H + (vv / sv) * (TOTAL_H - len(SEG)*MIN_H) for vv in vol]

    vtop = TOTAL_H / 2.0
    lines = ["year %.2f   window +/-%.1f yr" % (year, w / 2.0)]
    for i, (name, key, rgb, wf, mw, ts) in enumerate(SEG):
        v = lvl[i]
        if v is None:
            vtop -= hts[i]; lines.append("%-9s : no data" % name); continue
        width = max(MIN_W, wf(v))
        taper = _clamp(ts * slp[i], -TAPER_MAX, TAPER_MAX)
        topW = max(MIN_W, width - taper/2.0); botW = max(MIN_W, width + taper/2.0)
        vbot = vtop - hts[i]
        quad = [(-topW/2.0, vtop), (topW/2.0, vtop), (botW/2.0, vbot), (-botW/2.0, vbot), (-topW/2.0, vtop)]
        pl = rg.Polyline()
        for (x, yy) in quad: pl.Add(bp.PointAt(x*scale, yy*scale))
        c = pl.ToPolylineCurve(); crv.append(c)
        try: b = rg.Brep.CreatePlanarBreps(c, tol)
        except: b = rg.Brep.CreatePlanarBreps(c)
        srf.append(b[0] if b else None)
        col.append(Color.FromArgb(rgb[0], rgb[1], rgb[2]))
        lines.append("%-9s : %7.2f  [%s]  w=%.1f  taper=%+.1f  vol=%.2f"
                     % (name, v, flg[i], width, taper, vol[i]))
        vtop = vbot
    info = "\n".join(lines)
