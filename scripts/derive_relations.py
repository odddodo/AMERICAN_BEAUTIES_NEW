# derive_relations.py -- TASKS_BONDS_STRUCTURAL.md Task 4 / PART_BONDS.md Sec 4, revised
# per TASKS_BONDS_B3b_REVIEW.md Tasks B and C (one re-run, not two):
#
#   subdivision  if  children(after) ~= parent(before)      and  part_total unchanged
#   branch       if  part_total steps up ~= the new segment  and  no sibling shrinks
#   ambiguous    otherwise
#
# B3b Task B: the test now runs on NOMINAL dollars (pre-÷GDP), not the ÷GDP*100 ratios
# `part_bonds.csv` stores. Reason (found in the B3a HANDOFF, sharpened in the review):
# nominal GDP grew ~11.5% in 1973, so every ÷GDP ratio in the limb drops mechanically
# that year regardless of what the underlying volumes did -- a denominator effect several
# times the size of agency_mbs's own first-year contribution, enough to flip a clean
# branch into a false ambiguous. `part_bonds_dataset.xlsx` only ever stored ratios (the
# ÷GDP division happened upstream, during the original FRED Z.1 ingestion -- confirmed by
# inspection, not assumed), so nominal values are reconstructed here by multiplying back
# through shared/denominator.csv's nominal_gdp: nominal = ratio * gdp / 100 (the exact
# inverse of MARKET_BODY.md I1's own ratio formula). This round-trip introduces its own
# small error (GDP itself is annual, so this doesn't add sub-year noise, but the original
# ratio was already rounded before storage) -- noted here per the review's own requirement,
# not hidden. BOTH bases are computed and logged side by side (`test_basis`,
# `result_ratio`, `result_nominal`); `result_nominal` is authoritative and is what gets
# written back into taxonomy_bonds.csv's `relation` column, since the ratio basis is the
# one shown to be unreliable in a high-nominal-growth year.
#
# B3b Task C: the test now runs at each segment's `relation_year` (first appearance --
# drives this Sec 4 notation test) rather than `birth` (materiality -- drives rendering).
# They can differ: treasuries.tips's birth (2011, computed materiality) is 14 years after
# its relation_year (1997, first issuance) -- by 2011 both nominal and tips already exist
# on both sides of the treasuries boundary, so testing there proves nothing about what
# happened *at introduction*, which is what the TIPS case exists to demonstrate. Testing
# at relation_year instead recovers the intended mechanism. For the three `observed`
# segments (agency_debt/agency_mbs/abs.auto_card) birth and relation_year coincide, so
# this changes nothing for them.
#
# "before"/"after" are the year immediately before and `relation_year` itself (I13: level
# at a point, annual data here). Tolerance is THAT YEAR's own Task 1 reconciliation
# residual (parts/bonds/reconciliation_log.csv), converted to nominal dollars the same
# way (* gdp/100) for the nominal-basis test -- a year already known to reconcile poorly
# gets a wider berth than one that reconciles tightly, in either basis's own units.
#
# A segment attaches one of two ways (taxonomy_bonds.csv's own tree): under an aggregate
# node (treasuries/corporate/abs) as a dash-sibling, or directly under the bare root as
# one of the 6 reconciliation-set categories. Only the FIRST shape has a "parent" to
# subdivide; the second only ever tests as a branch (there is nothing to subdivide FROM).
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
DENOMINATOR_CSV = os.path.join(ROOT, "shared", "denominator.csv")
# TASKS_PRE_REAL_ESTATE.md Fix 5: one canonical path, defined once in bl.bonds_path.
RECON_LOG = bl.bonds_path(ROOT, "reconciliation_log.csv")
OUT_CSV = bl.bonds_path(ROOT, "relation_derivation_log.csv")

DATASET_FIRST_YEAR = 1945

# corporate.high_yield: explicitly not tested (PART_BONDS.md Sec 4 -- "if the data
# cannot separate original issue from fallen angels, say so and hold it as a dash with a
# note, do not fake the distinction"). Task 3 already found 5 sparse, non-monotonic
# observations and none in the asserted 1983 birth year itself -- there is no "before"/
# "after" snapshot to test at its relation_year (also 1983) at all. B3b acceptance check
# 6: if this ever stops being insufficient_data, something is wrong -- five reversing
# observations cannot support a derivation, on either basis.
NOT_TESTED = {"corporate.high_yield": "insufficient_data -- 5 sparse observations, none "
              "in the asserted 1983 relation_year itself; no before/after snapshot exists "
              "to test on either basis (Task 3 finding, reconfirmed here)."}


