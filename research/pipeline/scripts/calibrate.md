# `calibrate.py`

**It suggests how many agents to run at once on your computer.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 4 December 2026 | 142 lines at first, 396 at most | 9 | No replacement on record. The bare-agents plugin that holds it is marked confirmed in use |

## How it works

```text
Your computer
 ├ processor threads
 ├ free memory
 └ mains or battery
        │
        ▼
Short speed check (about 6 s, no model used)
        │
        ▼
Scale the measured widths ─► lower if memory is short
        │                    or the processor slows down
        ▼
Low, middle, upper ─► for agents with tools, and without
```

## The numbers

These show how load affected agents. They are the basis for its settings, not proof that the script helps.

| What | Before or without | After or with |
|---|---|---|
| Time for one shell command, 4 December 2026 | About 10 s with 1 or 2 agents | 14 to 15 s with 3 to 10 agents, 22 s with 11 to 20 agents, 48 s above 20 |
| Time for one Sonnet tool call (date not recorded, run not named) | 3 to 5 s with up to 10 side by side | 42 s at 11 to 20, 59 s above 20 |
| Starts with no answer, 4 December 2026 | 0 of 3,272 at 20 or fewer agents | 55 of 2,220 above 20 agents |
| Throttled wide run, 3 December 2026 (its width does not carry over to other runs) | Output flat from 14 to 18 agents | Output worse at 20. CPU read 75% while a probe suite ran 2 to 22 times slower |
| Time the machine check takes (run count and machine not stated) | Not recorded | About 6 s |

## How it was tested

No test on record compares work done with and without its settings.

**1. Load on recorded runs, 4 December 2026**
- **Tested on:** recorded agent runs. The script says 8,960 and the pull request says 9,010. The script names a laptop with 16 processor threads and 32 GB
- **Against:** different numbers of agents running at once
- **Run by:** not recorded
- **Judged by:** seconds per shell command, and starts with no answer
- **Result:** on that laptop, shell commands slowed as more agents ran. Reading and writing files did not slow
- **Falls short:** it does not test whether the script picks well, or how well its scaling suits other computers
- **Verdict:** thin
- **Source:** pull request #43; the script's opening notes

**2. Linux readings, date not recorded**
- **Tested on:** four tests using stand-in Linux system files
- **Against:** the old code
- **Run by:** not recorded
- **Judged by:** pass or fail
- **Result:** failed on the old code and passed on the new
- **Falls short:** real Linux files were left to the automatic checks, with no result recorded here
- **Verdict:** only shows that it runs
- **Source:** lesson record "Machine check for agent limits"

**3. Release checks, 3 December 2026**
- **Tested on:** the whole agent plugin that holds this script
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** pass or fail
- **Result:** 158 tests passed
- **Falls short:** does not say how many tested this script, or whether its settings help
- **Verdict:** only shows that it runs
- **Source:** pull request #39

## Where it broke

- 4 December 2026: the upper setting could give a number the launchers refused. Fixed that day.
- 8 December 2026: on Linux, memory that could be freed was not counted, so settings were capped too low. Fixed that day.

## Worth keeping

Measured settings, kept separate for agents with tools and without.  
Use it before running many agents on a new computer.  
It cannot see your plan's usage limit, so start low on a new plan.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-04 | born | 142 | Reads processors, memory and power, probes throttling, prints low, middle, upper. |
| 2026-12-04 | better | 150 | Measured, separate widths for doers and no-tool agents. |
| 2026-12-04 | better | 150 | --volume upper no longer prints a --jobs value that launchers refuse. |
| 2026-12-08 | better | 197 | Linux counts reclaimable memory, so widths are not capped falsely. Adds Linux power. |
| 2026-12-22 | bloat | 224 | Linux memory and power parsing rewritten with more guards and test overrides. |
| 2026-12-23 | bloat | 287 | Adds control group limits and Windows pool cap; skips useless probe on battery saver. |
| 2026-12-23 | bloat | 323 | Adds macOS memory, more power profiles and probe failure handling. |
| 2026-12-23 | bloat | 359 | Adds macOS power reading; says how to split settings above 16. |
| 2026-12-23 | bloat | 396 | Probe workers wait for each other; low-memory and doubtful-reading notes. |

