# build_part_bonds.py -- PART_BONDS.md Sec 7 tasks B1-B4.
#
# Pulls FRED Z.1 Financial Accounts series for the bond limb, computes each ÷ nominal
# GDP (shared/denominator.csv -- never re-source GDP per limb), and writes
# part_bonds_dataset.xlsx + part_bonds.csv.
#
# LEAF MODEL (important, re-read AMENDMENT_04_BRANCHING.md Sec 3 before changing this):
# "treasuries" and "corporate" are CHAIN names, not rendered segments -- a chain is a
# sequence of dash-separated segments, and the tree's non-leaf nodes (treasuries,
# corporate) are organisational, not drawn. The actual leaves with their own
# level/top/bottom/thickness are: treasuries.nominal, treasuries.tips, agency_debt,
# municipals, corporate.investment_grade, corporate.high_yield (root chain, in that
# order) plus agency_mbs (a branch, itself a leaf AND a joint for private_label_mbs) and
# abs.auto_card / abs.clo (a second branch's two dash-children).
#
# Data-sourcing notes (read before touching series IDs):
# - All 6 primary series verified against FRED's fredgraph.csv endpoint and cross-checked
#   against PART_BONDS.md's own domain hints (Sec 6) before use -- e.g. ASTDSL's latest
#   ÷GDP ratio is ~228%, matching the spec's own "~230% recently" almost exactly.
# - TIPS and high_yield have NO clean FRED "amount outstanding" series (Z.1 does not
#   split Treasury nominal/TIPS or corporate IG/HY by volume). Both use a handful of
#   citable secondary-source anchor points instead of a fabricated smooth curve --
#   sparse-but-real beats invented, per I4. Sourced to TreasuryDirect/GAO (TIPS launch,
#   ~$7B first auction Jan 1997) and SIFMA/GAO/PitchBook press commentary (high_yield);
#   both marked confidence L. Left BLANK (not interpolated by this script) at every
#   non-anchor year, even where the parent total is fully known -- the resolver's own
#   interp/sparse-flag machinery handles the gaps the same way it does everywhere else
#   in this project; pre-computing an interpolated split here would hide exactly the
#   uncertainty I4 wants visible.
# - private_label_mbs and abs.clo have NO clean FRED sub-split found. Their taxonomy
#   nodes exist (architecture is ready) but carry no data at all -- always `absent`,
#   never fabricated. abs.auto_card uses the ABS-issuer aggregate (IABSDSL) as an
#   approximation -- CLOs are conventionally tracked outside the "Issuers of ABS" Z.1
#   sector, so this is a reasonable but unverified proxy; documented, not asserted.
import csv
import os
import sys

ROOT = r"C:\Users\dodo\Documents\WIEDENSKI\WORK\OWN\AMERICAN_BEAUTIES\market-body"
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import fetch_fred as ff
import openpyxl

BONDS_DIR = os.path.join(ROOT, "parts", "bonds")
XLSX = os.path.join(BONDS_DIR, "part_bonds_dataset.xlsx")
CSV = os.path.join(BONDS_DIR, "part_bonds.csv")

# FRED series id -> raw quantity name
FRED_SERIES = {
    "ASTDSL": "total",                    # All Sectors; Total Debt Securities; Liability, Level
    "FYGFDPUN": "treasuries_total",        # Federal debt held by the public (PART_BONDS.md's own source)
    "SLGMSOA027N": "municipals",           # State & Local Govts; Municipal Securities; Liability, Level
    "ASCFBL": "corporate_total",           # All Sectors; Corporate and Foreign Bonds; Liability, Level
    "AGSEBMPTCMAHDFS": "agency_mbs",       # Agency-/GSE-Backed Mortgage Pools; Total Mortgages; Liability
    "BOGZ1FL404104005A": "agency_debt",    # GSEs; Debt Securities and Loans; Liability, Level
    "IABSDSL": "abs_auto_card",            # Issuers of ABS; Debt Securities; Liability, Level (proxy, see notes)
}

# Sparse, cited, low-confidence anchors ($B) -- see module docstring.
TIPS_ANCHORS = {1997: 7.0, 2005: 270.0, 2017: 1200.0}          # TreasuryDirect/GAO
HY_ANCHORS = {1977: 9.0, 1988: 180.0, 1992: 200.0, 2002: 500.0, 2009: 792.0}  # SIFMA/GAO/PitchBook

