# compute_domains.py -- full history -> shared/domains.csv (BUILD.md T4, master spec I12;
# rewritten for AMENDMENT_03_RESOLUTION_AND_DATING.md Sec 1-2 / I16).
#
# Domain = a PERCENTILE core (p_lo-p_hi of the series) with soft tanh-compressed tails,
# not raw min/max -- a domain set by the century's outlier goes blind in the normal
# range (chest.labor's old 74-100 min/max domain put a full recession's IQR at ~0.05 of
# the visible band). FROZEN once written: this script runs once per part, at build time,
# never at render time (I12). Re-running it after new data arrives is a deliberate
# re-freeze, not a silent per-frame recompute.
#
# Also runs the resolution test (AMENDMENT_03 Sec 2) for every segment: the IQR must
# occupy >=0.30 of the normalised band, or the domain is too wide to show ordinary
# variation and should be tightened (try 5/95, then 10/90) before shipping.
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
import bodylib as bl

DOMAINS_CSV = os.path.join(ROOT, "shared", "domains.csv")

# Per-part config: which file is this segment's FINEST available continuous frequency
# (AMENDMENT_03 Sec 1's "sample-size caveat" -- compute percentiles on that, not on a
# sparse event-window slice that would bias toward a couple of crisis months). The
# chest's own part_chest_monthly.csv is NOT "finer resolution" in that sense: it's only
# ~13 rows across two isolated crisis windows, not a continuous alternate-cadence series,
# so pooling it in would bias the percentile core toward 2008/2020 specifically. The
# head's part_head.csv, by contrast, IS continuously monthly across its whole history.
# space="linear" for every segment currently built (all 9 are ratios/percentages/spreads,
# already bounded); "log" is reserved for a future limb with multiplicative/wide-range
# raw values (nominal gold, market cap) per the amendment's own guidance.
PARTS = {
    "chest": {
        "dir": os.path.join(ROOT, "parts", "chest"),
        "csv": "part_chest.csv",
        "freq": "annual",
        "p_lo": 5.0, "p_hi": 95.0,   # annual-only per the amendment's own fallback rule
        "segments": {
            "labor": ("seg_labor", "linear"), "shoulders": ("seg_shoulders", "linear"),
            "heart": ("seg_heart", "linear"), "waist": ("seg_waist", "linear"),
            "hips": ("seg_hips", "linear"),
        },
    },
    "head": {
        "dir": os.path.join(ROOT, "parts", "head"),
        "csv": "part_head.csv",
        "freq": "monthly",
        "p_lo": 2.0, "p_hi": 98.0,   # finest available frequency -> tighter percentiles
        "segments": {
            "crown": ("seg_crown", "linear"), "eyes": ("seg_eyes", "linear"),
            "jaw": ("seg_jaw", "linear"), "neck": ("seg_neck", "linear"),
        },
    },
    # patch_04: bonds. Segment names use the taxonomy's dotted sub-path (e.g.
    # "treasuries.nominal") so the domain key becomes "bonds.treasuries.nominal",
    # matching Amendment 04's "keys become paths" convention. private_label_mbs and
    # abs.clo have no data at all (Sec 4/Notation in the workbook) -- omitted here on
    # purpose; no domain is computed for a segment that's always absent.
    #
    # TASKS_TO_SECOND_LEG.md Task 1.2: the three Task-1-restored aggregate nodes
    # (treasuries/corporate/abs) are resolved (participate in reconciliation) but never
    # drawn (CANON.md Sec 6.5) -- they had NO domain rows at all, so they saturated at
    # width 1.0 and produced wild sigma every time anything touched them. Real rows here
    # cost nothing (they never render) and close that open item. `abs` intentionally
    # shares seg_abs_auto_card with `abs.auto_card` -- the same documented proxy
    # part_bonds_gh.py's own PROXY_AGGREGATES already uses, not a new one.
    "bonds": {
        "dir": os.path.join(ROOT, "parts", "bonds"),
        "csv": "part_bonds.csv",
        "freq": "annual",
        "p_lo": 5.0, "p_hi": 95.0,
        "segments": {
            "treasuries": ("seg_treasuries_total", "linear"),
            "treasuries.nominal": ("seg_treasuries_nominal", "linear"),
            "treasuries.tips": ("seg_treasuries_tips", "linear"),
            "agency_debt": ("seg_agency_debt", "linear"),
            "municipals": ("seg_municipals", "linear"),
            "corporate": ("seg_corporate_total", "linear"),
            "corporate.investment_grade": ("seg_corporate_ig", "linear"),
            "corporate.high_yield": ("seg_corporate_hy", "linear"),
            "agency_mbs": ("seg_agency_mbs", "linear"),
            "abs": ("seg_abs_auto_card", "linear"),
            "abs.auto_card": ("seg_abs_auto_card", "linear"),
        },
    },
}

