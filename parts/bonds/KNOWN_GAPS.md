# Known gaps — bonds, as of `TASK_BONDS_MONTHLY_GATE.md`

`scripts/validate.py` reports 9 known gaps, none new this session. One line each, per
`TASK_BONDS_MONTHLY_GATE.md` §5: which are engine-level (real estate inherits them as-is)
and which are specific to this limb's data (real estate starts clean on these).

1. **TIPS derives `ambiguous` at its correct relation_year (1997), not `PART_BONDS.md`
   §4's predicted `subdivision`.** *Bonds-specific* — a real disagreement between the
   ratio- and nominal-basis derivation tests in this one segment's actual 1996→1997
   numbers, not a mechanism defect.
2. **2008 leg split: `corporate.high_yield` does not taper negative.** *Bonds-specific* —
   the data gap this session's task targeted; see `GATE_2008_STATUS.md`.
3. **Pre-1945 rendering is a single unsegmented chain (no real data further back).**
   *Split.* The rendering behavior (an honest black scaffold stub rather than the limb
   disappearing) is the engine-level `resolve_gated`/fallback mechanism and *is*
   inherited — any future limb with a pre-source-start gap gets the same honest stub for
   free. The absence of real pre-1945 volumes is bonds-specific (no Z.1 vintage goes back
   that far for this limb).
4. **Reconciliation drifts beyond ~4% across parts of 1970–2024 (worst 2007, ~10.2%).**
   *Bonds-specific* — traced to this limb's own segment categorization (see #7, #9), not
   a generic reconciliation-test defect.
5. **No real bonds year renders a grey junction.** *Split.* The junction mechanism itself
   (material/contest test, thickness, offset direction) is verified correct against
   synthetic data — that part is engine-level and inherited. That it never fires for real
   bonds data is bonds-specific topology: `treasuries.tips` never reaches
   `material_min` with real data, and `corporate.high_yield` is modeled as a branch (new
   axis), not a same-chain dash sibling — neither is a junction candidate under this
   limb's own topology.
6. **Task 4 Layer B: `corporate.high_yield` has no real 2008-window signal at any
   frequency.** *Bonds-specific* — same root data gap as #2, confirmed unchanged by the
   quarterly pull (`GATE_2008_STATUS.md`).
7. **Reconciliation fails the 3% tolerance in two eras: 1979–1990 (worst 1984, −8.61%)
   and 2001–2010 (worst 2007, +10.17%).** *Bonds-specific* — most likely
   `agency_mbs.private_label_mbs` never being populated (under-sum, matching its ~1985
   birth) and private-label volume being double-counted inside `seg_abs_auto_card`
   (over-sum) — both named findings about this limb's own segment definitions, not the
   reconciliation-check mechanism.
8. **`treasuries.tips` sigma stays 0.0 / top==bottom at 2000, 2015, 2021 even with
   sigma-tables rebuilt.** *Engine-level — will recur on any future limb with the same
   data shape.* `seg_treasuries_tips` has exactly 3 real observations, each pair more
   than 2 years apart, so `bl.blocks()`'s own blocking logic (`rolling_changes_blockwise`)
   places every point in its own 1-observation block and no window length ever finds 2
   real points inside one block to difference. Real estate inherits this exact failure
   mode wherever a segment has real-but-sparse (>2yr gaps) observations — worth knowing
   before a REIT-adjacent segment hits the same shape, not after.
9. **`agency_mbs` still derives `ambiguous` on nominal levels, not the reviewed-and-
   predicted `branch`.** *Bonds-specific* — a real, large, unexplained nominal swing in
   `part_total` at 1972→1973 unrelated to `agency_mbs` itself (some other reconciliation-
   set category grew substantially that year in nominal terms); reported as the review's
   own anticipated possible outcome, not forced to match the prediction.

## Summary for real estate

Two gaps are engine-level and will reappear unless addressed before or during that limb:
**#3**'s rendering half (already a feature, not a gap, in practice) and **#8** (sparse,
widely-spaced real observations defeat `bl.blocks()`'s windowing — check any real-estate
segment's observation spacing against this before assuming sigma will resolve). The
remaining seven are bonds' own data-sourcing and categorization facts and do not carry
over.
