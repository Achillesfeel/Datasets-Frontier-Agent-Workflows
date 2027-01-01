# `flow_io.py`

**It packs the input files, applies a model's line edits, shows the changes and runs local checks.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-12-22, from Bare Agents (MIT), commit 7d36902 | 198 lines at first, at most 378 | 6 recorded steps, more saved copies | `loop.py` is listed as its home today |

## How it works

```text
job files
  │
  ▼
pack once (Prefetch script) ─► check files match exactly
  │
  ▼
read model reply (this script calls no model)
  │
  ▼
apply line-number edits ─► write the diff (what changed)
  │
  ▼
run local checks ─► pass, or the end of the error output
```

## The numbers

No measurement on record.

## How it was tested

**1. Reading the Prefetch wiring, date not recorded**
- **Tested on:** the code of two repositories, on how the Prefetch script path is passed in
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** reading the code; it was not run end to end
- **Result:** the workflow needs a `prefetch` setting that points to a real file, and `flow_io.py` passes it on. Prefetch's own instructions leave this step out.
- **Falls short:** does not show that the script runs or helps
- **Verdict:** can't tell
- **Source:** lesson record "Agents workflow needs prefetch path"

## Where it broke

- 2026-12-23: a check that ran out of time caused a crash; changed the same day to count as a failed check.
- 2026-12-30: a check that could not be resumed kept its build name taken; fix sent in pull request #20, merge not recorded.
- 2026-12-30: on Windows, programs started early by a check could escape being stopped; changed the same day.

## Worth keeping

The small core: apply line edits, write the diff, run the checks.
Use it when a model's edits need checking on your own machine.
The 202-line version of 2026-12-23 is marked as best: the whole job, before the extra guards.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-22 | born | 198 | Packs once, applies line-number edits, writes diffs, runs checks, returns failure tail. |
| 2026-12-23 | better | 202 | 06:50: checks inherit HOME and cache variables, so toolchains find their profiles and caches. |
| 2026-12-23 | better | 316 | 09:38: timeout becomes a failed check, not a crash; executable bits kept; much process-tree code. |
| 2026-12-23 | bloat | 355 | 14:45 and 17:35: symlink checks, atomic writes, character refusals, interrupt and cleanup handling. |
| 2026-12-30 | bloat | 368 | Windows check starts suspended until inside its job, so early children cannot escape. |

### Every version on record: 14

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 1136 | 2026-12-22 | 198 | `git show 82c1cc83f7:skills/datasets-frontier-bare-agents/scripts/flow_io.py` |
| 776 | 2026-12-23 | 355 | `git show e7a6239dd1:skills/datasets-frontier-bare-agents/scripts/flow_io.py` |
| 854 | 2026-12-23 | 319 | `git show 15f4a7ac9e:skills/datasets-frontier-bare-agents/scripts/flow_io.py` |
| 908 | 2026-12-23 | 316 | `git show dc481c484f:skills/datasets-frontier-bare-agents/scripts/flow_io.py` |
| 1033 | 2026-12-23 | 202 | `git show caa6c2ba8f:skills/datasets-frontier-bare-agents/scripts/flow_io.py` |
| 2880 | 2026-12-26 | 368 | `git show ea562de877:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/flow_io.py` |
| 2940 | 2026-12-26 | 361 | `git show faca3738ea:skills/datasets-frontier-bare-agents/scripts/flow_io.py` |
| 329 | 2026-12-28 | 378 | private original |
| 381 | 2026-12-28 | 377 | private original |
| 546 | 2026-12-28 | 372 | private original |
| 550 | 2026-12-28 | 368 | private original |
| 559 | 2026-12-28 | 366 | private original |
| 578 | 2026-12-28 | 362 | private original |
| 604 | 2026-12-28 | 358 | private original |