### Every version on record: 10

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 28 | 2026-12-04 | 150 | private original |
| 43 | 2026-12-04 | 150 | private original |
| 61 | 2026-12-04 | 142 | private original |
| 1504 | 2026-12-04 | 150 | private original |
| 1266 | 2026-12-08 | 197 | private original |
| 1135 | 2026-12-22 | 224 | `git show 82c1cc83f7:skills/datasets-frontier-bare-agents/scripts/calibrate.py` |
| 775 | 2026-12-23 | 396 | `git show ea562de877:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/calibrate.py` |
| 853 | 2026-12-23 | 359 | `git show 15f4a7ac9e:skills/datasets-frontier-bare-agents/scripts/calibrate.py` |
| 907 | 2026-12-23 | 323 | `git show dc481c484f:skills/datasets-frontier-bare-agents/scripts/calibrate.py` |
| 1032 | 2026-12-23 | 287 | `git show caa6c2ba8f:skills/datasets-frontier-bare-agents/scripts/calibrate.py` |

### What the old guides said about it: 11 lines

Commands here are the old ones, kept to read.

- **procedure:** `calibrate.py` prints JSON `agents_at_once`, `no_tools_at_once`, `notes`; `--volume low\|middle\|upper` prints one number for `--jobs`; `--kind doers` (default) or `no-tools` affects only `--volume`; `--no-probe` skips the free ~6 s processor test (commands.md, number 2376)
- **rule:** `bridge_batch.py` exit 0 even with `REFUSED` rows (check every row), 2 bad args/request file, 3 index offline; `calibrate.py` exit 0, or 2 bad option (commands.md, number 2376)
- **rule:** Volume never above 16; battery saver, slow cores, low memory reduce it; cannot see plan usage limit, so start low (commands.md, number 2376)
- **procedure:** `python -I -B scripts/calibrate.py` prints the reading and low, middle, upper settings as JSON; `--volume middle` prints one number for `--jobs` (`--kind no-tools` for one-shots); widen or narrow a running doer wave with `--control` (full-guide.md, number 2377)
- **rule:** Use middle only when receipts from an earlier run on this login show agents have run on this Claude subscription, else low (the script cannot see the usage limit); upper only after reading wide-waves.md; put the pick on the launch card (full-guide.md, number 2377)
- **procedure:** `python -I -B scripts/calibrate.py` (free, no model). Read battery_saver and on_mains first: if saver is on or off mains, ask the user to plug in and disable it and rerun; if impossible keep jobs low all wave; null means unmeasured, go on. (wide-waves.md, number 2380)
- **number:** Timed check takes about 6 seconds on the machine. (wide-waves.md, number 2380)
- **rule:** Widths are estimates scaled from one laptop and the script cannot see plan limits, so start at `low`; saver mode makes timings misleading. (wide-waves.md, number 2380)
- **procedure:** `python -I -B scripts/calibrate.py` prints JSON (agents_at_once, no_tools_at_once, notes; low/middle/upper); `--volume low\|middle\|upper` prints one number for --jobs; `--kind doers` (default) or `no-tools` affects only --volume; `--no-probe` skips the processor timing test (commands.md, number 1128)
- **rule:** Never prints above 16; battery saver, slow cores under load and low free memory reduce settings; cannot see the plan's usage limit, so start new plans at low, otherwise take its setting, tell the user and carry on; widths are estimates scaled from one laptop; saver mode makes timings misleading. Exit 0, or 2 for a bad option (commands.md, number 1131)
- **number:** Processor timing test takes about six seconds (commands.md, number 1127)
