# build_bonds_reconstruction.py -- CANON.md Part 8 step 2 / TASKS_TO_SECOND_LEG.md Step 2.
#
# bonds.treasuries.nominal's own column (seg_treasuries_nominal / seg_treasuries_total, from
# FRED FYGFDPUN via scripts/build_part_bonds.py) starts 1970 -- confirmed directly against
# part_bonds.csv. Every year before that currently resolves via a fabricated BACKWARD clamp
# to 1970's value (bl.resolve's clamp-conflation defect, CANON.md Sec 4.2). This script
# writes a REAL, sourced replacement for exactly that 1945-1969 gap -- never invented (I4).
#
# agency_debt, municipals and corporate.investment_grade already carry real data from 1945
# (verified directly in part_bonds.csv); treasuries is the one segment in bonds with a
# genuine pre-1970 backward gap, so this script covers only it.
#
# Source: FRED FYPUGDA188S -- "Federal Debt Held by the Public as Percent of Gross Domestic
# Product," annual, 1939-present. This is not a proxy: treasuries.nominal already measures
# public-held debt / GDP (PART_BONDS.md Sec 1/3, I7 -- gross federal debt is a DIFFERENT
# quantity, chest.hips), and FYPUGDA188S is FRED/OMB's own long-run calculation of that exact
# ratio, already expressed as %GDP (no further division needed).
#
# TIPS did not exist before 1997 -- pre-1970 seg_treasuries_tips stays blank/absent, exactly
# as it already does 1970-1996; the reconstructed nominal/total values are NOT reduced by any
# TIPS anchor pre-1970 (there is nothing to subtract).
#
# Splice check (basis difference, not an error -- FYPUGDA188S is FRED's own GDP vintage,
# shared/denominator.csv is a separately-sourced GDP series): at 1970, the last year both
# series exist, FYPUGDA188S reads ~26.39 against part_bonds.csv's locally-computed 27.1428 --
# a ~0.8pp difference, logged below, not smoothed away.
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
OUT_CSV = bl.bonds_path(ROOT, "part_bonds_reconstructed.csv")

RECON_SERIES_ID = "FYPUGDA188S"
SPLICE_YEAR = 1970   # first year seg_treasuries_total has real data (verified against part_bonds.csv)


def first_real_year(csv_path, col):
    with open(csv_path, newline="") as f:
        for row in csv.DictReader(f):
            if row[col]:
                return int(row["period"]), float(row[col])
    return None, None


if __name__ == "__main__":
    print("Fetching", RECON_SERIES_ID, "...")
    pairs = ff.fetch(RECON_SERIES_ID)
    by_year = {}
    for date, val in pairs:
        y = int(date.split("-")[0])
        by_year[y] = val
    print("  n=%d  %d->%d" % (len(by_year), min(by_year), max(by_year)))

    splice_year, splice_real = first_real_year(os.path.join(BONDS_DIR, "part_bonds.csv"),
                                                 "seg_treasuries_total")
    if splice_year != SPLICE_YEAR:
        print("WARNING: part_bonds.csv's real seg_treasuries_total now starts %s, not the "
              "expected %s -- re-check SPLICE_YEAR before trusting this output."
              % (splice_year, SPLICE_YEAR))
    recon_at_splice = by_year.get(splice_year)
    if recon_at_splice is not None and splice_real is not None:
        print("Splice check at %d: FYPUGDA188S=%.4f  part_bonds.csv=%.4f  diff=%.4fpp" %
              (splice_year, recon_at_splice, splice_real, recon_at_splice - splice_real))

    rows = []
    for y in sorted(by_year):
        if y >= splice_year:
            continue   # real data already covers this year and later; reconstruction is
                        # for the gap ONLY -- resolve_gated never consults it past the splice
        rows.append((y, round(by_year[y], 4)))

    with open(OUT_CSV, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["period", "seg_treasuries_nominal", "seg_treasuries_total", "source", "confidence"])
        for y, v in rows:
            w.writerow([y, v, v, RECON_SERIES_ID, "M"])

    print("\nwrote", OUT_CSV, "-", len(rows), "years (%d-%d)" % (rows[0][0], rows[-1][0]))
