# export_flags.py -- 01_MILESTONES/AB_CHEST_HEAD_BONDS_READY_WRAPUP/EXPORT_FLAGS.md.
# Produces, for each of the eleven check years, a compact per-year text block (key ·
# level · flag · tier, one line per segment) plus a once-only coverage_summary.csv and
# the flags legend actually in use -- the worklist backbone for the next (data-
# enhancement) phase. Deliberately does NOT touch domains, fetch new data, or run the
# 2008 acceptance check (TASKS_BONDS_STRUCTURAL.md's own "not until all four are green").
#
# data_fraction (per part, per year): NOT the same quantity as lib/render3d.py's own
# `data_fraction` output (an axial data-vs-joints/spacers ratio, meaningful only for a
# branching limb with real internal joint geometry -- e.g. it reads 1.0 for a fully
# pre-1945 all-absent bonds leg, since a single scaffold stub has no internal joints to
# subtract, which is correct for THAT quantity but reads as "100% data" for a segment
# set that is 100% absent). EXPORT_FLAGS.md's own worked example (bonds data_frac 0.00
# for an all-absent leg) and MARKET_BODY.md Sec 3.1's plain-language definition ("share
# of extent that is data") both want COVERAGE, not joint geometry. This script defines
# that directly and uniformly for all three parts: the share of a part's (non-aggregate,
# for bonds) segments that resolve to a non-absent tier that year, unweighted -- there is
# no principled weighting without real geometry, and chest/head have none at all (no
# joints/spacers exist for a flat stacked-trapezoid part in the first place). A defined
# substitute, not a discovered number; documented here and in HANDOFF.md.
import csv
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "parts", "chest"))
sys.path.insert(0, os.path.join(ROOT, "parts", "head"))
sys.path.insert(0, os.path.join(ROOT, "parts", "bonds"))
import bodylib as bl
import part_chest_gh as chest
import part_head_gh as head
import part_bonds_gh as bonds

CHECK_YEARS = [1939, 1944, 1946, 1956, 1965, 1972, 1983, 1987, 2000, 2015, 2021]

DOMAINS = bl.load_domains(os.path.join(ROOT, "shared", "domains.csv"))
SIGMA_TABLE = bl.load_sigma_table(os.path.join(ROOT, "shared", "sigma_tables.csv"))
RENDER_LIMITS = bl.load_render_limits(os.path.join(ROOT, "shared", "render_limits.csv"))
TAXONOMY = bonds.load_taxonomy(os.path.join(ROOT, "parts", "bonds", "taxonomy_bonds.csv"))

CHEST_CSV = os.path.join(ROOT, "parts", "chest", "part_chest.csv")
CHEST_CSV_M = os.path.join(ROOT, "parts", "chest", "part_chest_monthly.csv")
HEAD_CSV = os.path.join(ROOT, "parts", "head", "part_head.csv")
BONDS_CSV = os.path.join(ROOT, "parts", "bonds", "part_bonds.csv")
# CANON.md Part 8 step 2: wire the real, sourced reconstruction (bonds.treasuries,
# 1945-69, FRED FYPUGDA188S) so this export reflects the best available state, not the
# honest-but-avoidable 'absent' fallback. Task 3's csv_monthly is NOT wired here -- none
# of the eleven check years falls inside its 2007-2009 quarterly window.
# TASKS_PRE_REAL_ESTATE.md Fix 5: one canonical path, defined once in bl.bonds_path.
BONDS_CSV_RECONSTRUCTED = bl.bonds_path(ROOT, "part_bonds_reconstructed.csv")


def load_confidence_tiers():
    out = {}
    with open(os.path.join(ROOT, "shared", "confidence_tiers.csv"), newline="") as f:
        for row in csv.DictReader(f):
            out[row["flag"]] = row["tier"]
    return out


TIERS = load_confidence_tiers()
TIER_PRECEDENCE = {"absent": 0, "reconstructed": 1, "estimated": 2, "fresh": 3, "sourced": 4}


def tier_for(flag_str):
    """Worst (lowest-precedence) tier among a comma-joined flag's recognised tokens --
    same resolution order the renderer's own colour choice uses (AMENDMENT_06). An
    unrecognised token (there are none, currently) is simply not counted."""
    hits = [TIERS[tok] for tok in flag_str.split(",") if tok in TIERS]
    if not hits:
        return "sourced"
    return min(hits, key=lambda t: TIER_PRECEDENCE.get(t, 4))


def coverage_data_fraction(fields, segments):
    # Chest/head signal pre-birth absence via the (out-of-scope-for-this-pass, see
    # HANDOFF.md) 'clamp' flag, never a literal 'absent' token -- only bonds gates on
    # birth explicitly. Must check the RESOLVED TIER, not the raw flag substring, or
    # every clamped-backward chest/head segment (e.g. head.eyes before 1990) is
    # miscounted as "covered".
    non_absent = sum(1 for s in segments if tier_for(fields[s]["flag"]) != "absent")
    return non_absent / float(len(segments)) if segments else 0.0


