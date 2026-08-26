# TASK — complete `part_bonds_monthly.csv`, then close or amend the 2008 gate

One fetch, one re-run, one decision. **Timeboxed: if it is not resolved in a single session,
take the exit in §6.** That exit is a legitimate outcome, not a failure.

Everything else in the repo is passing. `check_baseline_drift()` is clean, the eleven check
years re-derive byte-for-byte, the 1969/1970 seam holds. **Do not touch any of it.**

---

## 1. What is actually wrong

`parts/bonds/part_bonds_monthly.csv` has twelve quarterly rows, 2007.0 → 2009.75. Six columns
are populated. **Five are entirely empty:**

| Column | Rows filled |
|---|---|
| `seg_treasuries_total`, `seg_corporate_total`, `seg_agency_mbs`, `seg_abs_auto_card`, `seg_agency_debt`, `seg_municipals` | 12 / 12 |
| `seg_corporate_hy` | **0 / 12** |
| `seg_corporate_ig` | **0 / 12** |
| `seg_treasuries_nominal` | **0 / 12** |
| `seg_treasuries_tips` | **0 / 12** |
| `seg_private_label_mbs` | **0 / 12** |

Only aggregate-level columns were filled. Every child column is blank.

`PART_BONDS.md` §8 check 4 requires **`corporate.high_yield`** tapering hard negative against
`treasuries` tapering positive. With `seg_corporate_hy` empty, that check cannot run. It was not
run; `abs` was reported in its place.

**HY cannot be derived from what is there.** `corporate_total` is present but `corporate_ig` is
blank — two unknowns, one equation. `CANON.md` 6.6 names this case: underdetermined, leave both,
log it, do not guess. Deriving one from the other here would be fabrication.

### Why the substitute is not usable

The window reproduces the known 2001–2010 over-sum at quarterly resolution:

```
2007.0   +9.50%      2008.25  +9.31%      2009.25  +8.05%
2007.25  +9.45%      2008.50  +9.42%      2009.50  +7.57%
2007.50 +10.32%      2008.75  +8.58%      2009.75  +6.79%
2007.75 +10.16%      2009.0   +8.35%
2008.0   +9.78%
```

`CANON.md` Part 8 attributes that over-sum to a probable private-label double-count between
`agency_mbs` and `abs`. `seg_private_label_mbs` is blank here too.

So the reported `abs` decline (31.2517 → 23.1991, −25.8%) is contaminated. Auto and card ABS did
not shrink by a quarter in 2008–09; private-label MBS did. **The substitute check most likely
showed private-label MBS collapsing under an ABS label.**

### What the aggregates can and cannot show

```
2007.0 -> 2009.75
  treasuries_total   35.5543 ->  53.3358   +50.0%
  corporate_total    68.9444 ->  69.0942    +0.2%
  part_total        184.4712 -> 207.9033   +12.7%
```

The flat corporate total is exactly what an HY collapse against an IG flight-to-quality rally
looks like from the outside. **The aggregate is consistent with the split and cannot demonstrate
it.** That is why §8 names the children rather than the parent.

---

## 2. The fetch

Quarterly outstanding amounts, **2007-Q1 → 2009-Q4**, twelve rows, matching the existing
`period` values exactly (`2007.0, 2007.25, … 2009.75`).

**Required — the gate depends on these two:**
- `seg_corporate_hy` — SIFMA US corporate high-yield outstanding
- `seg_corporate_ig` — SIFMA US corporate investment-grade outstanding

Both, not one. Filling only HY leaves `ig` blank and the group still underdetermined for any
later parent–child check.

**Strongly wanted — fixes the contamination:**
- `seg_private_label_mbs` — SIFMA non-agency RMBS/CMBS outstanding

**Optional, only if it comes free from the same source:**
- `seg_treasuries_nominal`, `seg_treasuries_tips`

Divide every series by `shared/denominator.csv` GDP, as everywhere else. Quarterly GDP for
quarterly rows — if only annual GDP exists for these years, say so and use it consistently
rather than mixing.

**Do not fabricate. Do not interpolate from annual.** If a quarter is genuinely unavailable,
leave it blank and let it flag. A blank is a finding; a smooth invented curve is not.

### Two reconciliation checks on the fetched data

1. `seg_corporate_ig + seg_corporate_hy ≈ seg_corporate_total`, every quarter. If it does not
   hold, the fetched series are on a different basis than the existing total — **stop and report
   rather than adjusting either side.**
2. `seg_corporate_hy` at 2009 must reconcile with the real 2009 annual value already in
   `parts/bonds/part_bonds.csv`. If they disagree materially, the quarterly series is on a
   different definition.

If `private_label_mbs` lands, the over-sum above should shrink. Record the before/after residual
table either way. **Do not adjust `abs_auto_card` to make it fit** — if private-label volume
turns out to be inside that column, that is a data finding for a separate session, not something
to net out here.

---

## 3. Re-run check 4 as written

`treasuries` taper positive, `corporate.high_yield` taper hard negative, over 2007.92 → 2009.5.

Three outcomes, three actions:

