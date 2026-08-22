# Standalone validator for the pure-Python core of chest_torso_ghpython.py
# (interp / slope / std / widths) -- no Rhino dependency. Run with: python scratch_validate_core.py
import csv

MIN_H, TOTAL_H = 20.0, 170.0
TAPER_MAX      = 16.0
W_MIN, W_MAX, W_K = 3.0, 13.0, 0.6
MIN_W          = 2.0

EVENTS = [1907.8,1920.0,1929.8,1933.2,1937.4,1945.0,1948.9,1953.5,1957.6,1960.3,
          1969.9,1973.9,1980.0,1981.5,1987.8,1990.5,2001.2,2007.95,2020.15]

SEG = [
 ("labor",     "labor_util",        lambda v:(v-70.0)*3.6, 8.0, 3.0),
 ("shoulders", "m2_gdp",            lambda v:34.0+v*1.05, 10.0, 6.0),
 ("heart",     "m2_growth",         lambda v:20.0+v*4.0,  12.0, 2.0),
 ("waist",     "inflation_dec_yoy", lambda v:30.0+v*4.0,  14.0, 2.0),
 ("hips",      "debt_gdp",          lambda v:22.0+v*1.05, 12.0, 2.0),
]

def load(path, year_col="year"):
    data = {s[1]: {} for s in SEG}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            try: yr = float(row[year_col])
            except: continue
            for s in SEG:
                v = row.get(s[1], "")
                if v not in (None, ""):
                    try: data[s[1]][yr] = float(v)
                    except: pass
    return data

def blocks(series, gap=0.5):
    yrs = sorted(series.keys())
    out, cur = [], []
    for y in yrs:
        if cur and (y - cur[-1]) > gap:
            out.append((cur[0], cur[-1])); cur = []
        cur.append(y)
    if cur: out.append((cur[0], cur[-1]))
    return out

def interp(series, y):
    if not series: return None, "none"
    yrs = sorted(series.keys())
    if y <= yrs[0]:  return series[yrs[0]],  ("data" if y == yrs[0] else "clamp")
    if y >= yrs[-1]: return series[yrs[-1]], ("data" if y == yrs[-1] else "clamp")
    if y in series:  return series[y], "data"
    lo = max(k for k in yrs if k < y); hi = min(k for k in yrs if k > y)
    t = (y - lo) / (hi - lo)
    return series[lo] + t * (series[hi] - series[lo]), ("interp" if (hi - lo) <= 2 else "sparse")

def slope_std(series, y, w):
    pts = list(series.items()) if w is None else [(k, series[k]) for k in series if abs(k - y) <= w / 2.0]
    if len(pts) < 2: return 0.0, 0.0
    n = len(pts); sx = sum(p[0] for p in pts); sy = sum(p[1] for p in pts)
    sxx = sum(p[0]*p[0] for p in pts); sxy = sum(p[0]*p[1] for p in pts)
    den = n*sxx - sx*sx
    slope = 0.0 if den == 0 else (n*sxy - sx*sy) / den
    mean = sy / n
    std = (sum((p[1]-mean)**2 for p in pts) / n) ** 0.5
    return slope, std

def clamp(v, a, b): return a if v < a else (b if v > b else v)

def torso(year, data, mdata=None):
    d = min(abs(year - e) for e in EVENTS)
    w = clamp(W_MIN + W_K * d, W_MIN, W_MAX)
    out = []
    for name, key, wf, mw, ts in SEG:
        block = None
        if mdata is not None:
            for lo, hi in blocks(mdata[key]):
                if lo <= year <= hi: block = (lo, hi); break
        if block:
            series = {k: v for k, v in mdata[key].items() if block[0] <= k <= block[1]}
            v, fl = interp(series, year)
            s, st = slope_std(series, year, None)
            src = "monthly"
        else:
            v, fl = interp(data[key], year)
            s, st = slope_std(data[key], year, w)
            src = "annual"
        if v is None:
            out.append((name, None, fl, None, None, None, src)); continue
        width = max(MIN_W, wf(v))
        taper = clamp(ts * s, -TAPER_MAX, TAPER_MAX)
        out.append((name, v, fl, width, taper, st, src))
    return w, out

if __name__ == "__main__":
    data = load("chest_data.csv")
    mdata = load("chest_data_monthly.csv", "year_frac")
    for year in (1928.0, 1934.0, 1980.0, 2008.0, 2008.75, 2020.5):
        w, out = torso(year, data, mdata)
        print("\nyear %.2f  window +/-%.2f" % (year, w/2))
        for name, v, fl, width, taper, st, src in out:
            if v is None:
                print("  %-10s : no data" % name)
            else:
                print("  %-10s : v=%7.2f [%-6s/%s] width=%6.2f taper=%+6.2f vol=%.2f" % (name, v, fl, src, width, taper, st))
