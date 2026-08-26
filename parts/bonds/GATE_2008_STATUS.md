# 2008 gate status — BLOCKED ON DATA, not amended

`TASK_BONDS_MONTHLY_GATE.md`, taken to its §6 exit. Written so the next session (or the
one after that) does not repeat this fetch attempt from scratch.

## What was attempted

One fetch, this session, for the two required columns:

- `seg_corporate_hy` — SIFMA US corporate high-yield outstanding
- `seg_corporate_ig` — SIFMA US corporate investment-grade outstanding

Checked live (not recalled from memory, not re-assumed from `build_part_bonds.py`'s own
prior docstring note, though that note turns out correct):

- `https://www.sifma.org/research/statistics/us-corporate-bonds-statistics` — outstanding
  is reported as **one combined corporate-bond total** ("$11.7 trillion, +3.0% Y/Y" as of
  the current quarter shown). Investment-grade/high-yield is broken out only for
  **issuance** and **trading volume**, never for outstanding, at any frequency.
- `https://www.sifma.org/research/statistics/research-quarterly-fixed-income-outstanding/`
  — the dedicated "Outstanding" report itself. Five asset classes (Treasuries, Corporate,
  Agency, Municipal, Commercial Paper); corporate is one line, no IG/HY split, PDF-only
  (no machine-readable download).
- FRED — searched for any corporate-bond-outstanding series carrying an IG/HY cut. Every
  hit is a **yield or spread** series (`BAMLC0A0CMEY`, `BAMLH0A0HYM2EY`, the ICE BofA
  index yield/OAS families) — none is an amount-outstanding series. FRED's Z.1 financial
  accounts, which `build_part_bonds.py` already draws `seg_corporate_total` from, does not
  split corporate debt securities by rating at all.

**Conclusion: the split does not exist in published form, at any frequency, from any
source checked.** This is stronger than "needs a subscription or manual extraction" (the
task's own §6 trigger) — it is not that SIFMA gates the number, it is that SIFMA (and
FRED, and every index provider checked) does not compute or publish it for the outstanding
stock, only for the flow (issuance) and the traded volume. `HY_ANCHORS`/anything like it in
`build_part_bonds.py` are themselves five sparse, low-confidence, secondary-source
(SIFMA/GAO/PitchBook press commentary) point estimates, not a real continuous series —
which is why the annual file only has 5 non-blank years for this column out of ~80.

## The `private_label_mbs` side-finding (strongly wanted, not required)

A real, plausible quarterly proxy was found: FRED `BOGZ1FL673065105Q` ("Issuers of
Asset-Backed Securities; One-to-Four-Family Residential Mortgages; Asset, Level").
2007-Q1 = $2,286,422M (÷GDP ≈ 15.9%), peaking 2007-Q2 at $2,354,889M, declining to
$1,592,736M by 2009-Q4 — the right order of magnitude and the right shape (private-label
RMBS issuance froze in 2007-08, then the outstanding stock ran off) for what
`agency_mbs.private_label_mbs` is supposed to represent.

**Not populated, deliberately.** `seg_abs_auto_card` (the column feeding `bonds.abs`) is
itself a proxy: `IABSDSL`, "Issuers of ABS; Debt Securities; Liability, Level" — the
**entire** ABS-issuer sector's total liability, not an auto/card-only series (documented
in `build_part_bonds.py`'s own header). `BOGZ1FL673065105Q` sits on the **asset** side of
that same "Issuers of ABS" sector (673xxx series prefix) — the mortgage collateral behind
exactly the securities `IABSDSL`'s liability total already counts. Adding it as a new,
separately-summed column would very likely double-count residential private-label volume
that is already inside `seg_abs_auto_card`, compounding the over-sum this gate is trying
to explain rather than resolving it. `TASK_BONDS_MONTHLY_GATE.md` §2 is explicit that
`abs_auto_card` is not to be adjusted this session ("that is a data finding for a separate
session, not something to net out here") — populating `private_label_mbs` unilaterally
would be adjusting the other side of the same equation. Left blank; the finding is
recorded here and in `spec/CANON.md`'s Part 8 table instead of acted on.

This is itself evidence *for* `CANON.md`'s existing "probable private-label double-count
between `agency_mbs` and `abs`" hypothesis (Part 8, over-sum row) — the candidate series'
magnitude (~$2.3T, ~16% of GDP) is a substantial fraction of `seg_abs_auto_card`'s own
~$4.6T 2007 total, which is consistent with a large chunk of "abs" actually being
mislabeled private-label mortgage volume.

## What would unblock this

- A SIFMA subscriber-tier or licensed dataset with the outstanding IG/HY cut, if one
  exists (not confirmed either way — only the public statistics pages were checked).
- Bond-level data (e.g. Mergent FISD, a TRACE-derived outstanding-par reconstruction) that
  could be aggregated and rating-classified independently — a materially larger effort
  than "one fetch."
- Resolving the `abs_auto_card` / `private_label_mbs` double-count first (a separate
  session, per the task doc's own scoping) would at least let `private_label_mbs` be
  populated correctly, which — while it does not touch corporate HY/IG — would fix the
  over-sum this gate's original "why the substitute is not usable" argument turned on.

## What was NOT touched

- `parts/bonds/part_bonds_monthly.csv` — unchanged, byte for byte.
- `shared/domains.csv`, `taxonomy_bonds.csv`, `parts/bonds/part_bonds.csv` (annual),
  everything under `checks/baseline/`, all `.py` logic — untouched, per the task's own
  guard list. `python scripts/validate.py` re-run before and after this session's file
  edits: `check_baseline_drift()` clean, the eleven check years byte-identical, the
  1969/1970 seam unchanged (27.3286 reconstructed / 27.1428 measured), known-gap count
  still 9, no new gap.

## Why real estate proceeds anyway

Per the task doc's own §6 reasoning, restated because it is the actual decision being
acted on: the gate protects against structural defects in the branching mechanism
(parent/child, `part_total`, derived births and relations, the clamp fix) — all fixed and
verified, independent of this twelve-quarter coverage gap. What remains here is a coverage
gap in one window of one limb. Real estate has its own decisive check (the 2007–2009
REIT-versus-mortgage-stock divergence) that runs on real estate's own data and does not
depend on bonds' HY/IG split. Holding the project on twelve cells that no published source
currently contains would be the wrong trade.
