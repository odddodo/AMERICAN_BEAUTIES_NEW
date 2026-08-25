# TASKS — engine fixes before the real-estate leg

Five code fixes plus the baseline freeze. All four are in `lib/bodylib.py` or its immediate
callers, and all four are bugs real estate will hit in its first week — it is the sparse,
short-history, event-heavy limb, so every one of these would surface there and be
misattributed to the new data.

`RECIPE.md` §0's two gates are already met: the 2008 leg-split check passed (with the
`bonds.abs` finding, not the predicted HY toe), and the engine gate asserts no part
reimplements engine-owned patterns. This is not about re-opening those. It is about the three
defects that survived them, all of which share one root: **a scoped event block is being
treated as if it were the series itself.**

**Discipline.** `python3 scripts/validate.py` after every fix; must stay at 0 FAIL. Current
state is 231 PASS / 0 FAIL / 9 GAP / 2 SKIP. A new GAP needs a written reason in the existing
style. Never force a result.

---

## Fix 1 — `fresh` must be a property of the record, not of the view

### The bug

`FRESH_WINDOW = 2.0` and `data_or_fresh(tt)` returns `fresh` when `tt >= ts[-1] - fresh_window`.
`ts` comes from whatever dict `resolve()` was handed — and `segment_series()` hands it a
**truncated block**:

```python
sub = dict((k, v) for k, v in mdata[key].items() if lo <= k <= hi)
return sub, True
```

`part_bonds_monthly.csv` runs 2007.0 → 2009.75, so inside that block every point from 2007.75
onward reads as "within two years of the latest observation" and flags `fresh` → tier `fresh`
→ 180,180,180 light grey.

Measured, with the quarterly file wired:

| window | segments flagged `fresh` |
|---|---|
| `[2007, 2008]` without monthly | 0 |
| `[2007, 2008]` with monthly | 7 |
| `[2008, 2009]` with monthly | 9 |
| events-window `[2007.92, 2009.5]` with monthly | 7 |

So the entire bond leg desaturates across the single most important year in the limb, and the
only way to get colour back is to stop passing `csv_monthly` — i.e. to throw away the quarterly
data Task 2 sourced. **Shifting the render window does not fix this**; it moves 9 → 7.

The rule itself is correct where it was written: `FRESH_WINDOW`'s own comment says *"many macro
series revise their latest 1-2 vintages."* That is a statement about the **end of the record**.
A monthly block is a higher-resolution view of the *interior* of the record; its last row is a
boundary someone chose, not an unsettled vintage.

### The fix

Freshness must be evaluated against the underlying annual series' terminus, never the block's.

Change `segment_series()` to return the record terminus alongside the series:

```python
def segment_series(key, start, end, data, mdata):
    """-> (series, is_monthly, terminus). `terminus` is ALWAYS the annual record's last
    observation, even when a monthly block is returned: freshness is a property of the
    record (has this vintage settled?), not of the view (which slice am I looking at?).
    Handing a truncated block's own max to data_or_fresh mislabels an interior
    high-resolution window as an unsettled edge -- see CANON Sec 4.2's sibling defect,
    where a view-local fact was mistaken for a record-level one."""
```

`terminus = max(data[key].keys()) if data.get(key) else None`, returned in both branches.

Then thread it through: `resolve(series, t, fresh_window=FRESH_WINDOW, terminus=None)` where
`data_or_fresh` tests against `terminus if terminus is not None else ts[-1]`. Same optional
parameter on `resolve_gated`, passed straight through. Default `None` preserves today's
behaviour exactly for every caller that doesn't opt in — so this cannot regress the annual path.

Update the three parts to pass it. They already unpack `segment_series`; they now unpack three
values.

### This also changes the chest, which is frozen — intended, but decide it deliberately

`part_chest_monthly.csv` runs 2008.0 → 2020.9167 and hits the identical bug. Measured today:

```
window[2008.0, 2009.0]   fresh: labor, shoulders, heart, waist, hips
window[2008.5, 2009.0]   fresh: labor, shoulders, heart, waist, hips
```

