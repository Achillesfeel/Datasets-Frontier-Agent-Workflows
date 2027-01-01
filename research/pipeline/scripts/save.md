# `save.py`

**Saves indexing progress to disk in small pieces, so a stopped build can carry on.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 4 December 2026 | 137 lines at first, 382 at most | 6 | `lane.py` does its job today (`Held.refresh`, SQLite backup) |

## How it works

```text
new chunks: hash, vector, text
 │
 ▼
hold in memory ── 4,096 rows, or the run ends ──► write shard
                                                   │
                                                   ▼
                                   temp file ► rename ► manifest
                                                   │
finished file ── waits for all its chunks ─────────┤
                                                   ▼
                                               files.jsonl
restart ► read what is on disk ► skip what is already done
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Vectors on disk after a hard kill (date and conditions not recorded) | not measured | 49,579, with matching hashes |

## How it was tested

**1. Hard kill, date not recorded**
- **Tested on:** the indexer that uses this script; the data is not recorded
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** whether the index survived, with matching hashes
- **Result:** it survived with 49,579 vectors; other conditions not recorded
- **Falls short:** does not show how much work was lost, whether a restart finished the job, or any effect on speed. The version tested is not recorded.
- **Verdict:** thin
- **Source:** lesson record "Lab folder of index tools"

The owner asked whether saving would slow indexing by holding memory. No measurement of that is on record.

## Where it broke

No failure on record.

## Worth keeping

Write each shard to a temporary name, then rename it.
Record a file as done only after all its chunks are saved.
Reach for this when a long build must survive being stopped.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-04 | born | 137 | Atomic 4,096-vector shards, file journal, chunk hashes, resume, dump at exit. |
| 2026-12-22 | better | 152 | Removals appended to the journal; shared vectors kept for reuse. |
| 2026-12-23 | better | 262 | 1.10.0 merges small shards; also adds fsync, lost-chunk repair and failure handling. |
| 2026-12-23 | bloat | 368 | 1.11.0 adds writer lock, fuller disk flushes and retries; small waiting-list speedup. |
| 2026-12-23 | same | 379 | 1.11.3 reorders startup and splits loading, replay and replace into methods. |
| 2026-12-28 | same | 382 | Only three layout lines added to the docstring. |

### Every version on record: 7

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 195 | 2026-12-04 | 137 | private original |
| 3542 | 2026-12-22 | 152 | `git show 70ccd2136a:skills/datasets-frontier-prefetch/scripts/save.py` |
| 3071 | 2026-12-23 | 379 | `git show 78a7b077ff:skills/datasets-frontier-prefetch/scripts/save.py` |
| 3265 | 2026-12-23 | 368 | `git show a49cc0d741:skills/datasets-frontier-prefetch/scripts/save.py` |
| 3443 | 2026-12-23 | 262 | `git show b17f8a3c28:skills/datasets-frontier-prefetch/scripts/save.py` |
| 3481 | 2026-12-23 | 261 | `git show 7a522b7c68:skills/datasets-frontier-prefetch/scripts/save.py` |
| 2921 | 2026-12-28 | 382 | `git show ea562de877:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/save.py` |
