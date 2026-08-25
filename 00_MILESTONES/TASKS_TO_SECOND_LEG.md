# TASKS — from step 2 complete to the second leg

Everything Claude Code does between now and the point where Dominik renders. Five tasks, in
order. Task 5 ends with the tree ready for `CANON.md` Part 8 step 5 (freeze the baseline), which
needs Rhino and cannot be done headless.

**Read first:** `spec/CANON.md` §4.2, §2.6, §6.1, Part 8 · `spec/RECIPE.md` §0, §6, §8 ·
`spec/PART_BONDS.md` §4/§5.

**Preconditions, already met:** step 2 is complete; `scripts/validate.py` reports 216 PASS,
0 FAIL, 8 GAP, 2 SKIP; `checks/baseline/export_flags_check_years.txt` regenerated from HEAD.

**Discipline.** Run `python3 scripts/validate.py` after every task. It must stay at 0 FAIL. A new
GAP is acceptable **only** with a written reason in the `known_gap` call, in the style already
there: what was tried, what the number actually was, why no code change fixes it. Never force a
result to match a prediction — including any prediction in this document.

---

## Decisions already made — do not relitigate

| | |
|---|---|
| Reconstructed levels enter the domain computation | **yes** (Task 1) |
| `clamp` keeps its name, now forward-only | yes; rename to `stale` is out of scope |
| `birth_basis` has five values incl. `left_censored` | done, `RECIPE.md` §4 |
| Reconstruction requires a real `part_total` | yes — head/chest get none, correctly |

---

# Task 1 — Unfreeze and recompute domains

**Why now.** Step 2 made this urgent rather than cosmetic. `bonds.treasuries.nominal` carries a
frozen domain of `lo=24.37, hi=49.00, n=30` — computed from its 30 real observations, 1970–2017.
The reconstructed levels run to **80.90** (1946). Through the frozen domain, 49.00 → width 0.95
and 80.90 → 0.9967, so the whole 1945–55 stretch compresses into a sliver at near-maximum width.
The post-war paydown — Treasuries falling from ~61% of GDP to ~27% — would render as four
indistinguishable wide years and then a sudden resolve. The deep history would be reconstructed
and then flattened at the last step.

### 1.1 Include reconstructed levels

`scripts/compute_domains.py` currently reads raw series. It must instead compute over the levels
that **actually render** — which for a reconstructible segment includes its solved pre-record
values. There is no circularity: reconstruction consumes siblings' *raw* levels and `part_total`,
never its own target's domain.

Implementation: resolve each segment across its full year range through the part's own
`resolve_part` (which applies the overrides), collect the resulting levels, and compute the
domain from those. Not from `load_series` directly.

Record `n` honestly — it will rise from 30 to 55 for `treasuries.nominal`. Add a `basis` column
to `domains.csv`: `observed` where every contributing level is real, `mixed` where reconstructed
levels contributed. A reader must be able to tell which domains depend on the reconstruction
rule.

### 1.2 Aggregates still have no domains

`CANON.md` §6.5 open item: `treasuries`, `corporate`, `abs` have no domain rows and produce wild
sigma. They are never drawn (`aggregate=True`), but they are resolved. Give them real rows in the
same pass — computing a domain for a node that never renders costs nothing and removes a
permanent source of nonsense from the logs.

### 1.3 Chest onto frozen domains

`CANON.md` Part 8 open items: the chest still uses five hand-tuned `taper_sens` values. Migrate
to frozen domains + z-scored sigma, **deliberately**, verifying against 1928/1934/1980/2008 —
those four years are named in the spec because they are where the chest's readings are known.

This is the one part of Task 1 that can be deferred if it destabilises. If deferred, say so in a
`known_gap` and leave the chest frozen — but understand what it costs: cross-limb comparability
(I20, and the whole premise of a relational instrument) requires all four parts on one
calibration basis. Real estate calibrated against recomputed domains while the chest sits on hand
tuning means the two cannot be read against each other.

### Acceptance