None of the eleven check years resolve inside a chest monthly block, so `checks/baseline/` does
not move and the acceptance criteria below still hold. But every **event-window** chest render
across 2008 is currently light grey for exactly the reason the bond leg was, and Fix 1 corrects
it. That is the right outcome — a frozen part rendering "provisional" over the best-documented
stretch of its own record is wrong in the same way bonds was — but it does unfreeze chest
behaviour outside the check years. Note it in the commit message rather than letting a later
render surprise someone.

### Acceptance

1. `[2007, 2008]` and `[2008, 2009]` **with** `csv_monthly` produce **zero** `fresh` flags for
   bonds. Every segment with real quarterly data flags `data`.
2. Genuinely fresh points still flag `fresh`: resolving the annual series at 2024 (or whatever
   `max(period)` is) still returns `fresh`. The rule is being relocated, not deleted.
3. **Chest**: `[2008, 2009]` with `csv_monthly` yields zero `fresh` flags. Without this the fix
   gets verified on bonds only and the chest's monthly path stays untested.
4. All eleven check years byte-identical to `checks/baseline/` when `csv_monthly` is **not**
   passed — for all three parts.
5. A regression check asserting (1), (2) and (3) together, so the next monthly block can't
   reintroduce it.

---

## Fix 2 — one frequency per parent-child group

### The bug

At `[2008, 2009]`: `treasuries` (aggregate) = 47.373, while `treasuries.nominal` 50.655 +
`tips` 3.427 = 54.08. **Parent smaller than its children** — the B3a invariant, violated. Same
shape at `[2007, 2008]`: 36.27 against 40.225.

Cause: `part_bonds_monthly.csv` carries `seg_treasuries_total` but leaves
`seg_treasuries_nominal`, `seg_corporate_ig` and `seg_corporate_hy` blank. So
`segment_series()` hands the parent a quarterly block and the child the annual series, and the
group is reconciled across two frequencies that disagree on where 2009 sits.

This is the same root as Fix 1 — per-segment view selection, with no notion that a
parent-child group has to be looked at from one place.

### The fix

Frequency is a property of a **group**, not a segment. Decide once per group, then apply:

- If every member of the group has a monthly block covering `[start, end]` → all use monthly.
- If any member does not → **all** fall back to annual.

No mixing. A partial monthly block is worse than none, because it silently produces an
arithmetic contradiction rather than a visible gap.

Implement as a helper in `bodylib` (`group_series(keys, start, end, data, mdata)` returning one
`(is_monthly, terminus)` decision plus the per-key series), used by
`_parent_child_overrides` and by the reconciliation-set resolution. Do not solve this by
filling blanks in the quarterly CSV — real estate will hit the identical situation with partial
REIT coverage, and the engine has to handle it.

### Acceptance

1. `treasuries >= treasuries.nominal + tips` at every check year and across the whole 2007–2009
   window, at any frequency.
2. A check asserting parent ≥ Σchildren for **every** group in `PARENT_CHILD_GROUPS` across
   1945–2024 — this invariant currently has no standing assertion, which is why it slipped.
3. With the current partial `part_bonds_monthly.csv`, the treasuries group falls back to annual
   and says so in a flag or log line — the fallback must be visible, not silent.

---

## Fix 3 — close the resolver escape hatch

### The bug

`resolve()` still contains the original defect verbatim:

```python
if t <= ts[0]:
    return series[ts[0]], (data_or_fresh(ts[0]) if t == ts[0] else "clamp")
```

The step-2 guard lives in `resolve_gated()`, which is fine as architecture — except that two
callers never got moved: `part_bonds_gh.py` lines **304** and **309**, inside
`_parent_child_overrides`. At 1947 line 304 returns `(27.14, "clamp")` for treasuries: the 1970
value held backward 23 years, exactly the fabrication step 2 removed.

It does not corrupt current output, because `clamp` fails the real-flag test downstream and the
derivation declines. But the defective path is live and reachable, and the engine gate does not
catch it — `ENGINE_OWNED_PATTERNS` covers `valid_vols`, `def allocate`, `def segment_series`,
not bare `resolve`.

Real estate is precisely where this bites: REIT proxy before 1960 is backward-clamp territory
by construction, and a new part's author calling `bl.resolve` instead of `bl.resolve_gated`
gets a silently fabricated deep history that looks plausible.

