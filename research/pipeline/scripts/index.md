# `index.py`

**It indexes a folder by meaning once, saves it, and redoes only what changed.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-12-04 | 235 lines at first, 588 at most | 11 | `lane.py` does its job today |

## How it works

```text
folder of text and code
 │
 ▼
scan ─► skip files whose size and modified time
        are both unchanged
 │
 ▼
cut into chunks ─► skip any exact chunk seen before
 │
 ▼
graphics card or processor turns new chunks into numbers
 │
 ▼
saved index on disk (can stop and carry on later)
 ├─ status: how far it got
 └─ query: plain words ─► best matching file lines
tune: tries settings, names the fastest for this machine
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Indexing 162,591 text files (PC not recorded) | not measured | 32 minutes, 705 MB on disk |
| Chunks needing work in that run | all chunks | 238,280 unique (26% of all) |
| Card batch setting at 256 tokens (owner's tuning) | 16,384: slower | 4,096: faster (amount not recorded) |
| Time to run `tune` (8 GB laptop card) | not measured | about 5 minutes |

## How it was tested

**1. Card batch tuning, by 2026-12-05**
- **Tested on:** the owner's graphics card; the text used is not recorded
- **Against:** other batch settings
- **Run by:** not recorded
- **Judged by:** speed
- **Result:** 4,096 beat 16,384 at 256 tokens, so it became the default
- **Falls short:** no figures on record; one machine
- **Verdict:** thin
- **Source:** `CONVENTIONS-AND-FAILURES.md` line 688; commit `8a059c0c`

**2. Large folder index, date not recorded**
- **Tested on:** 162,591 text files
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** time, unique chunks, disk space
- **Result:** 32 minutes; 26% of chunks were unique; 705 MB
- **Falls short:** no run without skipping repeats; PC and load not recorded
- **Verdict:** thin
- **Source:** `CONVENTIONS-AND-FAILURES.md` line 593

**3. Hard kill, date not recorded**
- **Tested on:** an index build that was force-stopped
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** saved data still matching
- **Result:** 49,579 vectors survived, with matching hashes
- **Falls short:** one case on record
- **Verdict:** thin
- **Source:** lesson note "Lab folder of index tools"

**4. Old release against new, 2026-12-04**
- **Tested on:** 5 jobs with known answers, 3 tries each
- **Against:** the earlier version of the whole skill
- **Run by:** fresh Sonnet agents
- **Judged by:** right answers and cost
- **Result:** both 15 out of 15; new one 7% cheaper
- **Falls short:** many things changed at once; does not isolate `index.py`
- **Verdict:** can't tell
- **Source:** pull request #45

**5. Offline code tests, 2026-12-04 and 2026-12-13**
- **Tested on:** the whole prefetch skill's code
- **Against:** expected behaviour in the tests
- **Run by:** not recorded
- **Judged by:** pass or fail
- **Result:** 114 tests reported; later 188 passed, 2 skipped
- **Falls short:** does not show it helps
- **Verdict:** only shows that it runs
- **Source:** prefetch pull request #9; pull request #73

## Where it broke

- 2026-12-04: a rebuild went by size only, so it could miss same-size edits. Fixed.
- 2026-12-05: the batch setting of 16,384 was slower than 4,096. Default changed.
- 2026-12-22: deleted files had to be made to leave the index. Fixed.

## Worth keeping

- Skipping repeated chunks: only 26% were unique in the large run.
- Redoing only changed files, with stop and carry on.
- Run `tune` before a big build on a new machine.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-04 | born | 235 | Incremental, resumable build; chunk-hash reuse; parallel reads; bottleneck meter; one-shot query. |
| 2026-12-04 | worse | 187 | Lost query and tuning flags; gained modified-time check that catches same-size edits. |
| 2026-12-05 | better | 199 | Token budget follows token limit from measured tuning; readers and meter flags return. |
| 2026-12-22 | better | 207 | Deleted files leave the index; live-held index is refused. |
| 2026-12-23 | better | 238 | Status skips heavy imports; model loads only when something changed; failures survived. |
| 2026-12-24 | bloat | 373 | Signal handling, STOP-file timestamps, refusals and error paths; no speed gained. |
| 2026-12-24 | better | 448 | tune times token limits and batch budgets on the project's own text. |
| 2026-12-31 | better | 588 | One-shot query returns with JSON, copy counts and model lookup; long code. |

### Every version on record: 14

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 168 | 2026-12-04 | 187 | private original |
| 193 | 2026-12-04 | 235 | private original |
| 1516 | 2026-12-04 | 187 | private original |
| 1518 | 2026-12-04 | 200 | private original |
| 1519 | 2026-12-04 | 245 | private original |
| 142 | 2026-12-05 | 199 | private original |
| 3536 | 2026-12-22 | 207 | `git show 70ccd2136a:skills/datasets-frontier-prefetch/scripts/index.py` |
| 3066 | 2026-12-23 | 368 | `git show 78a7b077ff:skills/datasets-frontier-prefetch/scripts/index.py` |
| 3179 | 2026-12-23 | 347 | `git show 16ac0908d4:skills/datasets-frontier-prefetch/scripts/index.py` |
| 3257 | 2026-12-23 | 290 | `git show a49cc0d741:skills/datasets-frontier-prefetch/scripts/index.py` |
| 3435 | 2026-12-23 | 238 | `git show b17f8a3c28:skills/datasets-frontier-prefetch/scripts/index.py` |
| 2913 | 2026-12-24 | 448 | `git show ea562de877:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/index.py` |
| 3011 | 2026-12-24 | 373 | `git show 759cb3079c:skills/datasets-frontier-prefetch/scripts/index.py` |
| 2418 | 2026-12-31 | 588 | `git show d951ec6451:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/index.py` |

### What the old guides said about it: 28 lines

Commands here are the old ones, kept to read.

- **branch:** A 594,922,974-byte build stopped on request after 1,186.289 s, checkpoint covered 288,881,393 bytes, excluded (evidence.md, number 2443)
- **branch:** 1.4.0 added copy counting, a disk index held in RAM, holder and bridge (775845fd, 4 December). 1.5.0 released the idle graphics card (HISTORY.md, number 2300)
- **number:** 1.9.0 searching 58 text files from 1.7.0, 12 questions, 3 runs each. Median time, expected line at 8 kB / 24 kB: keywords 0.151 s, 9/12, 11/12; reload model and index 4.800 s, 9/12, 11/12; reuse RAM index 1.215 s, 10/12, 11/12. Opening index once 5.525 s. Two batches: 7.955 s reused, 9.600 s reloading (HISTORY.md, number 2300)
- **number:** 1.10.0 removing repeated scans: reporting 5,000 identical copies in one folder fell from 7.1 s to 0.14 s. Trimming a packet with 1,000 matching tests fell from 3.6 s to 0.02 s. Fixtures and repeat counts not given (HISTORY.md, number 2300)
- **rule:** 1.9.2 (a88b837): confirmation reads the current file, because an edit preserving size and modification time was missed and old words confirmed (test_confirm_uses_disk_when_metadata_is_preserved). Search can still miss such an edit (HISTORY.md, number 2300)
- **rule:** 1.10.0: record where vectors were saved before marking a file complete, so a failed save is not lost (test_a_failed_manifest_write_is_retried_before_records_in_add_file). 1.11.0: one writer per index. 1.12.2: keep the old index when a missing drive makes the project look empty (HISTORY.md, number 2300)
- **branch:** Added and cut as unused on 4 December, so every search then needed a running holder. Back in 1.16.0, reading today's index layout (HISTORY.md, number 2300)
- **procedure:** Staged build (tune first on a new machine): repeat `python -I -B scripts/index.py build project LANE/index --model MODEL --seconds 60` until `finished`; on exit 3 make the named unlistable or unmeasurable paths readable and repeat (nothing removed); pass the same `--model` to `open` (live-directory.md, number 2413)
- **rule:** Stop with `--seconds N`, a `STOP` file in the index folder, or Ctrl-C; next build resumes (live-directory.md, number 2413)
- **rule:** `--max-tokens` default 256 (shorter is faster, finds less): 256 to map a big tree, 512 where finding exact code matters (live-directory.md, number 2413)
- **number:** One card, one small model, meaning ranking alone, 4,096 tokens/call: 128 tokens = 385 chunks/s, 30/54 bugs; 256 = 174, 35; 512 = 56, 41 (live-directory.md, number 2413)
- **procedure:** Once per machine: `python -I -B scripts/index.py tune project --model MODEL` (times 3 token limits × 4 budgets, writes nothing to project or index, saves device choice with `--device auto`); close other GPU programs (best of two passes, still skewed by busy ones) (live-directory.md, number 2413)
- **rule:** Read `worth_setting` on last line: empty means omit `--token-budget` (default within a tenth of best); else pass that limit's `fastest` number to `build --token-budget`; on CPU it tries smaller budgets down to one text/call, much slower, add `--chunks 64` (live-directory.md, number 2413)
- **number:** Takes about 5 minutes on an 8 GB laptop card (live-directory.md, number 2413)
- **rule:** Default budget 4,096 tokens/call up to 256 tokens/chunk, 8,192 above (live-directory.md, number 2413)
- **number:** 8 GB laptop card, one small model: fastest budget 128 tokens = 4,096 (385 chunks/s), 256 = 4,096 (174), 512 = 8,192 (60); the largest budget was slowest at every length (live-directory.md, number 2413)
- **rule:** `--readers N` files read at once (default 16), `--meter N` progress seconds (default 10); progress lines end with the limit `SSD`/`CPU`/`GPU`; duplicate text embedded once; saved in whole pieces of 4,096 chunks, crash loses at most one (live-directory.md, number 2413)
- **number:** In the measured build the card was the limit; the drive was 97% idle (live-directory.md, number 2413)
- **procedure:** `python -I -B scripts/index.py query LANE/index "where the upload size is checked" --top 8 --model MODEL` (no holder needed); prints score, `path:first-last`, copy count; `--json` gives `results` with `score`, `path`, `first`, `last`, `copies` (live-directory.md, number 2413)
- **rule:** For one or two questions of an unheld index, seeing scores, or checking a staged build; else hold (each query reloads vectors and model; only a holder refreshes, shows code, merges keyword ranking, answers `confirm`/`find`/`copies`); writes nothing, takes no lock; answer as old as last build (live-directory.md, number 2413)
- **rule:** Needs same packages and model as `build`, stops plainly if missing; damaged index says rebuild; without `--model` searches usual places for the model the index names; with no saved device it times and saves one (live-directory.md, number 2413)
- **number:** Same tree: 162,591 text files in 32 min, 238,280 unique chunks (26% of all), 705 MB on disk (live-directory.md, number 2413)
- **rule:** `ROOT.sha256` hashes the resolved root path, not contents (moving root needs a new index); unlabelled old indexes are for reporting only, never add the label by hand (live-directory.md, number 2413)
- **rule:** Walk skips links, junctions, inaccessible entries, names with line breaks; index also skips secret-looking names, skipped folders, `.json`/`.jsonl`/`.csv`/`.tsv`/logs, unsupported types, files over 400,000 bytes; `changed` lists all kinds; `confirm` says `not an indexed text file` (live-directory.md, number 2413)
- **rule:** Secret detection is by name, so a secret inside a source file can be indexed; source text is stored on disk and in RAM, disk copy survives close and may keep old text (live-directory.md, number 2413)
- **procedure:** Large tree: repeat `index.py build project LANE/index --model MODEL --seconds 60` until `finished`, then open with same --model (live-directory.md, number 3529)
- **rule:** changed/refresh compare size and mtime (miss same-size edit with old time; touched file may look changed); count hashes reused on matching size+time; ROOT.sha256 hashes root path not contents (moving needs new index); keep unlabelled indexes for reporting only, build new, never add label by hand (live-directory.md, number 3529)
- **rule:** Walk skips links, junctions, inaccessible entries, names with line breaks; index also skips secret names, skipped folders, unsupported types, oversized files; a secret in ordinary source can be indexed (live-directory.md, number 3529)
