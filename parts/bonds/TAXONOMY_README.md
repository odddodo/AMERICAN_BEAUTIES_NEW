# taxonomy_bonds.csv — schema and conventions

## Schema

```
key, parent, relation, birth, slot, depth, aggregate
```

- `key` — `bonds.<segment>`, dotted path matching the generator's `SEGMENTS` list for
  leaves (`aggregate=0`) or an organisational node (`aggregate=1`).
- `parent` — the taxonomic parent (`bonds` for a bare-root child, or another `key`).
- `relation` — `subdivision` (same axis/chain as parent) | `branch` (new axis, a joint)
  | `ambiguous` (the derivation test in `PART_BONDS.md` Sec 4 could not call it cleanly).
- `birth` — first material year (>=2% of `part_total`, sustained 3yr, per Sec 5), or
  blank if no data source exists at all (`private_label_mbs`, `abs.clo`).
- `slot` — the frozen angular position (I18) on a ring of `SLOT_COUNT` positions,
  assigned once at a branch's birth and never reassigned as siblings are born later.
  Blank for a `subdivision` child (no new axis, nothing to place on the ring).
- `depth` — branch depth from the root chain (increments only on `relation=branch`).
- `aggregate` — `1` for an organisational parent node (`bonds.treasuries`,
  `bonds.corporate`, `bonds.abs`) that exists for resolution/reconciliation but is
  **excluded from rendered geometry** (`render/body_renderer_gh.py` skips any segment
  whose topology carries `aggregate: true` — see `lib/render3d.py`'s `build_chains()`).
  `0` for every rendered leaf segment.

## `SLOT_COUNT`

`SLOT_COUNT = 12`, defined in `lib/render3d.py`. A fixed ring size, never a count of
current children (I18) — `theta = slot * (360 / SLOT_COUNT)`, refined by
`AMENDMENT_04a_BRANCH_CONTROLS.md`'s `phase`/`spread`/`eps_deg`. This was previously
undocumented outside the source file; recorded here per `TASKS_BONDS_STRUCTURAL.md` B3a
Task 1a so the frozen-ring invariant it depends on isn't tribal knowledge.

## Slot reassignment (2026, B3a Task 1a) — the one permitted in this pass

Before this pass, `bonds.abs.auto_card` held slot 3 directly and was itself the branch
point off the root chain. This was a mis-modelling: `PART_BONDS.md` Sec 2 shows `abs` as
a real parent node with `auto_card`/`clo` as its dash children, matching `treasuries` and
`corporate`'s own structure. Task 1a restores that node (`bonds.abs`, `aggregate=1`,
`relation=branch`, `slot=3`) and re-parents `abs.auto_card` under it as a plain
`subdivision` dash, which surrenders its own slot (now blank).

This is a **correction of which node the slot belongs to**, not a re-index of the ring:
the branch still occupies slot 3, at the same angle, off the same chain start point — the
geometry is unchanged. No other segment's slot moved. `agency_mbs` keeps slot 0;
`corporate.high_yield` keeps slot 6 (I18 — both frozen at their original birth,
untouched by this pass).

`render3d.py`'s render-time slot lookup walks up a subdivision chain to the nearest
ancestor carrying a non-blank slot, so `abs.auto_card`'s branch direction is computed
from `bonds.abs`'s slot=3 exactly as before the reassignment — verified by direct
geometry comparison (`scripts/validate.py`), not just by re-reading the CSV.

## Dash-children share their branch's slot by design (this is not a collision)

`TASKS_BONDS_B3b.md` Task I2 raised a question worth answering explicitly: `bonds.abs.
auto_card` and `bonds.abs.clo` both *resolve* to effective slot 3 (walking up through
`abs`), and `bonds.agency_mbs.private_label_mbs` resolves to slot 0 (walking up through
`agency_mbs`) — three keys apparently "sharing" two slots.

This is the walk-up mechanism working correctly, not a ring collision. **A slot marks a
branch point (one axis off the trunk), not a segment.** Everything dash-subdivided along
that one branch — however many segments deep — is drawn sequentially *inline* on that
same already-positioned axis; it never competes for a second ring position. Compare: no
two *branch* nodes (nodes that actually claim their own axis — `agency_mbs`, `abs`,
`corporate.high_yield`) share a slot, and that is the invariant I18 actually protects.
Their own taxonomy `slot` cells are blank by design (`abs.auto_card`, `abs.clo`,
`agency_mbs.private_label_mbs` — confirm directly in `taxonomy_bonds.csv`, not just via
the walked-up value); a raw, non-blank slot on a dash child would be the real bug this
task was checking for, and none exists.
