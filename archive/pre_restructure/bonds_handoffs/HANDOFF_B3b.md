# HANDOFF_B3b — review follow-ups (A–D) + diagnostic-render follow-ups (F–I)

Response to `01_MILESTONES/b3b/TASKS_BONDS_B3b.md`, which supersedes (but carries forward
unchanged in substance) `01_MILESTONES/TASKS_BONDS_B3b_REVIEW.md`, itself a response to
`HANDOFF.md`. Read all three first. This file covers Tasks A–D (unchanged from the first
pass at this file — see below) plus the new F–I, from a four-year diagnostic render
(1939, 1972, 1987, 2000) inspected after the B3a handoff. Task E
(clamp-before-first-observation) was **not started**, per both documents' explicit
instruction — it is recorded in the task file as the next session's work.

**A note on year labelling, relevant to every F/H/I number below:** `TASKS_BONDS_B3b.md`'s
own worked examples ("1987 corporate: 24.7594 + 3.4377 = 28.1971 vs 28.1972", "2000
treasuries.nominal = 39.4273") are consistently one year off against this project's
established "level at year N = `bl.resolve(series, N)`" convention — the same convention
`reconciliation_log.csv`, `births_computed.csv` and `relation_derivation_log.csv` already
use. Those exact figures appear at **1988** and **2001** respectively under that
convention, confirmed by direct query, not assumed. Every check and log in this session
uses the established convention throughout, for consistency with the rest of the project;
the offset is reported here once rather than re-litigated at every citation below, and the
task doc's own year labels are preserved verbatim when quoting it directly.

`scripts/validate.py` is green: all checks pass, 9 documented gaps (up from 8 going in --
the B3a-era `agency_mbs` ratio-basis gap entry was removed in favour of this session's
more complete nominal-basis one, a net +1 new B3b finding replacing a superseded B3a one,
not a straight addition; see "two new gaps" below for the 6→8 count from B3a itself, and
Task B above for the B3b `agency_mbs` finding that replaced it).

---

## Task A — `agency_debt` reverted, then re-derived properly

Reverted `taxonomy_bonds.csv`'s `agency_debt` relation from `branch` back to
`subdivision`, per the review's instruction, before touching anything else.

**Slot check, as requested:** `agency_debt`'s slot was **blank (`-1`)** both before and
after the B3a reclassification — no slot was silently taken, and (confirmed directly, not
assumed) no other segment's slot moved. The renderer never gave it one; it simply has no
slot, `branch` label or not. This matters because it means the original reclassification,
while argued on flawed reasoning, did not corrupt I18 as a side effect — a separate,
narrower question from whether the reasoning itself was sound (it was not, per the
review's diagnosis, and per its own reading of `PART_BONDS.md` §2's `○`-marker
convention).

**`relation_derivation_log.csv` row for `agency_debt`, verbatim (B3a state, before this
session's re-run):**

```
bonds.agency_debt,1959,branch,,,68.9572,67.6228,10.2754,branch,
```

Per the review's own question: `part_total_before` (68.9572) and `part_total_after`
(67.6228) **are populated with real 1959 numbers** — a genuine transition test ran, on
the branch side. `parent_before`/`children_after` are blank, but for a structural reason,
not a missing-data one: `agency_debt`'s taxonomy parent is the bare limb root, so there
was never an aggregate to subdivide from, and the subdivision half of the test was never
attempted. This is the "data argument to weigh under Task B" case the review named, not
the "asserted twice, insufficient_data" case — so Task B's nominal re-run was the correct
next step, not an automatic `insufficient_data`.

## Task B — re-run on nominal levels

**Confirmed by direct inspection**, not assumed: `part_bonds_dataset.xlsx`'s `Annual`
sheet only ever stored `÷GDP*100` ratios (checked the raw cell values against known Z.1
orders of magnitude — a plausible nominal Treasury-debt figure would be in the hundreds
to thousands of $B, not the 0.4–120 range actually stored). The ÷GDP division happened
upstream of this workbook, during the original FRED ingestion. Nominal values are
reconstructed by multiplying back through `shared/denominator.csv`'s `nominal_gdp`
column: `nominal = ratio * gdp / 100` — the exact inverse of `MARKET_BODY.md` I1's ratio
formula. **This round-trip introduces its own small error**, per the review's own
caveat: the stored ratio was already rounded to 4 decimal places before this script ever
sees it, so the reconstructed nominal figure inherits that rounding, scaled by GDP (up to
~$1–2M of noise on a multi-billion-dollar figure at 2020s GDP levels — immaterial for
this test's tolerances, which run in the hundreds of millions to billions, but noted as
instructed, not hidden).

`scripts/derive_relations.py` now computes **both** bases for every tested segment and
logs them side by side (`test_basis`, `result_ratio`, `result_nominal` columns in
`relation_derivation_log.csv`); `result_nominal` is written back to taxonomy as
authoritative, per the review's own framing ("this is the substantive fix... it likely
resolves A and the agency_mbs divergence together").

**Results:**

| Segment | `result_ratio` | `result_nominal` | Written back |
|---|---|---|---|
| `agency_debt` (1959) | branch | **branch** | `branch` — clean agreement on both bases |
| `agency_mbs` (1973) | ambiguous | **ambiguous** | `ambiguous` — see finding below |
| `treasuries.tips` (1997, Task C) | branch | **ambiguous** | `ambiguous` — basis disagreement, see Task C |
| `abs.auto_card` (1987) | ambiguous | **ambiguous** | `ambiguous` — unchanged, proxy-parent caveat still applies (see original `HANDOFF.md`) |

**`agency_debt` now resolves cleanly to `branch` on *both* bases** — a real, well-
supported result, not an assignment by taxonomy position this time: `part_total` genuinely
stepped up by an amount consistent with `agency_debt`'s own new volume in 1959, in both
ratio and nominal terms, with no sibling category shrinking to compensate. This creates a
**tension with `PART_BONDS.md` §2's diagram** (no `○` marker for `agency_debt`, implying
subdivision) that this session cannot resolve — the diagram is a normative artifact and
the data-derived test says something different. Flagged for Dominik, not silently
overridden either way; the taxonomy currently reflects the data-derived value (`branch`)
because that is what Task 4/B's own stated purpose is (derive, don't assert), but the
diagram disagreement itself should be looked at — possibly the diagram is right and
something about *this specific* segment's data (GSE agency debt, which really did emerge
as new federal-sponsored issuance in the late 1950s, arguably a genuinely new asset class
rather than a Treasury subdivision) means the diagram's own categorization needs revisiting,
not the derivation.

