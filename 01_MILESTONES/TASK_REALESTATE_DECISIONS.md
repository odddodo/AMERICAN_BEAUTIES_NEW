# TASK — apply the real-estate design decisions, then hand off

The pre-data pass raised five findings. Four are accepted as reported. Three design questions
were escalated and are now decided. This task records the decisions in the right files so the
next session starts with them settled.

**No data work. No spec written for the limb itself** — that is `RECIPE.md` §1, and it belongs to
the limb session, not this one. This task only makes the ground correct.

---

## The three decisions

### D1 — REITs branch, render on their own scale, and are NOT summed into the limb total

REITs are a new instrument arriving at a datable moment with volume that did not previously exist
in the limb. That is a branch, not a subdivision, and the branch mechanism handles it.

But REIT market capitalisation is a **market price of equity claims**, while every other segment
here is **appraised property value**. Those differ by leverage and by premium or discount to net
asset value. They are not the same quantity and must not be added together.

The project already has this pattern: the credit spread sits in the head and mirrors the bond
limb — it renders, it tapers, it is never added to a total. REITs take the same treatment.

Consequences:
- `reits` renders and tapers normally, against its own frozen domain.
- `reits` is **excluded** from the limb total and from any parent-child check.
- The overlap with `commercial` is therefore structural and harmless — it is never summed, so it
  cannot double-count.
- The decisive 2008 check is **strengthened**, not weakened: a fast-moving market price against a
  slow appraised stock is exactly the divergence, and the two segments are now visibly measuring
  different things rather than pretending to be commensurable.

### D2 — The limb total is the sum of the property parts, and is called a sum

Not sourced independently. The reasoning, recorded because a later session will otherwise
re-litigate it:

A century of property data is stitched from sources that change definition, coverage and
methodology repeatedly. An independent total would not be a clean arbiter — it would be a second
inconsistent series generating residuals that cannot be resolved, only chased. Bonds could support
an independent total because the postwar financial accounts are one consistent framework;
property over 1900–present is not.

**Write it as a sum. Describe it as a sum. Never describe it as a reconciliation check.** A total
computed from the parts and then compared to the parts is a tautology — always true, tells you
nothing. The middle state, where a sum is documented as a check, is the only genuinely bad
outcome: it gives false confidence.

Consequences:
- The limb-level reconciliation check **does not apply** to this limb. Do not write it, do not
  assert it, do not report a residual.
- The parent-child check **still applies** where a real aggregate has real children
  (`commercial` over `corporate`/`noncorporate`).
- The cross-part boundary check **still applies** — mortgage debt belongs to bonds, property
  value belongs here, and that separation must be asserted numerically.

### D3 — The decisive check is now load-bearing, and must be marked as such

With the limb-level sum no longer functioning as a check, this limb's error detection rests
almost entirely on **the 2007–2009 divergence between REIT value and the appraised property
stock**.

In bonds, the equivalent check was one of six. Here it is close to the only one. It was nearly
substituted away in bonds when its data proved unavailable — a different segment pair was reported
in its place. That must not be possible here.

Record in the limb spec, when written, that this check is load-bearing and may not be substituted,
weakened, or reported against a different segment pair. If it cannot run, it is marked **blocked**
and the limb is not signed off.

---

## What to change

### 1. Fix the source note — it has been wrong since the original spec

