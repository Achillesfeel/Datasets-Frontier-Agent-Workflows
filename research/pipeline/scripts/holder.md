# `holder.py`

**Keeps a folder's index in memory, so many questions get fast answers.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 4 Dec 2026 | 355 lines at first, at most 1,114 | 14 | On. Its home today is `lane.py` |

## How it works

```text
saved index on disk
   │
   ▼
holder.py ── loads it into memory, writes a "live" notice
   │
   ├─ every 300 s or when asked ─► re-read changed files only
   │                               save new pieces to disk
   ├─ card idle for 30 s ────────► free the graphics card
   │
question ─► bridge.py ─► holder.py ─► checks the file ─► answer

"keep" mode: unexpected stop ─► start again
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| 12 questions, 58 files, 3 repeats (plain word search: 0.15 s) | 4.8 s, loading again | 1.2 s, held |
| Two batches, counting the 5.5 s to open (worked out from medians) | 9.6 s cold | 7.96 s held |
| Agents on 3 questions, about 100 MB of code, one run each: time | 179 s | 127 s |
| Same run: data read | 403 MB | 59 MB |
| Same run: file reads | 34,753 | 4,142 |
| Load a large tree, one laptop, once | not compared | 8 s, 816 MB of memory |
| Come back after a hard kill, once | not compared | 10 s |
| Fetch lines of a file, once | not compared | 0.13 s |
| Reload the graphics card, quiet PC / busy PC | not compared | 0.35 s / 1.7 s |

## How it was tested

**1. Agents sharing a warm index, recorded 31 Dec 2026**
- **Tested on:** three questions about about 100 MB of game engine code
- **Against:** a fresh reader for each question
- **Run by:** agents; model not recorded
- **Judged by:** time, data read, file reads, two blind markers
- **Result:** faster and far less reading, but the markers scored the warm answers **lower**
- **Falls short:** one run each. Building the index took 382 s. The record says it pays off after about 22 jobs, but does not show the working. A separate claim that holding halves tool calls has no figures.
- **Verdict:** thin
- **Source:** `docs/proof.md`

**2. Held against loading again, recorded 31 Dec 2026**
- **Tested on:** 12 questions over 58 files, Prefetch 1.9.0, 3 repeats
- **Against:** loading again each time, and plain word search
- **Run by:** not recorded
- **Judged by:** seconds and hits
- **Result:** held took 1.2 s against 4.8 s. Hits were 10/12 and 11/12. Word search was faster still on this small project.
- **Falls short:** small project only. Opening cost 5.5 s. With that counted, two batches took 7.96 s against 9.6 s, and keywords still won.
- **Verdict:** thin
- **Source:** `docs/evidence.md` lines 70 and 72; `docs/proof.md`

**3. Graphics card release, 4 Dec 2026**
- **Tested on:** an RTX 5050 with a small model (bge-small)
- **Against:** holding the card
- **Run by:** not recorded
- **Judged by:** reload time and card memory
- **Result:** reload 0.35 s (middle of 4 tries). Holding uses 257 MB of card memory. A busy PC took 1.7 s to reload.
- **Falls short:** shows the cost of releasing, not a gain in real work
- **Verdict:** thin
- **Source:** commit `5aec4ae6`; pull request prefetch #9

**4. Large tree, date not recorded**
- **Tested on:** one laptop. The guide says a 320,000-file tree; a lesson note says 162,591 files were loaded.
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** load time, memory, restart time, line fetch time
- **Result:** 8 s, 816 MB, 10 s, 0.13 s
- **Falls short:** measured once. A live relay test with agents shows no result.
- **Verdict:** only shows that it runs
- **Source:** `live-directory.md` lines 258 and 259; lesson record

**5. Code tests, 4 to 28 Dec 2026**
- **Tested on:** the plugin's scripts, including this one
- **Against:** on 28 Dec, the proof set was also run on the close-page fix alone, where it failed, and on this change, where it passed (each watched twice)
- **Run by:** test scripts; a second independent reviewer on 28 Dec
- **Judged by:** pass or fail
- **Result:** 114 offline tests (4 Dec). 1,129 passed and 5 skipped (28 Dec, full suite on Windows).
- **Falls short:** Windows only on 28 Dec. Other computers and logins were faked. Does not show it helps.
- **Verdict:** only shows that it runs
- **Source:** pull requests prefetch #9 and Datasets-Frontier-Prefetch #19

## Where it broke

- 4 Dec 2026: read any path asked for, including outside the folder or secret-named files. Fixed.
- 24 Dec 2026: an oversized match showed nothing. Fixed, it now shows part.
- 24 Dec 2026: the index could be lost if the drive vanished. Fixed, it is now kept.
- 28 Dec 2026: closing could stop a holder that another open had started. Fixed.
- 28 Dec 2026: tidying of old notice drafts was not limited to its own. Fixed.
- 31 Dec 2026: a restarted worker wrote cache files into the skill folder. Fixed.
- Still a limit: a same-size edit with an unchanged timestamp can slip past the file check on each answer. Only `confirm` reads the file every time.

## Worth keeping

- Load once, then re-read only changed files. Use it for many questions on the same folder.
- `confirm` reads the real file every time. Use it to check one finding.
- For a small project or only a few questions, try plain word search first.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-04 | born | 355 | Warm RAM index, changed-file re-reads, ask, find, lines, confirm, copies, keep. |
| 2026-12-04 | better | 442 | Frees idle graphics card, restarts after stalls, batches disk writes under one lock. |
| 2026-12-22 | better | 497 | Serves ranked chunks, code-first option, to the packet builder. Handles empty index. |
| 2026-12-22 | better | 646 | Caches keyword tables and word counts, batches reports; confirm now always rereads file. |
| 2026-12-23 | better | 827 | Spare vector rows end full-matrix copies; faster new-chunk dedupe; much failure handling. |
| 2026-12-23 | bloat | 1026 | Three releases of path spellings, ports, notices and shutdown edge cases; no measured speed. |
| 2026-12-24 | better | 1074 | Shows part of an oversized match instead of nothing; keeps index if drive vanishes. |
| 2026-12-28 | bloat | 1114 | Notice-file locking, open ownership words and stricter temp cleanup. |
| 2026-12-31 | same | 1114 | Restarted worker no longer writes bytecode into the skill folder. |

### Every version on record: 17

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 167 | 2026-12-04 | 442 | private original |
| 192 | 2026-12-04 | 355 | private original |
| 1485 | 2026-12-04 | 433 | private original |
| 1521 | 2026-12-04 | 414 | private original |
| 1537 | 2026-12-04 | 355 | private original |
| 3501 | 2026-12-22 | 646 | `git show 290e729b48:skills/datasets-frontier-prefetch/scripts/holder.py` |
| 3535 | 2026-12-22 | 497 | `git show 70ccd2136a:skills/datasets-frontier-prefetch/scripts/holder.py` |
| 3065 | 2026-12-23 | 1026 | `git show 78a7b077ff:skills/datasets-frontier-prefetch/scripts/holder.py` |
| 3178 | 2026-12-23 | 953 | `git show 16ac0908d4:skills/datasets-frontier-prefetch/scripts/holder.py` |
| 3256 | 2026-12-23 | 918 | `git show a49cc0d741:skills/datasets-frontier-prefetch/scripts/holder.py` |
| 3434 | 2026-12-23 | 827 | `git show b17f8a3c28:skills/datasets-frontier-prefetch/scripts/holder.py` |
| 3474 | 2026-12-23 | 737 | `git show 7a522b7c68:skills/datasets-frontier-prefetch/scripts/holder.py` |
| 3010 | 2026-12-24 | 1074 | `git show 759cb3079c:skills/datasets-frontier-prefetch/scripts/holder.py` |
| 3034 | 2026-12-24 | 1072 | `git show e721caf013:skills/datasets-frontier-prefetch/scripts/holder.py` |
| 2912 | 2026-12-28 | 1114 | `git show ea562de877:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/holder.py` |
| 2960 | 2026-12-28 | 1104 | `git show e6bd4df0bc:skills/datasets-frontier-prefetch/scripts/holder.py` |
| 2741 | 2026-12-31 | 1114 | `git show e8c0439584:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/holder.py` |

### What the old guides said about it: 27 lines

Commands here are the old ones, kept to read.

- **branch:** 1.4.0 added copy counting, a disk index held in RAM, holder and bridge (775845fd, 4 December). 1.5.0 released the idle graphics card (HISTORY.md, number 2300)
- **number:** 1.9.0 searching 58 text files from 1.7.0, 12 questions, 3 runs each. Median time, expected line at 8 kB / 24 kB: keywords 0.151 s, 9/12, 11/12; reload model and index 4.800 s, 9/12, 11/12; reuse RAM index 1.215 s, 10/12, 11/12. Opening index once 5.525 s. Two batches: 7.955 s reused, 9.600 s reloading (HISTORY.md, number 2300)
- **rule:** Worker starts with -B so a held lane writes no __pycache__ into the skill folder (HISTORY.md, number 2300)
- **number:** 1.14.0 tests, Windows: PR #18 14 new (4 controls), 1,088 passed, 5 skipped; PR #19 41 new, 1,129 passed, 5 skipped; PR #20 5 new, 1,134 passed, 5 skipped, real waits timed at 60.0 s and 5.0 s with clean retry; keeper-wait tests first ran on Linux in that PR's Ubuntu job (HISTORY.md, number 2300)
- **rule:** Use a live directory when many questions or agents need one tree: a holder keeps the text index in RAM; run commands from the skill folder (python3 on Linux or if `python` missing) (live-directory.md, number 2413)
- **rule:** A build or refresh finding no text file is refused and keeps the index (unplugged drive looks empty); if files are really gone, delete the index folder (live-directory.md, number 2413)
- **rule:** A refresh meeting a running one waits up to 240 s then runs its own, including all edits made before the call (live-directory.md, number 2413)
- **rule:** Default refresh interval 60 s for a lane, 300 s for a standalone holder; `--every 0` = manual; results can lag edits, so confirm important lines (live-directory.md, number 2413)
- **procedure:** Separately built index: `python -I -B scripts/holder.py keep project INDEX --model MODEL` in a dedicated terminal (`--every 60` to match a lane, `--count COUNT` for `copies`); `keep` restarts a dead holder; stop with `bridge.py INDEX stop`; one project and one writer per index (live-directory.md, number 2413)
- **procedure:** After a skill upgrade restart holders: lane owner closes and opens in a fresh directory; standalone: `bridge.py INDEX stop` then `holder.py keep` (live-directory.md, number 2413)
- **rule:** Loads model at start, frees GPU after 30 idle s (index stays in RAM), reloads on demand; `--gpu-idle 120` waits longer; `--gpu-idle 0` keeps it loaded (ask first on a shared computer) (live-directory.md, number 2413)
- **rule:** `status`: `holder.card` device, `holder.card_held` model loaded, `holder.last_refresh_age_seconds`, `holder.keeper_error`, `holder.card_keeper_error`; large age with error means auto refresh is failing, read lane `holder.log` (live-directory.md, number 2413)
- **number:** Model reload about 0.35 s on a quiet PC, about 1.7 s with agents and tests running; holding costs about 260 MB card memory (live-directory.md, number 2413)
- **rule:** Raise `--gpu-idle` when questions come over a minute apart on a busy PC (live-directory.md, number 2413)
- **rule:** Standalone `--card-timeout` default 60 s: an embedding running that long past 0.05 s per text means the card stalled; holder exits 3, freeing the card, and `keep` restarts from disk (live-directory.md, number 2413)
- **rule:** `--ram-mb` default 3,000 only warns once at start for a standalone holder; nothing caps RAM (check `holder.ram_mb`) (live-directory.md, number 2413)
- **rule:** `--reserve` asks Windows to lock index pieces, pin memory and keep the PC awake (not lock the project); reserves nothing on Linux/macOS, and `reserved` notes say so and name unreservable files (live-directory.md, number 2413)
- **number:** Same tree: loaded in 8 s, 816 MB RAM, back in 10 s after hard kill (live-directory.md, number 2413)
- **number:** About 5 MB RAM per 1,000 text files (copies held once); another record of about 520 MB for 150,000 files is a lower rate, run not named (live-directory.md, number 2413)
- **procedure:** Project unreachable: restore it; with `--every 0` run `bridge.py LANE/index refresh`; check `holder.last_refresh_age_seconds`; until success the old index answers, unlistable files stay indexed until known missing (live-directory.md, number 2413)
- **rule:** `cannot start: port ...`: port from `--port` is taken; exits 2 before loading and `keep` doesn't retry; omit `--port` for a free one (live-directory.md, number 2413)
- **rule:** Search, `changed`, refresh and `lines` can miss a same-size edit keeping mtime; use `confirm` or read the file (live-directory.md, number 2413)
- **rule:** `find`/`ask` read the index; a slow or failed refresh can leave old results, so check last refresh and keeper error (live-directory.md, number 2413)
- **rule:** Listens on this computer only; neither a lane nor copied job is a sandbox (live-directory.md, number 2413)
- **rule:** `LANE/index/LIVE.lock` serialises holder and close; may linger, never shows liveness, never delete it; holders/close from 1.13.2 or earlier ignore it and can write or remove the notice out of turn (live-directory.md, number 2413)
- **rule:** --model MODEL picks model on open; refresh every 60 s (--every 0 manual); search can lag edits. Standalone: `holder.py keep PROJECT INDEX --model MODEL` in a dedicated terminal, end with `bridge.py INDEX stop`; one project and one writer per index (live-directory.md, number 3529)
- **rule:** Loads model at start, frees GPU after 30 idle s (index stays in RAM), reloads on demand; --gpu-idle 120 longer, 0 keeps loaded (ask first on shared computer); status shows holder.card, holder.card_held (live-directory.md, number 3529)