### The fix

**Recommended: make `resolve()` itself refuse backward**, returning `(None, "absent")`, and keep
`resolve_gated()` as the reconstruction-aware wrapper. Then no defective path exists to
forget about. This is safe — `resolve_gated` already tests `t >= min(reconstruct.keys())`
before delegating, so nothing anywhere wants a backward clamp.

**Alternative, if that destabilises:** leave `resolve()` alone and make the gate enforce the
discipline. Either way:

- Fix lines 304 and 309 to `bl.resolve_gated(...)`.
- Add `bl.resolve(` to `ENGINE_OWNED_PATTERNS`, **stripping comment lines before scanning** —
  `part_bonds_gh.py` line 166 mentions `bl.resolve()` in prose and would false-positive.
- State in the docstring which function is the part-facing API. Right now that is only
  discoverable by reading both.

### Acceptance

1. No part file calls bare `bl.resolve(` in executable code; the gate check enforces it and
   does not trip on comments.
2. `bl.resolve(series, t)` for `t` before `min(series)` returns `(None, "absent")` — or, under
   the alternative, is unreachable from any part.
3. Full sweep 1920–2024, all parts: no exception, thickness sums exact.
4. Eleven check years unchanged against `checks/baseline/`.

---

## Fix 4 — settle the window convention in the Grasshopper components

The canonical window for check year *Y* is **`start = Y − 1.0, end = Y`**. Confirmed three
ways: `export_flags.py` line 86 (`start, end = float(year) - 1.0, float(year)`, labelling each
block `window[start,end]`), `validate.py` at all three call sites, and **I13** (`width` = level
at `end`; `taper` = change `start`→`end`). A check year names the year the window *ends* on.

The GH components were being driven at `start = Y, end = Y + 1`, so every render resolved a
year late and the filenames disagreed with `checks/baseline/` by one.

Make the components take a single `year` input and derive `start = year - 1.0, end = year`
internally, so the convention cannot drift again. If a free-form window is still wanted for
event work, keep it as a separate explicit `start`/`end` pair — but the check-year path should
not require anyone to remember the offset.

**Note for the 2008 work specifically:** the check-year window `[2007, 2008]` captures the
*onset* (`abs.auto_card` sigma −1.63, `treasuries.nominal` +3.59). The collapse is in
`[2008, 2009]` (−2.51, +4.16). `events.csv` gives the Great Recession as 2007-12 → 2009-06,
which is neither. These are two different jobs: the baseline freeze uses `[Y−1, Y]`, the
leg-split gate uses the events window. Do not collapse them into one.

### Acceptance

1. A component driven with `year = 2008` resolves `[2007.0, 2008.0]`.
2. Its flags match the `=== 2008 ===` block of `checks/baseline/export_flags_check_years.txt`
   exactly.

---

## Fix 5 — one path per generated CSV, one writer per path

### The bug

Four bonds logs exist at **two paths each**, currently byte-identical:

```
parts/bonds/reconciliation_log.csv        parts/bonds/logs/reconciliation_log.csv
parts/bonds/births_computed.csv           parts/bonds/logs/births_computed.csv
parts/bonds/parent_child_log.csv          parts/bonds/logs/parent_child_log.csv
parts/bonds/relation_derivation_log.csv   parts/bonds/logs/relation_derivation_log.csv
```

Identical means nothing is stale *right now*. It does not mean this is safe.
`check_parent_child.py` writes to `logs/`, something else writes to the parent directory, and
the moment one writer runs without the other they diverge silently — with no marker saying
which is authoritative. A future reader (or a future session) opens whichever one it finds
first.

This is not hypothetical for this project: the restructure moved these files into `logs/` and
left four scripts pointing at the old location, which is why `validate.py` crashed on
`births_computed.csv` before step 2. The duplicate is that same drift growing back.

It also matters for a live open question. The pre-1970 reconciliation disagreement — the log
saying 1947 residual −79.26% while the renderer says +22.29% for the same window — is exactly
the class of bug that becomes unresolvable once two copies of the log exist and nobody knows
which one the number came from.