# TASKS_TO_SECOND_LEG.md Task 1.1 / CANON.md Part 8 step 2: segments with a real, sourced
# reconstruction (lib.bodylib.resolve_gated's `reconstruct` series -- never fabricated)
# contribute those pre-record levels to the domain too, since they now actually render.
# {domain_key: (reconstruction_csv, column)}. Only bonds.treasuries/treasuries.nominal
# have one so far (build_bonds_reconstruction.py, FRED FYPUGDA188S 1945-69).
# TASKS_PRE_REAL_ESTATE.md Fix 5: one canonical path, defined once in bl.bonds_path.
RECONSTRUCT = {
    "bonds.treasuries": (bl.bonds_path(ROOT, "part_bonds_reconstructed.csv"), "seg_treasuries_total"),
    "bonds.treasuries.nominal": (bl.bonds_path(ROOT, "part_bonds_reconstructed.csv"), "seg_treasuries_nominal"),
}

# Per-segment percentile overrides (AMENDMENT_03 Sec 2): the part-level p_lo/p_hi above
# is the *starting* choice; each override here is the WIDEST (loosest, least tail
# compression) percentile pair found -- by sweeping 2/98, 5/95, 7.5/92.5, 10/90 -- that
# still clears the 0.30 resolution-test threshold for that specific segment. Going
# narrower than necessary would needlessly compress more of the tail (hurting check 2:
# 1933 must stay distinguishable from 1982), so only override where the part default
# actually fails. Re-run this sweep (see BUILD.md session log for the method) if new
# data materially shifts a segment's distribution.
PERCENTILE_OVERRIDE = {
    "chest.labor": (10.0, 90.0),
    "chest.shoulders": (7.5, 92.5),
    "chest.waist": (10.0, 90.0),
    "head.crown": (5.0, 95.0),
    "head.eyes": (5.0, 95.0),
    "head.jaw": (5.0, 95.0),
    "bonds.municipals": (10.0, 90.0),
    "bonds.corporate.investment_grade": (7.5, 92.5),
    "bonds.abs.auto_card": (7.5, 92.5),
    # TASKS_TO_SECOND_LEG.md Task 1: bonds.abs newly widened by Task 1.2 (a real domain
    # row for the aggregate, same column as abs.auto_card) and landed just under the
    # 0.30 threshold at the part default (5/95) -- 0.295. One step tighter, per the sweep.
    "bonds.abs": (7.5, 92.5),
    # TASK_FREEZE_BASELINE.md Sec 0.2 -- Dominik's call: the WWII debt peak (1946,
    # 106.31% of GDP, from the FYPUGDA188S reconstruction) is not an outlier to be
    # percentile-clipped, it is the largest structural fact in the early bond leg. The
    # part default (5/95) put 1946 at hi=78.73 (width 0.99) against 1944's 82.34 (width
    # 0.957) -- a 29% level gap rendering as a 3% width gap. True min/max (0/100) for
    # both the aggregate and the leaf that carry the reconstructed deep history --
    # nothing to clip against, since a WWII-magnitude debt/GDP ratio has not recurred
    # and is exactly the outlier remap (I15) exists to show, not hide.
    "bonds.treasuries": (0.0, 100.0),
    "bonds.treasuries.nominal": (0.0, 100.0),
    # NOTE: bonds.treasuries.nominal fails the I16/AMENDMENT_03 0.30 resolution test at
    # true min/max (0.197 -- swept 2/98 too, still 0.216) -- the WWII peak so dominates
    # the 5x range that ordinary post-1970 variation compresses below the formal
    # threshold. This is the OPPOSITE failure mode the threshold was built to catch (an
    # outlier-DOMINATED domain, not an outlier-BLIND one) -- known and accepted, not
    # silently ignored; see validate.py's own known_gap and CANON.md Sec 6.5/Part 8.
    # bonds.treasuries (the aggregate) passes at true min/max (0.308) -- narrower range,
    # same reasoning otherwise.
}