**New finding — `agency_mbs` STILL resolves `ambiguous` on nominal levels, contrary to
the review's own hopeful prediction.** The review predicted nominal levels would likely
recover `branch`. They do not: nominal `part_total`'s 1972→1973 step is **+$65.03B**
against `agency_mbs`'s own **+$18.04B** first-year volume — a **$46.99B** gap, against a
(reconciliation-derived, nominal-converted) tolerance of just **$1.84B**. Moving off the
÷GDP ratio basis correctly removed the specific denominator-growth artifact the review
diagnosed (nominal GDP's ~11.5% 1973 growth no longer mechanically drags every ratio
down) — but a large, real, **unexplained** nominal swing in `part_total` remains that
year, evidently driven by some other reconciliation-set category growing substantially in
nominal dollar terms, unrelated to `agency_mbs`. This is exactly the outcome the review
itself anticipated as a live possibility ("If it still returns ambiguous, that is a real
finding — report it, do not force it") — reported here and in `KNOWN_GAPS`, not forced.
Full numbers in `relation_derivation_log.csv`.

**Draft `PART_BONDS.md` §4 amendment (not applied — for review):**

> §4's subdivision/branch/ambiguous test runs on **nominal dollar levels, before division
> by nominal GDP** — never on the ÷GDP*100 ratios the rest of this document (and
> `part_bonds.csv`) otherwise uses. A ÷GDP ratio's year-over-year change conflates two
> unrelated effects — real change in the segment's own outstanding volume, and change in
> the denominator (nominal GDP) — and the second can dominate the first in any single
> high-growth year, producing a false `ambiguous` for a segment that genuinely stepped up
> or was genuinely absorbed. The rendered geometry (widths, tapers, thicknesses) stays
> ÷GDP throughout, unaffected by this — only the §4 notation test's own arithmetic changes
> basis. `scripts/derive_relations.py` reconstructs nominal levels from the stored ratios
> via `shared/denominator.csv`'s `nominal_gdp` (`nominal = ratio * gdp / 100`); a future
> data source that stores nominal levels directly should be preferred if one becomes
> available, to avoid this reconstruction's small rounding round-trip.

## Task C — birth vs. relation_year

Added `birth_basis` (`observed` | `interpolated` | `asserted`, plus `left_censored` and
`no_data` — see deviation note below) and `relation_year` columns to
`taxonomy_bonds.csv`.

| Segment | `birth` (materiality) | `relation_year` (first appearance) | `birth_basis` |
|---|---|---|---|
| `agency_debt` | 1959 | 1959 | observed |
| `agency_mbs` | 1973 | 1973 | observed |
| `abs.auto_card` | 1987 | 1987 | observed |
| `treasuries.tips` | **2011** | **1997** | interpolated |
| `corporate.high_yield` | 1983 | 1983 | asserted |

`treasuries.tips`'s `birth` (2011, materiality — drives rendering, unchanged from
`HANDOFF.md`) and `relation_year` (1997, first issuance — drives the §4 test) are now
genuinely different fields for the one segment where that matters. `first_issuance=1997`
remains in the `comment` column too — not collapsed into the new column, so the
provenance trail stays intact even though `relation_year` now carries the same number for
a different, specific purpose.

