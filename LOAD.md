# LOAD — what to read, and what not to

The reading load for building a limb is **constant**, not proportional to how many limbs already
exist. If a session finds itself reading another limb's history, it is reading the wrong file.

## Routing

| Task | Read | Do NOT read |
|---|---|---|
| **Design / build a limb** | `PRINCIPLES.md` · `CONTRACT.md` · `RECIPE.md` · your own `parts/<name>/INIT.md` | any other limb's `STATUS.md` · `ENGINE.md` · `READING.md` · `archive/` |
| **Read a body / date a render** | `PRINCIPLES.md` · `READING.md` | everything else |
| **Fix the engine or renderer** | `PRINCIPLES.md` · `CONTRACT.md` · `lib/ENGINE.md` | limb folders except as evidence |
| **Understand the project as a human** | `GUIDE_HUMAN.md` | — |

Total for a limb session: **~21K**, the same for limb two as for limb five.

## The four levels, and why

| Level | File | Grows with limbs? |
|---|---|---|
| **Principles** | `PRINCIPLES.md` | no — fixed at 20 invariants |
| **Contract** | `CONTRACT.md` | no — only if the engine changes |
| **Procedure** | `RECIPE.md` | slowly, from lessons — not from limbs |
| **Instances** | `parts/<name>/STATUS.md` | yes — and stays local |

Mixing these was the problem. One limb's findings were ~40% of the old canon; four limbs would
have made it unreadable while helping no one build limb five.

`READING.md` is a different job — reading a finished body, not building one. `lib/ENGINE.md`
holds renderer math and resolver internals: real, needed, and not a limb designer's concern.

## Two tracks

**Engine** and **limbs** move independently.

- Engine defects (clamp semantics, `MIN_OBS`, `bl.blocks()` sparsity, decorative `relation`) live
  in `lib/ENGINE.md` and are one workstream.
- Each limb declares which engine version it was built against, in its `STATUS.md`.

A limb does not stall on an engine defect unless it actually hits one. If it does, that is a note
in `ENGINE.md` and a version constraint — not a blocked project.

## Current state

- **Frozen:** chest, head
- **Built:** bonds (right leg) — one check blocked on unpublished data, see
  `parts/bonds/STATUS.md`
- **Next:** real estate (left leg) — start at `parts/realestate/INIT.md`
- **Then:** equities (right arm), commodities (left arm)

`archive/` is not normative. Do not build from it, do not cite it.