def compute_part(part_name, cfg):
    """-> {key: (domain_dict, series_values, resolution_ok, iqr_band, basis)}"""
    seg_cols = [col for col, _ in cfg["segments"].values()]
    series_by_col = bl.load_series(os.path.join(cfg["dir"], cfg["csv"]), seg_cols, "period")

    out = {}
    for seg, (col, space) in cfg["segments"].items():
        key = part_name + "." + seg
        series = series_by_col[col]

        # TASKS_TO_SECOND_LEG.md Task 1.1: domains must be computed over the levels that
        # ACTUALLY RENDER, which for a reconstructible segment includes its real,
        # sourced pre-record values (Step 2's `reconstruct` series) -- not just the raw
        # column. No circularity: reconstruction consumes a DIFFERENT source (FRED
        # FYPUGDA188S for bonds.treasuries) or siblings' own raw levels, never this
        # segment's own domain.
        basis = "observed"
        combined = dict(series)
        if key in RECONSTRUCT:
            recon_path, recon_col = RECONSTRUCT[key]
            recon_series = bl.load_series(recon_path, [recon_col], "period")[recon_col]
            if recon_series:
                basis = "mixed"
                merged = dict(recon_series)
                merged.update(combined)   # real observations win on any (shouldn't-happen) overlap
                combined = merged

        values = list(combined.values())
        p_lo, p_hi = PERCENTILE_OVERRIDE.get(key, (cfg["p_lo"], cfg["p_hi"]))
        domain = bl.build_domain(values, space=space, p_lo=p_lo, p_hi=p_hi)
        ok, iqr_band = bl.resolution_ok(combined, domain)
        out[key] = {"domain": domain, "freq": cfg["freq"], "resolution_ok": ok,
                     "iqr_band": iqr_band, "basis": basis}
    return out


def save_domains(all_domains):
    with open(DOMAINS_CSV, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["key", "space", "lo", "hi", "t_lo", "t_hi", "p_lo", "p_hi", "n", "freq", "basis"])
        for key in sorted(all_domains.keys()):
            d = all_domains[key]["domain"]
            # t_lo/t_hi: never round down to literal 0 -- build_domain() floors them at
            # 1e-9 specifically so normalise()'s tanh division is always defined; a
            # segment with many pre-emergence zero years (e.g. bonds.abs.auto_card) can
            # have a percentile-core edge that sits exactly at 0, and round(1e-9, 6)
            # rounds that guard right back to 0.0, reintroducing the ZeroDivisionError
            # the floor exists to prevent. max(..., 1e-9) after rounding keeps the floor.
            t_lo = max(round(d["t_lo"], 6), 1e-9)
            t_hi = max(round(d["t_hi"], 6), 1e-9)
            # TASKS_TO_SECOND_LEG.md Task 1.1: 'observed' (every contributing level real)
            # vs 'mixed' (Step 2 reconstruction levels contributed) -- a reader must be
            # able to tell which domains depend on the reconstruction rule.
            w.writerow([key, d["space"], round(d["lo"], 6), round(d["hi"], 6),
                        t_lo, t_hi, d["p_lo"], d["p_hi"],
                        d["n"], all_domains[key]["freq"], all_domains[key]["basis"]])


def print_resolution_table(all_domains):
    print("\nResolution test (AMENDMENT_03 Sec 2: IQR must occupy >= 0.30 of the band)")
    print("%-20s %8s %8s %10s %6s" % ("key", "iqr_band", "n", "freq", "ok"))
    any_fail = False
    for key in sorted(all_domains.keys()):
        d = all_domains[key]
        band = d["iqr_band"]
        band_str = "%.3f" % band if band is not None else "n/a"
        flag = "PASS" if d["resolution_ok"] else "FAIL <-- tighten percentiles"
        if not d["resolution_ok"]:
            any_fail = True
        print("%-20s %8s %8d %10s %6s" % (key, band_str, d["domain"]["n"], d["freq"], flag))
    if any_fail:
        print("\n  ^ segments marked FAIL are effectively decorative -- ordinary variation")
        print("    reads as flat. Tighten p_lo/p_hi (try 5/95, then 10/90) and re-run.")
    return not any_fail


if __name__ == "__main__":
    all_domains = {}
    for part_name, cfg in PARTS.items():
        all_domains.update(compute_part(part_name, cfg))

    print("Computed percentile domains (core = p_lo-p_hi, soft tanh tails, I16):")
    for key in sorted(all_domains.keys()):
        d = all_domains[key]["domain"]
        print("  %-20s space=%-6s lo=%9.4f hi=%9.4f t_lo=%8.4f t_hi=%8.4f n=%4d" %
              (key, d["space"], d["lo"], d["hi"], d["t_lo"], d["t_hi"], d["n"]))

    all_ok = print_resolution_table(all_domains)

    save_domains(all_domains)
    print("\nwrote", DOMAINS_CSV, "-", len(all_domains), "keys",
          "(all pass resolution test)" if all_ok else "(SOME FAIL RESOLUTION TEST -- see above)")