Wherever the per-limb source notes now live (they came from the old canon's body-map section),
real estate is described as *"household + commercial real-estate value ÷ GDP; Fed Financial
Accounts B.101, from 1945."*

**B.101 is households and nonprofits only** — owner-occupied housing, farm houses, mobile homes,
unrented second homes, vacant land. It contains no commercial real estate. The limb as described
needs the corporate and noncorporate business tables as well.

Correct the note to name all three sources. Add a line that the household table alone does not
cover the limb as defined.

This was wrong in the original master spec before the restructure, so it has been wrong the whole
time. Correct it at the source — otherwise equities and commodities inherit a source note that has
already misled one limb.

### 2. Record the three decisions in `parts/realestate/INIT.md`

Add a section, before the segment tree, titled "Decisions already taken." State D1, D2 and D3 with
their reasoning, at roughly the length given above. The next session must not have to re-derive
them or re-open them.

Update the provisional tree in that file to:

```
realestate                              root chain
├─ owner_occupied_residential   always      household table
├─ commercial                   always      AGGREGATE — corporate + noncorporate
│   ├─ corporate                always      dash
│   └─ noncorporate             always      dash
└─ ○ reits                      1972        BRANCH, MIRROR — not summed
```

Note `relation_year` for `reits` is **1972**, the first Nareit observation, not 1960. The twelve
years between the REIT Act and the first observation have no source. `shared/anchors.csv` carries
a 1960 absence row that will disagree with the derived value; **record the disagreement, do not
edit the anchor.**

`insufficient_data` is an acceptable outcome for the REIT relation test and is not a failure.

### 3. Replace the materiality guidance with a measurement instruction

`INIT.md` and the recipe currently inherit bonds' 2% threshold. The pre-data pass estimated REIT
market cap at 2–3% of GDP and proposed lowering the threshold to 0.5%. My own rough figures put it
near 6% of GDP and around 2.3% of a 280% limb total — right at the threshold rather than well
below it.

**Neither figure is measured. That is the problem.** The only stated justification for changing a
threshold is currently an estimate, and the direction of the change happens to be the one that
keeps the segment visible.

Replace with:

> Compute the actual per-year `reits ÷ limb_total` series during the column inventory, before the
> threshold is chosen. Set the threshold on what makes a segment structurally meaningful in this
> limb — not on what keeps `reits` renderable. Record the arithmetic.
>
> Materiality is per-limb by design (bonds' 2% lives in its own limb spec, not in the shared
> files), so a different value here is not a violation. It must simply be justified on measured
> numbers.
>
> Because `reits` is a mirror (D1) and is not summed, this threshold governs **rendering only**.
> But if `reits` does not render, the decisive check has nothing to read — so the measurement
> gates the limb.

### 4. Record the thickness constraint as a reason, not a footnote

The volatility measure needs 24 observations over a 10-year trailing window. Annual data yields
at most 10, so every segment falls through to equal-share thickness and one of the three encoded
moments does nothing. Quarterly data reaches 40 and resolves it.

This is already a known engine-level item. Add to `INIT.md` that it is a **concrete reason the
quarterly file must be wired and populated**, not merely present — the limb loses a third of its
grammar otherwise.

### 5. Add the missing render limits

`shared/render_limits.csv` has no `realestate` row. Add one, copying the existing leg values used
for bonds. If bonds has no explicit row either and inherits a default, record which default
applies rather than inventing a value.

### 6. File the engine request

The pre-data pass found that the path resolution in the generator is hard-coded per limb, and
correctly declined to copy it, since a limb may not edit shared code.

Add it to `lib/ENGINE.md` as an engine-track item: generalise the per-limb path lookup so a new
limb supplies a name rather than duplicating logic. Note that real estate is blocked on it for
generator work but not for spec work.

**This is the two-track split working on its first real contact.** A limb hit an engine limitation
and filed upstream instead of hacking locally. Record it as the expected pattern.

---

## Verify

1. `python scripts/validate.py` — gap count still 9, no new gaps, no new failures, drift clean.
   **Documentation and a single CSV row must not move any of these.**
2. Limb-session load — the four files a limb session reads — still under 40K. Report the number;
   `INIT.md` will have grown.
3. `parts/realestate/INIT.md` states all three decisions and the corrected tree.
4. No source note anywhere still names the household table alone as covering this limb.

## Do not

- Write `spec/PART_REALESTATE.md`. That is the limb session's first task.
- Fetch, compute or inventory any data.
- Change bonds' materiality threshold, or anything else under `parts/bonds/`.
- Touch `lib/*.py`, `render/`, `scripts/`, or any frozen file.
- Re-open D1, D2 or D3. They are decided; record them.
- `git add`, `commit`, or `push`.

## Report

Short. What changed, the verification numbers, and anything that contradicts these instructions —
report it rather than working around it. The two prior passes both caught a wrong instruction and
said so; that remains the standard.
