# `batch-reads`

**A page of instructions that has the agent do several GitHub and Git reads at once, using the script `gh_batch.py`.**

| Born | Size | Versions | Now |
|---|---|---|---|
| Not recorded (in use by 23 Nov 2026) | Copies of 37 and 39 lines | At least 2 (1.0.2, 1.0.3) | Retired 28 Nov 2026. `prefetch` does its job |

## How it works

```text
Agent needs several reads that do not depend on each other
  │
  ├─ local files ───────► ask for them in one tool call
  │
  ├─ known commits ─────► one local Git command
  │                         └─ missing? report it, or ask
  │                            GitHub if the task allows
  └─ GitHub reads ──────► gh_batch.py
                            ├─ checks every path first
                            ├─ up to 8 read-only requests
                            ▼
                          results in the order asked
                            ▼
                          agent checks each before using it
```

## The numbers

No measurement on record.

## How it was tested

**1. Reader behaviour tests, date not recorded**
- **Tested on:** 8 tests of order, errors, bad paths, list files and result types. The ones shown use faked GitHub replies.
- **Against:** expected outputs
- **Run by:** a script, no model
- **Judged by:** pass or fail
- **Result:** 8 of 8 passed
- **Falls short:** does not show it saves time or tokens, or that an agent follows the page
- **Verdict:** only shows that it runs
- **Source:** test output 6498, test file 1872

**2. Read-only tests, date not recorded**
- **Tested on:** 2 tests: every call is a read, and inputs shaped like writes are refused before any call
- **Against:** expected behaviour
- **Run by:** a script, no model
- **Judged by:** pass or fail
- **Result:** 2 of 2 passed
- **Falls short:** does not show it helps
- **Verdict:** only shows that it runs
- **Source:** test output 6498

## Where it broke

- 23 Nov 2026: three batching rules overlapped, including this one. Version 1.0.3 narrowed its description. A full fix was not recorded before it was retired.
- 24 Nov 2026: plain local reads and local Git requests still matched this page as well as another. The record says only the owner's setting would end that.

## Worth keeping

- The reader: read-only, several GitHub requests at once, answers in the order asked.
- A live GitHub check needs a live request. A local copy cannot show what GitHub holds.
- For batch reading now, use `prefetch`. The decision on record is not to bring this one back.

---

## The full record

### Every copy on record

| Number | First seen | Lines |
|---:|---|---:|
| 1873 | 2026-11-24 | 37 |
| 1859 | 2026-11-24 | 39 |

### Every line about it in the records: 10

- **?** · dropped · The old batch-reads helper was retired in the private Claude Boost repository.
- **?** · built · Prefetch was added on 28 Nov to replace the old batch-reads helper.
- **?** · dropped · The Claude Boost GitHub reader `batch-reads` was set off everywhere except the Boost project.
- **?** · built · `batch-reads` 1.0.3 says it is not for one project's chats because `batch-local-work` does that job.
- **2026-11-24** · fault · Plain local reads and local git requests still matched the Boost `batch-reads` skill as well.
- **2026-11-28** · built · Prefetch replaced the old batch-reads helper.
- **28 Nov** · dropped · The Boost Task Helper (batch-reads) was retired because Prefetch replaces it and it was installed nowhere.
- **2026-11-28** · dropped · The old batch-reads helper was retired to keep one name per tool.
- **2026-11-23** · found on the second read · Three batching rules overlap: the batch-local-work skill, the `boost-task-helper:batch-reads` plugin skill and the instruction page's Batching paragraph.
- **2026-11-23** · found on the second read · The overlapping `batch-reads` 1.0.2 skill file sits in the boost-personal-local plugin cache.