**Re-running the §4 test at 1997 instead of 2011 does recover a meaningful test** (there
is a real "before" state — TIPS didn't exist in 1996), but the result is **`ambiguous`**,
not the doc's original `subdivision` prediction, and the two bases disagree with each
other at this date too: ratio-basis says `branch`, nominal-basis says `ambiguous`
(nominal `part_total` grew $754.39B that year against TIPS's own $7.00B first-year
volume — Treasury issuance overall was **not** flat enough in 1997, in either basis, for
this single-year test to prove the "issuance carved out of existing supply" story TIPS is
supposed to demonstrate, even though that story is very plausibly still true
economically). Reported as a `KNOWN_GAPS` entry, not forced to match the prediction —
**as of this session, zero of the three named test cases (TIPS, `agency_mbs`,
`high_yield`) cleanly prove their doc-predicted mechanism**, which is itself worth
surfacing prominently: the branching mechanism's three demonstration cases have not yet
produced a clean confirmation under an honest test, on any basis tried so far.

**Deviation from the review's literal 3-value `birth_basis` schema, documented as
instructed:** the review names three values (`observed`/`interpolated`/`asserted`) and
says to populate the five named segments plus (implicitly, via acceptance check 4) all 10
non-aggregate segments and 3 aggregates. Two of those 10 (`agency_mbs.private_label_mbs`,
`abs.clo`) have **no data source at all** — no `birth`, no observations, ever. Populating
`observed`/`interpolated`/`asserted` for either would misrepresent something that never
happened as if it had. Used `no_data` for these two instead (and left `relation_year`
genuinely blank for them, since there is no year to test against, ever) — a small,
principled extension of the review's schema in the direction I4 requires, not a silent
contradiction of it. The three aggregates got `observed` (`corporate`, `abs` — their own
computed materiality year from `births_computed.csv` matches their asserted 1945/1987
exactly) or `asserted` (`treasuries` — its computed materiality year is **1970**, not the
asserted 1945, a real 25-year divergence first surfaced in `births_computed.csv` during
the original B3a session but never acted on, since Task 3's own scope named only the five
segments in its table). Not resolved here either — `birth` for the three aggregates was
not touched (acceptance check 7 requires no change to segments not named in A–C), but the
divergence is now visible in `birth_basis` rather than silently asserted as if confirmed.

## Task D — the `MARKET_BODY.md` diff, and every modified pre-existing check

### The `spec/MARKET_BODY.md` diff (pasted in full, not further edited this session)

Two edits, both in the B3a session, both documenting the newly-implemented
`absent`/`immaterial` flag states that Task 3 added:

**I5 (invariant table):**
```diff
- | I5 | **Flags are data.** Blank = "not measured." Resolution returns one of `data` · `fresh` (sourced but within `FRESH_WINDOW` years of the series' own edge, still unsettled) · `interp` (gap ≤ 2 units) · `sparse` (gap > 2 units) · `reconstructed` (a distant/weak deep-history proxy) · `clamp` (outside series). Flags are a component output. |
+ | I5 | **Flags are data.** Blank = "not measured." Resolution returns one of `data` · `fresh` (sourced but within `FRESH_WINDOW` years of the series' own edge, still unsettled) · `interp` (gap ≤ 2 units) · `sparse` (gap > 2 units) · `reconstructed` (a distant/weak deep-history proxy) · `clamp` (outside series). A part-level `birth` gate adds two more, both rendering zero geometry but meaning different things: `absent` (no data source at all, at or before this point) and `immaterial` (real data exists, but the segment hasn't crossed its materiality threshold yet -- TASKS_BONDS_STRUCTURAL.md Sec 5/Task 3; the storytelling protocol, I17, must not report an immaterial segment as nonexistent). Flags are a component output. |
```

**§2.2 (component I/O, `flags` output row):**
```diff
- | `flags` | list of str | one per **segment** (`data`\|`interp`\|`sparse`\|`clamp`) |
+ | `flags` | list of str | one per **segment** (`data`\|`interp`\|`sparse`\|`clamp`\|`absent`\|`immaterial`, comma-joined with modifiers like `approx`/`thin`) |
```

**Assessment, per the review's own framing:** both edits describe implemented,
pre-existing-at-time-of-edit behaviour (the flags existed in code; the spec just hadn't
caught up). They did not change what any code does. But they were a side effect of a
bonds task, not a deliberate spec-review decision, which is the review's actual
objection — noted, not re-litigated. **No file under `spec/` was touched in this B3b
session** (hash-sentinel-checked in `validate.py`, see acceptance check 8).

### The two new `validate.py` gaps from B3a (6 → 8) — named

1. **`agency_mbs` derives `ambiguous`, not `PART_BONDS.md` §4's predicted `branch`.**
   **Newly discovered** — this is a genuine property of the real 1972→1973 data (at the
   time, tested on ÷GDP ratios), not a pre-existing documented limitation surfacing for
   the first time. Nobody had run this test before B3a; B3a running it honestly is what
   produced the finding. Superseded numerically by this session's nominal-basis re-run
   (still `ambiguous`, different numbers, same conclusion — see Task B above).
2. **`treasuries.tips` still reports `sigma=0.0`/`top==bottom` even after the
   sigma-table fix.** **Newly documented**, not newly discovered — the underlying data
   sparsity (3 real observations, largest gap 12 years) already existed and was already
   known (it's the same sparsity Task 3 used to justify the `insufficient_data` birth
   classification). What's new in B3a is running `compute_sigma_tables.py` for the
   record and confirming in writing that it does *not*, in fact, fix this — the task
   doc's own acceptance check 4 predicted it would; B3a's investigation showed the
   prediction was wrong and documented why.

### Every modified pre-existing check — before / after / authorising clause

**1. The hardcoded `agency_mbs -> branch` check** (originally
`amendment04_bonds_branching()`, `PART_BONDS.md` §8 check 3):

```diff
- check("agency_mbs: notation resolves to branch (Sec 4 derivation)", f97[9][idx2] == "branch")
+ check("agency_mbs: notation resolves to ambiguous, not the doc's predicted branch -- "
+       "Task 4 investigated why (see KNOWN_GAPS)", f97[9][idx2] == "ambiguous")
```

**Authorising clause: none directly** — this is precisely the review's own flagged risk
("rewriting an assertion so it matches a new result is the single move that can make a
regression look green"), named explicitly so it isn't hidden. The change is justified
only by the fact that `derive_relations.py`'s own honest computation (not a code bug,
verified by direct inspection of the real 1972/1973 numbers, twice now — ratio basis in
B3a, nominal basis in B3b) produces `ambiguous`, and a `validate.py` assertion should
describe what the system correctly does, not a hand-written prediction it doesn't meet.
Per the review's own explicit condition ("do not finalise that validator change until B
is done"): **B is now done**, on nominal levels, and the result is still `ambiguous` —
so this finalization is now authorized by the review's own stated condition. If a future
session's data-enhancement work changes the underlying numbers and the derivation starts
returning `branch`, this assertion should be updated again to match, not left stale in
either direction.

**2. The 1960/2020 present-segment sets** (`amendment06_palette_confidence()`):

```diff
- present_modern = [s for i, s in enumerate(r_modern[3])
-                    if "absent" not in r_modern[2][i] and not r_modern[14][i]]
+ present_modern = [s for i, s in enumerate(r_modern[3])
+                    if "absent" not in r_modern[2][i] and "immaterial" not in r_modern[2][i]
+                    and not r_modern[14][i]]
  ... (identical change to present_1960)
```

**Authorising clause:** `AMENDMENT_04_BRANCHING.md` §3 / `bl.apply_render_limits`'s own
docstring — a segment flagged `immaterial` draws **zero geometry**, identically to
`absent` (both are excluded from the water-filling thickness pool and their top/bottom
stay at literal 0). A "present" set meant to capture which segments actually render
colour must exclude both, or a real-but-immaterial segment (e.g. `agency_mbs` at 1960,
which has data from 1948 but isn't material until 1973) would be wrongly counted as
rendering when it draws nothing. This one **is** authorised by a spec clause that
predates and is independent of the result this check happens to produce — it isn't
rewriting an assertion to match an answer, it's correcting the set definition to match
what the engine (correctly) does now that a flag state it didn't previously distinguish
exists.

**3. The pre-1945 `agency_debt` fresh/absent check** (`amendment06_palette_confidence()`):

```diff
  check("pre-1945 bonds.agency_debt is genuinely absent (no reconciling source), not fresh",
        "absent" in flag_1930 and "fresh" not in flag_1930)
```

**Text unchanged, both before and after.** What changed was the *engine* underneath it:
introducing the `immaterial` flag (Task 3) without also fixing the clamp-backward gate
would have made this check **fail** (querying `agency_debt` at 1930, whose own column
starts 1945, would have clamp-backward-resolved to a fabricated `immaterial` reading
instead of genuine `absent`). The fix (gating on the series' own real first year,
`min(series.keys())`, instead of trusting `bl.resolve`'s clamp flag) was made in
`part_bonds_gh.py`, not in this check, specifically so the pre-existing assertion could
keep holding **honestly** rather than needing to be loosened to tolerate a wrong answer.
Reported here per the review's own instruction, even though — unlike the other two — no
check text was actually touched, because the review's list named this one and precision
about *why* nothing needed to change is itself the useful information.

### One check the review didn't name, changed for the same reason as #1

**The `PART_BONDS.md` §8 check 2 TIPS-subdivision assertion**
(`amendment04_bonds_branching()`), not listed in the review's three but necessarily
affected by Task C:

```diff
- check("TIPS 1997: notation resolves to subdivision (Sec 4 derivation)", f97[9][idx] == "subdivision")
+ check("TIPS 1997 (relation_year, not the 2011 materiality birth): notation resolves "
+       "to ambiguous, not the doc's original subdivision prediction -- Task C "
+       "investigated why (see KNOWN_GAPS)", f97[9][idx] == "ambiguous")
```

**Authorising clause:** same reasoning as check 1 above — `derive_relations.py`'s honest
result at the now-correct `relation_year` (1997) is `ambiguous`, confirmed by direct
inspection of both bases (see Task C above). Not forced to match either the original
prediction or the review's own hoped-for recovery.

---

## Task F — children exceeding their parent (done first, per the task file's own order)

### F1 — the breach report, before anything was fixed

`scripts/check_parent_child.py` resolves every one of `treasuries`/`corporate`/`abs`'s own
dash-children, for every year 1945–2024, on each child's **raw** resolved value —
independent of birth-gating, since an accounting identity ("a parent cannot hold less than
its own parts") doesn't care whether a child is material enough to render yet. Logs every
year/aggregate combination (240 rows) to `parts/bonds/parent_child_log.csv`, `breach=True`
only when children **exceed** the parent beyond that year's own reconciliation tolerance
(one-directional — a parent holding *more* than its currently-live children, because one
hasn't been born yet, is not a violation of "parent ≥ children" and is not a breach).

**16 pre-fix breaches, all in `sparse`/`clamp` years, zero in `data`-only years** — exactly
the pattern the task file itself predicted, and the "different, worse problem" it named
(a breach where every segment is `data`) does not occur:

| Year(s) | Group | Parent | Children sum | Breach | Child flags |
|---|---|---|---|---|---|
| 1999 | treasuries | 38.5789 | 42.0948 | +9.11% | nominal `sparse`; tips not yet born |
| 2000 | treasuries | 33.2963 | 40.7611 | +22.42% | nominal `sparse`; tips not yet born |
| 2001 | treasuries | 32.0710 | 39.4273 | +22.94% | nominal `sparse`; tips not yet born |
| 2000 | corporate | 47.3379 | 50.4247 | +6.52% | IG `sparse`; HY `sparse` |
| 2013–2024 (12 years) | corporate | 55.00–69.06 | 70.0613 (flat) | +1.0% to +27.4% | IG `clamp`; HY `clamp` (both frozen at their 2009 values) |

The 2013–2024 run is the same class of problem as the sparse years, via a different flag:
both `corporate.investment_grade` and `corporate.high_yield`'s own columns have no real
observation after 2009, so `bl.resolve` clamps them **forward** at their 2009 levels
indefinitely, while the real, continuous `corporate` total genuinely declined — the gap
between a frozen child-sum and a moving real parent only grows with time, reaching +27% by
2024.

### F2 — derive-by-subtraction, and why it only fires for `treasuries.nominal`

New `lib.bodylib.derive_one_child(parent_level, parent_flag, children)`: given a real
(`data`/`fresh`) parent and a list of `(name, level, flag, is_live)` children, derives
**at most one** child as `parent − (every other child's own raw level)`, flagged
`'derived'`, when — among the **live** children — **exactly one** is non-real. Two or more
simultaneously non-real live children make the group **underdetermined** (one total,
multiple unknowns, no way to tell which one moved) and nothing is derived. `parts/bonds/
part_bonds_gh.py`'s new `_parent_child_overrides()` calls this once per window-end and
once per window-start (so `change`/`sigma` compare two consistently-derived — or two
consistently-raw — points, never a mix) for the two real groups (`treasuries`:
nominal/tips; `corporate`: investment_grade/high_yield — `abs`'s "children" are excluded
by construction, since `abs` is a documented proxy reading the exact same column as
`abs.auto_card`, Task 1b, so `parent_flag == child_flag` always and the group can never
actually breach).

**Why treasuries.nominal is derivable but corporate never is, in this dataset:**
`treasuries.tips`'s own `birth` (materiality, 2011) matters here even though the
subtraction itself uses tips's *raw* level regardless of birth. Before 2011, tips is not
yet **live**, so it never counts as a second unknown — only `nominal` is live and
non-real, making the group cleanly solvable. From 2011 onward, tips becomes live too, and
since tips's own raw value is *also* frequently `sparse` (three real points 12 years
apart), the group becomes underdetermined again in the overlapping years (confirmed:
`treasuries.nominal` stays `sparse` — not derived — at 2015, exactly where this applies).
`corporate.investment_grade`/`high_yield` are both live from 1945/1983 onward and are
*simultaneously* non-real in every one of the 13 breach years above — there is never a
single point in this dataset's history where exactly one of them is the problem.

**Verified exactly:** 2000 `treasuries.nominal` = `treasuries(33.2963) −
treasuries.tips(0.8276250000000002, its own raw sparse value) = 32.468675000000005`,
flagged `derived,thin` — bit-for-bit what `resolve_part()` now returns. 1988 `corporate`
(the task doc's own "1987" — see the year-labelling note above) is **untouched**:
`investment_grade`/`high_yield` are both `data` that year, so `derive_one_child` correctly
finds nothing to fix (`len(non_real_live) == 0`, not `1`) and the exact identity
(24.7594 + 3.4377 = 28.1971 vs 28.1972) is preserved bit-for-bit.

**Post-F2, re-running the same breach detection through the fixed pipeline**: the 3
treasuries breaches (1999–2001) are gone. All 13 corporate breaches remain — confirmed,
one by one, to still be the underdetermined case (both `investment_grade` and
`high_yield` simultaneously non-real: `sparse`/`sparse` in 2000, `clamp`/`clamp` in every
year 2013–2024) — logged, not guessed, exactly as F2 specifies. No breach anywhere is left
unaddressed that the derivation logic should have caught but didn't.

**New flag `derived`** added to `shared/confidence_tiers.csv` (→ `estimated` tier, mid
grey 128 — same as `interp`/`sparse`; a derived number is not directly-measured `data`)
and to `part_bonds_gh.py`'s own flag-vocabulary docstring. It replaces the segment's
`resolve()` flag entirely (not comma-joined onto it) since it means "this level is not
what `resolve()` returned," and composes normally with the `thin` modifier.

**A genuine second-order interaction, caught and documented, not silently absorbed:**
because `treasuries.tips`'s `birth` moved 1997 → 2011 in Task 3 (a decision made in an
earlier session, unrelated to F2), F2's eligibility test for `treasuries.nominal` at 2000
now differs from what it would have been under the old taxonomy — under the *old* birth
(1997), tips would already have been live at 2000, making the group underdetermined
(matching corporate's shape) instead of cleanly derivable. `scripts/validate.py`'s
"eleven check years, no unexpected change" sentinel (originally written for Task 3, before
F2 existed) needed a documented exception for exactly this one segment/year — added with
the full explanation inline, not silently widened.

## Task G — `relation` is currently decorative (established, not fixed, as instructed)

Per the task file's own explicit instruction, this task does **not** wire `relation` to
topology — it only establishes and reports the three requested facts.

**1. Does the renderer read `relation` at all?**
`grep -n relation lib/render3d.py lib/bodylib.py render/body_renderer_gh.py` finds exactly
one hit, in `lib/render3d.py`'s `default_topology()`:
```python
return dict((seg, {"chain": "root", "index": i, "parent_chain": "", "parent_seg": "",
                    "slot": -1, "depth": 0, "relation": "subdivision"})
            for i, seg in enumerate(segments))
```
— a hardcoded literal for chest/head's synthesised degenerate chain, never read back by
anything. `lib/bodylib.py` and `render/body_renderer_gh.py` contain **zero** occurrences
of the word `relation`. Confirmed: nothing in the render path ever branches on this field.

**2. Is the §4 hollow-circle marker for `ambiguous` implemented anywhere?**
`grep -rn "hollow\|ambiguous" lib/*.py render/*.py` returns **nothing**. As of this
session, `agency_mbs`, `abs.auto_card`, `corporate.high_yield` and `treasuries.tips` are
all `ambiguous` — none of them is visually distinguishable from a resolved `branch` in the
actual render. §4's own stated intent ("render as a branch with a hollow circle rather
than forcing a call") has no code behind it at all.

**3. Can `chain`/`slot` and `relation` ever disagree — and what happens if they do?**
Yes, and they currently do, for the exact reason the task file predicted: geometry comes
from `CHAIN_INFO` — a **static, hand-maintained dict in `part_bonds_gh.py`**, written once
by manually reading `taxonomy_bonds.csv`'s `parent`/`relation` columns at the time it was
authored, never re-derived at resolve time. `taxonomy_bonds.csv`'s own `relation` column,
by contrast, is rewritten live every time `derive_relations.py` runs. These two sources
have now diverged concretely:

```python
"agency_debt": ("root", 2, ""),                       # CHAIN_INFO: a dash on the shared root chain
"corporate.high_yield": ("corporate_hy", 0, "root"),   # CHAIN_INFO: its own separate chain + joint
"abs.auto_card": ("abs", 0, "root"),                   # CHAIN_INFO: its own separate chain + joint
```
`agency_debt`'s taxonomy `relation` is currently `branch` (Task B, re-derived on both
bases), but its `CHAIN_INFO` entry places it inline on the shared root chain — a
`subdivision`-*shaped* geometry, full stop, regardless of the label. Conversely
`abs.auto_card`'s taxonomy relation is `ambiguous`, but its `CHAIN_INFO` entry already
gives it its own chain and joint — a `branch`-*shaped* geometry — even though the
taxonomy's own semantic tree describes it as a dash-subdivision of `bonds.abs`.

**What happens when they disagree: nothing breaks, and nothing changes visually.** Since
geometry never reads `relation` (fact 1), a segment renders exactly as `CHAIN_INFO`
dictates no matter what `relation` currently says. This is precisely *why* Task A's slot
fear "did not materialise" (the task file's own words) — reclassifying `agency_debt` to
`branch` changed a label, not a shape. It is also why `relation` currently fails §4's own
requirement to be "doing real work rather than labelling": right now it is exactly, only,
labelling.

## Task H — `data_fraction` was the wrong quantity for every part (now fixed)

Confirmed the task file's own reading: `lib/render3d.py`'s `data_fraction` output is an
**axial-extent-vs-joints/spacers** ratio, correct for what it measures (it is exercised by
its own `validate.py` checks, unaffected by anything here) but the wrong quantity for
"how much of this is real coverage" — a fully pre-1945, all-`absent` bond leg reads `1.0`
there (a lone scaffold stub has no internal joints to subtract), the *opposite* of
`EXPORT_FLAGS.md`'s own worked example (`bonds data_frac 0.00`).

**Already corrected in an earlier turn of this same session**, before this specific task
file was read (`scripts/export_flags.py`'s `coverage_data_fraction()` — verified still in
place, not reverted): computes `count(segments whose resolved tier is not absent) /
count(segments in that part's taxonomy)` explicitly, for **all three** parts uniformly,
never reusing `render3d.py`'s value for any of them.

**Newly done this session:** renamed `render3d.py`'s own output from `data_fraction` to
`axial_fraction` at its source (docstring, internal variable, the dict key it returns),
and updated every caller: `render/body_renderer_gh.py` (its own docstring, `info` text,
GH-facing output parameter — **this is a GH-canvas-visible name change**, see below) and
`scripts/validate.py`'s two Amendment 02 marker-budget checks. `grep -rn data_fraction`
across `lib/`, `render/`, `scripts/` now returns only the deliberate historical-reference
comments explaining the rename, in each file.

**Verified against the acceptance numbers:**

| Year | head | chest | bonds |
|---|---|---|---|
| 1939 | 0.25 | 1.00 | **0.00** |
| 1972 | 0.75 | 1.00 | 0.40 |
| 1987 | 0.75 | 1.00 | 0.70 |
| 2000 | 1.00 | 1.00 | 0.70 |

`bonds` 1939 = 0.00, exactly matching the task doc's own worked example. `head` varies
genuinely (0.25 → 0.75 → 0.75 → 1.00) — confirmed via `head.eyes`'s own real emergence
(VIXCLS starts 1990; in 1939/1972/1987 it's the pre-1990 clamp-backward state that
correctly reads `absent`-tier, not `sourced`). `chest` is flat at `1.00` across all four
diagnostic years — **verified this is a fact about chest's data, not a reused stale
constant**, by checking a year outside the diagnostic set: 1920, before any chest segment
has real data, correctly reads `0.00`, and 1928 (partial data start) correctly reads
`0.80`. Chest has no per-segment staggered emergence the way head does (all 5 chest series
were sourced together, starting 1928–29) — once chest data exists at all, it exists for
every segment simultaneously, and stays that way through 2024. `1.00` across
1939/1972/1987/2000 is therefore the honest answer for chest specifically, not the bug
this task set out to find; the mechanism itself is proven live by the pre-1928 numbers.

**A GH-canvas-visible consequence, flagged per this session's established pattern for
manual Rhino-side steps:** `body_renderer_gh.py`'s own output parameter is now named
`axial_fraction`, not `data_fraction`. Any existing GH wiring reading that specific output
(a Panel, a comparison node, etc.) needs relabelling on the canvas — this cannot be fixed
from the script side, the same way the earlier `aggregate`-input wiring gap could not be.

## Task I — small items

**I1. `tier` was already in the export.** `scripts/export_flags.py`'s per-segment lines
already emit `key · level · flag · tier` (confirmed: the fourth token on every line is a
real tier — `sourced`/`fresh`/`estimated`/`reconstructed`/`absent`), from the same earlier
turn of this session that fixed the `data_frac` computation (Task H). The task file's own
complaint ("the export emits flags and r0/r1 radii but no tier") describes a *different*
artifact — `render/body_renderer_gh.py`'s own live `info` text output (which does print
`r0`/`r1` per segment, for Rhino-side debugging) — not `scripts/export_flags.py`, which was
purpose-built against `EXPORT_FLAGS.md`'s exact spec and never had radii in the first
place. No code change needed; noted here so the two artifacts aren't conflated going
forward.

**I2. `abs.auto_card`/`abs.clo`/`private_label_mbs` "sharing" a slot: confirmed
inheritance, not collision — README updated.** Each of these three keys' own
`taxonomy_bonds.csv` `slot` cell is genuinely blank (verified directly, not inferred);
the *effective* (walked-up) slot value they resolve to at render time is what the task
file's diagnostic render was reading. This is I18's dash/branch distinction working as
designed: a slot marks a **branch point** (one axis off the trunk), not a segment: every
dash-subdivided segment along one already-positioned branch shares that branch's one slot
by construction, because they are drawn sequentially inline on the same axis, never
competing for a second ring position. The real invariant — no two *branch* nodes
(`agency_mbs`, `abs`, `corporate.high_yield`) share a slot — holds. Added a new section to
`parts/bonds/TAXONOMY_README.md`, "Dash-children share their branch's slot by design
(this is not a collision)", stating this rule explicitly next to `SLOT_COUNT`, since the
task file's own confusion shows the existing Task 1a note didn't generalise clearly enough
to the newer `abs.clo`/`private_label_mbs` cases added after it was written.

**I3. Two landmines behind the aggregate suppression — confirmed present, not fixed
(domains frozen, I12).** Verified directly, numbers below (task doc's own figures are
one-year-shifted per the labelling note above, but the qualitative finding is identical):
- **No domains.** `shared/domains.csv` has no `bonds.treasuries` or `bonds.corporate` row
  at all — confirmed by direct grep. Both aggregates fall back to `DEFAULT_DOMAIN` and
  saturate at `width: 1.0` in every year checked (1972, 1987, 2000).
- **Wild sigma.** `bonds.abs`'s `sigma` swings from `0.0` (pre-birth) to `22.9993` (1988)
  to `3.0464` (2001) — a newborn-segment z-score against a near-zero historical sigma
  table entry. Under Amendment 02's remap-not-truncate rule, this would produce an extreme
  taper if `abs` were ever rendered.
Both are invisible today only because aggregates never render (Task 1c). Recorded here as
explicit prerequisites for whenever the deferred §1c decision (render an aggregate when
its children are all absent) is made — not touched in this pass.

**I4. `MARKET_BODY.md` §2.6 vs. I20 — draft supersession note (not applied; spec files
untouched this session, hash-sentinel-verified).**

> §2.6's original "one hue family per part" rule (coral arms, cool-green legs, red-family
> head) is **superseded by I20** (`AMENDMENT_06_PALETTE_CONFIDENCE.md`): seven functional
> roles spanning multiple hue families (heat red/pink, leverage purple, claims blue,
> policy yellow, …), with a no-adjacent-repeat rule replacing the single-hue-per-part
> constraint. The render follows I20 and is correct — a polychrome bond limb is the
> no-adjacent-repeat rule working as designed, not a `segment_roles.csv` defect. §2.6
> should be marked superseded (or removed) so it stops reading as normative to the next
> person who opens this file without also knowing I20 postdates it.

---

## Everything raised, not fixed, this session

- **`agency_debt`'s data-derived `branch` vs. `PART_BONDS.md` §2's diagram (no `○`
  marker, implying subdivision)** — new tension this session found, not resolved either
  direction. Needs Dominik's read on whether the diagram or the data-derived test is
  right for this specific segment.
- **`bonds.treasuries`'s asserted birth (1945) vs. its own computed materiality year
  (1970)** — now visible via `birth_basis=asserted` on the aggregate, not silently
  presented as `observed`. Not changed (out of this pass's named scope).
- **Zero of the three named §4 test cases (TIPS, `agency_mbs`, `high_yield`) currently
  prove their predicted mechanism**, on any basis tried across both sessions. Worth
  a session of its own before treating the branching mechanism as validated.
- **Task E — clamp-before-first-observation — deliberately not started**, per both
  documents' explicit instruction. Recorded in `TASKS_BONDS_B3b_REVIEW.md` §E and
  `TASKS_BONDS_B3b.md` §E; not repeated here.
- All 7 numbered out-of-scope items and the head clamp-backward finding from the
  original `HANDOFF.md` remain open and are not repeated here — see that file.
- **`relation` is decorative** (Task G) — established this session, deliberately not
  wired to geometry per the task file's own instruction. A real fix needs its own pass
  and will change what several check-year images look like, so it should not be
  interleaved with unrelated render verification, same reasoning as Task E.
- **The §4 hollow-circle `ambiguous` marker has no implementation anywhere** (Task G,
  finding 2) — currently 4 of the limb's segments are `ambiguous` and none of them reads
  differently from a resolved `branch` in the actual render.
- **Two landmines behind the aggregate-suppression decision** (Task I3) — no
  `domains.csv` entries for `treasuries`/`corporate` (saturate at width 1.0), and wild
  `sigma` on `abs` (up to ~23) — both invisible only because aggregates never render
  (Task 1c). Explicit prerequisites for whenever that deferred decision is made.
- **`MARKET_BODY.md` §2.6 reads as normative but is superseded by I20`** (Task I4) —
  draft supersession note above, not applied to the spec file this session.
- **Zero of the three named §4 test cases (TIPS, `agency_mbs`, `high_yield`) currently
  prove their predicted mechanism**, on any basis tried across both sessions. Worth
  a session of its own before treating the branching mechanism as validated.

## Deliverables in this session

**Tasks A–D:**
- `parts/bonds/taxonomy_bonds.csv` — `agency_debt` reverted then re-derived to `branch`
  (data-confirmed, both bases); `birth_basis` + `relation_year` columns added
- `scripts/derive_relations.py` — nominal-basis test (`shared/denominator.csv`
  round-trip), `relation_year`-based testing, dual-basis logging, corrected failure-
  reason text generation (a real bug in the B3a version's notes, fixed here — see the
  script's own inline comment)
- `parts/bonds/relation_derivation_log.csv` — regenerated, both bases, both test years
- `scripts/validate.py` — new `b3b_review()` covering acceptance checks 1–8; three
  pre-existing checks corrected (documented above) plus the TIPS one; the superseded
  B3a `agency_mbs` gap text removed in favour of the more complete B3b version

**Tasks F–I:**
- `scripts/check_parent_child.py` (new) — Task F1's pre-fix breach report
- `parts/bonds/parent_child_log.csv` (new) — 240 rows, 1945–2024 × 3 aggregates
- `lib/bodylib.py` — new `derive_one_child()` (Task F2's engine-level accounting-identity
  primitive) and `REAL_FLAGS` constant
- `parts/bonds/part_bonds_gh.py` — new `PARENT_CHILD_GROUPS` config and
  `_parent_child_overrides()`, wired into `resolve_part()`'s main loop; `'derived'` flag
  documented in the module docstring
- `shared/confidence_tiers.csv` — `derived → estimated` tier row added
- `lib/render3d.py` — `data_fraction` renamed `axial_fraction` at its source (Task H)
- `render/body_renderer_gh.py` — updated to match (**GH-canvas-visible: the component's
  own output parameter name changed**, see Task H above)
- `scripts/validate.py` — two Amendment 02 checks renamed to match; the Task-3 "eleven
  check years, no unexpected change" sentinel given a documented, explained exception
  for `treasuries.nominal` at 2000 (a real F2/Task-3 interaction, not a regression); new
  `b3b_task_f_and_h()` covering acceptance checks 1–3 and 10–11
- `parts/bonds/TAXONOMY_README.md` — new section confirming and documenting the
  dash-children slot-inheritance rule (Task I2)
- This file, extended with Tasks F–I