def load_reconciliation_residuals():
    out = {}
    with open(RECON_LOG, newline="") as f:
        for row in csv.DictReader(f):
            out[int(row["year"])] = abs(float(row["residual_abs"]))
    return out


def load_nominal_gdp():
    out = {}
    with open(DENOMINATOR_CSV, newline="") as f:
        for row in csv.DictReader(f):
            if row["nominal_gdp"]:
                out[int(row["year"])] = float(row["nominal_gdp"])
    return out


def aggregate_ancestor(seg, taxonomy):
    """Walk up taxonomy parents to the nearest aggregate=True node -- the "parent" a
    subdivision test reconciles against. None if the segment attaches at the bare root
    (bonds itself is never in `taxonomy`, so this terminates)."""
    seen = set()
    cur = taxonomy.get(seg, {}).get("parent_seg", "")
    while cur and cur not in seen:
        seen.add(cur)
        if taxonomy.get(cur, {}).get("aggregate"):
            return cur
        cur = taxonomy.get(cur, {}).get("parent_seg", "")
    return None


def siblings_under(agg_key, taxonomy):
    """All OTHER segments whose nearest aggregate ancestor is `agg_key` -- the rest of
    the dash-family a subdivision test sums against."""
    return [s for s in taxonomy if s != agg_key and aggregate_ancestor(s, taxonomy) == agg_key]


