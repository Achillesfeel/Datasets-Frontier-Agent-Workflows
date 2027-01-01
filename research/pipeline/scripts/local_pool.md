# `local_pool.py`

**An old name that passes you to a reusable set of Python workers, now kept in `stage.py`.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-11-21 | 81 lines at first and at most; 13 now | 2 | A pass-through; `stage.py` does the job |

## How it works

```text
Old caller asks for local_pool
  │
  ▼
local_pool.py (13 lines) ──► stage.py: LocalProcessPool

The pool as first written (81 lines):
Groups of jobs + worker count (1 to 8, or "auto"; usual 4)
  │
  ▼
Start one set of workers
  ├─ hold at most 2 jobs per worker in the queue
  └─ use the same workers for every group
  │
  ▼
Results come out group by group, in the order sent
```

## The numbers

All from one Intel i7-13620H laptop on mains power, November 2026. How busy it was is not recorded. These were earlier builds, so the exact pool code tested is not recorded.

| What | Before or without | After or with |
|---|---|---|
| Reusing one pool, 96 made-up pages (median) | 0.821 s | 0.149 s (about 5.5 times faster; 20 Nov 2026 speed review gives 5.5–6.7 times) |
| Shared pool against a pool per role, long heavy job, Codex | 10.123 s | 10.230 s (no gain) |
| 4 against 8 workers, 16 jobs, Claude Code (median) | 2.006 s | 1.709 s |
| 4 against 8 workers, 16 jobs, Codex (median) | 2.014 s | 1.622 s |

## How it was tested

**1. Reusing one pool, November 2026**
- **Tested on:** 96 made-up pages
- **Against:** the run without one reused pool (exact setup not recorded)
- **Run by:** a script, no model
- **Judged by:** median seconds
- **Result:** 0.821 s down to 0.149 s on the laptop above. The 20 Nov 2026 speed review gives reusing one pool as 5.5–6.7 times faster. The conditions behind the 6.7 figure are not recorded
- **Falls short:** made-up pages, one PC, not re-run. Number of repeats not recorded
- **Verdict:** thin
- **Source:** Claude Boost performance page, line 32; `batch-local-work.md`, line 146; Claude Boost speed review, 20 Nov 2026

**2. Shared pool on a long heavy job, November 2026**
- **Tested on:** a sustained CPU-heavy job in Codex
- **Against:** a separate pool for each role
- **Run by:** a script, no model
- **Judged by:** seconds taken
- **Result:** 10.123 s per role, 10.230 s shared, on the same laptop
- **Falls short:** repeats and job size not recorded
- **Verdict:** can't tell. It shows no gain in this one case
- **Source:** Claude Boost performance page, line 32

**3. 4 against 8 workers, November 2026**
- **Tested on:** 16 separate CPU jobs, with matched inputs
- **Against:** 4 workers
- **Run by:** a script, no model, started through Claude Code and Codex
- **Judged by:** median seconds until all results came back, including start-up
- **Result:** 8 won all 3 pairs in each. Typical saving within pairs was 14.8% (Claude Code) and 17.1% (Codex). All 16 answers were checked
- **Falls short:** only 3 pairs each, one PC. Tests the worker count, not this file
- **Verdict:** thin
- **Source:** Claude Boost performance page, lines 25 and 30

No test of the 13-line pass-through is on record.

## Where it broke

No failure on record.

## Worth keeping

Reusing one set of workers was the part linked to the big gain.
Reach for it with many short, separate CPU jobs. A long heavy job showed no gain.
New code can import `LocalProcessPool` straight from `stage.py`.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-31 | born | 13 | Brought back as a shim re-exporting LocalProcessPool from stage.py; no command line |

### Every version on record: 2

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 1855 | 2026-11-21 | 81 | private original |
| 2430 | 2026-12-31 | 13 | `git show 4f352951c1:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/local_pool.py` |

### What the old guides said about it: 16 lines

