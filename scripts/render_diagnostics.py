# render_diagnostics.py -- TASK_FREEZE_BASELINE.md Sec 4: the five windows that test the
# five TASKS_PRE_REAL_ESTATE.md fixes and the reconstruction seam. NOT part of the
# canonical eleven check years -- they belong in checks/diagnostics/, not
# checks/baseline/, and are never compared by check_baseline_drift().
#
# Writes the same per-segment text block export_flags.py's own format_block produces
# (key . level . flag . tier), one file per diagnostic, so Dominik has a concrete
# resolved reference to render against in Rhino -- the .txt matters as much as the
# eventual image, since it carries what makes a visual difference diagnosable rather
# than merely visible.
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "parts", "chest"))
sys.path.insert(0, os.path.join(ROOT, "parts", "bonds"))
import bodylib as bl
import export_flags as ef   # reuses tier_for/fill_rgb-equivalent formatting via TIERS
import part_chest_gh as chest
import part_bonds_gh as bonds

DIAG_DIR = os.path.join(ROOT, "checks", "diagnostics")

DOMAINS = bl.load_domains(os.path.join(ROOT, "shared", "domains.csv"))
SIGMA_TABLE = bl.load_sigma_table(os.path.join(ROOT, "shared", "sigma_tables.csv"))
TAXONOMY = bonds.load_taxonomy(os.path.join(ROOT, "parts", "bonds", "taxonomy_bonds.csv"))
CHEST_CSV = os.path.join(ROOT, "parts", "chest", "part_chest.csv")
CHEST_CSV_M = os.path.join(ROOT, "parts", "chest", "part_chest_monthly.csv")
BONDS_CSV = os.path.join(ROOT, "parts", "bonds", "part_bonds.csv")
RECON_CSV = bl.bonds_path(ROOT, "part_bonds_reconstructed.csv")
MONTHLY_CSV = bl.bonds_path(ROOT, "part_bonds_monthly.csv")


def bonds_block(name, start, end, expect, use_monthly=False):
    monthly = MONTHLY_CSV if use_monthly else None
    f = bonds.resolve_part(start, end, BONDS_CSV, DOMAINS, SIGMA_TABLE, TAXONOMY, RECON_CSV, monthly)
    lines = ["=== %s ===  window[%s,%s]  csv_monthly=%s  tests: %s" %
             (name, start, end, "wired" if use_monthly else "not wired", expect)]
    for seg in bonds.SEGMENTS:
        if f[seg]["aggregate"]:
            continue
        s = f[seg]
        level_str = "%.4f" % s["level"] if s["level"] is not None else "—"
        lines.append("  bonds.%-24s %-9s %-20s width=%s" %
                      (seg, level_str, s["flag"], s["width"]))
    for seg in ("treasuries", "corporate", "abs"):
        s = f[seg]
        level_str = "%.4f" % s["level"] if s["level"] is not None else "—"
        lines.append("  bonds.%-24s %-9s %-20s width=%s  sigma=%s (aggregate)" %
                      (seg, level_str, s["flag"], s["width"], s["sigma"]))
    return "\n".join(lines)


def chest_block(name, start, end, expect, use_monthly=False):
    csv_m = CHEST_CSV_M if use_monthly else None
    f = chest.resolve_part(start, end, CHEST_CSV, csv_m, DOMAINS, SIGMA_TABLE)
    lines = ["=== %s ===  window[%s,%s]  csv_monthly=%s  tests: %s" %
              (name, start, end, "wired" if use_monthly else "not wired", expect)]
    for seg in chest.SEGMENTS:
        s = f[seg]
        level_str = "%.4f" % s["level"] if s["level"] is not None else "—"
        lines.append("  chest.%-24s %-9s %-20s width=%s" % (seg, level_str, s["flag"], s["width"]))
    return "\n".join(lines)


DIAGNOSTICS = [
    ("1969_seam_reconstructed",
     lambda: bonds_block("1969 (seam, reconstructed side)", 1968.0, 1969.0,
                          "reconstructed, level 27.3286")),
    ("1970_seam_measured",
     lambda: bonds_block("1970 (seam, measured side)", 1969.0, 1970.0,
                          "data, level 27.1428")),
    ("2009_bonds_fix1_fix2",
     lambda: bonds_block("2009 bonds (Fix 1, Fix 2)", 2008.0, 2009.0,
                          "zero fresh among quarterly-backed segments; "
                          "treasuries >= nominal + tips", use_monthly=True)),
    ("2009_chest_fix1",
     lambda: chest_block("2009 chest (Fix 1)", 2008.0, 2009.0, "zero fresh", use_monthly=True)),
    ("leg_split_gate_window",
     lambda: bonds_block("leg split (the gate's own window)", 2007.9167, 2009.5,
                          "treasuries positive, abs negative", use_monthly=True)),
]


if __name__ == "__main__":
    if not os.path.isdir(DIAG_DIR):
        os.makedirs(DIAG_DIR)
    for name, fn in DIAGNOSTICS:
        text = fn()
        path = os.path.join(DIAG_DIR, name + ".txt")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text + "\n")
        print("wrote", path)
