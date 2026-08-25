# check_parent_child.py -- TASKS_BONDS_B3b.md Task F1. Every aggregate node's level must
# be >= the sum of its LIVE children's levels (within that year's reconciliation
# tolerance) -- a parent cannot hold less than what its own parts add up to. Reports the
# full breach list to parts/bonds/parent_child_log.csv for every year 1945-2024, for all
# three aggregates, BEFORE any fix is written (Task F1's own explicit instruction: report
# first, fix in F2 only after the breach pattern is understood).
#
# "Live child" = a segment whose own taxonomy `birth` is at or before the query year AND
# has a real resolved level that year (not None). A child not yet born contributes
# nothing to the sum -- consistent with how reconciliation_log.csv (Task 1) and every
# other check in this project treats pre-birth segments.
#
# NOTE on year labelling: TASKS_BONDS_B3b.md's own worked examples ("1987 corporate:
# 24.7594 + 3.4377 = 28.1971 vs 28.1972", "2000 treasuries.nominal = 39.4273") are off by
# one year against this project's established "level at year N = bl.resolve(series, N)"
# convention (the same one reconciliation_log.csv, births_computed.csv and
# relation_derivation_log.csv already use) -- those exact numbers appear at year 1988 and
# 2001 respectively under that convention, confirmed by direct query. This script uses
# the established convention throughout, for consistency with every other log in this
# project; the offset is flagged in HANDOFF_B3b.md, not silently absorbed into a new
# one-off convention just to match the task doc's prose.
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
# TASKS_PRE_REAL_ESTATE.md Fix 5: one canonical path, defined once in bl.bonds_path --
# both under parts/bonds/logs/, not re-joined here.
RECON_LOG = bl.bonds_path(ROOT, "reconciliation_log.csv")
OUT_CSV = bl.bonds_path(ROOT, "parent_child_log.csv")

FIRST_YEAR, LAST_YEAR = 1945, 2024

# Aggregate -> its own direct dash-children (Task 1's taxonomy tree). abs.clo's taxonomy
# `parent` is abs.auto_card, not abs itself, but it is still part of the abs FAMILY for
# reconciliation purposes (and it never has real data, so it never actually contributes).
GROUPS = {
    "treasuries": ["treasuries.nominal", "treasuries.tips"],
    "corporate": ["corporate.investment_grade", "corporate.high_yield"],
    "abs": ["abs.auto_card", "abs.clo"],
}


def load_residuals():
    out = {}
    with open(RECON_LOG, newline="") as f:
        for row in csv.DictReader(f):
            out[int(row["year"])] = abs(float(row["residual_abs"]))
    return out


def check():
    seg_cols = dict((s, c) for s, c in bonds.SEG_COL.items())
    all_series = bl.load_series(BONDS_CSV, list(seg_cols.values()), "period")
    taxonomy = bonds.load_taxonomy(TAXONOMY_CSV)
    residuals = load_residuals()

    def level(seg, year):
        v, flag = bl.resolve(all_series[seg_cols[seg]], year)
        return v, flag

    rows = []
    for year in range(FIRST_YEAR, LAST_YEAR + 1):
        tol = residuals.get(year)
        for agg, children in GROUPS.items():
            p_level, p_flag = level(agg, float(year))
            child_bits = []
            children_sum = 0.0
            for c in children:
                birth = taxonomy.get(c, {}).get("birth")
                if birth is None or year < int(birth):
                    child_bits.append(c.split(".")[-1] + ":not_born")
                    continue
                v, f = level(c, float(year))
                if v is None:
                    child_bits.append(c.split(".")[-1] + ":no_data")
                    continue
                children_sum += v
                child_bits.append("%s:%.4f(%s)" % (c.split(".")[-1], v, f))

            breach_abs = children_sum - (p_level or 0.0)
            breach_pct = (breach_abs / p_level * 100.0) if p_level else None
            t = tol if tol is not None else 0.0
            # F1's own assertion is one-directional: parent_level >= children_sum. A
            # parent LARGER than its live children (breach_abs negative -- e.g. a child
            # not yet born, so the parent covers more than what's currently itemised) is
            # not a violation of that assertion; only children EXCEEDING their parent is.
            is_breach = p_level is not None and breach_abs > t

            rows.append({"year": year, "parent_key": "bonds." + agg,
                         "parent_level": round(p_level, 4) if p_level is not None else "",
                         "children_sum": round(children_sum, 4),
                         "breach_abs": round(breach_abs, 4),
                         "breach_pct": round(breach_pct, 4) if breach_pct is not None else "",
                         "tolerance": round(t, 4), "breach": is_breach,
                         "parent_flag": p_flag, "child_flags": "; ".join(child_bits)})

    with open(OUT_CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["year", "parent_key", "parent_level", "children_sum",
                                           "breach_abs", "breach_pct", "tolerance", "breach",
                                           "parent_flag", "child_flags"])
        w.writeheader()
        for row in rows:
            w.writerow(row)
    print("wrote", OUT_CSV, "(%d rows)" % len(rows))
    return rows


if __name__ == "__main__":
    rows = check()
    breaches = [r for r in rows if r["breach"]]
    print("%d breaches out of %d rows" % (len(breaches), len(rows)))

    by_flag_class = {}
    for r in breaches:
        # crude flag-class bucketing: does ANY child in this row carry sparse/interp?
        cls = "sparse_or_interp" if ("sparse" in r["child_flags"] or "interp" in r["child_flags"]) \
            else ("data_only" if "sparse" not in r["child_flags"] and "interp" not in r["child_flags"]
                  and "clamp" not in r["child_flags"] else "other")
        by_flag_class.setdefault(cls, []).append(r)
    for cls, rs in sorted(by_flag_class.items()):
        print(" %s: %d breaches, years: %s" % (cls, len(rs), sorted(set(r["year"] for r in rs))))

    print()
    print("Any breach where the PARENT is data/fresh but child flags contain no "
          "sparse/interp/clamp at all (i.e. a same-quality-data breach -- would be a "
          "different, worse problem per Task F1's own instruction):")
    worse = [r for r in breaches if r["parent_flag"] in ("data", "fresh") and
             not any(tok in r["child_flags"] for tok in ("sparse", "interp", "clamp"))]
    if worse:
        for r in worse:
            print("  ", r)
    else:
        print("  none found")
