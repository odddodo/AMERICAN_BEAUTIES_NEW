# PART: BONDS — specification

Read `MARKET_BODY.md` (invariants) and `AMENDMENT_04_BRANCHING.md` (topology, renderer) first.
This file covers only what is bond-specific.

**Why this limb first.** It is the cleanest volume data in the project — Fed Financial Accounts
from 1945, unambiguous outstanding amounts — and it is the only limb that contains a clean
subdivision, a clean branch, *and* an ambiguous case in the same structure. It proves the whole
branching mechanism before any harder limb depends on it.

---

## 1. What the limb is

Volume = **debt securities outstanding ÷ nominal GDP × 100**. Unlike the chest and head, this
limb has a meaningful `part_total` and meaningful `seg_*_share`, and the segments **must
reconcile** to the total. That reconciliation is not just a data check here — it is what
derives the dash/circle notation (§4).

Attachment: right leg. Legs are the grounded, income-bearing limbs; bonds is the load-bearing
one.

**I7 boundary — do not double-count.** Only **publicly-held** Treasuries belong here. Gross
federal debt (which includes intragovernmental holdings such as the Social Security trust fund)
is a *chest* vital sign, `chest.hips`, and is a different quantity. A frequent and silent error;
assert the difference in the build.

---

## 2. Segment tree

Ordered proximal → distal by establishment. `○` marks a branch (new axis, sphere joint);
everything else is a subdivision on its parent's axis (dash spacer).

```
bonds                                        root chain
├─ treasuries                    always
│   ├─ nominal                   always      dash
│   └─ tips                      1997        dash        ← clean subdivision test
├─ agency_debt                   ~1930s
├─ municipals                    always
├─ corporate                     always
│   ├─ investment_grade          always      dash
│   └─ high_yield                ~1983       dash → ?    ← the ambiguous case (§4)
├─ ○ agency_mbs                  1970        BRANCH      ← clean branch test
│   └─ ○ private_label_mbs       ~1985       branch
└─ ○ abs                         1985        BRANCH
    ├─ auto_card                 1985        dash
    └─ clo                       ~1995       dash
```

Birth years are **first material year** (§5 threshold), not first issuance. Verify each against
the sources before freezing; several are approximate as written.

---

## 3. Sources and data walls

| Series | Source | Starts | Notes |
|---|---|---|---|
| All segments, modern | SIFMA US fixed income outstanding | ~1980 | the detailed breakdown; best segment granularity |
| Limb total + coarse segments | Fed Financial Accounts (Z.1), L.208 onward | 1945 | quarterly; the backbone |
| Treasuries held by public | Treasury / FRED `FYGFDPUN` | 1939 | **public-held only** (§1) |
| Pre-1945 | Goldsmith national balance sheets | ~1900 | decadal, coarse, `M`/`L` confidence — limb total only, no segments |
| Denominator | `shared/denominator.csv` | — | never re-source GDP |

**Tiers.** Full segment tree ~1980 →. Coarse segments (treasuries / corporate / municipal /
agency) 1945–1980. Limb total only, annual and low confidence, 1900–1945. Before 1945 the limb
renders as a single unsegmented chain — which is honest, and is itself a reading: the
market had not yet differentiated.

---

## 4. Deriving dash vs circle from the data

**Do not assign the notation by judgement.** For each segment's birth year, test:

```
subdivision  if  Σ(children after) ≈ parent(before)        and  part_total unchanged
branch       if  part_total steps up by ≈ the new segment  and  no parent shrinks
```
Tolerance: the reconciliation residual already tracked for this limb. Log the test result per
birth year and store `relation` in `taxonomy_bonds.csv`. If a birth passes neither test cleanly,
flag it `ambiguous` and render it as a branch with a hollow circle rather than forcing a call.

> **[RESTRUCTURE reconciliation note]** Two refinements postdate this section; see `CONTRACT.md`
> §4 rather than restating the reasoning here. First, **the test runs on nominal levels,
> pre-denominator** — on ÷GDP ratios a growing denominator can masquerade as every segment
> shrinking at once. Second, **the test runs at `relation_year` (first appearance), not `birth`
> (materiality)** — those are now two separate columns (§5 below); running the test at a
> materiality birth years after first issuance makes it vacuous, since both children already
> exist on either side of the boundary by then.

**The three test cases, and what each proves:**

**TIPS (1997) — expect subdivision.** Treasuries existed; TIPS is a new *type* of Treasury.
Issuance shifts within the Treasury total rather than adding to it. If the test returns
"branch", the reconciliation or the public-held filter is wrong.

**Agency MBS (1970) — expect branch.** Mortgages existed before, but as loans on bank balance
sheets, not as tradeable securities. Securitisation added volume to the bond limb without
subtracting from any bond segment. The interesting part is that this volume arrives from
*outside* the limb entirely — a graft from real estate. Record the link; that connective tissue
is exactly what tore in 2008, and a future reader should be able to find it.

**High yield (~1983) — expect ambiguity, and that is the point.** Fallen angels always existed:
bonds downgraded below investment grade, unambiguously a subdivision. Milken's innovation was
*original-issue* high yield — speculative-grade from birth — which let issuers who previously
had no bond-market access create genuinely new supply. So this segment begins as a dash and
becomes a circle, and the transition is visible in the data as the year original issuance
overtakes fallen angels. **If the pipeline can render that transition, the notation is doing
real work rather than labelling.** If the data cannot separate original issue from fallen
angels, say so and hold it as a dash with a note — do not fake the distinction.

