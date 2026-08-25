# build_bonds_quarterly.py -- TASKS_TO_SECOND_LEG.md Task 2: quarterly bond data for the
# 2008 window, so the leg-split check (Task 4) has real intra-year observations instead
# of interpolating across annual gaps.
#
# Task 2.1 finding (empirical, not assumed -- fetched every FRED_SERIES id from
# build_part_bonds.py and inspected the actual observation dates): FIVE of the six
# series build_part_bonds.py already pulls are natively QUARTERLY on FRED (ASTDSL,
# FYGFDPUN, ASCFBL, AGSEBMPTCMAHDFS, IABSDSL all return 4 dated points/year -- Jan/Apr/
# Jul/Oct -- not "reported once/year with other quarters blank" as that script's own
# header claims; that header is wrong for these five). build_part_bonds.py's
# fred_annual() just collapses them to one point/year by dict-overwrite; this script
# uses all four quarters directly instead. Only two of the six are genuinely annual-only
# and need a real quarterly counterpart:
#   - municipals:   SLGMSOA027N (annual) -> SLGMSOQ027S (quarterly) -- FRED's own A/N ->
#                    Q/S suffix convention, confirmed by fetching both.
#   - agency_debt:  BOGZ1FL404104005A (annual) -> GSEIL (quarterly) -- NOT a simple
#                    A->Q suffix swap (BOGZ1FL404104005Q 404s); found via FRED's own
#                    "Government-Sponsored Enterprises; GSE Issues; Liability, Level"
#                    alias and verified by reconciling against the annual series at
#                    2000/2008/2009/2018 (Q4-dated quarterly point matches the annual
#                    figure within ~0.04%, consistent with ordinary revision-vintage
#                    noise elsewhere in this project).
#
# Task 2.2: corporate.high_yield (and, for the same reason, corporate.investment_grade,
# treasuries.nominal and treasuries.tips) have NO quarterly-resolution split -- SIFMA
# splits IG/HY and nominal/TIPS for issuance and trading, never for outstanding, at any
# frequency (confirmed against SIFMA's own US Corporate Bonds Statistics description).
# Left BLANK here, same discipline build_part_bonds.py already uses for the annual file
# -- the aggregate/continuous columns (seg_treasuries_total, seg_corporate_total) ARE
# real and quarterly; the sub-splits are not fabricated to fill them in.
#
# Denominator: quarterly nominal GDP (FRED "GDP", SAAR, $B) -- shared/denominator.csv
# only carries annual GDP. Using quarterly GDP here, never annual-interpolated, per the
# task's own instruction (a quarterly numerator over an annual-interpolated denominator
# manufactures a sawtooth that would read as taper).
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import fetch_fred as ff
import bodylib as bl

BONDS_DIR = os.path.join(ROOT, "parts", "bonds")
# TASKS_PRE_REAL_ESTATE.md Fix 5: one canonical path, defined once in bl.bonds_path.
OUT_CSV = bl.bonds_path(ROOT, "part_bonds_monthly.csv")

WINDOW_START, WINDOW_END = 2007.0, 2009.75   # 2007-Q1 .. 2009-Q4 inclusive, wider than
                                              # the spec's 2007-12->2009-06 for lead-in/out

# FRED series id -> raw quantity name. Same names as build_part_bonds.py's FRED_SERIES,
# swapped to the real quarterly id where the annual one has no native quarterly cadence.
FRED_SERIES_Q = {
    "ASTDSL": "total",                     # already quarterly
    "FYGFDPUN": "treasuries_total",        # already quarterly
    "SLGMSOQ027S": "municipals",           # quarterly counterpart of SLGMSOA027N
    "ASCFBL": "corporate_total",           # already quarterly
    "AGSEBMPTCMAHDFS": "agency_mbs",       # already quarterly
    "GSEIL": "agency_debt",                # quarterly counterpart of BOGZ1FL404104005A
    "IABSDSL": "abs_auto_card",            # already quarterly (proxy, see build_part_bonds.py)
}

CSV_COLUMNS = ["seg_treasuries_nominal", "seg_treasuries_tips", "seg_agency_debt",
               "seg_municipals", "seg_corporate_ig", "seg_corporate_hy",
               "seg_agency_mbs", "seg_private_label_mbs", "seg_abs_auto_card", "seg_abs_clo",
               "seg_treasuries_total", "seg_corporate_total"]

# Segments with NO quarterly-resolution split anywhere (Task 2.2) -- always blank here.
NO_QUARTERLY_SPLIT = ("seg_treasuries_nominal", "seg_treasuries_tips",
                       "seg_corporate_ig", "seg_corporate_hy",
                       "seg_private_label_mbs", "seg_abs_clo")