**Passes.** Record it in `checks/diagnostics/`, mark the gate met in `CANON.md` Part 8, done.

**Fails with real HY data present.** That is a genuine finding about the limb, not a data gap.
Report the numbers and stop. Do not adjust the window, the tolerance, or the segment to make it
pass — `CANON.md` Part 9: *never rewrite an assertion to match a new result.*

**Cannot run because the data could not be fetched.** Go to §6.

---

## 4. Guard the things that already work

Before and after, run `python scripts/validate.py` and confirm:

- `check_baseline_drift()` passes — all frozen hashes match
- the eleven check years still re-derive byte-for-byte identical to
  `checks/baseline/export_flags_check_years.txt`
- the 1969/1970 seam is unchanged (1969 reconstructed 27.3286 / 1970 measured 27.1428)
- the known-gap count is still **9**, and no new gap appears

**Adding twelve quarterly rows to one part file must not move any of these.** If it does, stop —
something is reading the monthly file where it should not, and that is a bigger finding than the
gate.

Do not touch: `shared/domains.csv` (frozen, I12) · `taxonomy_bonds.csv` (slots frozen, I18) ·
`parts/bonds/part_bonds.csv` (annual) · anything under `checks/baseline/` · any `.py` logic.

The only file that changes is `part_bonds_monthly.csv`, plus new diagnostic output and the two
log/report files named below.

---

## 5. Also answer this while you are here

`CANON.md` Part 8 lists nine known gaps as "pre-existing, none new." **Name them, one line
each**, in `parts/bonds/KNOWN_GAPS.md`, with which are inherited by a future limb and which are
bonds-specific. Real estate will inherit whatever is engine-level, and it is cheaper to know now
than to discover it in a REIT proxy.

Two small CANON edits, if the file is being touched anyway:

- **I1** — add: *"Exception: the notation reconciliation test (6.1) runs pre-denominator; I1
  governs rendering."* Right now I1 and 6.1 read as contradictory and nothing reconciles them.
- **Part 8** — note that the decorative-`relation` defect and the HY data gap **gate the same
  thing**. `PART_BONDS.md` §4 nominates high yield as the case proving the notation does real
  work rather than labelling; that proof needs the dash→circle transition to be *visible*. Even
  with perfect HY data, unwired notation means the test case cannot deliver its stated payload.
  They are parallel blockers on one claim, currently listed as two unrelated rows.

---

## 6. The exit — take it without regret

**If the HY and IG series cannot be fetched cleanly in one session, stop.**

Signals that it is time: the source needs a subscription or manual extraction; the fetched
series is on an incompatible basis and reconciliation fails; more than one further data question
opens up; or the fix starts requiring changes outside `part_bonds_monthly.csv`.

Then do this instead:

1. In `CANON.md` Part 8, change the `part_bonds_monthly.csv` row to:
   > **2008 gate: BLOCKED ON DATA — not amended.** Check 4 as written is correct. It cannot run
   > because `seg_corporate_hy` and `seg_corporate_ig` are empty for 2007–2009 and HY is not
   > derivable from `corporate_total` alone (6.6, underdetermined). The aggregate columns are
   > consistent with the expected split — `treasuries` +50.0%, `corporate_total` +0.2% across
   > the window — but consistency is not demonstration. **Do not substitute another segment
   > pair.** `abs` was tried and is contaminated by an ~9–10% over-sum traceable to missing
   > `private_label_mbs`.
2. Write `parts/bonds/GATE_2008_STATUS.md` — what was attempted, what the source refused, what
   would unblock it.
3. Leave everything else exactly as it is.

**Then real estate proceeds anyway.** This is the deliberate choice, and the reasoning matters:

- The gate protects against **structural** defects in the branching mechanism. Those were the
  B3a/B3b work, and they are fixed and verified — parent nodes, `part_total`, derived births and
  relations, parent ≥ children, the clamp fix, a frozen baseline that re-derives byte-for-byte.
- What remains is a **coverage** gap in one twelve-quarter window. Real estate does not depend on
  it. It has its own decisive check — the 2007–2009 REIT-versus-mortgage-stock divergence — and
  that check runs on real estate's own data.
- The two-leg cross-read that motivated real estate needs *both* legs to have crisis-window
  coverage. Building the second leg is what makes the missing bond quarters worth fetching, and
  is likely to surface the same source in the process.

Holding the whole project on twelve missing cells in one file would be the wrong trade. Record
it honestly, carry it forward as a named open item, and move.

---

## Deliverables

- `parts/bonds/part_bonds_monthly.csv` — child columns filled, or unchanged with §6 taken
- `parts/bonds/KNOWN_GAPS.md` — the nine gaps named
- `checks/diagnostics/` — check 4 output if it ran
- `parts/bonds/monthly_reconciliation_log.csv` — residuals before and after
- `parts/bonds/GATE_2008_STATUS.md` — only if §6 is taken
- `spec/CANON.md` — the two edits in §5, plus the Part 8 status line
- A short report: what was fetched, what reconciled, what did not, what you did not touch

Nothing committed. Dominik reviews first.
