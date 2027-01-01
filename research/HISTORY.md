# How it got here

Two months, 49 scripts and 400 or so versions, traced from the code itself.

| When | What |
|---|---|
| **22 October 2026** | `swarm.py`, 317 lines. Many bare agents on small pieces of code: no tools, no settings, one paragraph of prompt. Everything in Bare Agents comes from this |
| **19 November** | `worker.py`, 234 lines. One shell call for a whole batch. Eight commands went from 14.3 s to 0.52 s |
| **21 November** | `gh_batch.py`, 78 lines. 30 GitHub reads in 2.8 s. Everything in Prefetch comes from this |
| **28 November** | Both go out as plugins |
| **4 and 5 December** | The peak for size: a project held in memory, a chain of models, one small note that told a chat to batch |
| **22 to 24 December** | The peak for speed, inside scripts already three times the size |
| **23 to 31 December** | Guards, receipts, locks. 45 scripts, 27,743 lines, hardly any of it speed |
| **31 December** | Started again: 13 scripts, about 2,400 lines, eight skills in one plugin |

## The same thing, over and over

Each script was born small and working. Then it grew.

| Script | Born | Lines then | Lines at most | Today |
|---|---|---:|---:|---|
| `swarm.py` | 10-22 | 317 | 998 | `loop.py`, 456 |
| `run_tool_worker.py` | 11-28 | 238 | 1,283 | `doers.py`, 98 |
| `bare.py` | 12-04 | 81 | 910 | `crew.py`, 267 |
| `run_oneshot.py` | 12-04 | 243 | 1,134 | `send.py`, 77 |
| `packet.py` | 12-04 | 476 | 1,176 | `pack.py`, 197 |
| `holder.py` | 12-04 | 355 | 1,114 | `lane.py`, 389 |
| `lane.py 1.x` | 12-05 | 492 | 1,772 | `lane.py`, 389 |
| `workflow.py` | 12-22 | 759 | 2,046 | `loop.py`, 456 |

Each guard looked sensible by itself. Nobody asked what the output did before and after.

## What went missing on the way

- **The fastest one of all.** The burst batch lived inside Claude Boost, a desktop app that was wiped as doing nothing, and the batch went with it. [Its own tests](pipeline/scripts/claude-boost.md) show it helped local work on a busy PC.
- **Coming by itself.** A 102-line note told a chat to batch at its third read by hand. It grew to 377 lines, then was made optional, then went. Now the name of each skill does that job.
- **Carrying on after a stop, one loader for everyone, no old answers.** All built once, all lost in a clean-up, all back.

Every script is in the database, with what each version gained and lost:

```sh
python plugins/frontier-loadout/scripts/db.py --sql "select at, kind, lines, what from steps where script = 'packet.py'"
```

## What came from where

930 different files were left by the two old plugins, this repository before the rebuild, and the private records of the runs. Each one was read or sorted by what it is, and has a home.

| What it was | Public | Private | Its home now |
|---|---:|---:|---|
| Results | 42 | 16 | [EVIDENCE.md](EVIDENCE.md) and `frontier.db` |
| How to use it | 132 | 10 | The skills, each script's `--help`, [the runbook](../docs/RUNBOOK.md) |
| Why it was built so | 1 | 19 | [BEST-CHOICES.md](../docs/BEST-CHOICES.md) |
| What changed | 11 | 74 | This page and [the changelog](../CHANGELOG.md) |
| Code | 109 | 97 | Replaced by the thirteen scripts |
| Pictures | 13 | | Left out: made for the old plugins |
| About another job | 10 | 396 | Left out |

The private ones stay private. Their numbers are in the evidence, without their names. Every public file and its home:

```sh
python plugins/frontier-loadout/scripts/db.py --sql "select path, kind, home, holds from sources where kind = 'result'"
```