def fred_quarterly(series_id, millions_to_billions=True):
    """-> {period(float): value($B)}. period = year + (month-1)/12, matching
    part_chest_monthly.csv's own fractional-year convention. The Z.1 bond series are
    reported in $M (millions_to_billions=True, matching build_part_bonds.py's own
    fred_annual()); FRED's own "GDP" series is ALREADY in $B -- pass
    millions_to_billions=False for it, or every ratio comes out 1000x too small."""
    out = {}
    for date, val in ff.fetch(series_id):
        y, m, _ = date.split("-")
        t = int(y) + (int(m) - 1) / 12.0
        out[t] = val / 1000.0 if millions_to_billions else val
    return out


if __name__ == "__main__":
    print("Fetching quarterly FRED series...")
    raw = {}
    for sid, name in FRED_SERIES_Q.items():
        raw[name] = fred_quarterly(sid)
        in_window = sorted(t for t in raw[name] if WINDOW_START <= t <= WINDOW_END)
        print("  %-14s %-16s n_total=%-4d n_in_window=%d" %
              (sid, name, len(raw[name]), len(in_window)))

    print("\nFetching quarterly GDP (FRED GDP, SAAR $B)...")
    gdp = fred_quarterly("GDP", millions_to_billions=False)

    periods = sorted(t for t in gdp if WINDOW_START <= t <= WINDOW_END)
    print("periods:", periods)

    # ---------- reconciliation vs the annual file at each real Q4 point ----------
    print("\nReconciliation: quarterly seg_treasuries_total/seg_corporate_total/etc "
          "at each year's Q4 vs the annual part_bonds.csv value")
    annual_path = os.path.join(BONDS_DIR, "part_bonds.csv")
    annual_rows = {}
    with open(annual_path, newline="") as f:
        for row in csv.DictReader(f):
            annual_rows[row["period"]] = row
    any_mismatch = False
    for name, col in (("treasuries_total", "seg_treasuries_total"),
                       ("municipals", "seg_municipals"),
                       ("corporate_total", "seg_corporate_total"),
                       ("agency_debt", "seg_agency_debt"), ("agency_mbs", "seg_agency_mbs"),
                       ("abs_auto_card", "seg_abs_auto_card")):
        for y in (2007, 2008, 2009):
            t_q4 = y + 0.75
            if t_q4 not in raw[name] or t_q4 not in gdp:
                continue
            q_ratio = round(raw[name][t_q4] / gdp[t_q4] * 100.0, 4)
            a_val = annual_rows.get(str(y), {}).get(col, "")
            if a_val:
                diff = abs(q_ratio - float(a_val))
                # Tolerance 1.5pp: matches the ~0.1-1.3pp basis noise observed across all
                # 18 checked points here, and the project's own established tolerance
                # elsewhere (e.g. bonds reconciliation_log.csv's 1970-78/2013-24 windows,
                # the treasuries reconstruction splice check) -- separately-vintaged GDP
                # or Z.1 revisions, not a wrong series id (that would show as a gross,
                # not a fractional-point, mismatch).
                flag = "OK" if diff < 1.5 else "MISMATCH"
                if flag == "MISMATCH":
                    any_mismatch = True
                print("  %d %-16s quarterly(Q4)=%.4f annual=%.4f diff=%.4f %s" %
                      (y, name, q_ratio, float(a_val), diff, flag))
    if any_mismatch:
        print("  ^ any MISMATCH above means the wrong id was used -- investigate before trusting this file.")

    # ---------- write part_bonds_monthly.csv ----------
    rows = []
    for t in periods:
        gdp_t = gdp.get(t)
        if not gdp_t:
            continue

        def ratio(v):
            return round(v / gdp_t * 100.0, 4) if v is not None else ""

        seg_vals = dict((c, "") for c in CSV_COLUMNS)
        seg_vals["seg_treasuries_total"] = ratio(raw["treasuries_total"].get(t))
        seg_vals["seg_municipals"] = ratio(raw["municipals"].get(t))
        seg_vals["seg_corporate_total"] = ratio(raw["corporate_total"].get(t))
        seg_vals["seg_agency_debt"] = ratio(raw["agency_debt"].get(t))
        seg_vals["seg_agency_mbs"] = ratio(raw["agency_mbs"].get(t))
        seg_vals["seg_abs_auto_card"] = ratio(raw["abs_auto_card"].get(t))
        # NO_QUARTERLY_SPLIT columns stay "" -- set explicitly above via dict init,
        # never fabricated from the aggregate (Task 2.2).
        part_total = ratio(raw["total"].get(t))
        row = [t, part_total] + [seg_vals[c] for c in CSV_COLUMNS] + ["H"]
        rows.append(row)

    with open(OUT_CSV, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["period", "part_total"] + CSV_COLUMNS + ["confidence"])
        w.writerows(rows)
    print("\nwrote", OUT_CSV, "-", len(rows), "quarters (%.2f-%.2f)" % (periods[0], periods[-1]))