**Honesty caveat to record in the workbook README.** Securitisation *moves* assets into
tradeable form rather than creating economic novelty — those mortgages already existed. A circle
means "new to this limb's market structure," not "new to the economy." Crypto will be new in
both senses; MBS only the first.

---

## 5. Materiality threshold

A segment earns its own division only above **2 % of the limb total, sustained 3 years**. Below
that it aggregates into its parent. Without this the modern bond limb becomes a comb of
hairlines — the real market has dozens of sub-categories and rendering all of them would defeat
the purpose.

Consequence: `birth` means *became material*, which is the more honest date. It requires the
third flag state from Amendment 04 — `immaterial` (existed, below threshold) renders identically
to `absent` but means something different, and the storytelling protocol must not report an
immaterial segment as nonexistent.

> **[RESTRUCTURE reconciliation note]** This section still implies a single `birth`. There are
> now three columns — `birth` (materiality), `relation_year` (first appearance), and
> `birth_basis` (`observed`/`interpolated`/`asserted`/`no_data`) — see `CONTRACT.md` §3 rather
> than restating the schema here.

---

## 6. Domains (provisional — compute and freeze per I16)

Percentile cores with soft tails, computed on the finest available frequency:
```
bonds.total              lo  30    hi 250     # ÷GDP; ~35 in the 1970s to >230 recently
```

> UNRESOLVED: this figure conflicts with `part_bonds.csv`'s own `part_total` (61.07 in 1972).
> The domain bounds above were probably set from the same assumption. Resolve before
> recomputing domains.

```
bonds.treasuries         lo  10    hi 100
bonds.corporate          lo   5    hi  60
bonds.corporate.hy       lo   0    hi  12
bonds.agency_mbs         lo   0    hi  60
bonds.municipals         lo   2    hi  20
bonds.abs                lo   0    hi  15
```
Run the §I16 resolution test on every one — the IQR must occupy ≥ 0.30 of the normalised band.
The limb total's range is about 8×, so check whether it needs `space = log`; the sub-segments
probably do not.

---

## 7. Build tasks

**B1 — Pull volumes.** Fed Z.1 for the 1945+ backbone; SIFMA for the 1980+ segment breakdown.
Compute every series ÷ `denominator.csv` GDP. Keep **public-held** Treasuries only.

**B2 — Build `taxonomy_bonds.csv`** — `key, parent, relation, birth, slot, depth`. Assign slots
at birth per I18 and never reassign.

**B3 — Reconciliation and notation derivation.** Run §4 for every birth year; write `relation`
back into the taxonomy; log the residual per year. This step *is* the dash/circle decision.

**B4 — Build `part_bonds_dataset.xlsx`** and export `part_bonds.csv` + `part_bonds_monthly.csv`
on the §1.5 schema, with `part_total` populated (unlike chest and head).

**B5 — Domains.** Compute, run the resolution test, freeze.

**B6 — Limb generator** `parts/bonds/part_bonds_gh.py` — config block plus a `bodylib` call,
emitting the Amendment 04 §3 topology fields.

**B7 — Renderer** `render/body_renderer_gh.py` per Amendment 04 §5, verified first against the
existing chest (a degenerate tree must render unchanged).

---

## 8. Acceptance checks

1. **Reconciliation.** `Σ seg_* ≈ part_total` within tolerance for every year from 1980; log the
   residual and investigate anything over ~3 %.
2. **TIPS 1997.** Treasury total unchanged across the birth; nominal + TIPS ≈ prior Treasuries.
   Notation resolves to `subdivision`.
3. **MBS 1970.** `part_total` steps up; no existing segment shrinks. Notation resolves to
   `branch` [RESTRUCTURE note: as built, `agency_mbs` resolves `ambiguous` under the
   nominal-basis test, on both the ratio and nominal bases — see `parts/bonds/STATUS.md`. Check
   left as written]. A new axis appears in the render, and every pre-existing branch holds its slot
   (Amendment 04 check 1).
4. **2008 — the leg splits.** [RESTRUCTURE note, `TASKS_TO_SECOND_LEG.md` Task 4, run on real
   quarterly data: over 2007-Q4→2009-Q2, `treasuries` tapers hard positive (σ = +3.53) while
   `bonds.abs` tapers hard negative (σ = −4.99) — **not** `corporate.high_yield`, which cannot
   taper at all (σ = 0.0; five annual anchors, no quarterly split exists at any frequency, a
   property of the SIFMA data, not a gap in sourcing). `agency_mbs` — government-guaranteed —
   stays mildly positive (σ = +1.29), unlike the private-label ABS/MBS that actually collapsed.
   This is the deleveraging archetype and the single most important thing this limb has to
   show; it appears, on `bonds.abs`, not on the segment originally named here. See
   `spec/READING.md` §5.4 for the full finding.] Over a 2007-12 → 2009-06 window, the `high_yield`
   segment tapers hard negative while `treasuries` tapers positive. This is the deleveraging
   archetype and the single most important thing this limb has to show; if it does not appear,
   the limb is wrong.
5. **Pre-1945.** The limb renders as one unsegmented chain, flagged, with no fabricated
   segments.
6. **No double-count.** `bonds.treasuries` (public-held) is materially smaller than
   `chest.hips` × GDP (gross debt) in every year. If they match, the wrong Treasury series was
   pulled.
