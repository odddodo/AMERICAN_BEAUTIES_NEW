# AMENDMENT 03 — resolution and dating

Applies to `scripts/compute_domains.py`, `lib/bodylib.py`, and §3 of `MARKET_BODY.md`.
Do after AMENDMENT 02. Two independent fixes plus one new archetype.

---

## 0. What went wrong

A 1968–1972 strip was read as "no recession in these five years." 1970 was a recession —
unemployment 3.5 % → 6.1 %. The labor segment looked constant because it *was* nearly
constant on screen, and the reason is a domain bug:

`chest.labor` has domain 74–100, its floor set by 1933 (24.9 % unemployment). Every post-war
recession lives between roughly 3.5 % and 10 % unemployment — utilisation 90 to 96.5. That is
**6 points inside a 26-point domain**, under a quarter of the range, and AMENDMENT 02's remap
compresses it further into the visible band. A full recession therefore moves the segment by
about a tenth of its visible width and reads as flat.

**Generalise it: any domain set by min/max over the whole century is dominated by its outlier
and goes blind in the normal range.** This is not a labor problem. It applies to
`chest.waist` (1932 deflation, 1946 spike), `chest.heart` (2020), `head.crown` (1981),
`head.jaw` (1932), and to every limb series with a Depression or 1980 extreme.