### The fix

`parts/bonds/logs/` is the canonical location — it is where the restructure put them and where
`check_parent_child.py` already writes.

1. Delete the four copies at `parts/bonds/*.csv`.
2. Grep every script for writes to a generated CSV and confirm each resolves under `logs/`.
   Check reads too: a script reading the old path will silently get nothing after the delete.
3. Define the path **once**, in one place, and have every writer and reader import it — not
   four `os.path.join(ROOT, "parts", "bonds", "logs", ...)` calls that can drift
   independently. A `LOGS_DIR` constant in `bodylib` or a small shared module.
4. Same rule for `parts/bonds/part_bonds_reconstructed.csv` and `part_bonds_monthly.csv`: one
   writer, one path, named in one place. These are new and it is cheap to get right now.

### The general rule, worth stating in the spec

**A generated file has exactly one canonical path and exactly one writer.** Anything else means
two answers to the same question with no way to tell which is current. Add it to `RECIPE.md`
§7 (Generator, renderer, validation) so real estate inherits it rather than rediscovering it —
that limb will generate its own logs on day one, and it is far cheaper to establish the
convention before there are two limbs' worth of them.

### Acceptance

1. No generated CSV exists at two paths anywhere in the tree.
2. Every generated path is defined once and imported, not re-joined per call site.
3. `python3 scripts/validate.py` and every `scripts/build_*.py` / `check_*.py` run clean from a
   fresh clone after the deletes — proving nothing was reading the old location.
4. `RECIPE.md` §7 states the rule.


---

## Then — freeze the baseline (`CANON.md` Part 8 step 5)

Claude Code cannot finish this: `render/body_renderer_gh.py` imports `Rhino.Geometry`, so the
renders happen in Rhino. What Claude Code **can** do first, and should:

- Re-run `scripts/export_flags.py` and commit the regenerated
  `checks/baseline/export_flags_check_years.txt` **as its own commit**, before Fixes 1–4, so
  their effect is separable from the current state.
- Confirm `data_frac` is still the documented substitute (unweighted share of non-absent
  segments) and say so at the freeze point, since Part 8 asks for a real geometry-derived one
  and only the renderer can produce it.

Why this matters and is not tidiness: real estate will change shared code — every limb so far
has — and without eleven reference renders there is no way to prove the chest, head and bonds
didn't move while it did. That is exactly the position that made step 2 hard to start.

---

## Deferred — bonds-local, not blocking

Do **not** do these before real estate. They touch no shared code and real estate never reads
them.

- **The reconciliation log and the renderer disagree pre-1970.** The log reports 1947 residual
  −79.26% with `seg_sum = 18.3556` (treasuries excluded); the renderer reports the same window
  at `seg_sum = 108.2136`, residual +22.29% (treasuries at 89.858, sourced from
  `FYPUGDA188S`). Two answers for one year.
- **`ASTDSL` appears to under-count Treasuries pre-1970.** The +22.29% is the real signal:
  FRED's public-held-debt ratio plus the real siblings exceeds `part_total` by a fifth. This is
  probably the true origin of the original −59% residual, and it deserves a `known_gap` and a
  tolerance decision for 1945–69 rather than silence.
- `MIN_OBS = 24` / thickness dead outside the head (§2.6).
- `relation` decorative, not wired to topology (§6.1).
- `abs.clo` and `agency_mbs.private_label_mbs` sourcing — `RECIPE.md` §8 places data
  enhancement after **both** legs exist.

---

## Order

1. Regenerate and commit the baseline (separate commit, before any code change).
2. Fix 5 — one path per generated CSV. Do this **first** among the code changes: Fixes 1–3
   change what gets written into those logs, and you want a single unambiguous destination
   before that happens, not after.
3. Fix 1 — `fresh` vs the record terminus.
4. Fix 2 — frequency coherence per group. Depends on Fix 1's `terminus` plumbing.
5. Fix 3 — close the escape hatch.
6. Fix 4 — window convention in the components.
7. Hand to Dominik for the Rhino freeze.

Fixes 1 and 2 share the same root and are cleanest done together. Fix 3 is independent and can
go anywhere after Fix 5.
