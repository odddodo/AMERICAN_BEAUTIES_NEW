# fetch_fred.py -- one FRED series -> tidy list of (date_str, value). No deps beyond
# the standard library, so it runs the same everywhere this project runs (BUILD.md).
import csv
import io
import urllib.request


def fetch(series_id, timeout=15):
    """-> list of (YYYY-MM-DD str, float) for every non-missing observation."""
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=%s" % series_id
    r = urllib.request.urlopen(url, timeout=timeout)
    text = r.read().decode("utf-8")
    reader = csv.DictReader(io.StringIO(text))
    out = []
    for row in reader:
        date = row["observation_date"]
        val = row[series_id]
        if val not in (".", ""):
            out.append((date, float(val)))
    return out


def to_monthly_dict(pairs):
    """[(date,val), ...] -> {year+ (month-1)/12 (float): val}. Assumes monthly obs
    dated on the 1st of each month (FRED convention)."""
    out = {}
    for date, val in pairs:
        y, m, _ = date.split("-")
        out[int(y) + (int(m) - 1) / 12.0] = val
    return out


if __name__ == "__main__":
    import sys
    sid = sys.argv[1] if len(sys.argv) > 1 else "FEDFUNDS"
    data = fetch(sid)
    print(sid, "-", len(data), "observations,", data[0], "...", data[-1])
