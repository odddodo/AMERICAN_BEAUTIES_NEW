# TASK — freeze the baseline (`CANON.md` Part 8 step 5)

Claude Code cannot finish this alone: `render/body_renderer_gh.py` imports `Rhino.Geometry`, so
the images come from Rhino. This task is everything **around** the images — the harness, the
manifest, the verification, and the drift detector that makes the freeze mean something.

A baseline that is only a folder of PNGs is not a baseline. It has to answer, a year from now:
*which code produced this, from which data, under which convention, and has anything moved
since?* That is what this task builds.

**Precondition:** Fixes 1–5 from `TASKS_PRE_REAL_ESTATE.md` are in and
`python3 scripts/validate.py` is at 0 FAIL.

---

## 0. Two open questions the freeze would otherwise bake in

Both were found while deriving the expected values below. **Neither is a code bug** — they are
decisions. Surface them, get an answer, and only then freeze. Freezing first makes the wrong
answer the reference.

### 0.1 The reconstruction predates the birth

`parts/bonds/part_bonds_reconstructed.csv` covers **1939–1969**. `bonds.treasuries`' taxonomy
birth is **1945** (`birth_basis: asserted`), and `part_total` also starts 1945. So for 1939–1944
there is real, sourced FYPUGDA188S data behind a segment the birth gate says is not yet born:

```
1939 -> 44.3079      1944 -> 82.3357
```

1939 and 1944 are both check years, and both previously rendered as clean all-absent black
scaffolds. Report which flag actually wins at those two years (`immaterial`, `absent`, or
`reconstructed`) and what renders.

Then answer the real question: **should `birth` move to 1939 with `birth_basis: left_censored`?**
The argument for is that `RECIPE.md` §4 defines `left_censored` as *the asset predates the
record* and 1945 was asserted only because `part_total` starts there — which is a fact about
`ASTDSL`, not about Treasuries, and Treasuries in 1939 were neither small nor immaterial. The
argument against is I9 (emergence is legible; never backfill before a birth) and that moving a
birth changes `relation_year` and the §6.1 notation test.

Do not decide this unilaterally. Report both readings with the numbers and let Dominik call it.

### 0.2 The post-war peak saturates

`bonds.treasuries.nominal` has `hi = 78.7282` (`basis: mixed`, `p_lo/p_hi = 7.5/92.5`). Measured
against it:

| year | level | width |
|---|---|---|
| 1939 | 44.31 | 0.3639 |
| 1944 | 82.34 | **0.9571** |
| **1946** | **106.31** | **0.9900** |
| 1956 | 49.45 | 0.4514 |
| 1965 | 35.13 | 0.2077 |
| 1969 | 27.33 | 0.0748 |

A **29%** difference in level between 1944 and 1946 renders as a **3%** difference in width.
`bonds.treasuries` (the aggregate) is the same story: `hi = 98.48` against a 106.31 peak.

This is the Task 1 failure re-appearing at the top end. The percentile clip is doing what it was
built for — resisting outliers — but the WWII debt peak is not an outlier, it is the largest
structural fact in the early bond leg, and clipping it makes 1944, 1946 and 1947 read alike.

Report the numbers. The likely fix is that segments carrying reconstructed deep history need
their percentile clip widened (or dropped to true min/max) because their range is genuinely
wider than a modern-only series — but that is a calibration decision, and it is Dominik's.

**Freezing a baseline in which 1944 and 1946 are indistinguishable makes that the reference
against which every future change is judged.** Raise it before, not after.

---

## 1. `scripts/freeze_baseline.py`

One script, run once, that produces everything reproducible about the freeze.

### Windows

Eleven check years, window `[Y − 1.0, Y]` — the year names where the window **ends** (I13:
`width` = level at `end`). Take the year list from `validate.py`'s existing `CHECK_YEARS`
constant; do not re-declare it.

```
1939  1944  1946  1956  1965  1972  1983  1987  2000  2015  2021
```

### Outputs, all into `checks/baseline/`

1. `export_flags_check_years.txt` — regenerate via the existing exporter, unchanged in format.
2. `coverage_summary.csv` and `flags_legend.txt` — same.
3. `baseline_manifest.md` — new, and the point of the exercise. Must record:
   - the git commit SHA the freeze was produced from, and whether the tree was dirty;
   - SHA-256 of every input that feeds a render: `part_*.csv`, `part_*_monthly.csv`,
     `part_bonds_reconstructed.csv`, `taxonomy_bonds.csv`, `domains.csv`,
     `sigma_tables.csv`, `render_limits.csv`, `confidence_tiers.csv`, `events.csv`;
   - the window convention, stated explicitly as `start = Y − 1.0, end = Y`;
   - **the `data_frac` basis** — see §2, this one is mandatory;
   - the five-tier ladder with its RGB values as frozen, so a later palette change is
     detectable;
   - the resolution of §0.1 and §0.2, once Dominik has decided them.

