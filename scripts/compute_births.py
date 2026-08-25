# compute_births.py -- TASKS_BONDS_STRUCTURAL.md Task 3. PART_BONDS.md Sec 5: a segment
# earns its own division only above 2% of part_total, sustained 3 years; `birth` means
# "became material", not "first issued" or "first asserted". Derives that year from the
# data itself (never fabricates it) and writes parts/bonds/births_computed.csv.
#
# Two regimes, because the segments split cleanly into two data shapes:
#
#   DENSE   (continuous annual coverage, no gap ever > 1yr): agency_debt, agency_mbs,
#           abs.auto_card, and the other backbone columns. The 3-consecutive-year test
#           runs directly on real observations -- no interpolation needed or used.
#
#   SPARSE  (real observations years apart): treasuries.tips (1997/2005/2017) and
#           corporate.high_yield (1977/1988/1992/2002/2009). Here a crossing year can
#           only be produced by interpolating between real points, and Task 3 is
#           explicit that this is not always trustworthy ("do not interpolate a birth
#           year out of five points" -- corporate.high_yield). The gate applied: only
#           trust an interpolated crossing if the segment's REAL observations are
#           monotonically non-decreasing (no observed reversal). treasuries.tips's three
#           points (0.06% -> 1.16% -> 2.96%) never reverse, so a straight-line crossing
#           between two real points is a reasonable estimate, confirmed sustained by
#           clamping forward from 2017 (itself real, already above threshold) to the
#           dataset's end. corporate.high_yield's five points DO reverse (2.99% in 1988
#           down to 2.39% in 1992) -- direct, observed proof that this series is not
#           well-behaved between its own real points, so interpolating a crossing year
#           out of an 11-year gap (1977-1988) would be a guess dressed as a measurement.
#           Logged `insufficient_data`, left asserted, per Task 3's own instruction.
#
# Never fabricates: a segment that cannot pass either regime's test is logged and left
# alone, not assigned a plausible-looking year.
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "parts", "bonds"))
import bodylib as bl
import part_bonds_gh as bonds

BONDS_CSV = os.path.join(ROOT, "parts", "bonds", "part_bonds.csv")
TAXONOMY_CSV = os.path.join(ROOT, "parts", "bonds", "taxonomy_bonds.csv")
# TASKS_PRE_REAL_ESTATE.md Fix 5: one canonical path, defined once in bl.bonds_path.
OUT_CSV = bl.bonds_path(ROOT, "births_computed.csv")

MATERIALITY = 0.02   # 2% of part_total, PART_BONDS.md Sec 5
SUSTAIN_YEARS = 3

# Segments with no real data source at all (build_part_bonds.py's own header) -- never
# computable, never asserted, always None. Not an error to skip them here.
NO_DATA_SEGMENTS = set(["agency_mbs.private_label_mbs", "abs.clo"])


def load_raw():
    """part_bonds.csv -> (years, part_total_by_year, {seg: {year: value}}) using ONLY
    literal, present cells -- no bl.resolve, no interpolation. This is deliberately the
    raw CSV, not the resolved series, because the dense/sparse distinction below depends
    on which years are REALLY measured versus filled in."""
    rows = {}
    f = open(BONDS_CSV, "r")
    try:
        for row in csv.DictReader(f):
            if not row["period"].strip():
                continue
            y = int(float(row["period"]))
            rows[y] = row
    finally:
        f.close()
    years = sorted(rows.keys())
    part_total = {}
    for y in years:
        v = rows[y]["part_total"].strip()
        if v:
            part_total[y] = float(v)
    series = {}
    for seg, col in bonds.SEG_COL.items():
        s = {}
        for y in years:
            v = rows[y][col].strip()
            if v:
                s[y] = float(v)
        series[seg] = s
    return years, part_total, series


def dense_test(s, part_total):
    """3 REAL consecutive years >= MATERIALITY, using literal observations only.
    -> (birth_year, share_at_birth) or (None, None)."""
    ys = sorted(s.keys())
    for y in ys:
        if y + 1 not in s or y + 2 not in s:
            continue
        if y not in part_total or y + 1 not in part_total or y + 2 not in part_total:
            continue
        ratios = [s[yy] / part_total[yy] for yy in (y, y + 1, y + 2)]
        if all(r >= MATERIALITY for r in ratios):
            return y, ratios[0]
    return None, None