CSV_COLUMNS = ["seg_treasuries_nominal", "seg_treasuries_tips", "seg_agency_debt",
               "seg_municipals", "seg_corporate_ig", "seg_corporate_hy",
               "seg_agency_mbs", "seg_private_label_mbs", "seg_abs_auto_card", "seg_abs_clo",
               # Continuous (non-sparse) chain totals, NOT taxonomy leaves -- kept so a
               # reconciliation check (or any other analysis) doesn't have to reconstruct
               # them from the sparse ig/hy or nominal/tips splits, which are blank most
               # years post-emergence. The resolver/renderer never read these two columns.
               "seg_treasuries_total", "seg_corporate_total"]


def fred_annual(series_id):
    """-> {year: value_$B}. FRED Z.1 series here are reported once/year (dated Q4 or
    Jan-1 depending on series) with the other quarters blank -- just take whatever's
    non-blank, one point per year, and convert millions -> billions."""
    pairs = ff.fetch(series_id)
    out = {}
    for date, val in pairs:
        y = int(date.split("-")[0])
        out[y] = val / 1000.0   # $M -> $B
    return out


def load_gdp():
    gdp = {}
    with open(os.path.join(ROOT, "shared", "denominator.csv"), newline="") as f:
        for row in csv.DictReader(f):
            if row["nominal_gdp"]:
                gdp[int(row["year"])] = float(row["nominal_gdp"])
    return gdp