def run_test(seg, test_year, taxonomy, part_total, residuals, gdp, level_fn, space):
    """One full subdivision/branch test for `seg` at `test_year`, in the given `space`
    ("ratio" or "nominal"). -> dict with parent_before/children_after/part_total_before/
    part_total_after/residual/result/note, all in `space`'s own units. `level_fn(seg,
    year)` returns the raw ÷GDP*100 level; this function converts to nominal internally
    when space == "nominal"."""
    def conv(v, year):
        if v is None or space == "ratio":
            return v
        g = gdp.get(year)
        return None if g is None else v * g / 100.0

    tol_ratio = residuals.get(test_year)
    if tol_ratio is None:
        return {"parent_before": "", "children_after": "", "part_total_before": "",
                "part_total_after": "", "residual": "", "result": "insufficient_data",
                "note": "no reconciliation_log.csv row for %d (part_total missing)" % test_year}
    tol = conv(tol_ratio, test_year) if space == "nominal" else tol_ratio
    if tol is None:
        return {"parent_before": "", "children_after": "", "part_total_before": "",
                "part_total_after": "", "residual": "", "result": "insufficient_data",
                "note": "no nominal_gdp for %d -- cannot convert tolerance to nominal" % test_year}

    pt_before = conv(part_total.get(test_year - 1), test_year - 1)
    pt_after = conv(part_total.get(test_year), test_year)
    seg_after = conv(level_fn(seg, test_year), test_year)

    agg = aggregate_ancestor(seg, taxonomy)
    subdivision_ok = False
    parent_before = children_after = None
    if agg is not None:
        parent_before = conv(level_fn(agg, test_year - 1), test_year - 1)
        fam = siblings_under(agg, taxonomy)
        raw_children = (level_fn(seg, test_year) or 0.0) + sum(
            (level_fn(s, test_year) or 0.0) for s in fam
            if taxonomy.get(s, {}).get("birth") is not None and test_year >= int(taxonomy[s]["birth"]))
        children_after = conv(raw_children, test_year)
        pt_unchanged = (pt_before is not None and pt_after is not None and
                        abs(pt_after - pt_before) <= tol + abs(seg_after or 0.0))
        if parent_before is not None and children_after is not None:
            subdivision_ok = abs(children_after - parent_before) <= tol and pt_unchanged

    branch_ok = False
    no_sibling_shrinks = True
    if pt_before is not None and pt_after is not None and seg_after is not None:
        step = pt_after - pt_before
        branch_matches_step = abs(step - seg_after) <= tol
        for other in bonds.RECONCILIATION_SET:
            if other == seg or other == agg:
                continue
            other_before = conv(level_fn(other, test_year - 1), test_year - 1)
            other_after = conv(level_fn(other, test_year), test_year)
            if other_before is not None and other_after is not None and (other_before - other_after) > tol:
                no_sibling_shrinks = False
        branch_ok = branch_matches_step and no_sibling_shrinks

    note = ""
    if subdivision_ok and not branch_ok:
        result = "subdivision"
    elif branch_ok and not subdivision_ok:
        result = "branch"
    elif subdivision_ok and branch_ok:
        result = "ambiguous"
        note = "both tests passed within tolerance -- genuinely ambiguous, not a code fault"
    else:
        result = "ambiguous"
        reasons = []
        if agg is None:
            reasons.append("no aggregate parent to subdivide from")
        elif parent_before is None or children_after is None:
            reasons.append("subdivision test not computable (missing parent/children data)")
        else:
            # Two independent sub-conditions gate subdivision_ok -- report whichever one
            # (or both) actually failed, not a generic "> tol" that may not be true of
            # the number being printed (a real bug this comment replaced: the old text
            # always blamed the children/parent gap even when that check had PASSED and
            # it was pt_unchanged that failed).
            gap = abs(children_after - parent_before)
            sub_reasons = []
            if gap > tol:
                sub_reasons.append("|children_after(%.4f) - parent_before(%.4f)| = %.4f > tol %.4f"
                                    % (children_after, parent_before, gap, tol))
            if not pt_unchanged:
                pt_gap = abs(pt_after - pt_before) if (pt_before is not None and pt_after is not None) else None
                sub_reasons.append("part_total NOT unchanged: |%.4f - %.4f| = %s > tol+seg (%.4f)"
                                    % (pt_after, pt_before, ("%.4f" % pt_gap) if pt_gap is not None else "?",
                                       tol + abs(seg_after or 0.0)))
            reasons.append("subdivision failed: " + (" AND ".join(sub_reasons) if sub_reasons else
                            "condition false despite both sub-checks passing (should not happen)"))
        if pt_before is None or pt_after is None or seg_after is None:
            reasons.append("branch test not computable (missing part_total or segment data)")
        else:
            step = pt_after - pt_before
            branch_reasons = []
            if abs(step - seg_after) > tol:
                branch_reasons.append("part_total step (%.4f) vs new segment (%.4f), |diff| = %.4f > tol %.4f"
                                       % (step, seg_after, abs(step - seg_after), tol))
            if not no_sibling_shrinks:
                branch_reasons.append("a sibling shrank beyond tolerance")
            reasons.append("branch failed: " + (" AND ".join(branch_reasons) if branch_reasons else
                            "condition false despite both sub-checks passing (should not happen)"))
        note = "; ".join(reasons)

    return {"parent_before": round(parent_before, 4) if parent_before is not None else "",
            "children_after": round(children_after, 4) if children_after is not None else "",
            "part_total_before": round(pt_before, 4) if pt_before is not None else "",
            "part_total_after": round(pt_after, 4) if pt_after is not None else "",
            "residual": round(tol, 4), "result": result, "note": note}


