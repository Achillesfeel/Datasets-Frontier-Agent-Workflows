# `frontier_capacity.py`

**It suggests how many processes to run for CPU-heavy work.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-11-20 (first seen) | 126 lines at first and at most; 18 on 2026-12-31 | 2 on record | `stage.py width` does the job; this old name still calls it |

## How it works

```text
Then (126 lines): all the code was in this file

Now (18 lines):
 you, or an older caller   (--jobs N is optional)
   │
   ▼
 frontier_capacity.py ─► stage.py (must sit beside it)
                           │
                           ├─ count the CPUs
                           ├─ check limits (Windows or Linux)
                           └─ suggest a width
                           │
                           ▼
                         one JSON line
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

No failure on record.

## Worth keeping

- The useful part: it checks the CPU limits on the job, then suggests a width. Reach for it with a batch of independent CPU jobs.
- Related, not a test of this script: 8 fixed workers beat 4 (16 CPU jobs, one 16-thread laptop on AC power, November 2026, 3 pairs per app).
- Median times there went from about 2.0 s to 1.6–1.7 s. Whether this script's suggestion helps is not recorded.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-31 | born | 18 | Only version: thin alias calling stage.py's width_main, restored with command staging. |

### Every version on record: 2

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 1854 | 2026-11-25 | 126 | private original |
| 2429 | 2026-12-31 | 18 | `git show 4f352951c1:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/frontier_capacity.py` |

### What the old guides said about it: 5 lines

Commands here are the old ones, kept to read.

- **procedure:** One script for many files; Python process pool (`LocalProcessPool`, 1–8 workers or "auto" with job_count, spawn) for many short CPU jobs; frontier_capacity.py reads CPU limits, prints one JSON line, `--jobs N`; both from frontier-boost 0.2.0, MIT (batch-local-work.md, number 4674)
- **branch:** The scripts split off from Claude Boost's `local-work` skill (MIT). They are byte-identical to the `frontier-boost` 0.2.0 plugin copies, are not under git and carry no version (23 Nov 2026). (REVIEW-batch-local-work.md, number 1808)
- **procedure:** See what `"auto"` would pick: `python -I -B "frontier_capacity.py" --jobs 6`; it only reads CPU limits and prints one line of JSON (226f4813__worker-pool.md, number 1856)
- **procedure:** From skills/local-work/scripts run `python -I -B frontier_capacity.py --jobs 6` in the same job context; prints the selected width and counts used, read-only (README.md, number 6596)
- **rule:** Windows uses process affinity and default CPU-set counts; Linux also affinity and visible cgroup quotas; others Python's CPU counts; point-in-time, ignoring memory, thermals and competing apps, so use fewer workers for memory-heavy jobs or concurrent pools (README.md, number 6596)