1. `bonds.treasuries.nominal` domain `hi` ≥ 80.90; 1946 no longer renders within 0.01 of 1948.
2. Every domain row has a `basis` of `observed` or `mixed`, and the three aggregates have rows.
3. All eleven check years render, thickness sums exactly 1.0 wherever any segment is present.
4. Re-run `scripts/export_flags.py`; diff against `checks/baseline/`. **Widths will move. Flags
   must not.** A flag change here means the domain recompute altered resolution, which it must
   not — domains map level to width, downstream of resolution.
5. If the chest migration is done: 1928/1934/1980/2008 readings are unchanged in *direction* and
   the diff is written up. If deferred: a `known_gap` with the reason.

---

# Task 2 — Quarterly data for the 2008 window

I did the sourcing research. Two findings, one good and one that changes Task 4.

### 2.1 Z.1 quarterly is obtainable — no new source needed

`scripts/build_part_bonds.py` fetches six FRED Z.1 series at **annual** frequency, and its own
docstring says so: *"reported once/year (dated Q4 or Jan-1 depending on series) with the other
quarters blank."* Z.1 publishes every series at both frequencies; FRED exposes both, distinguished
by an `A`/`Q` suffix on the `BOGZ1…` form (`BOGZ1FL404104005A` → `BOGZ1FL404104005Q`).

So the quarterly data is the same source, the same `fredgraph.csv` endpoint, the same
`scripts/fetch_fred.py`. **This is an ID swap, not a sourcing problem.**

Do this:

- For each of the six IDs in `FRED_SERIES`, find its quarterly counterpart. The friendly aliases
  (`ASTDSL`, `ASCFBL`, `SLGMSOA027N`, `AGSEBMPTCMAHDFS`, `IABSDSL`) each have a `BOGZ1…Q` form;
  resolve them via the FRED series page rather than guessing, and **record the mapping in the
  module docstring** with the same rigor the annual list already has.