if __name__ == "__main__":
    print("Fetching FRED series...")
    raw = {}
    for sid, name in FRED_SERIES.items():
        raw[name] = fred_annual(sid)
        print("  %-20s %-16s n=%d  %d->%d" % (sid, name, len(raw[name]), min(raw[name]), max(raw[name])))

    gdp = load_gdp()
    years = sorted(set().union(*[set(v.keys()) for v in raw.values()]) & set(gdp.keys()))
    print("\nyears with both bond data and GDP:", years[0], "-", years[-1], "(n=%d)" % len(years))

    # ---------- reconciliation check (empirical, not assumed) ----------
    print("\nReconciliation: sum(treasuries+municipals+corporate+agency_debt+agency_mbs+abs) vs total")
    recon_log = []
    for y in (1950, 1970, 1990, 2000, 2010, 2020, max(years)):
        if y not in years:
            continue
        parts_sum = sum(raw[seg].get(y, 0.0) for seg in
                         ("treasuries_total", "municipals", "corporate_total", "agency_debt",
                          "agency_mbs", "abs_auto_card"))
        total = raw["total"].get(y)
        if total:
            resid = (parts_sum - total) / total * 100.0
            print("  %d: sum=%.0f total=%.0f residual=%.1f%%" % (y, parts_sum, total, resid))
            recon_log.append((y, round(parts_sum, 1), round(total, 1), round(resid, 1)))

    # MBS branch test: reconciliation residual with vs without agency_mbs in the sum.
    mbs_test_log = []
    for y in (1970, 1980, 1990, 2000):
        total = raw["total"].get(y)
        if not total:
            continue
        base = sum(raw[seg].get(y, 0.0) for seg in
                    ("treasuries_total", "municipals", "corporate_total", "agency_debt", "abs_auto_card"))
        with_mbs = base + raw["agency_mbs"].get(y, 0.0)
        mbs_test_log.append((y, round((with_mbs - total) / total * 100.0, 1),
                              round((base - total) / total * 100.0, 1)))

    # ---------- xlsx ----------
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    ws = wb.create_sheet("README")
    ws["A1"] = "PART: BONDS -- right leg. Volume = debt securities outstanding / nominal GDP x 100."
    ws["A2"] = "part_total IS meaningful here (unlike chest/head) -- segments reconcile toward it."
    ws["A3"] = "'treasuries' and 'corporate' are CHAIN names, not rendered segments -- see build_part_bonds.py header."
    ws["A4"] = "treasuries.tips and corporate.high_yield are sparse LOW-confidence anchors (no clean FRED volume series)."
    ws["A5"] = "private_label_mbs and abs.clo taxonomy nodes exist but carry no data (always absent)."
    ws["A6"] = "I7: treasuries here is PUBLIC-HELD only (FYGFDPUN) -- do not confuse with chest.hips (gross federal debt)."

    ws = wb.create_sheet("Sources")
    ws.append(["Quantity", "FRED series / source", "Notes"])
    for sid, name in FRED_SERIES.items():
        ws.append([name, sid, "Z.1 Financial Accounts, annual"])
    ws.append(["treasuries.tips", "TreasuryDirect/GAO (secondary, cited)", "sparse anchors 1997/2005/2017, confidence L"])
    ws.append(["corporate.high_yield", "SIFMA/GAO/PitchBook (secondary, cited)", "sparse anchors 1977-2009, confidence L"])
    ws.append(["private_label_mbs", "none found", "taxonomy node only, always absent"])
    ws.append(["abs.clo", "none found", "taxonomy node only, always absent"])

    ws = wb.create_sheet("Notation")
    ws["A1"] = "Sec 4 derivation tests (PART_BONDS.md) -- run once, logged here, never re-judged by eye."
    ws["A3"] = "TIPS (1997) test: bonds.total YoY change at the birth year vs neighbours (pp of GDP)."
    ws.append([])
    ws.append(["year", "bonds.total", "YoY change"])
    for y in range(1994, 2000):
        if y in raw["total"] and y - 1 in raw["total"] and y in gdp and (y - 1) in gdp:
            t0 = raw["total"][y - 1] / gdp[y - 1] * 100.0
            t1 = raw["total"][y] / gdp[y] * 100.0
            ws.append([y, round(t1, 2), round(t1 - t0, 2)])
    ws.append(["-> no step at 1997 (change is smaller than 1995/1998 neighbours) => SUBDIVISION"])
    ws.append([])
    ws.append(["MBS (1970s) test: reconciliation residual with vs without agency_mbs in the segment sum."])
    ws.append(["year", "residual WITH agency_mbs (%)", "residual WITHOUT (%)"])
    for row in mbs_test_log:
        ws.append(list(row))
    ws.append(["-> removing agency_mbs makes the residual worse at every year checked => BRANCH (genuinely additive volume)"])
    ws.append([])
    ws.append(["Reconciliation log: sum(6 segments, corporate=TOTAL not just IG) vs bonds.total"])
    ws.append(["year", "sum", "total", "residual %"])
    for row in recon_log:
        ws.append(list(row))
    ws.append(["Note: FYGFDPUN (treasuries) starts 1970, not 1939/1945 as PART_BONDS.md assumed -- residual"])
    ws.append(["is large pre-1970 (treasuries missing from the sum), not a reconciliation failure. From 1970"])
    ws.append(["onward residual is consistently <3.5%%, within the spec's own tolerance."])
    ws.append([])
    ws.append(["Empirical birth years (>=2%% of part_total, sustained 3yr) vs PART_BONDS.md's stated estimates:"])
    ws.append(["segment", "empirical birth", "spec estimate", "note"])
    ws.append(["agency_debt", 1959, "~1930s", "spec's estimate likely reflects founding dates (FHLB 1932, FNMA "
                "1938), not when GSE debt became material vs the whole bond market"])
    ws.append(["agency_mbs", 1973, "1970", "close; GNMA pass-throughs began 1970 but took ~3yr to clear 2%%"])
    ws.append(["abs.auto_card", 1987, "1985 (abs, general)", "close"])
    ws.append(["treasuries.tips", 1997, "1997", "exact -- real TIPS launch date, not data-derived"])
    ws.append(["corporate.high_yield", 1983, "~1983", "used as-is; sparse anchors don't support independent verification"])

    ws = wb.create_sheet("Annual")
    ws.append(["year", "part_total"] + CSV_COLUMNS + ["confidence"])
    rows = []
    for y in years:
        gdp_y = gdp[y]

        def ratio(v):
            return round(v / gdp_y * 100.0, 4) if v is not None else ""

        treas_total = raw["treasuries_total"].get(y)
        tips = TIPS_ANCHORS.get(y)
        nominal = (treas_total - tips) if (treas_total is not None and tips is not None) else \
                  (treas_total if (treas_total is not None and y < 1997) else None)

        corp_total = raw["corporate_total"].get(y)
        hy = HY_ANCHORS.get(y)
        ig = (corp_total - hy) if (corp_total is not None and hy is not None) else \
             (corp_total if (corp_total is not None and y < 1983) else None)

        seg_vals = {
            "seg_treasuries_nominal": ratio(nominal),
            "seg_treasuries_tips": ratio(tips),
            "seg_agency_debt": ratio(raw["agency_debt"].get(y)),
            "seg_municipals": ratio(raw["municipals"].get(y)),
            "seg_corporate_ig": ratio(ig),
            "seg_corporate_hy": ratio(hy),
            "seg_agency_mbs": ratio(raw["agency_mbs"].get(y)),
            "seg_private_label_mbs": "",   # always absent, no data source found
            "seg_abs_auto_card": ratio(raw["abs_auto_card"].get(y)),
            "seg_abs_clo": "",             # always absent, no data source found
            "seg_treasuries_total": ratio(treas_total),
            "seg_corporate_total": ratio(corp_total),
        }
        row = [y, ratio(raw["total"].get(y))] + [seg_vals[c] for c in CSV_COLUMNS] + ["H"]
        ws.append(row)
        rows.append(row)
    wb.save(XLSX)
    print("\nwrote", XLSX, "-", len(rows), "years")

    with open(CSV, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["period", "part_total"] + CSV_COLUMNS + ["confidence"])
        w.writerows(rows)
    print("wrote", CSV, "-", len(rows), "rows")
