# build_part_head.py -- PART_HEAD.md Sec 6, tasks A-D.
# Pulls FEDFUNDS/VIXCLS/AAA/BAA/GS10/TB3MS, computes jaw=BAA-AAA and neck=GS10-TB3MS,
# builds part_head_dataset.xlsx (README/Annual/Event_Monthly/Sources/Formulas pattern),
# exports part_head.csv, and freezes the 4 head domains.csv keys.
#
# Deliberate deviation from the generic per-part file split (documented in the xlsx
# README sheet too): the head's whole value is *continuous* monthly resolution across
# its full history -- unlike the chest, where monthly detail only exists near a handful
# of crisis event windows. So "Event_Monthly" here holds every month, not an event-only
# subset, and part_head.csv (the primary CSV) is exported at monthly resolution directly
# -- there is no separate part_head_monthly.csv. PART_HEAD.md Sec 6-F's acceptance tests
# (e.g. the 2019 neck-crossing quiet-warning) need month-level precision in a year with
# no crisis event, which an event-window-only monthly sheet could not provide.
import csv
import os
import sys

ROOT = r"C:\Users\dodo\Documents\WIEDENSKI\WORK\OWN\AMERICAN_BEAUTIES\market-body"
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import fetch_fred as ff
import openpyxl
from openpyxl.styles import Font

HEAD_DIR = os.path.join(ROOT, "parts", "head")
XLSX = os.path.join(HEAD_DIR, "part_head_dataset.xlsx")
CSV = os.path.join(HEAD_DIR, "part_head.csv")


def monthly_avg_daily(pairs):
    """Daily (date,val) pairs -> {year_frac: monthly_mean}. Used for VIXCLS (daily)."""
    buckets = {}
    for date, val in pairs:
        y, m, _ = date.split("-")
        key = int(y) + (int(m) - 1) / 12.0
        buckets.setdefault(key, []).append(val)
    return dict((k, sum(v) / len(v)) for k, v in buckets.items())


