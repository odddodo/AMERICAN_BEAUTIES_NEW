# AMENDMENT 02 — absolute render limits

Applies to `lib/bodylib.py`. Normative rule is **I15** in `MARKET_BODY.md`; this file is the
implementation. Do this after the §5b amendments in `BUILD.md` are working — it is a final
transform on already-correct numbers, not a change to how they are computed.

**Problem it fixes.** A segment at its domain floor currently renders at width ≈ 0: invisible,
and in a lofted solid, degenerate. A segment at its ceiling can swallow its neighbours. In
strip renders (I14) both failures get worse, because every figure is small — confirmed on a
five-frame 2018–2022 strip where nine segments collapsed into three or four readable masses
and per-segment diagnosis became impossible.

---

## 1. The core rule: remap, never truncate

```python
# WRONG — destroys information at both ends
w_out = max(W_MIN, min(W_MAX, w))

# RIGHT — compresses uniformly, preserves ordering and relative spacing
w_out = W_MIN + w * (W_MAX - W_MIN)          # w already in [0, 1]
```
`clamp()` maps every value below the floor onto the *same* stub, so a segment at 1 % of its
domain and one at 11 % become indistinguishable — real distinctions destroyed exactly where
the data is most extreme. The linear remap guarantees the same bounds while keeping every
value distinct. **`clamp` remains correct for keeping `w` inside [0,1] before the remap; it is
wrong as the remap itself.**

---

## 2. Width — ordering matters

Taper is applied in normalised space, *then* remapped, so taper can never push a segment out
of bounds:

```python
w      = clamp((level - lo) / (hi - lo), 0.0, 1.0)      # domain normalise (I12)
h      = TAPER_GAIN * clamp(sigma, -SIGMA_CLAMP, SIGMA_CLAMP)
top    = clamp(w - h, 0.0, 1.0)
bottom = clamp(w + h, 0.0, 1.0)
top    = W_MIN + top    * (W_MAX - W_MIN)               # remap (I15)
bottom = W_MIN + bottom * (W_MAX - W_MIN)
```
Both outputs are now guaranteed in `[W_MIN, W_MAX]`. Do **not** remap `w` first and then apply
taper — that reintroduces overflow and re-inflates the taper by the band width.

---

## 3. Thickness — constrained allocation, not a remap

Thickness cannot use a plain remap, because the segments must still sum to the part's fixed
total extent (I3). Use water-filling:

```python
def allocate_thickness(shares, n, T_MIN, T_MAX, TOTAL=1.0):
    # feasibility first — never silently squash
    if n * T_MIN > TOTAL:  raise ValueError("T_MIN too large for %d segments" % n)
    if n * T_MAX < TOTAL:  raise ValueError("T_MAX too small for %d segments" % n)

    free = TOTAL - n * T_MIN
    t = [T_MIN + s * free for s in shares]          # floor everyone, distribute the rest

    capped = [False] * n
    for _ in range(n):                              # terminates: one cap per pass minimum
        over = [i for i in range(n) if not capped[i] and t[i] > T_MAX]
        if not over: break
        excess = sum(t[i] - T_MAX for i in over)
        for i in over:
            t[i] = T_MAX; capped[i] = True
        free_idx = [i for i in range(n) if not capped[i]]
        if not free_idx: break
        pool = sum(t[i] - T_MIN for i in free_idx)
        for i in free_idx:                          # redistribute by remaining headroom
            share = (t[i] - T_MIN) / pool if pool > 0 else 1.0 / len(free_idx)
            t[i] += excess * share
    return t
```
`shares` are the volatility shares from I13 (fixed trailing period), summing to 1. Output sums
to `TOTAL` within float tolerance — **assert this**; a thickness allocation that doesn't sum to
the fixed total has broken I3.

Note the interaction with `MIN_T`: `MIN_T` is a floor on *volatility* before the shares are
formed; `T_MIN` is a floor on *rendered extent*. They are different constants doing different
jobs — keep both.

---

## 4. Configuration

Bounds are **fractions**, not model units, so they survive any downstream scale. Per part, in
`shared/render_limits.csv`:

```
part,   w_min, w_max, t_min, t_max
chest,  0.12,  1.00,  0.08,  0.45
head,   0.15,  1.00,  0.10,  0.40
```
Head floors sit slightly higher because it has four segments rather than five and is drawn at a
smaller scale (`s:150 h:50` vs the chest's `s:200 h:150` in the reference renders), so its
segments reach absolute invisibility sooner.

**Absolute model-unit floor (optional, downstream).** Because the resolver emits fractions, the
absolute minimum after scaling is deterministic: `scale × w_min`. Apply a hard model-unit floor
in Grasshopper only if part scales will vary widely between renders; otherwise the fractional
clamp already guarantees it. Do not put model units in the resolver — it has no scale input by
design.

**Strip preset.** For `strip_n > 1`, raise the floors (suggest `w_min 0.20`, `t_min 0.14`).
Small figures need chunkier minima to stay readable, and a strip's job is trajectory and
anomaly, not per-segment diagnosis. Add a `strip` column to the config or a second row set.

---

## 5. Acceptance checks

1. **Bounds hold.** Across every year 1929–2024 and every segment, `w_min ≤ top ≤ w_max` and
   likewise for `bottom`. No exceptions, including at domain extremes.
2. **Ordering preserved.** For any two years where segment X's level was strictly ordered
   before the remap, it remains strictly ordered after. This is the test `clamp` fails and the
   remap passes — write it explicitly.
3. **Thickness sums.** For every part and every window, `abs(sum(thickness) − 1.0) < 1e-9`.
4. **Infeasible config raises.** `n × t_min > 1` must throw, not silently renormalise.
5. **Visual, on the known strip.** Re-render 2018–2022. The 2020 frame must remain the visible
   outlier — the clamp must not compress the anomaly into the pack. If 2020 stops standing out,
   `w_min` is too high.
6. **Crown regression.** Resolve `head.crown` for 2018–2022 and print `level`, `top`, `bottom`.
   Expected level path ≈ 2.4 → 1.55 → 0.09 → 0.08 → 4.33 (%), so the **2022 crown must be the
   widest of the five**. A strip render read it as shrinking; confirm numerically whether that
   was a misread of a small revolved solid or a real pipeline fault (short `FEDFUNDS` pull →
   `clamp` flag on the last frames would show it immediately).

Check 6 is the open question from the last session and is worth running first — it is cheap and
it either clears the pipeline or finds a real bug.
