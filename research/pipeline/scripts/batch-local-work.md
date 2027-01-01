# `batch-local-work`

**A page of instructions: do local computer work in as few model turns as possible, safely.**

| Born | Size | Versions | Now |
|---|---|---|---|
| On or before 21 Nov 2026 (earliest dated record that names it) | 53 lines at first, 66 at most | Undated, 1.1.0 (never installed), 1.2.0, 1.2.1 | On at 25 Nov 2026 as 1.2.1. Later state not recorded |

## How it works

```text
task with several known local steps
 │
 ▼
send all reads and searches in one message
 │
 ▼
group steps that do not depend on each other
 ├─ short: run in one line
 └─ long: write a new script and run it, same message
 │
 ▼
stop on first error (or run all checks and record each)
 │
 ▼
read the result
 ├─ hard to undo, and allowed: its own separate call
 └─ needs the owner's word: stop and list it
```

## The numbers

A "round trip" is one model turn that uses tools and waits for the answer. How busy the PC was is not recorded for any row.

| What | Before or without | After or with |
|---|---|---|
| Haiku reading task, with a reading sentence added | 9 round trips | 2 round trips |
| Sonnet, everyday tasks, with the batching line | About 2 round trips | About 2 round trips |
| Many-files job: read a helper's code, or write own script (models not stated) | 9 round trips (read code) | 4 round trips (own script) |
| Four-tier run: Opus, Sonnet, Fable | Not recorded | 3, 3 and 5 round trips |
| Helper script: reuse one worker pool, 96 made-up pages (median) | 0.821 s | 0.149 s |
| Helper script: long heavy job, pool per role or one shared | 10.123 s (per role) | 10.230 s (shared) |

How often the skill itself was used:

- A review on 23 Nov 2026 found one direct call of the skill, on 22 Nov 2026.
- No other chat called it by name.
- The review judged that the rule mostly reaches chats through the owner's instruction page, not the skill.
- So changing the skill alone may have limited effect.

## How it was tested

**1. Reading sentence and batching line, November 2026**
- **Tested on:** a Haiku reading task (five files) and Sonnet everyday tasks
- **Against:** the same work without the added line
- **Run by:** Haiku and Sonnet
- **Judged by:** number of round trips
- **Result:** Haiku went from 9 to 2. Sonnet took about 2 either way
- **Falls short:** not re-run, run records not found, number of runs not given. Does not show time or cost saved
- **Verdict:** thin
- **Source:** history file `batch-local-work.md`, lines 128 and 129

**2. Two round-trip checks on earlier runs, November 2026**
- **Tested on:** a many-files job (21 Nov), and a live four-tier workflow
- **Against:** own script against reading a helper's code. The four-tier run had nothing to compare with
- **Run by:** Opus, Sonnet and Fable in the four-tier run. Not stated for the other
- **Judged by:** number of round trips
- **Result:** 4 against 9. The four-tier run took 3, 3 and 5
- **Falls short:** not re-run. The four-tier run used earlier wording. Neither shows the whole page helps
- **Verdict:** can't tell
- **Source:** same history file, lines 127 and 136

**3. Worker pool timing (helper script), November 2026**
- **Tested on:** 96 made-up pages, and a long job that was heavy on the processor
- **Against:** no pool reuse, and a separate pool for each role
- **Run by:** the long job was a Codex run; not recorded for the 96 pages
- **Judged by:** seconds
- **Result:** reuse was about 5.5 times faster on the 96 pages. A shared pool was no faster on the long job
- **Falls short:** not re-run, and measured by the tool the script came from. A pool saves start-up time, not computing time
- **Verdict:** thin
- **Source:** same history file, lines 146 and 147; review defect D6

**4. Version 1.2.0 test script, 23 Nov 2026**
- **Tested on:** the skill's files and wording
- **Against:** the older 1.1.0 text, which some checks had to fail
- **Run by:** a script, no model
- **Judged by:** pass or fail, including whether file copies match
- **Result:** not recorded
- **Falls short:** does not measure speed or round trips
- **Verdict:** can't tell
- **Source:** record 4703

**5. List of requests that should or should not load it, 23 Nov 2026**
- **Tested on:** 21 written requests (10 should load it, 11 should not)
- **Against:** the other skills on offer
- **Run by:** not run against a live chat
- **Judged by:** whether the right skill loads
- **Result:** none. Two requests also fit another skill on paper
- **Falls short:** shows nothing about real loading
- **Verdict:** can't tell
- **Source:** record 1796

## Where it broke

No failure on record.

A review on 23 Nov 2026 found faults in the wording, such as unclear stop rules. These were not recorded as failures in use.

## Worth keeping

- Send all known reads and checks in one message.
- Wait for the result before any step that depends on it.
- Give hard-to-undo steps their own call, and stop if they need the owner's word.

---

## The full record

### Every copy on record

| Number | First seen | Lines |
|---:|---|---:|
| 1902 | 2026-11-24 | 53 |
| 1868 | 2026-11-24 | 62 |
| 1852 | 2026-11-24 | 64 |
| 1875 | 2026-11-24 | 64 |
| 1840 | 2026-11-24 | 64 |
| 1797 | 2026-11-24 | 66 |
| 1799 | 2026-11-24 | 64 |
| 1800 | 2026-11-24 | 64 |
| 1801 | 2026-11-24 | 63 |
| 1802 | 2026-11-24 | 64 |
| 1803 | 2026-11-24 | 64 |
| 1804 | 2026-11-24 | 64 |
| 1805 | 2026-11-24 | 64 |
| 1806 | 2026-11-24 | 63 |
| 1807 | 2026-11-24 | 64 |

### Every line about it in the records: 13

- **2026-11-21** · built · Claude's batching entry point was the global skill `batch-local-work`, with a short rule in the user CLAUDE.md.
- **?** · built · `batch-reads` 1.0.3 says it is not for one project's chats because `batch-local-work` does that job.
- **2026-11-24** · built · `batch-local-work` tells a chat and workflow workers to do local shell work in as few round trips as possible.
- **2026-11-24** · learned · `batch-local-work` was narrowed so that it is not for committing, pushing or opening pull requests.
- **?** · built · `batch-local-work` 1.2.0 was installed.
- **2026-11-25** · built · `batch-local-work` v1.2.1 grouped known shell steps into few calls, stopped on the first error and kept hard-to-undo steps separate.
- **2026-11-25** · built · `batch-local-work` was live on 25 November.
- **?** · built · The batch-local-work skill v1.2.1 set batching rules: fewest round trips, stop on first error, hard-to-undo steps in their own call.
- **2026-11-21** · found on the second read · No change for the helper had been made to Codex's AGENTS.md or the `batch-local-work` skill.
- **?** · found on the second read · The batch-local-work skill holds the Claude-side rules for both batching and reserved steps.
- **2026-11-23** · found on the second read · Three batching rules overlap: the batch-local-work skill, the `boost-task-helper:batch-reads` plugin skill and the instruction page's Batching paragraph.
- **2026-11-21** · found on the second read · The batch-local-work skill is outside the lane fingerprint, while the user CLAUDE.md is inside it.
- **2026-12-31** · found on the second read · Guidance on grouping work into few calls is in Prefetch's `batch-local-work.md` reference.