Do **not** copy the data files into `checks/baseline/`. Hashes plus the commit SHA are enough
to prove what produced the render, and duplicating generated data is exactly what Fix 5 just
removed.

---

## 2. `data_frac` — freeze it honestly

`CANON.md` Part 8 step 5 asks for "a real `data_frac`". `export_flags.py` computes a
**documented substitute** — the unweighted share of non-absent segments — and says so in its own
docstring, because it builds no geometry. The real one is the axial data-vs-joints/spacers ratio
and only exists once something is rendered; the GH components already emit it (the bare number
after the flag block in the render text output).

Whichever value lands in the baseline, `baseline_manifest.md` must name which it is, in one
line, per part. This is not pedantry: a year from now a `data_frac` in a baseline file is
either a measurement or an approximation, and there is no way to tell them apart after the
fact.

If Dominik supplies the geometry-derived numbers from the Rhino pass, record those and mark
them `geometry`. Otherwise record the substitute and mark it `substitute (unweighted
non-absent share)`.

---

## 3. The image slot

Define the naming convention and create the folder; Dominik fills it.

```
checks/baseline/renders/<year>.jpg          e.g. 1939.jpg
checks/baseline/renders/<year>.txt          the component's own text output for that year
```

The `.txt` files matter as much as the images — they carry the resolved JSON, per-segment flags,
radii and `axial_fraction`, which is what makes a visual difference diagnosable later instead of
merely visible.

Add a short `checks/baseline/renders/README.md` stating the convention and that the eleven are
canonical.

---

## 4. Diagnostics — render, but do not freeze

These test the five fixes and the reconstruction seam. They are not part of the canonical
eleven and belong in `checks/diagnostics/`, not `checks/baseline/`.

| render | window | tests | expected |
|---|---|---|---|
| 1969 | `[1968, 1969]` | seam, reconstructed side | `reconstructed`, level 27.3286 |
| 1970 | `[1969, 1970]` | seam, measured side | `data`, level 27.1428 |
| 2009 bonds | `[2008, 2009]` **with `csv_monthly`** | Fix 1, Fix 2 | zero `fresh`; `treasuries ≥ nominal + tips` |
| 2009 chest | `[2008, 2009]` **with `csv_monthly`** | Fix 1 on the chest path | zero `fresh` |
| leg split | `[2007.92, 2009.5]` **with `csv_monthly`** | the gate's own window | `treasuries` positive, `abs` negative |

**The seam pair is the highest-value test in the set.** 27.3286 reconstructed against 27.1428
measured is a 0.7% gap across the splice — two independent sources, two different GDP vintages.
The two renders should be near-identical in width and differ only in fill: dark grey resolving
into the segment's own colour. A visible width step there means the splice is worse than the
arithmetic claims and everything reconstructed before 1970 is suspect. It has never actually
been rendered — the earlier attempt used the wrong window convention and both sides came out
measured.

---

## 5. `check_baseline_drift()` in `validate.py`

The freeze is only useful if something notices when the tree stops matching it. Add a section
that:

1. re-derives the eleven check years from current code and compares to
   `checks/baseline/export_flags_check_years.txt` **byte for byte**;
2. re-hashes every input listed in the manifest and reports any that changed;
3. on mismatch, prints the specific year, segment and field that moved — not just "differs".

This should **fail**, not warn. A silent baseline is the state the project was in when step 2
started: `checks/baseline/` existed, nothing checked it, and it had drifted by one line
(`bonds.treasuries.nominal` at 2000) that nobody noticed until it was diffed by hand.

When the drift is intended, the fix is to re-freeze deliberately and say why in the manifest —
not to relax the check.

---

## 6. Acceptance

1. `scripts/freeze_baseline.py` runs from a fresh clone and is idempotent — running twice
   produces byte-identical output.
2. `baseline_manifest.md` records commit SHA, all input hashes, the window convention, the
   `data_frac` basis per part, and the tier RGBs.
3. `checks/baseline/renders/` exists with its README and the naming convention documented.
4. Diagnostics live in `checks/diagnostics/`, clearly separated from the canonical eleven.
5. `check_baseline_drift()` passes on the freshly frozen tree, and demonstrably **fails** when a
   single input value is perturbed — test that, don't assume it.
6. `python3 scripts/validate.py` at 0 FAIL.
7. §0.1 and §0.2 are reported with numbers, and the manifest records how each was decided.

---

## 7. Order

1. Report §0.1 and §0.2 to Dominik. **Wait for the calls.** Everything downstream freezes them
   in.
2. Apply whatever he decides, re-run `validate.py`.
3. Build `freeze_baseline.py`, generate the text artefacts and the manifest.
4. Add `check_baseline_drift()`, and verify it fails on a perturbed input.
5. Hand the render list to Dominik for the Rhino pass; he fills
   `checks/baseline/renders/` and `checks/diagnostics/`.
6. Record the geometry-derived `data_frac` in the manifest once the renders exist, and re-run
   the drift check.