def format_block(year):
    start, end = float(year) - 1.0, float(year)
    lines = ["=== %d ===  window[%s,%s] annual" % (year, start, end)]

    chest_fields = chest.resolve_part(start, end, CHEST_CSV, CHEST_CSV_M, DOMAINS, SIGMA_TABLE)
    bl.apply_render_limits(chest_fields, chest.SEGMENTS, *RENDER_LIMITS[("chest", False)])
    head_fields = head.resolve_part(start, end, HEAD_CSV, DOMAINS, SIGMA_TABLE)
    bl.apply_render_limits(head_fields, head.SEGMENTS, *RENDER_LIMITS[("head", False)])
    bonds_fields = bonds.resolve_part(start, end, BONDS_CSV, DOMAINS, SIGMA_TABLE, TAXONOMY,
                                       BONDS_CSV_RECONSTRUCTED)
    w_min, w_max, t_min, t_max = RENDER_LIMITS[("bonds", False)]
    bl.apply_render_limits(bonds_fields, bonds.SEGMENTS, w_min, w_max, t_min, t_max)

    bonds_rendered = [s for s in bonds.SEGMENTS if not bonds_fields[s]["aggregate"]]
    for part_name, part_fields, part_segments in (
            ("head", head_fields, head.SEGMENTS),
            ("chest", chest_fields, chest.SEGMENTS),
            ("bonds", bonds_fields, bonds_rendered)):
        frac = coverage_data_fraction(part_fields, part_segments)
        lines.append("%-11s data_frac %.2f" % (part_name, frac))
        for seg in part_segments:
            f = part_fields[seg]
            level_str = "%.4f" % f["level"] if f["level"] is not None else "\u2014"
            lines.append("  %-24s %-9s %-10s %s" % (part_name + "." + seg, level_str,
                                                      f["flag"], tier_for(f["flag"])))
    return "\n".join(lines)


def coverage_summary():
    """key, first_data_year, last_data_year, n_absent_years, n_recon_years -- resolves
    every year 1900-2024 per key and counts tiers, per EXPORT_FLAGS.md."""
    rows = []
    specs = [("head", head.SEGMENTS, lambda s, y: head.resolve_part(y - 1.0, y, HEAD_CSV, DOMAINS, SIGMA_TABLE)[s]),
             ("chest", chest.SEGMENTS, lambda s, y: chest.resolve_part(y - 1.0, y, CHEST_CSV, CHEST_CSV_M, DOMAINS, SIGMA_TABLE)[s]),
             ("bonds", [s for s in bonds.SEGMENTS if not TAXONOMY.get(s, {}).get("aggregate")],
              lambda s, y: bonds.resolve_part(y - 1.0, y, BONDS_CSV, DOMAINS, SIGMA_TABLE, TAXONOMY,
                                              BONDS_CSV_RECONSTRUCTED)[s])]
    for part_name, segments, resolver in specs:
        # resolve all segments at once per year (cheaper than one call per segment)
        cache = {}
        for seg in segments:
            first_year = last_year = None
            n_absent = n_recon = 0
            for y in range(1900, 2025):
                if y not in cache:
                    if part_name == "head":
                        cache[y] = head.resolve_part(float(y) - 1.0, float(y), HEAD_CSV, DOMAINS, SIGMA_TABLE)
                    elif part_name == "chest":
                        cache[y] = chest.resolve_part(float(y) - 1.0, float(y), CHEST_CSV, CHEST_CSV_M, DOMAINS, SIGMA_TABLE)
                    else:
                        cache[y] = bonds.resolve_part(float(y) - 1.0, float(y), BONDS_CSV, DOMAINS,
                                                       SIGMA_TABLE, TAXONOMY, BONDS_CSV_RECONSTRUCTED)
                flag = cache[y][seg]["flag"]
                tier = tier_for(flag)
                if tier != "absent":
                    if first_year is None:
                        first_year = y
                    last_year = y
                else:
                    n_absent += 1
                if tier == "reconstructed":
                    n_recon += 1
            rows.append({"key": part_name + "." + seg, "first_data_year": first_year or "",
                         "last_data_year": last_year or "", "n_absent_years": n_absent,
                         "n_recon_years": n_recon})
    out_path = os.path.join(ROOT, "coverage_summary.csv")
    with open(out_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["key", "first_data_year", "last_data_year",
                                           "n_absent_years", "n_recon_years"])
        w.writeheader()
        w.writerows(rows)
    print("wrote", out_path, "(%d keys)" % len(rows))
    return rows


def flags_legend():
    out_path = os.path.join(ROOT, "flags_legend.txt")
    with open(out_path, "w") as f:
        f.write("Flags actually in use (shared/confidence_tiers.csv), flag -> tier:\n")
        for flag, tier in TIERS.items():
            f.write("  %-14s -> %s\n" % (flag, tier))
        f.write("\nModifiers appended (comma-joined, do not carry their own tier): "
                "approx, thin\n")
    print("wrote", out_path)


if __name__ == "__main__":
    out_path = os.path.join(ROOT, "export_flags_check_years.txt")
    with open(out_path, "w", encoding="utf-8") as f:
        for year in CHECK_YEARS:
            f.write(format_block(year))
            f.write("\n\n")
    print("wrote", out_path, "(%d years)" % len(CHECK_YEARS))

    coverage_summary()
    flags_legend()
