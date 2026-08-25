# freeze_baseline.py -- CANON.md Part 8 step 5 / TASK_FREEZE_BASELINE.md.
#
# One script, run once, producing everything reproducible about the freeze -- the
# harness, manifest and verification around the images, not the images themselves
# (render/body_renderer_gh.py imports Rhino.Geometry; that half is Dominik's).
#
# A baseline that is only a folder of PNGs answers nothing a year from now. This script
# answers: which code produced this, from which data, under which convention, and (via
# scripts/validate.py's check_baseline_drift) has anything moved since.
#
# Idempotent by construction: every output here is a deterministic function of the
# current tree (text exports, hashes, git state) -- running it twice with no
# intervening change produces byte-identical files.
import hashlib
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "lib"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "parts", "chest"))
sys.path.insert(0, os.path.join(ROOT, "parts", "head"))
sys.path.insert(0, os.path.join(ROOT, "parts", "bonds"))
import bodylib as bl
import export_flags as ef
import validate as v   # module-level constant only (CHECK_YEARS) -- its own checks are
                        # guarded under __main__ and never run on import.

BASELINE_DIR = os.path.join(ROOT, "checks", "baseline")

# TASK_FREEZE_BASELINE.md Sec 1: every input that feeds a render. Do NOT copy these
# files into checks/baseline/ -- hashes + the commit SHA are enough to prove what
# produced the render, and duplicating generated data is exactly what Fix 5 removed.
HASHED_INPUTS = [
    os.path.join("parts", "chest", "part_chest.csv"),
    os.path.join("parts", "chest", "part_chest_monthly.csv"),
    os.path.join("parts", "head", "part_head.csv"),
    os.path.join("parts", "bonds", "part_bonds.csv"),
    os.path.join("parts", "bonds", "part_bonds_monthly.csv"),
    os.path.join("parts", "bonds", "part_bonds_reconstructed.csv"),
    os.path.join("parts", "bonds", "taxonomy_bonds.csv"),
    os.path.join("shared", "domains.csv"),
    os.path.join("shared", "sigma_tables.csv"),
    os.path.join("shared", "render_limits.csv"),
    os.path.join("shared", "confidence_tiers.csv"),
    os.path.join("shared", "events.csv"),
]


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def git_state():
    """-> (sha, dirty). ROOT is its own git repo (separate from any parent). Never
    raises -- a missing/broken git just records 'unknown', since the manifest's honesty
    matters more than the freeze failing outright over an unrelated git problem."""
    try:
        sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                       stderr=subprocess.DEVNULL).decode().strip()
        status = subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT,
                                          stderr=subprocess.DEVNULL).decode()
        dirty = bool(status.strip())
        return sha, dirty
    except Exception:
        return "unknown", None


def load_confidence_tiers():
    out = []
    with open(os.path.join(ROOT, "shared", "confidence_tiers.csv"), newline="") as f:
        import csv
        for row in csv.DictReader(f):
            out.append(row)
    return out


def write_text_exports():
    """Sec 1.1-1.2: regenerate via the existing exporter, format unchanged."""
    # TASK_FREEZE_BASELINE.md Sec 1: take the year list from validate.py's own
    # CHECK_YEARS, do not re-declare it (export_flags.py carries its own copy,
    # pre-existing and identical -- not touched here).
    check_years_path = os.path.join(BASELINE_DIR, "export_flags_check_years.txt")
    with open(check_years_path, "w", encoding="utf-8") as f:
        for year in v.CHECK_YEARS:
            f.write(ef.format_block(year))
            f.write("\n\n")
    print("wrote", check_years_path)

    ef.coverage_summary()   # writes to ROOT/coverage_summary.csv (its own fixed path)
    src = os.path.join(ROOT, "coverage_summary.csv")
    dst = os.path.join(BASELINE_DIR, "coverage_summary.csv")
    with open(src, "rb") as fsrc, open(dst, "wb") as fdst:
        fdst.write(fsrc.read())
    os.remove(src)   # Fix 5: one canonical path -- checks/baseline/, not also ROOT/
    print("wrote", dst)

    ef.flags_legend()   # writes to ROOT/flags_legend.txt (its own fixed path)
    src = os.path.join(ROOT, "flags_legend.txt")
    dst = os.path.join(ROOT, "shared", "flags_legend.txt")
    with open(src, "rb") as fsrc, open(dst, "wb") as fdst:
        fdst.write(fsrc.read())
    os.remove(src)
    print("wrote", dst)