def derive():
    part_total = bl.load_series(BONDS_CSV, ["part_total"], "period")["part_total"]
    seg_cols = dict((s, c) for s, c in bonds.SEG_COL.items())
    all_series = bl.load_series(BONDS_CSV, list(seg_cols.values()), "period")

    def level(seg, year):
        v, _ = bl.resolve(all_series[seg_cols[seg]], year)
        return v

    residuals = load_reconciliation_residuals()
    gdp = load_nominal_gdp()
    taxonomy = bonds.load_taxonomy(TAXONOMY_CSV)

    rows = []
    for seg in bonds.SEGMENTS:
        tax = taxonomy.get(seg, {})
        if tax.get("aggregate"):
            continue   # aggregates themselves aren't dash-children of anything to test
        birth = tax.get("birth")
        if birth is None:
            continue   # no data source at all -- nothing to derive (private_label_mbs, abs.clo)
        relation_year = tax.get("relation_year")
        relation_year = int(relation_year) if relation_year is not None else int(birth)

        if seg in NOT_TESTED:
            rows.append({"key": "bonds." + seg, "birth": int(birth), "relation_year": relation_year,
                         "test": "none", "test_basis": "none",
                         "parent_before": "", "children_after": "",
                         "part_total_before": "", "part_total_after": "",
                         "residual": "", "result_ratio": "insufficient_data",
                         "result_nominal": "insufficient_data", "result": "insufficient_data",
                         "note": NOT_TESTED[seg]})
            continue

        if relation_year <= DATASET_FIRST_YEAR:
            rows.append({"key": "bonds." + seg, "birth": int(birth), "relation_year": relation_year,
                         "test": "none", "test_basis": "none",
                         "parent_before": "", "children_after": "",
                         "part_total_before": "", "part_total_after": "",
                         "residual": "", "result_ratio": "left_censored",
                         "result_nominal": "left_censored", "result": "left_censored",
                         "note": "relation_year at or before the dataset's own first year "
                                 "(%d) -- no 'before' state exists to test a transition against"
                                 % DATASET_FIRST_YEAR})
            continue

        agg = aggregate_ancestor(seg, taxonomy)
        test_kind = "subdivision" if agg else "branch"

        r_ratio = run_test(seg, relation_year, taxonomy, part_total, residuals, gdp, level, "ratio")
        r_nominal = run_test(seg, relation_year, taxonomy, part_total, residuals, gdp, level, "nominal")

        final = r_nominal["result"]   # B3b Task B: nominal is authoritative
        note = "ratio-basis: %s (%s) || nominal-basis: %s (%s)" % (
            r_ratio["result"], r_ratio["note"] or "clean", r_nominal["result"], r_nominal["note"] or "clean")
        if r_ratio["result"] != r_nominal["result"]:
            note = "BASIS DISAGREEMENT -- " + note

        rows.append({"key": "bonds." + seg, "birth": int(birth), "relation_year": relation_year,
                     "test": test_kind, "test_basis": "nominal (authoritative) + ratio (comparison)",
                     "parent_before": r_nominal["parent_before"], "children_after": r_nominal["children_after"],
                     "part_total_before": r_nominal["part_total_before"], "part_total_after": r_nominal["part_total_after"],
                     "residual": r_nominal["residual"], "result_ratio": r_ratio["result"],
                     "result_nominal": r_nominal["result"], "result": final, "note": note})

    with open(OUT_CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["key", "birth", "relation_year", "test", "test_basis",
                                           "parent_before", "children_after", "part_total_before",
                                           "part_total_after", "residual", "result_ratio",
                                           "result_nominal", "result", "note"])
        w.writeheader()
        for row in rows:
            w.writerow(row)
    print("wrote", OUT_CSV, "(%d segments)" % len(rows))
    return rows


def write_back(rows):
    """Write derived `result` (the nominal-basis result, per B3b Task B) back into
    taxonomy_bonds.csv's `relation` column -- only for rows that actually produced a real
    test result (subdivision/branch/ambiguous); insufficient_data/left_censored rows
    leave the taxonomy's existing relation alone."""
    with open(TAXONOMY_CSV, newline="") as f:
        tax_rows = list(csv.DictReader(f))
        fieldnames = list(tax_rows[0].keys())

    derived = dict((r["key"], r["result"]) for r in rows
                    if r["result"] in ("subdivision", "branch", "ambiguous"))
    changed = []
    for row in tax_rows:
        if row["key"] in derived and derived[row["key"]] != row["relation"]:
            changed.append((row["key"], row["relation"], derived[row["key"]]))
        if row["key"] in derived:
            row["relation"] = derived[row["key"]]

    with open(TAXONOMY_CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(tax_rows)

    if changed:
        print("relation changed (previous -> nominal-basis derived):")
        for key, old, new in changed:
            print("  %s: %s -> %s" % (key, old, new))
    return changed


if __name__ == "__main__":
    rows = derive()
    for row in rows:
        print(" ", row["key"], "relation_year", row["relation_year"], "->", row["result"],
              "(ratio:", row["result_ratio"], "nominal:", row["result_nominal"], ")")
    write_back(rows)