The second failure was procedural: the era was proposed from *dynamics* ("hard easing while
employment holds — that's 1998"), then structure was offered only as a test. Dynamics repeat
every cycle and can date nothing on their own; a sharp easing year looks alike in 1970, 1998
and 2019. Structure is the clock.

---

## 1. Percentile domains with soft tails

Replace min/max domains in `compute_domains.py`.

```python
def build_domain(series, space="linear", p_lo=2.0, p_hi=98.0):
    v = [log(x) for x in series if x > 0] if space == "log" else list(series)
    lo, hi   = percentile(v, p_lo), percentile(v, p_hi)
    vmin,vmax= min(v), max(v)
    # tail scales chosen so the historical extreme lands near 0.01 / 0.99
    t_lo = max((lo - vmin) / 1.1, 1e-9)
    t_hi = max((vmax - hi) / 1.1, 1e-9)
    return dict(space=space, lo=lo, hi=hi, t_lo=t_lo, t_hi=t_hi)

def normalise(value, d):
    v = log(value) if d["space"] == "log" and value > 0 else value
    if v <= d["lo"]:   return 0.05 * (1.0 + tanh((v - d["lo"]) / d["t_lo"]))   # → (0, 0.05)
    if v >= d["hi"]:   return 0.95 + 0.05 * tanh((v - d["hi"]) / d["t_hi"])    # → (0.95, 1)
    return 0.05 + 0.90 * (v - d["lo"]) / (d["hi"] - d["lo"])                   # core band
```

The core 2nd–98th percentile band gets 90 % of the visible range; the tails get 5 % each and
compress asymptotically. The function is continuous at both joins (`tanh(0) = 0`), bounded in
[0, 1], and **never clips** — 1933 stays distinguishable from 1982, it just stops consuming
three-quarters of the scale.

**Sample-size caveat.** With ~95 annual observations the 1st percentile *is* effectively the
minimum, so percentiles change nothing. Compute domains on the **finest available frequency**
(monthly → ~1,100 points, where the 2nd percentile excludes the Depression trough properly).
Where only annual data exists, use 5th/95th and record it in `domains.csv`.

**Log space.** Add a `space` column (`linear|log`). Use `log` for any series with
multiplicative dynamics and a wide range — nominal gold (\$35 → \$2,000+ is 57×), market
capitalisation, bond volumes. Linear normalisation would push everything before ~2005 into
the bottom fifth of the scale. Ratios already bounded by GDP normally stay linear.

`domains.csv` becomes: `key, space, lo, hi, t_lo, t_hi, p_lo, p_hi, n, freq`. Still frozen
once computed (I12).

---

## 2. The resolution test (automatic, run at build time)

A domain is only useful if ordinary variation is visible. Enforce:

> **The interquartile range of the series must occupy at least 0.30 of the normalised
> [0, 1] band.**

```python
def resolution_ok(series, d):
    q1, q3 = percentile(series, 25), percentile(series, 75)
    return (normalise(q3, d) - normalise(q1, d)) >= 0.30
```
Fail → the domain is too wide; tighten the percentiles (try 5/95, then 10/90) and re-test.
Log a warning naming the segment. **This check would have caught the labor bug at build
time** — the old 74–100 domain puts labor's IQR at roughly 0.05 of the band.

Run it for every segment of every part and print a table. Any segment under 0.30 is
effectively decorative.

---

## 3. Dating protocol (new — §3.2b of the master spec)

Distinct from the reading protocol in §3.2, which assumes the window is known. Use this when
asked *when* a body is from.

**Rule: structure bounds the era, dynamics pick the year within it. Never propose an era from
dynamics alone.**

1. **Absence.** Which segments are missing? A null segment is a hard upper bound on the date
   — the asset did not exist yet. This is the strongest single signal in the model.
2. **Pinning.** Which segments show near-zero variance while their neighbours move? That is
   administrative control, not calm (§5), and it brackets a specific policy regime.
3. **Structural ratios.** Read the slow monotone channels — debt/GDP, bond-leg ÷GDP,
   market-cap ÷GDP. Debt/GDP alone runs ≈ 16 → 106 → 32 → 55 → 105 → 128 across the century,
   so narrow hips exclude most of the post-1980 record before any dynamic reading begins.
4. **Bracket, then and only then read dynamics** to pick the year inside the bracket.
5. **Cross-check** the candidate against `events.csv`: does the anomaly frame coincide with a
   listed event?

Report the bracket *and* the year, so a wrong year inside a right bracket is visible as such.

---

## 4. Timestamp segments and `shared/anchors.csv`

Some segments date a frame absolutely rather than relatively. Publish them:

```
key,                fact,                          from,      to,       type
commodities.gold,   fixed at $35/oz — zero variance,1934-01,   1971-08,  pinned
chest.waist,        wage & price controls,          1971-08,   1974-04,  pinned
head.crown,         ZIRP — crown at domain floor,   2008-12,   2015-12,  pinned
head.crown,         ZIRP — second episode,          2020-03,   2022-03,  pinned
bonds.hy,           high-yield market absent,       —,         1983,     absence
bonds.mbs,          agency MBS absent,              —,         1970,     absence
realestate.reits,   REITs absent,                   —,         1960,     absence
equities.crypto,    crypto absent,                  —,         2009,     absence
head.eyes,          VIX unavailable (data, not asset),—,       1990,     absence
```
`type` is `pinned` (variance suppressed by policy) or `absence` (asset did not exist). The
dating protocol reads this file first.

---

## 5. New archetype — pinned segment / administered prices

Add to §3.3 of the master spec:

| Archetype | Signature | Meaning |
|---|---|---|
| **Administered prices** | A segment shows near-zero variance while its neighbours are volatile — most diagnostically, the chest heart flares wide while the waist stays narrow and flat | Price formation is suppressed by policy, not by conditions. The giveaway is that the two segments *contradict* each other: money growth near 13 % with inflation falling is not a real disinflation. Expect violent catch-up when the control ends — 1971–74 controls, then 1973–74. |

The general principle is worth stating on its own: **a quiet segment surrounded by loud ones
is suspicious, not reassuring.** Calm and suppression look identical in a single frame and are
distinguished only by the neighbours' behaviour, or by `anchors.csv`.

**Model limitation to record in §3.5:** the body cannot distinguish administered prices from
genuine disinflation. It can only show the contradiction. Say so rather than narrating a
disinflation that did not happen.

---

## 6. On "more limbs will prevent this"

Half right, and the half that is wrong matters.

**Right, and strongly so:** gold is the single best dating instrument in the whole project.
Fixed at \$35 from 1934 to August 1971, then floating — a segment with *literally zero
variance* for 37 years that then explodes. Nothing else in the dataset produces so
unambiguous a timestamp, and it would have dated this strip in one glance. Bonds add the same
kind of signal through emergence: no high-yield toe before ~1983, no agency MBS before ~1970.
Absence and pinning are absolute; levels and dynamics are relative. That is exactly why §3 and
§4 above put them first.

**Wrong, and this is the trap:** the domain bug is orthogonal to how many parts exist, and it
*worsens* with each one. Every added series brings its own century-scale outlier — gold's 57×
range, 1981's 15 % yields, 2020's money growth — and under min/max domains each new segment
goes blind in its normal range exactly as labor did. A fuller body with broken domains is not
a more legible body; it is more segments that all look flat. Fix §1 and §2 **before** building
the limbs, not after.

---

## 7. Acceptance checks

1. **The failing case.** Resolve `chest.labor` for 1969 and 1970. The 1970 width must be
   visibly narrower — target at least 0.10 of the normalised band, versus roughly 0.02 today.
2. **Outlier preserved.** 1933 labor must still be distinguishable from 1982 labor after soft
   compression. Compression, not clipping.
3. **Resolution test passes** for every segment of every built part (IQR ≥ 0.30). Print the
   table; investigate anything under 0.30 rather than accepting it.
4. **Continuity.** `normalise` has no jump at `lo` or `hi` — sweep a fine range across each
   join and assert the step is below 1e-6.
5. **Log space.** With a synthetic 35 → 2000 series, linear normalisation puts the median
   below 0.1 and log puts it near 0.5. Confirm before applying to gold.
6. **Dating regression.** Feed a 1968–1972 snapshot to the dating protocol. It must bracket
   pre-1980 from the hips alone, before reading any taper.
7. **Domains re-frozen.** After recomputation, `domains.csv` is written once and nothing
   recomputes it at render time (I12 still holds).

---

## 8. Where each change lands

| Change | File |
|---|---|
| Percentile domains, soft tails, log space | `scripts/compute_domains.py`, `lib/bodylib.py::normalise` |
| Resolution test | `scripts/compute_domains.py` (build-time), `scripts/validate.py` |
| `anchors.csv` | `shared/anchors.csv` (new) |
| Dating protocol | `MARKET_BODY.md` §3.2b (new) |
| Administered-prices archetype | `MARKET_BODY.md` §3.3 |
| Limitation note | `MARKET_BODY.md` §3.5 |
| Domain schema columns | `shared/domains.csv` header |

**Regression risk.** Changing domains changes every rendered width in every part. Re-run the
AMENDMENT 02 checks afterwards — particularly check 5, that 2020 still reads as the outlier in
a 2018–2022 strip. Narrower domains make more segments *more* expressive, so verify the clamp
still holds and nothing saturates.
