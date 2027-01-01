# `bare.py`

**Shared safety and set-up parts used by the scripts that start worker agents.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-12-04 | 81 lines at first, 1,006 at most (summary table says 910) | 28 listed (summary table says 11) | Its job now sits in `loop.py` (Crew class) |

## How it works

```text
launcher asks to start a worker
 │
 ├─► check model name and launch settings
 ├─► pass only allowed settings to the worker
 ├─► lock the output folder
 ▼
start worker ──► stop it and its child processes
 │
 ▼
read reply
 ├─► which model answered, tokens used
 ├─► usage limit hit? when does it reset?
 └─► find the answer in the reply
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Five real jobs, 3 trials each (whole 2.0.0 release, not this file alone) | Version 1.5.3 | Matched it 15 of 15, cost 7% less |
| Slim agents at once, on one laptop | Worse at 20 | Best at 15 to 16 |

## How it was tested

**1. Simpler release against the old one, date not recorded**
- **Tested on:** five real jobs, 3 trials each
- **Against:** version 1.5.3
- **Run by:** not recorded
- **Judged by:** matching results and cost
- **Result:** 15 of 15 matched, 7% cheaper
- **Falls short:** covers the whole 2.0.0 release. This file's share is not measured. Speed not recorded.
- **Verdict:** thin
- **Source:** lesson "Simpler bare-agents, same results"

**2. How many agents at once, date not recorded**
- **Tested on:** one laptop, slim agents
- **Against:** 20 at once
- **Run by:** not recorded
- **Judged by:** not recorded
- **Result:** 15 to 16 did best, 20 did worse
- **Falls short:** no figures, job or load on the PC recorded
- **Verdict:** thin
- **Source:** code note beside `MAX_JOBS`

**3. Fix checks, 2026-12-30**
- **Tested on:** the test suite, with 10 new cases
- **Against:** the main code before the fixes
- **Run by:** test suite. The pull request says it was made with Claude Code.
- **Judged by:** pass or fail
- **Result:** the 10 new cases failed before and passed after. Full suite: 1,076 passed, 14 skipped.
- **Falls short:** covers several files. Does not show speed or savings.
- **Verdict:** only shows that it runs, and that those cases are fixed
- **Source:** pull request 20

**4. Offline tests at release, 2026-12-04**
- **Tested on:** bare-agents 2.0.0
- **Against:** nothing (the old version had 162 tests, this had 122)
- **Run by:** not recorded
- **Judged by:** not recorded
- **Result:** 122 offline tests listed
- **Falls short:** does not show that it helps
- **Verdict:** only shows that it runs
- **Source:** pull request 8

**5. Spending gate (`Purse`), date not recorded**
- **Tested on:** 26 selected tests
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** pass or fail
- **Result:** all 26 passed
- **Falls short:** run on changes not yet committed. 999 tests were left out. No full run shown.
- **Verdict:** only shows that it runs
- **Source:** lesson "Purse spend gate for agent launchers"

## Where it broke

- Date not recorded: workers got session secrets. Cut back in 1.1.4, and the filter moved into this file in 2.0.0.
- Date not recorded: API keys pass to workers with no prompt. A warning was added 2026-12-30. Making it opt-in is not recorded.
- Date not recorded: workers can outlive their time limit and keep spending. Later note still open, no confirmed fix.
- Date not recorded: the spending cap is not a hard stop for a call already sent. No fix recorded.
- Date not recorded: missing Windows settings made tools write into wrongly named folders. The settings were added to the allowed list.
- Date not recorded: on Windows, a worker's early child processes could fall outside the job used to stop its process tree. Fixed 2026-12-30.
- Date not recorded: without some POSIX settings, `$TMPDIR` and `$USER` are empty in workers, temp files go to the shared `/tmp`, and tools run in the C locale. The settings were added to the allowed list.

## Worth keeping

- The allow list for worker settings: use it whenever starting a child agent.
- The process-tree stop: use it when a worker may start its own processes.
- The load check: use it to see what each worker carries before its task.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-04 | born | 81 | Shared environment, model check, limit pattern, token count and load probe. |
| 2026-12-22 | same | 83 | Probe got a US$0.05 figure and now reports cost when it fails. |
| 2026-12-23 | better | 412 | Added process-tree stop, JSON finding in answers, limits read only from error channels. |
| 2026-12-23 | better | 463 | Leftover children stopped 0.5 s after worker exit, instead of waiting for timeout. |
| 2026-12-23 | bloat | 603 | Limit regex and Windows cleanup edge cases piled up, plus stricter JSON rejection. |
| 2026-12-24 | bloat | 627 | Output folder lock: protects runs, saves no time in normal use. |
| 2026-12-30 | bloat | 685 | Model swap detection, suspended Windows start and billing warning. Correctness guards, no speed. |
| 2026-12-31 | bloat | 910 | Added token estimate and limit reset times among many more checks. |

### Every version on record: 28

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 27 | 2026-12-04 | 81 | private original |
| 4294 | 2026-12-21 | 82 | private original |
| 1133 | 2026-12-22 | 83 | `git show 82c1cc83f7:skills/datasets-frontier-bare-agents/scripts/bare.py` |
| 773 | 2026-12-23 | 603 | `git show e7a6239dd1:skills/datasets-frontier-bare-agents/scripts/bare.py` |
| 851 | 2026-12-23 | 481 | `git show 15f4a7ac9e:skills/datasets-frontier-bare-agents/scripts/bare.py` |
| 905 | 2026-12-23 | 463 | `git show dc481c484f:skills/datasets-frontier-bare-agents/scripts/bare.py` |
| 1030 | 2026-12-23 | 412 | `git show caa6c2ba8f:skills/datasets-frontier-bare-agents/scripts/bare.py` |
| 1072 | 2026-12-23 | 361 | `git show 7635fabd50:skills/datasets-frontier-bare-agents/scripts/bare.py` |
| 705 | 2026-12-24 | 627 | `git show 1b533f3695:skills/datasets-frontier-bare-agents/scripts/bare.py` |
| 2879 | 2026-12-26 | 685 | `git show ea562de877:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/bare.py` |
| 634 | 2026-12-27 | 660 | `git show 931d8e6888:skills/datasets-frontier-bare-agents/scripts/bare.py` |
| 295 | 2026-12-28 | 1006 | private original |
| 411 | 2026-12-28 | 1001 | private original |
| 436 | 2026-12-28 | 999 | private original |
| 448 | 2026-12-28 | 935 | private original |
| 460 | 2026-12-28 | 951 | private original |
| 491 | 2026-12-28 | 887 | private original |
| 509 | 2026-12-28 | 870 | private original |
| 522 | 2026-12-28 | 814 | private original |
| 530 | 2026-12-28 | 809 | private original |
| 539 | 2026-12-28 | 730 | private original |
| 576 | 2026-12-28 | 725 | private original |
| 591 | 2026-12-28 | 715 | private original |
| 603 | 2026-12-28 | 670 | private original |
| 608 | 2026-12-28 | 709 | private original |
| 613 | 2026-12-28 | 692 | private original |
| 6520 | 2026-12-28 | 652 | private original |
| 2319 | 2026-12-31 | 910 | `git show 291d4f97bf:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/bare.py` |