def write_manifest():
    """Sec 1.3: the point of the exercise."""
    sha, dirty = git_state()
    tiers = load_confidence_tiers()

    lines = []
    lines.append("# Baseline manifest")
    lines.append("")
    lines.append("Generated by `scripts/freeze_baseline.py`. Answers, a year from now: which code")
    lines.append("produced this, from which data, under which convention, and has anything moved")
    lines.append("since (`scripts/validate.py`'s `check_baseline_drift`).")
    lines.append("")
    lines.append("## Provenance")
    lines.append("")
    lines.append("- Commit: `%s`" % sha)
    lines.append("- Working tree: %s" % ("DIRTY (uncommitted changes present at freeze time)"
                                          if dirty else "clean" if dirty is False else "unknown"))
    lines.append("")
    lines.append("## Window convention")
    lines.append("")
    lines.append("`start = Y - 1.0, end = Y` -- the year names where the window **ends** (I13:")
    lines.append("`width` is the level *at* `end`). Eleven check years (`validate.py`'s own")
    lines.append("`CHECK_YEARS`, not re-declared here):")
    lines.append("")
    lines.append("```")
    lines.append("  ".join(str(y) for y in v.CHECK_YEARS))
    lines.append("```")
    lines.append("")
    lines.append("## Input hashes (SHA-256)")
    lines.append("")
    lines.append("Every input that feeds a render. Not copied here -- these hashes plus the commit")
    lines.append("SHA above are enough to prove what produced the render (Fix 5: one canonical path,")
    lines.append("no duplicated generated data).")
    lines.append("")
    for rel in HASHED_INPUTS:
        full = os.path.join(ROOT, rel)
        if os.path.exists(full):
            lines.append("- `%s`: `%s`" % (rel.replace(os.sep, "/"), sha256_of(full)))
        else:
            lines.append("- `%s`: MISSING" % rel.replace(os.sep, "/"))
    lines.append("")
    lines.append("## `data_frac` basis")
    lines.append("")
    lines.append("Mandatory, per `TASK_FREEZE_BASELINE.md` Sec 2 -- a `data_frac` in a baseline file")
    lines.append("is either a measurement or an approximation, and there is no way to tell them apart")
    lines.append("after the fact.")
    lines.append("")
    lines.append("| part | basis |")
    lines.append("|---|---|")
    lines.append("| head | substitute (unweighted non-absent segment share, "
                 "`export_flags.py`'s own `coverage_data_fraction`) |")
    lines.append("| chest | substitute (unweighted non-absent segment share) |")
    lines.append("| bonds | substitute (unweighted non-absent segment share, "
                 "non-aggregate segments only) |")
    lines.append("")
    lines.append("No Rhino render has been produced yet, so no part has a geometry-derived")
    lines.append("`axial_fraction` recorded here. Once Dominik supplies the render text output")
    lines.append("(`checks/baseline/renders/<year>.txt`), replace the relevant row(s) above with")
    lines.append("`geometry`, per part, and re-run `check_baseline_drift`.")
    lines.append("")
    lines.append("## Confidence ladder (frozen)")
    lines.append("")
    lines.append("`shared/confidence_tiers.csv`, recorded here so a later palette change is")
    lines.append("detectable independently of that file's own hash above.")
    lines.append("")
    lines.append("| flag | tier | RGB |")
    lines.append("|---|---|---|")
    for row in tiers:
        lines.append("| `%s` | %s | `%s,%s,%s` |" % (row["flag"], row["tier"], row["r"], row["g"], row["b"]))
    lines.append("")
    lines.append("## Sec 0.1 / 0.2 -- decided, before this freeze")
    lines.append("")
    lines.append("Both raised in `TASK_FREEZE_BASELINE.md` Sec 0 and decided by Dominik before this")
    lines.append("script was run (its own Sec 0's explicit order: report, wait, only then freeze).")
    lines.append("")
    lines.append("**Sec 0.1 -- the reconstruction predates the birth.** Decided: move "
                  "`bonds.treasuries`/`bonds.treasuries.nominal`'s birth from the asserted 1945 to")
    lines.append("1939 (`birth_basis: left_censored`), matching the real FRED FYPUGDA188S")
    lines.append("reconstruction's own coverage. 1939 and 1944 (both check years) now resolve")
    lines.append("`reconstructed` (levels 44.3079 / 82.3357) instead of `absent` -- confirmed the")
    lines.append("ONLY two check-year/segment combinations this move touches (diffed against the")
    lines.append("pre-decision baseline). `taxonomy_bonds.csv`'s own `comment` column carries the")
    lines.append("full provenance note.")
    lines.append("")
    lines.append("**Sec 0.2 -- the post-war peak saturates.** Decided: widen `bonds.treasuries` and")
    lines.append("`bonds.treasuries.nominal`'s domains to true min/max (`compute_domains.py`'s own")
    lines.append("`PERCENTILE_OVERRIDE`, `(0.0, 100.0)`) instead of the part-default 5/95 percentile")
    lines.append("core. 1944 vs 1946 now render at width 0.692 vs 0.950 (was 0.957 vs 0.990) -- clearly")
    lines.append("distinguishable. Known, accepted consequence: `bonds.treasuries.nominal` no longer")
    lines.append("clears the I16/AMENDMENT_03 0.30 IQR resolution test (0.197) -- the WWII peak so")
    lines.append("dominates the range that ordinary post-1970 variation compresses below the formal")
    lines.append("threshold. This is the opposite failure mode the threshold exists to catch")
    lines.append("(outlier-dominated, not outlier-blind); `validate.py`'s own domain-resolution check")
    lines.append("carries this as a documented, named exception, not a silently loosened assertion.")
    lines.append("")

    manifest_path = os.path.join(BASELINE_DIR, "baseline_manifest.md")
    with open(manifest_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("wrote", manifest_path)


if __name__ == "__main__":
    write_text_exports()
    write_manifest()
    print("\nfreeze complete. checks/baseline/renders/ and checks/diagnostics/ are Dominik's "
          "next step (Rhino) -- see checks/baseline/renders/README.md for the convention.")
