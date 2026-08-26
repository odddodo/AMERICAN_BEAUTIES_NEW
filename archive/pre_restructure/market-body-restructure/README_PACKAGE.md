# Package — hand this to Claude Code

Four files. Drop all of them into the repo root, then give Claude Code this instruction:

> Read `TASK_CLAUDE_CODE_RESTRUCTURE.md` and follow it.

| File | Role |
|---|---|
| `TASK_CLAUDE_CODE_RESTRUCTURE.md` | the instructions |
| `CANON.md` | authoritative — goes to `01_RESTRUCTURE/spec/` |
| `RECIPE.md` | authoritative — goes to `01_RESTRUCTURE/spec/` |
| `LOAD.md`  | authoritative — goes to `01_RESTRUCTURE/` root |

Claude Code assembles `01_RESTRUCTURE/` and writes `RESTRUCTURE_REPORT.md`. It does not commit.

## What CANON.md replaces

`MARKET_BODY.md` · `GUIDE_AI.md` · `BUILD.md` · `AMENDMENT_02` · `03` · `04` · `04a` · `05` · `06`

Twelve spec files and ~220KB become five files. Written from a full read of all of them at
commit `20d2059`.

## Decisions taken, all reversible

- **CANON references PART_BONDS rather than absorbing it.** A corrected worked example serves a
  new limb session better than a compressed abstraction of one.
- **`render/body_renderer_gh.py` is live; `render_body_gh.py` is archived.** The latter's own
  header identifies it as the superseded 2D-only renderer.
- **`GUIDE_AI.md` is archived, not updated.** It predates B3a/B3b — no `derived` or
  `immaterial`, a single `birth`, asserted relations. CANON is what it was trying to be.
- **`BUILD.md` archived whole.** 50KB of its 72KB is session logs; the normative remainder is in
  CANON 3.5 and RECIPE.

## Read the report before committing

`RESTRUCTURE_REPORT.md`'s last section lists anything in the code that contradicts CANON. CANON
was assembled from a full read of the spec but only a partial read of the code — where they
disagree, the code is evidence and the canon is a claim.
