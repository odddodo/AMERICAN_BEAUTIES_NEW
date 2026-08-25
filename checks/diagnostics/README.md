# Diagnostics

Render these, but **do not freeze them** — they are not part of the canonical eleven
(`checks/baseline/`) and `check_baseline_drift()` never compares against them. They test the
five `TASKS_PRE_REAL_ESTATE.md` fixes and the reconstruction seam specifically, on windows the
eleven check years don't happen to exercise.

Each `.txt` here was generated headlessly by `scripts/render_diagnostics.py` (resolved levels,
flags, widths — the same per-segment shape `export_flags.py`'s own check-year blocks use).
Dominik renders the matching image in Rhino, at the stated window, and reads the two side by
side — the `.txt` is what makes a visual difference diagnosable, not just visible.

| file | window | csv_monthly | tests | expected |
|---|---|---|---|---|
| `1969_seam_reconstructed.txt` | `[1968, 1969]` | not wired | seam, reconstructed side | `reconstructed`, level 27.3286 |
| `1970_seam_measured.txt` | `[1969, 1970]` | not wired | seam, measured side | `data`, level 27.1428 |
| `2009_bonds_fix1_fix2.txt` | `[2008, 2009]` | wired | Fix 1, Fix 2 | zero `fresh` among the quarterly-backed segments (`corporate.investment_grade`/`corporate.high_yield` staying `fresh` is expected — their own annual record genuinely ends near 2009, a real record-edge fact Fix 1 does not touch); `treasuries >= nominal + tips` |
| `2009_chest_fix1.txt` | `[2008, 2009]` | wired | Fix 1 on the chest path | zero `fresh` |
| `leg_split_gate_window.txt` | `[2007.9167, 2009.5]` | wired | the 2008 gate's own window (`PART_BONDS.md` §8 check 4) | `treasuries` tapers positive, `abs` tapers negative |

**The seam pair is the highest-value diagnostic here.** Verified headlessly: 1969 resolves
`reconstructed` at level 27.3286 (FRED FYPUGDA188S); 1970 resolves `data` at level 27.1428 (FRED
FYGFDPUN, the measured series) — a 0.68% level gap across the splice, from two independent
sources on two different GDP vintages. The two widths (0.0993 vs 0.0973) differ by 0.002 — near
enough that the two renders should look like the same bar in a different shade, not two
different bars. This has never actually been rendered before now: the pre-`TASK_PRE_REAL_ESTATE`
window convention put the check a year off (see Fix 4), and both sides of the seam came out
measured. **A visible width step here would mean the splice is worse than the arithmetic
claims, and everything reconstructed before 1970 is suspect** — look at this one first.

Regenerate with:

```
python scripts/render_diagnostics.py
```

## Dominik's render pass (2026-08-25) -- naming reconciled, all five verified

Dominik rendered against these windows in Rhino but named the files by year/window
rather than by the diagnostic name above, and rendered the **full body** (head +
chest + bonds together) rather than the isolated single-part blocks this script
produces:

| Dominik's file | corresponds to | full-body or part-only |
|---|---|---|
| `1969.jpg` / `1969.txt` | `1969_seam_reconstructed` | full body (bonds section matches) |
| `1970.jpg` / `1970.txt` | `1970_seam_measured` | full body (bonds section matches) |
| `2009.jpg` / `2009.txt` | `2009_bonds_fix1_fix2` **and** `2009_chest_fix1` (same window, one render) | full body |
| `2009.5.txt` | `leg_split_gate_window` | bonds section only present, no head/chest needed for this check |
| `legsplit_2007_2009.jpg` | `leg_split_gate_window` (image only, no matching `.txt` — `2009.5.txt` above already covers it) | — |

Both naming schemes now coexist in this folder; this script's own five files stay
as the part-isolated reference, Dominik's as the actual Rhino-rendered record.
Neither is stale -- keep both.

**All five checks verified against Dominik's real numbers, not assumed:**

- `1969.txt`: `bonds.treasuries.nominal` = 27.3286, flag `reconstructed` — exact match.
- `1970.txt`: `bonds.treasuries.nominal` = 27.1428, flag `data` — exact match. The
  0.68% level step across the seam is real and small, as predicted; no visible
  discontinuity that would call the reconstruction into question.
- `2009.txt` bonds: zero `fresh` among the quarterly-backed segments (`treasuries.nominal`
  is `derived`, `agency_debt`/`municipals`/`agency_mbs`/`abs.auto_card` are `data`);
  `corporate.investment_grade` and `corporate.high_yield` are `fresh` as expected
  (their own annual record genuinely ends near 2009); `treasuries` (54.0824) =
  `treasuries.nominal` (50.6550) + `treasuries.tips` (3.4274) within rounding.
- `2009.txt` chest: all five segments `data`, zero `fresh`.
- `2009.5.txt`: `bonds.treasuries` sigma = +2.8159 (tapers positive), `bonds.abs`
  sigma = -6.0386 (tapers negative) — the 2008 leg-split gate's own expected split.
