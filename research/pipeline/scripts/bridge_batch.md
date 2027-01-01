# `bridge_batch.py`

**It asks the live code index many read-only questions in one go.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 5 Dec 2026 | 157 lines at first, at most 242 | 7 steps in its history | `lane.py` takes many at once; `batch.py` combines them |

## How it works

```text
questions file (JSON list: confirm, lines, find, ask, copies)
   │
   ▼
check each question ──► bad one: REFUSED, carry on
   │
   ▼
load the bridge once ──► can't load: one process per question
   │
   ├──► index not live, hung or gone: stop (exit 3)
   ▼
one answer part per question, each header marked with a token
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Judge's turns (one trial, a chain of agents) | 97 | 33 |
| Run time (same trial) | 502 s | 281 s |
| Judge's cost (same trial) | 47 cents | 61 cents |

In that one trial it saved time, not money.

## How it was tested

**1. Chain trial, recorded 5 Dec 2026**
- **Tested on:** a chain of agents doing work and judging it. The job is not recorded.
- **Against:** the same kind of work without batching. How closely they matched is not recorded.
- **Run by:** agents, including a judge. Models not recorded.
- **Judged by:** turns, seconds and cost.
- **Result:** turns 97 to 33, time 502 s to 281 s, cost 47 to 61 cents.
- **Falls short:** one trial only. PC load is not recorded. Quality of the answers is not recorded.
- **Verdict:** thin.
- **Source:** bare-agents pull request #10; lesson "batch the quote confirmations".

**2. Code tests and second reading, 22 to 23 Dec 2026**
- **Tested on:** the whole skill, including fixes to this script.
- **Against:** for 2.7.0, each code fix had a test that failed before it.
- **Run by:** test suite on Windows. A separate reader checked changed scripts.
- **Judged by:** pass or fail.
- **Result:** 2.7.1 had 691 passed, 9 skipped. The reader found nothing blocking.
- **Falls short:** 2.7.1 was not run on Linux or macOS. It does not show the script helps.
- **Verdict:** only shows that it runs.
- **Source:** Datasets-Frontier-Bare-Agents pull requests #5 and #6.

## Where it broke

- 22 Dec 2026: answer headers had no run token to tell them from answer text. Fixed.
- 23 Dec 2026: one failing question could stop the others. Fixed.
- 23 Dec 2026: a dead or hung index holder could cause repeated long waits. Fixed.
- 23 Dec 2026: a busy holder was treated as gone. Fixed.
- 28 Dec 2026: the backup route opened console windows. Fixed (commit 66f0a952).
- 28 Dec 2026: "busy" was read differently on the two routes. Fixed (commit 59c412e3).

## Worth keeping

- Load the bridge once and ask everything in one run.
- Use it when an agent has many quotes or lines to check.
- Read every answer part: exit 0 can still include REFUSED.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-05 | born | 157 | Five request kinds, one JSON file, one process; falls back to a process each. |
| 2026-12-08 | same | 157 | Linux: documentation examples say python3. |
| 2026-12-22 | bloat | 186 | Strict input validation and header sanitising added; also accepts BOM-marked JSON files. |
| 2026-12-23 | same | 188 | Failure reasons read from stderr; help survives python -OO. |
| 2026-12-23 | bloat | 204 | Random header tokens and wider catching; one failing request no longer stops others. |
| 2026-12-23 | better | 218 | Dead or hung holder stops the run, avoiding repeated long waits. |
| 2026-12-23 | better | 241 | Answers print as they arrive; busy holder no longer treated as gone. |

### Every version on record: 9

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 6 | 2026-12-05 | 157 | private original |
| 1265 | 2026-12-08 | 157 | private original |
| 1134 | 2026-12-22 | 186 | `git show 82c1cc83f7:skills/datasets-frontier-bare-agents/scripts/bridge_batch.py` |
| 774 | 2026-12-23 | 241 | `git show ea562de877:plugins/bare-agents/skills/datasets-frontier-bare-agents/scripts/bridge_batch.py` |
| 852 | 2026-12-23 | 218 | `git show 15f4a7ac9e:skills/datasets-frontier-bare-agents/scripts/bridge_batch.py` |
| 906 | 2026-12-23 | 204 | `git show dc481c484f:skills/datasets-frontier-bare-agents/scripts/bridge_batch.py` |
| 1031 | 2026-12-23 | 188 | `git show caa6c2ba8f:skills/datasets-frontier-bare-agents/scripts/bridge_batch.py` |
| 354 | 2026-12-28 | 231 | private original |
| 577 | 2026-12-28 | 242 | private original |

### What the old guides said about it: 6 lines

Commands here are the old ones, kept to read.

- **procedure:** Use it to ask Prefetch's live index several things in one run (no paid reader; a meaning search can reload the local embedding model) (commands.md, number 2376)
- **rule:** `bridge_batch.py` exit 0 even with `REFUSED` rows (check every row), 2 bad args/request file, 3 index offline; `calibrate.py` exit 0, or 2 bad option (commands.md, number 2376)
- **procedure:** `python -I -B scripts/bridge_batch.py --bridge "<prefetch skill>/scripts/bridge.py" "<index>" "<work>/asks.json"`; asks.json is a list of read-only requests (`confirm`, `lines`, `find`, `ask`, `copies`), e.g. `[{"do":"confirm","path":"src/a.py","line":12,"quote":"words copied from that line"}]`; send the whole list in one turn (full-guide.md, number 2377)
- **rule:** One output part per request; a malformed or refused one shows `REFUSED` and the rest continue; exit 3 when the index is not live (full-guide.md, number 2377)
- **number:** One trial with batching: judge turns 97 to 33, runtime 502 to 281 s, judge cost up from 47 to 61 cents (full-guide.md, number 2377)
- **procedure:** Several live line confirmations at once: `python -I -B scripts/bridge_batch.py --bridge "<prefetch>/scripts/bridge.py" "<index>" asks.json`; exit 0 every request answered, 2 bad input, 3 index not live (commands.md, number 1128)
