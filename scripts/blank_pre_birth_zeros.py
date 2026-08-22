# blank_pre_birth_zeros.py -- TASKS_BONDS_STRUCTURAL.md Task 1d. "Blank = not measured,
# NEVER 0" (Sec 1.5) applies to volume series only, never generalised across the body
# (chest.seg_waist genuinely crosses zero -- that IS the information, per BUILD.md Sec 4).
# Explicit column allowlist, never a wildcard over seg_* -- see the task's own caveat.
import csv
import os

ROOT = r"C:\Users\dodo\Documents\WIEDENSKI\WORK\OWN\AMERICAN_BEAUTIES\market-body"
CSV_PATH = os.path.join(ROOT, "parts", "bonds", "part_bonds.csv")

# {column: set(years to blank)} -- literal 0.0 cells that mean "not measured", not "measured
# and zero". agency_mbs: 1945-1947 (GNMA pass-throughs didn't exist yet, 1970 is the real
# programme start, 1973 the empirical birth). abs_auto_card: 1945-1982 (ABS market didn't
# exist yet; first real value is 1983's 0.1006).
ALLOWLIST = {
    "seg_agency_mbs": set(range(1945, 1948)),
    "seg_abs_auto_card": set(range(1945, 1983)),
}

if __name__ == "__main__":
    with open(CSV_PATH, "r", newline="") as f:
        rows = list(csv.DictReader(f))
        fieldnames = list(rows[0].keys())

    n_blanked = 0
    for row in rows:
        year = int(float(row["period"]))
        for col, years in ALLOWLIST.items():
            if year in years and row.get(col, "") == "0.0":
                row[col] = ""
                n_blanked += 1

    with open(CSV_PATH, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    print("blanked", n_blanked, "cells in", CSV_PATH)