def build():
    print("Fetching FRED series...")
    fedfunds = ff.to_monthly_dict(ff.fetch("FEDFUNDS"))
    vix_daily = ff.fetch("VIXCLS")
    vix = monthly_avg_daily(vix_daily)
    aaa = ff.to_monthly_dict(ff.fetch("AAA"))
    baa = ff.to_monthly_dict(ff.fetch("BAA"))
    gs10 = ff.to_monthly_dict(ff.fetch("GS10"))
    tb3ms = ff.to_monthly_dict(ff.fetch("TB3MS"))
    print("  FEDFUNDS", len(fedfunds), "VIXCLS(monthly-avg)", len(vix),
          "AAA", len(aaa), "BAA", len(baa), "GS10", len(gs10), "TB3MS", len(tb3ms))

    all_months = sorted(set(fedfunds) | set(vix) | set(aaa) | set(baa) | set(gs10) | set(tb3ms))
    lo, hi = all_months[0], all_months[-1]

    rows = []  # (period, crown, eyes, jaw, neck, confidence, notes)
    for t in all_months:
        crown = fedfunds.get(t)
        eyes = vix.get(t)
        jaw = (baa[t] - aaa[t]) if (t in baa and t in aaa) else None
        neck = (gs10[t] - tb3ms[t]) if (t in gs10 and t in tb3ms) else None
        if crown is None and eyes is None and jaw is None and neck is None:
            continue
        conf = "H"
        notes = ""
        if eyes is not None and t in vix and t not in {k: 1 for k in fedfunds}:
            pass
        rows.append((round(t, 4), crown, eyes, jaw, neck, conf))

    print("built", len(rows), "monthly rows,", lo, "->", hi)

    # ---------- data-wall check (PART_HEAD.md Sec 6 check) ----------
    def first_year(d):
        return int(min(d.keys())) if d else None
    walls = {"crown (FEDFUNDS)": (first_year(fedfunds), 1954),
             "eyes (VIXCLS)": (first_year(vix), 1990),
             "jaw (AAA/BAA)": (first_year(aaa), 1919),
             "neck (GS10, binding leg)": (first_year(gs10), 1953)}
    print("\nData wall check:")
    for name, (got, expect) in walls.items():
        flag = "OK" if got == expect else ("CHECK got=%s expect=%s" % (got, expect))
        print("  ", name, "starts", got, flag)

    # ---------- xlsx ----------
    wb = openpyxl.Workbook()
    wb.remove(wb.active)

    ws = wb.create_sheet("README")
    ws["A1"] = "PART: HEAD -- crown . eyes . jaw . neck"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A2"] = "Units exception (PART_HEAD.md Sec 1): percentage points, NOT /GDP ratios."
    ws["A3"] = "part_total is not a sum of segments here and is left blank (see BUILD.md Sec 3)."
    ws["A4"] = ("'Event_Monthly' below is CONTINUOUS for the head (every month), not "
                "event-window-only like the chest -- see build_part_head.py header comment.")
    ws["A5"] = "Sources: FRED FEDFUNDS, VIXCLS (monthly mean of daily), AAA, BAA, GS10, TB3MS."

    ws = wb.create_sheet("Annual")
    ws.append(["Year", "Crown (Dec, %)", "Eyes (Dec avg)", "Jaw (Dec, pp)", "Neck (Dec, pp)", "Confidence"])
    by_year_dec = {}
    for t, crown, eyes, jaw, neck, conf in rows:
        y = int(t)
        m = round((t - y) * 12) + 1
        if m == 12:
            by_year_dec[y] = (crown, eyes, jaw, neck, conf)
    for y in sorted(by_year_dec):
        crown, eyes, jaw, neck, conf = by_year_dec[y]
        ws.append([y, crown, eyes, jaw, neck, conf])

    ws = wb.create_sheet("Event_Monthly")
    ws.append(["Date (YYYY-MM)", "Crown FEDFUNDS (%)", "Eyes VIXCLS (monthly mean)",
               "Jaw BAA-AAA (pp)", "Neck GS10-TB3MS (pp)", "Confidence"])
    for t, crown, eyes, jaw, neck, conf in rows:
        y = int(t)
        m = round((t - y) * 12) + 1
        ws.append(["%04d-%02d" % (y, m), crown, eyes, jaw, neck, conf])

    ws = wb.create_sheet("Sources")
    ws.append(["Series", "Source", "Coverage", "Freq.", "URL"])
    ws.append(["Crown (policy rate)", "FRED FEDFUNDS, monthly effective", "1954-07+", "M", "fred.stlouisfed.org/series/FEDFUNDS"])
    ws.append(["Eyes (implied vol)", "FRED VIXCLS, daily close, monthly mean computed here", "1990-01+", "D->M", "fred.stlouisfed.org/series/VIXCLS"])
    ws.append(["Jaw (credit stress)", "FRED AAA, BAA (Moody's), spread = BAA-AAA", "1919-01+", "M", "fred.stlouisfed.org/series/BAA"])
    ws.append(["Neck (curve slope)", "FRED GS10, TB3MS, slope = GS10-TB3MS", "1953-04+ (binding: GS10)", "M", "fred.stlouisfed.org/series/GS10"])

    ws = wb.create_sheet("Formulas")
    ws.append(["Column", "Formula", "Notes"])
    ws.append(["Jaw", "BAA - AAA", "Moody's seasoned corporate bond yields"])
    ws.append(["Neck", "GS10 - TB3MS", "10y CMT minus 3mo secondary-market bill"])
    ws.append(["Eyes (monthly)", "mean(VIXCLS daily closes in month)", "Computed here; documented, not a FRED-native monthly series"])

    wb.save(XLSX)
    print("\nwrote", XLSX)

    # ---------- part_head.csv (monthly, primary interface -- see header note) ----------
    with open(CSV, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["period", "part_total", "seg_crown", "seg_eyes", "seg_jaw", "seg_neck", "confidence"])
        for t, crown, eyes, jaw, neck, conf in rows:
            w.writerow([t, "",
                        "" if crown is None else round(crown, 4),
                        "" if eyes is None else round(eyes, 4),
                        "" if jaw is None else round(jaw, 4),
                        "" if neck is None else round(neck, 4),
                        conf])
    print("wrote", CSV, "-", len(rows), "rows")


if __name__ == "__main__":
    build()
