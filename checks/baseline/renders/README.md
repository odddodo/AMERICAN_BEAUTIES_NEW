# Baseline renders

The eleven canonical check years, and only these eleven — no other year belongs in this
folder:

```
1939  1944  1946  1956  1965  1972  1983  1987  2000  2015  2021
```

Window convention (`baseline_manifest.md` states this too, once per freeze): `start = Y - 1.0,
end = Y`. The year names where the window **ends** — `width` is the level *at* `end` (I13).

## Naming

```
checks/baseline/renders/<year>.jpg     e.g. 1939.jpg
checks/baseline/renders/<year>.txt     the component's own text output for that year
```

`<year>.jpg` is the Rhino render at that window. `<year>.txt` is whatever
`render/body_renderer_gh.py`'s own `info` output produces for that same window — the
resolved JSON, per-segment flags, radii, and `axial_fraction`. **The `.txt` files matter as
much as the images** — they carry what makes a visual difference diagnosable later, not just
visible. A render that looks different from an old screenshot is a question; a render whose
`.txt` also differs, in a named field, is an answer.

## Filling this folder

This folder is empty except for this file — `scripts/freeze_baseline.py` only produces the
harness around the images (`export_flags_check_years.txt`, `coverage_summary.csv`,
`flags_legend.txt`, `baseline_manifest.md`, one level up), never the images themselves.
`render/body_renderer_gh.py` imports `Rhino.Geometry`; that half of the freeze runs in Rhino,
by Dominik, not headless.

Once filled, re-run `scripts/validate.py`'s `check_baseline_drift()` — it re-hashes every input
named in `baseline_manifest.md` and re-derives the eleven check years from current code,
comparing byte-for-byte against `export_flags_check_years.txt`. It does not (and cannot,
headlessly) check the images or `.txt` files against anything — that comparison, image to
image, `.txt` to `.txt`, is Dominik's own read.