def sparse_test(s, part_total, last_year):
    """Interpolated crossing, trusted only if the real ratio observations never reverse.
    -> (birth_year, share_at_birth, note, status). status is one of:
        left_censored     -- already material at the first available real observation;
                              the true birth may predate this column's own coverage, so
                              the first real year is reported, not fabricated precision
        computed          -- a genuine below->above crossing, interpolated between two
                              monotonic real points, sustained to the dataset's end
        insufficient_data -- observations too few, too sparse, or reverse (real proof
                              the series doesn't behave well enough to interpolate)
        never_material    -- real observations exist but none reach threshold
    birth_year is None unless status is left_censored or computed."""
    ratios = sorted(((y, s[y] / part_total[y]) for y in s if y in part_total), key=lambda p: p[0])
    if len(ratios) < 1:
        return None, None, "no real observation with a matching part_total", "insufficient_data"

    first_y, first_r = ratios[0]
    if first_r >= MATERIALITY:
        return first_y, first_r, ("already >= %.0f%% (%.2f%%) at the first available real "
               "observation (%d) -- true birth may predate this column's own coverage; "
               "reporting the earliest year this dataset can defend, not a fabricated "
               "earlier one" % (MATERIALITY * 100.0, first_r * 100.0, first_y)), "left_censored"

    if len(ratios) < 2:
        return None, None, "only 1 real observation and it is below threshold", "insufficient_data"

    monotonic = all(ratios[i + 1][1] >= ratios[i][1] for i in range(len(ratios) - 1))
    if not monotonic:
        for i in range(len(ratios) - 1):
            if ratios[i + 1][1] < ratios[i][1]:
                y0, r0 = ratios[i]
                y1, r1 = ratios[i + 1]
                return None, None, (
                    "non-monotonic (%d real observations) -- observed reversal %d: "
                    "%.2f%% -> %d: %.2f%% proves this series is not well-behaved between "
                    "its own real points; interpolating a crossing year across an "
                    "unmeasured gap would not be a measurement" % (len(ratios), y0, r0 * 100.0,
                    y1, r1 * 100.0)), "insufficient_data"

    if ratios[-1][1] < MATERIALITY:
        return None, None, "never reaches materiality even at its last real observation", "never_material"

    # find the bracketing pair the 2% line falls between (first pair where it crosses --
    # first_r < MATERIALITY already established above, so this always finds one)
    crossing = None
    for i in range(len(ratios) - 1):
        y0, r0 = ratios[i]
        y1, r1 = ratios[i + 1]
        if r0 < MATERIALITY <= r1:
            frac = (MATERIALITY - r0) / (r1 - r0)
            crossing = y0 + frac * (y1 - y0)
            break

    birth_year = int(crossing) + 1 if crossing != int(crossing) else int(crossing)

    # sustained: from birth_year through the dataset's last year, the (real-then-clamped)
    # ratio never drops back below threshold -- guaranteed by monotonicity once crossed,
    # since every later real point is >= the crossing ratio and clamp only holds the last
    # real point forward. Still require the span itself is >= SUSTAIN_YEARS.
    if last_year - birth_year + 1 < SUSTAIN_YEARS:
        return None, None, "crossing year leaves fewer than %d years before the dataset ends" % SUSTAIN_YEARS, "insufficient_data"

    return birth_year, MATERIALITY, "monotonic, interpolated crossing at %.2f" % crossing, "computed"


def compute():
    years, part_total, series = load_raw()
    last_year = years[-1]
    taxonomy = bonds.load_taxonomy(TAXONOMY_CSV)

    out_rows = []
    for seg in bonds.SEGMENTS:
        if seg in NO_DATA_SEGMENTS:
            continue
        s = series.get(seg, {})
        current_birth = taxonomy.get(seg, {}).get("birth")
        if not s:
            out_rows.append({"key": "bonds." + seg, "computed_birth": "", "share_at_birth": "",
                              "current_birth": current_birth if current_birth is not None else "",
                              "delta": "", "status": "no_data",
                              "note": "no real observations in part_bonds.csv"})
            continue

        real_years = sorted(s.keys())
        gaps = [real_years[i + 1] - real_years[i] for i in range(len(real_years) - 1)]
        dense = bool(gaps) and max(gaps) <= 1

        if dense:
            birth, share = dense_test(s, part_total)
            if birth is None:
                out_rows.append({"key": "bonds." + seg, "computed_birth": "", "share_at_birth": "",
                                  "current_birth": current_birth if current_birth is not None else "",
                                  "delta": "", "status": "never_material",
                                  "note": "dense series, never sustains %d consecutive years >= %.0f%%"
                                          % (SUSTAIN_YEARS, MATERIALITY * 100.0)})
                continue
            status = "computed"
            note = "dense series, %d real consecutive years >= %.0f%%" % (SUSTAIN_YEARS, MATERIALITY * 100.0)
        else:
            birth, share, note, status = sparse_test(s, part_total, last_year)
            if birth is None:
                out_rows.append({"key": "bonds." + seg, "computed_birth": "", "share_at_birth": "",
                                  "current_birth": current_birth if current_birth is not None else "",
                                  "delta": "", "status": status, "note": note})
                continue

        delta = "" if current_birth is None else round(birth - current_birth, 4)
        out_rows.append({"key": "bonds." + seg, "computed_birth": birth,
                          "share_at_birth": round(share, 4),
                          "current_birth": current_birth if current_birth is not None else "",
                          "delta": delta, "status": status, "note": note})

    f = open(OUT_CSV, "w", newline="")
    try:
        w = csv.DictWriter(f, fieldnames=["key", "computed_birth", "share_at_birth",
                                           "current_birth", "delta", "status", "note"])
        w.writeheader()
        for row in out_rows:
            w.writerow(row)
    finally:
        f.close()
    print("wrote", OUT_CSV, "(%d segments)" % len(out_rows))
    return out_rows


if __name__ == "__main__":
    for row in compute():
        print(" ", row["key"], "->", row["status"], row.get("computed_birth"), row.get("note"))
