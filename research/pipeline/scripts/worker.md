# `worker.py`

**It does a whole batch of file jobs in one shell call.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 19 Nov 2026 | 234 lines at first and at most (the code listing shows 235) | 1 | `batch.py` does its job (31 Dec 2026). The original was lost when Claude Boost was wiped |

## How it works

```text
task list file  or  one task
          │
          ▼
check every task has its own id
          │
          ▼
take this share of the list (if split into shards)
          │
          ▼
run jobs side by side (1 to 32, starts at 1)
  ├─ fingerprint a file      ├─ read its text
  ├─ measure compressed      ├─ search its lines
  └─ pick fields from JSON
          │
          ▼
one list of results, sorted by id ► screen or new report
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Eight dependent hash commands, pair 1 (Nov 2026, Claude Code, one Windows laptop) | 14.282 s in separate calls | 0.515 s in one call |
| Same test, pair 2 | 15.515 s in separate calls | 0.484 s in one call |

## How it was tested

**1. One call against eight, November 2026**
- **Tested on:** eight hash commands that depend on each other. The owner's script list links this result to `worker.py`; the test write-up does not name the script.
- **Against:** the same work as eight separate tool calls.
- **Run by:** scripts did the timing, started through Claude Code. No model wrote or judged the timings.
- **Judged by:** seconds from the first call to the last result.
- **Result:** about 30 times quicker, on one Intel i7-13620H Windows laptop on AC power.
- **Falls short:** only two pairs, on one PC. Nearly all the saving is the wait between calls, so it depends on how many calls you would have made. It does not measure answer quality or a model's thinking time.
- **Verdict:** thin. The gain was large both times, but the sample is small.
- **Source:** Claude Boost performance page, line 32; proof page `docs/proof.md`; speed review, 20 Nov 2026.

## Where it broke

No failure on record.

## Worth keeping

Put many small file jobs into one call.
Reach for it when you would otherwise make several tool calls one after another.
Today, use `batch.py`.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|

### Every version on record: 1

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 6574 | 2026-11-20 | 235 | private original |

### What the old guides said about it: 12 lines

Commands here are the old ones, kept to read.

- **number:** Batching short local calls and sharing a worker pool gave clear gains in recorded workloads; scheduler exposure verified in selected Windows trials with mixed elapsed-time changes; keep results tied to workload and edition (RESUME.md, number 6534)
- **number:** 8 matched workers: 99,531,364 of 101,766,482 input tokens from cache (incl. writes); no savings control; 1 of 9 lacked counts (evidence.md, number 2443)
- **number:** Call about 10 s with 1–2 workers, 22 s with 11–20, 48 s above 20 (evidence.md, number 2443)
- **number:** Median 0.821 s to 0.149 s over 96 pages (batch-local-work.md, number 4674)
- **rule:** Skip the pool with no jobs: `LocalProcessPool("auto", job_count=0)` raises ValueError; example checks `if files:` (de8dbda7__REVIEW-batch-local-work.md, number 4676)
- **number:** Pool reuse 5.5× (0.821 to 0.149 s, 96 synthetic pages); claimed 6.7× not found; long CPU-heavy Codex job: shared pool 10.230 s vs per-role 10.123 s, so pools save start-up, not compute (Claude Boost source/public/docs/performance-history.md line 51) (de8dbda7__REVIEW-batch-local-work.md, number 4676)
- **procedure:** Put in every worker prompt: "Work in as few round trips as you can. Reading: send every Read, Grep and Glob you need together in one message, never one file per turn, or read several files with one shell command. Shell: run the steps you already know in one call (write a script and run it in the same message when it is more than one line), and stop on the first error. A delete, push or other step that is hard to undo is never chained onto another command, not even with &&: run it as its own call after you have read the result it depends on." Compare saved workflow copies word for word (batch-local-work.md, number 2427)
- **number:** Reported November 2026, unverified: four-tier run with earlier "Shell work" line, round trips Opus challenger 3, Sonnet builder 3, Fable reviewer 5, Haiku reader 9 (five files singly). With reading sentence Haiku took 2. Sonnet ~2 with or without. Cheaper workers gained most (batch-local-work.md, number 2427)
- **rule:** --jobs sets I/O threads, separate from the process pool width (README.md, number 6596)
- **procedure:** Write a UTF-8 manifest in the job workspace, e.g. {"tasks":[{"id":"original","op":"sha256","path":"input one.txt"},{"id":"errors","op":"search","path":"build.log","query":"ERROR"}]} (relative paths resolve beside it); run with Python 3.10+: `python -I -B "/absolute/path/to/scripts/worker.py" --manifest "batch.json" --jobs 4`; check exit status and match results by task ID (SKILL.md, number 6596)
- **rule:** Operations: sha256, search (literal, case-sensitive), text (UTF-8), json_fields (takes a fields array), zlib (compressed size and digest) (SKILL.md, number 6593)
- **rule:** --output publishes a new file only after every task succeeds, refuses an existing destination and needs hard-link support; with stdout a failed batch may hold partial successes; re-read a changing input before a consequential edit (SKILL.md, number 6593)