Commands here are the old ones, kept to read.

- **procedure:** One script for many files; Python process pool (`LocalProcessPool`, 1–8 workers or "auto" with job_count, spawn) for many short CPU jobs; frontier_capacity.py reads CPU limits, prints one JSON line, `--jobs N`; both from frontier-boost 0.2.0, MIT (batch-local-work.md, number 4674)
- **rule:** Use 2–3 workers when 4 agents run at once on this PC's 16 threads; pool risks: leftover state, stale code, bad worker, cancelling (batch-local-work.md, number 4674)
- **rule:** Skip the pool when there are zero jobs (`if files:`), because `LocalProcessPool("auto", job_count=0)` raises `ValueError`. (REVIEW-batch-local-work.md, number 1808)
- **rule:** A reused pool saves start-up time, not computing time. (REVIEW-batch-local-work.md, number 1808)
- **number:** Pool reuse was 5.5× faster (0.821 s to 0.149 s) on 96 synthetic pages. The claimed upper figure of 6.7× was not found. (REVIEW-batch-local-work.md, number 1808)
- **number:** On a long CPU-heavy job in a Codex run, one shared pool was no faster than per-role pools: 10.230 s shared, 10.123 s per-role. (REVIEW-batch-local-work.md, number 1808)
- **branch:** The scripts split off from Claude Boost's `local-work` skill (MIT). They are byte-identical to the `frontier-boost` 0.2.0 plugin copies, are not under git and carry no version (23 Nov 2026). (REVIEW-batch-local-work.md, number 1808)
- **rule:** Use a persistent worker pool for many short jobs: it saves Python start-up time, not computing time (226f4813__worker-pool.md, number 1856)
- **number:** Reusing one pool for 96 synthetic (small) pages: median 0.821 → 0.149 s, about 5.5× faster (Claude Boost `docs/performance-history.md`, line 51) (226f4813__worker-pool.md, number 1856)
- **number:** Long CPU-heavy job (Codex run): shared pool 10.230 s against per-role pools 10.123 s, no faster (226f4813__worker-pool.md, number 1856)
- **number:** Reusing a pool measured 5.5–6.7× faster than a new process per job on this PC (Claude Boost, 19 Nov 2026) (e4db8da9__worker-pool.md, number 4683)
- **procedure:** Add the `batch-local-work` skill's `resources` folder to `sys.path`; `from local_pool import LocalProcessPool`; define the job function at top level; under `if __name__ == "__main__":` and only `if files:`, `with LocalProcessPool("auto", job_count=len(files)) as pool:` then `for results in pool.map_groups(check, [files]):` (226f4813__worker-pool.md, number 1903)
- **rule:** 1 to 8 workers, or `"auto"` with `job_count`, sized from CPU limits by `frontier_capacity.py`; use 2–3 inside a workflow with several agents running at once; skip the pool with no jobs, since `"auto"` with `job_count=0` raises an error (226f4813__worker-pool.md, number 1903)
- **rule:** Leftover state (cwd, environment, globals) carries between jobs: pass everything as arguments. Stale code: restart after editing. A crash or leak hits later jobs: check every result, use fewer workers for memory-heavy jobs. One job can't be cancelled cleanly: set timeouts and stop the whole pool if one hangs (226f4813__worker-pool.md, number 1903)
- **branch:** `local_pool.py` and `frontier_capacity.py` were taken from Claude Boost's companion plugin (`frontier-boost` 0.2.0, byte-identical on 23 Nov 2026) into `batch-local-work` (226f4813__worker-pool.md, number 1903)
- **procedure:** Import LocalProcessPool, open one pool per authorized job, feed logical groups via map_groups(function, groups) with an importable top-level function and main guard (auto: LocalProcessPool("auto", job_count=n)); results keep group and input order; stay within one workspace and permission context; workers write independent outputs, one coordinator publishes each report (SKILL.md, number 6596)
