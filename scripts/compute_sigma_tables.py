# compute_sigma_tables.py -- window-matched sigma tables (BUILD.md T4b, MARKET_BODY.md
# I11, patch_01 amendment A). For each segment key and each supported window length,
# computes mu/sigma/n of ALL historical % changes of that length across the segment's
# full record, and caches to shared/sigma_tables.csv (key, window, mu, sigma, n).
#
# Required because a single fixed-length history (the original T3/T5 approach) makes a
# long window's sigma saturate at the clamp: a 3-year change is almost always "many
# sigma" against a distribution built from 1-year-ish changes. Comparing like against
# like fixes that.
import csv
import os
import sys

ROOT = r"C:\Users\dodo\Documents\WIEDENSKI\WORK\OWN\AMERICAN_BEAUTIES\market-body"
sys.path.insert(0, os.path.join(ROOT, "lib"))
import bodylib as bl

SIGMA_CSV = os.path.join(ROOT, "shared", "sigma_tables.csv")

# supported window lengths, in years -- MARKET_BODY.md Sec 2.3b
WINDOWS = [("1mo", 1.0 / 12.0), ("3mo", 3.0 / 12.0), ("6mo", 6.0 / 12.0),
           ("1y", 1.0), ("2y", 2.0), ("3y", 3.0)]


def rolling_changes_blockwise(series, span, mode="ratio", gap=2.0):
    """changes of length `span` (via bl.change_value, mode-aware -- see bodylib.py),
    sampled at each block's own natural spacing, never interpolating across a real data
    gap (e.g. never bridging the ~11yr gap between the 2008 and 2020 chest event-monthly
    blocks) -- reuses bodylib.blocks()."""
    if span <= 0 or len(series) < 2:
        return []
    out = []
    for lo, hi in bl.blocks(series, gap):
        chunk_ts = sorted(t for t in series if lo <= t <= hi)
        if len(chunk_ts) < 2:
            continue
        step = min(chunk_ts[i + 1] - chunk_ts[i] for i in range(len(chunk_ts) - 1))
        if step <= 0:
            continue
        t = lo
        while t + span <= hi + 1e-9:
            v0, _ = bl.resolve(series, t)
            v1, _ = bl.resolve(series, t + span)
            if v0 is not None and v1 is not None:
                out.append(bl.change_value(v0, v1, mode))
            t += step
    return out


def mu_sigma(values):
    n = len(values)
    if n == 0:
        return 0.0, 0.0, 0
    mean = sum(values) / n
    var = sum((v - mean) ** 2 for v in values) / n
    return mean, var ** 0.5, n


# Segments that are signed OR merely approach zero closely use an absolute (pp)
# difference instead of a percent-change ratio -- see bodylib.change_value's docstring.
# head.crown is here too: FEDFUNDS never goes negative, but it sat at ~0.05-0.09% for
# years (2009-15, 2020-21 ZIRP), which produces the exact same blow-up (changes up to
# ~9,875% were observed) even though crown never crosses zero. Keep this list in sync
# with each part_<name>_gh.py's own SEG config (CHANGE_MODE there).
SIGNED_DIFF_SEGMENTS = {
    "chest.waist", "chest.heart", "head.neck", "head.crown",
    # patch_04: bonds segments born at/near literal 0 within our 1945+ data window
    # (agency_mbs, abs.auto_card) or via sparse anchor points starting small
    # (treasuries.tips, corporate.high_yield) -- same ratio blow-up risk as above.
    "bonds.treasuries.tips", "bonds.agency_mbs", "bonds.abs.auto_card", "bonds.corporate.high_yield",
    # TASKS_BONDS_STRUCTURAL.md Task 4: bonds.abs is a proxy for the same
    # seg_abs_auto_card column (Task 1b) -- same near-zero 1983-87 values, same mode.
    "bonds.abs",
}


def build_rows(part, seg_map, csv_path, csv_monthly_path=None):
    """seg_map: {segment_name: csv_column}. Pools samples from BOTH the annual and
    monthly files (when present) for every window length -- e.g. for the chest, 1y/2y/3y
    changes come almost entirely from the annual file, while 1mo/3mo/6mo can only come
    from the sparse event-window monthly file (small n, honestly reported, not padded)."""
    seg_cols = list(seg_map.values())
    annual = bl.load_series(csv_path, seg_cols, "period")
    monthly = bl.load_series(csv_monthly_path, seg_cols, "period") if (csv_monthly_path and os.path.exists(csv_monthly_path)) else dict((c, {}) for c in seg_cols)

    rows = []
    for seg, col in seg_map.items():
        mode = "diff" if (part + "." + seg) in SIGNED_DIFF_SEGMENTS else "ratio"
        for label, span in WINDOWS:
            changes = (rolling_changes_blockwise(annual[col], span, mode) +
                       rolling_changes_blockwise(monthly[col], span, mode))
            mu, sigma, n = mu_sigma(changes)
            rows.append((part + "." + seg, label, span, round(mu, 4), round(sigma, 4), n))
    return rows


if __name__ == "__main__":
    chest_map = {"labor": "seg_labor", "shoulders": "seg_shoulders", "heart": "seg_heart",
                 "waist": "seg_waist", "hips": "seg_hips"}
    head_map = {"crown": "seg_crown", "eyes": "seg_eyes", "jaw": "seg_jaw", "neck": "seg_neck"}

    all_rows = []
    all_rows += build_rows("chest", chest_map,
                            os.path.join(ROOT, "parts", "chest", "part_chest.csv"),
                            os.path.join(ROOT, "parts", "chest", "part_chest_monthly.csv"))
    all_rows += build_rows("head", head_map,
                            os.path.join(ROOT, "parts", "head", "part_head.csv"))

    bonds_map = {
        "treasuries.nominal": "seg_treasuries_nominal", "treasuries.tips": "seg_treasuries_tips",
        "agency_debt": "seg_agency_debt", "municipals": "seg_municipals",
        "corporate.investment_grade": "seg_corporate_ig", "corporate.high_yield": "seg_corporate_hy",
        "agency_mbs": "seg_agency_mbs", "abs.auto_card": "seg_abs_auto_card",
        # TASKS_BONDS_STRUCTURAL.md Task 4 prerequisite: the three Task 1 aggregate
        # nodes had no sigma_tables.csv rows at all (they didn't exist before this
        # session's Task 1). treasuries/corporate read their own continuous total
        # columns; abs is the documented proxy onto seg_abs_auto_card (Task 1b) --
        # same column as abs.auto_card, so its sigma row is intentionally identical.
        "treasuries": "seg_treasuries_total", "corporate": "seg_corporate_total",
        "abs": "seg_abs_auto_card",
    }
    all_rows += build_rows("bonds", bonds_map,
                            os.path.join(ROOT, "parts", "bonds", "part_bonds.csv"))

    with open(SIGMA_CSV, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["key", "window", "window_years", "mu", "sigma", "n"])
        w.writerows(all_rows)

    print("wrote", SIGMA_CSV, "-", len(all_rows), "rows")
    for row in all_rows:
        print(" ", row)