- Write `parts/bonds/part_bonds_monthly.csv`, quarterly rows 2007-Q1 → 2009-Q4 (wider than the
  spec's 2007-12 → 2009-06, so the window has lead-in and lead-out). Same column names as
  `part_bonds.csv`, `period` as fractional year.
- Same ÷ nominal GDP treatment. Use quarterly GDP, not annual interpolated — a quarterly
  numerator over an annual denominator manufactures a sawtooth that will read as taper.
- Verify each quarterly series against the annual value already in `part_bonds.csv` at the
  matching year. They must agree at the Q4 point. If they don't, the ID is wrong.

### 2.2 `corporate.high_yield` outstanding is not obtainable — and this is structural

SIFMA tracks corporate bonds outstanding, and breaks out investment grade vs high yield for
**issuance** and **trading volume** — but *not* for outstanding. That is a property of the
dataset, not a gap in my search. It is why the repo has exactly five hand-entered anchors
(`HY_ANCHORS`, sourced to SIFMA/GAO/PitchBook press commentary) rather than a series.

The remaining sources are index providers — ICE BofA, Bloomberg — whose par-outstanding series
are licensed, or chart images inside bank research PDFs, which are not a source.

**Do not fabricate an anchor.** I4. Record it:

```
known_gap("corporate.high_yield has no obtainable outstanding-volume series at any frequency",
          "SIFMA splits corporate IG/HY for issuance and trading but NOT for outstanding -- "
          "confirmed against SIFMA's own US Corporate Bonds Statistics description. The five "
          "existing HY_ANCHORS are press-cited point estimates, not a series. Index-provider "
          "par-outstanding (ICE BofA, Bloomberg) is licensed. No free source exists; this is a "
          "property of the data, not a search failure.")
```

### Acceptance

1. `parts/bonds/part_bonds_monthly.csv` exists, quarterly, 2007-Q1 → 2009-Q4.
2. Every quarterly series reconciles to its annual counterpart at Q4, within rounding.
3. The A→Q ID mapping is documented in `build_part_bonds.py` at the same standard as the annual
   list.
4. `corporate_hy` is **blank** in the monthly file. Not zero, not interpolated. Blank plus flag.
5. A `known_gap` in the terms above.

---

# Task 3 — Wire monthly into bonds, and hoist the loader

The chest already does this: `_segment_series(key, start, end, data, mdata)` picks a monthly
event-window block over the annual series where one exists. Bonds needs the same.

**Do not copy it.** Move it into `lib/bodylib.py` and have both parts call it. This is the exact
point where Part 8's step 3 and step 4 are the same work — writing a second copy here creates the
duplicate that Task 5 then has to un-write, and the duplicated-share-pool defect step 2 uncovered
is what that pattern produces.

Bonds' `run()` and `resolve_part()` gain a `csv_monthly_path` parameter, matching the chest's
signature. Grasshopper injects `csv_monthly` the same way (see `part_chest_gh.py`'s `__main__`
block). Keep it optional — the parameter absent must behave exactly as today.

### Acceptance

1. `bl` owns one `segment_series`; `part_chest_gh` and `part_bonds_gh` both call it; neither has
   a local copy.
2. `csv_monthly_path=None` reproduces the current annual behaviour **exactly** — all eleven check
   years byte-identical against `checks/baseline/`.
3. With the monthly file, a window inside 2007–2009 resolves at quarterly granularity, and the
   flag reflects the monthly block rather than annual interpolation.
4. Chest behaviour is unchanged — it was already using this path.

---

# Task 4 — The 2008 leg-split check

**Read this section before writing the check.** The spec's expectation may not survive contact
with the data, for a reason that is about the measure, not the implementation.

### 4.1 What the spec expects

`CANON.md` §5.4: *"The bond leg splits: Treasury taper positive (flight to quality) while the HY
toe collapses."* Part 8 step 3: *"`high_yield` tapers hard negative while `treasuries` tapers
positive."*

### 4.2 Why half of it probably won't fire

The bond leg measures **debt securities outstanding ÷ GDP**. In a credit crisis, high-yield *par
outstanding* does not collapse:

- new issuance stops, which reduces *inflow*, not the stock;
- **fallen angels** — investment-grade issuers downgraded below BBB− — move par *into* the HY
  bucket, and 2008–09 was one of the largest downgrade waves on record;
- defaults remove par slowly, through restructuring, over years;
- and GDP itself fell, so the ÷GDP denominator *shrinks*, pushing the ratio up.

What collapsed in 2008 was HY **market value** and **spreads**, which are a different quantity
from the one this limb measures. "The HY toe collapses" is a market-value intuition applied to a
volume series.

The other half fires hard, and the annual data already shows it: `seg_treasuries_total` goes
35.54 (2007) → 43.31 (2008) → 54.08 (2009). That is an enormous, unambiguous positive taper.

### 4.3 What to do about it

**Run it and report what happens. Do not force it.** This is the repo's own standing discipline —
`relation_derivation_log.csv`'s note, and the B3b review's *"If it still returns ambiguous, that
is a real finding — report it, do not force it."*

Build the check in two layers:

**Layer A — the split that the measure can express.** Across 2007-Q4 → 2009-Q2: does
`treasuries` taper strongly positive while *at least one* credit-risk segment tapers negative or
diverges sharply from it? Test the divergence, not the collapse. `agency_mbs` and `abs` both have
real quarterly Z.1 data through the window and are the credit-risk segments that *do* have
volume series. If the leg splits, it will split there.

**Layer B — the HY toe, blocked and logged.** `corporate.high_yield` has five annual anchors,
`sigma = 0`, and no quarterly data (Task 2.2). It cannot taper. Assert that it *cannot*, with the
reason, rather than asserting a value.

### 4.4 If Layer A also fails to split

That is a finding about the limb, not a bug, and it must be written up rather than patched
around. The honest conclusion would be that a volume-only bond leg cannot express a credit event,
and that the 2008 signature needs either a second dimension (spread or market value, which
changes what the limb *is* and belongs in CANON, not in a script) or acceptance that the leg
shows the flight-to-quality half only.

**Do not add a spread dimension in this task.** That is a spec change and it is Dominik's call.

### Acceptance

1. Layer A runs on real quarterly data and produces a stated numeric result, whichever way it
   goes.
2. `corporate.high_yield`'s inability to taper is asserted with its reason, not worked around.
3. Whatever the outcome, `spec/PART_BONDS.md` §5 and `CANON.md` §5.4 are updated to say what the
   check actually showed. If §5.4's "HY toe collapses" is not reproducible on a volume measure,
   §5.4 says so — the spec follows the data.
4. No fabricated HY value anywhere, at any frequency.

---

# Task 5 — Close the engine gate

`RECIPE.md` §0 makes this non-negotiable before a new limb: *"`lib/bodylib.py` is the single
engine, no per-part special cases."*

### 5.1 The remaining duplication

All three parts carry their own near-identical thickness-share block — the `valid_vols` /
`sv` / `MIN_T * n_thin` / `remaining` sequence. Step 2 fixed the *symptom* engine-side by
renormalising in `apply_render_limits`, but the three copies remain, and they were the cause: the
head and chest each got the share pool wrong (no present-filter) while bonds got it right. Three
copies of one rule produced two bugs and one correct implementation, with no way to tell which
was which.

Hoist it into `bodylib` as one function taking `(vols, thin, present, min_t)`. Delete all three
copies.

### 5.2 Assert the gate

Add to `validate.py`: no `parts/*/part_*_gh.py` contains the engine-owned patterns. Simplest
robust form is a source-text check over the three part files for the specific token sequences
that indicate a reimplementation (`valid_vols`, a local `allocate`, a local `segment_series`).
Crude, but it fails loudly the next time someone copies rather than calls — which is exactly the
failure mode this gate exists to catch.

### 5.3 Then re-verify everything

Full sweep 1920–2024, all three parts, every year: no exception, thickness sums exactly 1.0
wherever any segment is present and exactly 0.0 where all are absent.

### Acceptance

1. One thickness-share implementation, in `bodylib`. Three deleted.
2. The gate check exists and passes.
3. Full-range sweep clean.
4. `checks/baseline/` regenerated once, at the very end, after Tasks 1–5 are all in. Widths will
   have moved (Task 1); flags should only have moved where Task 4's monthly wiring changes
   resolution inside 2007–2009.

---

# Handoff — what Dominik does next

**Step 6, freeze the baseline.** Re-render the eleven check years (1939, 1944, 1946, 1956, 1965,
1972, 1983, 1987, 2000, 2015, 2021) with `tier` and a real geometry-derived `data_frac` into
`checks/baseline/`.

This needs Rhino. `render/body_renderer_gh.py` imports `Rhino.Geometry` and
`System.Drawing.Color`; `lib/render3d.py` is pure Python and stays testable headless, but it
produces geometry, not images.

Note that `export_flags.py` currently computes `data_frac` as a **defined substitute** — the
unweighted share of non-absent segments — and says so in its own docstring, precisely because it
builds no geometry. Part 8's "a real `data_frac`" means the axial data-vs-joints/spacers ratio,
which only exists once something is actually rendered.

Two things to look at in that render, both new this pass:

- **bonds 1945–69** is now dark grey (`reconstructed`) rather than black, with real solved
  levels, and after Task 1 those levels have room to differentiate.
- **head 1920–1954** renders at low arity for the first time — at 1939 the jaw takes the entire
  head extent with crown, eyes and neck as black scaffold at zero. Visibly different, and
  correct.

---

# Out of scope

- `MIN_OBS = 24` / thickness dead outside the head (§2.6). Every segment in play carries `thin`
  before and after. It is a real defect and it is not this sequence.
- `relation` decorative, not wired to topology (§6.1).
- Renaming `clamp` → `stale`.
- Adding a spread or market-value dimension to the bond leg (Task 4.4) — spec change, Dominik's.
- `abs.clo` and `agency_mbs.private_label_mbs` sourcing. The latter is the probable cause of the
  1979–90 under-sum and is what tore in 2008; it is data enhancement, which `RECIPE.md` §8 places
  after **both** legs exist. Which gaps cost a reading is only visible once there is a reading
  to lose.
- Real estate itself. Fresh session, `PART_REAL_ESTATE.md` written before any data is pulled.
