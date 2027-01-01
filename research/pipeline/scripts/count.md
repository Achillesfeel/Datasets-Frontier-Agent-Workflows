# `count.py`

**Counts every file in a folder tree and finds identical copies, with no AI model.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 4 December 2026 | 216 lines at first, at most 571 | 10 | `files.py` does its job today |

## How it works

```text
folder
  │
  ▼
list each file: path, size, date changed (links skipped)
  │
  ├─ size is unique, empty, or name looks secret ► not opened
  ▼
same size as another file
  │
  ├─ path, size and date as last time ► reuse fingerprint
  ▼
read and fingerprint (tries 1, 4, 8, 16 readers, keeps best)
  │
  ▼
saved index ► report of files and known copies
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Files fingerprinted per second, one laptop | 1 reader: 653 | 16 readers: 1,856 |
| 320,000 files, 12 GB, one laptop, measured once | not measured | Count 23 s, then 308,000 files fingerprinted in 158 s (about 3 minutes in all) |
| Share of space taken by copies, same tree | not a before and after | 61% |
| A whole drive, 2.4 million files | not measured | 41 minutes, no tokens |

These are not all from the same version of the code, or the versions are not recorded. The speed fixes of 23 December have no measurement on record.

## How it was tested

**1. 16 readers against 1, date not recorded**
- **Tested on:** fingerprinting files on one laptop
- **Against:** 1 reader
- **Run by:** a script, no model
- **Judged by:** files per second
- **Result:** 1,856 with 16 readers, 653 with 1
- **Falls short:** How busy the PC was, and the number of runs, are not recorded. It says nothing about other drives.
- **Verdict:** thin
- **Source:** plugin page `live-directory.md`, line 40

**2. A 320,000-file tree, early December 2026**
- **Tested on:** 12 GB on one laptop
- **Against:** nothing
- **Run by:** a script, no model
- **Judged by:** time taken, and share of space in copies
- **Result:** 23 s to count, 158 s to fingerprint, 61% copies
- **Falls short:** One tree, measured once. No other tool was compared. It does not show that every copy found was checked.
- **Verdict:** thin
- **Source:** `live-directory.md`, lines 225 and 256; commit 72ff07a9

**3. A whole drive, date not recorded**
- **Tested on:** 2.4 million files
- **Against:** nothing
- **Run by:** a script, no model
- **Judged by:** time taken and tokens used
- **Result:** 41 minutes, no tokens
- **Falls short:** The PC, drive size and how busy it was are not recorded.
- **Verdict:** thin
- **Source:** conventions file, line 602

**4. Odd file names in the report, 16 December 2026**
- **Tested on:** review fix F475
- **Against:** the code before the fix
- **Run by:** not recorded for the test; the commit was co-written by Claude Sonnet 5.5
- **Judged by:** test fails before, passes after
- **Result:** failed before, passed after
- **Falls short:** Covers this fault only. It does not show the tool saves time or finds all copies.
- **Verdict:** proven for this fix
- **Source:** pull request #80; commit b9cad2f8

**5. Running on Linux, 7 December 2026**
- **Tested on:** the plugin's test sets
- **Against:** nothing recorded for this script
- **Run by:** not recorded
- **Judged by:** tests passing
- **Result:** the pull request says the sets passed
- **Falls short:** No separate result for `count.py`.
- **Verdict:** only shows that it runs
- **Source:** pull request #58

## Where it broke

- 7 December 2026: crashed on a file name that was not standard text (UTF-8) on Linux. Fixed.
- 16 December 2026: the report could crash on some file names. Fixed.

## Worth keeping

- Only fingerprint files that share a size, and save each result for next time.
- Reach for this method when you need to count a big folder or find exact copies without tokens.
- "No known copy" does not prove a file is the only one. Check before deleting.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-04 | born | 216 | Resumable count, same-size-only hashing, hash reuse, auto-tuned readers, saved-index report. |
| 2026-12-05 | same | 219 | Report gained a size note for large trees. |
| 2026-12-17 | same | 227 | 12-08 and 12-17: Linux file names and UTF-8 output fixes. |
| 2026-12-22 | bloat | 289 | 12-21 and 12-22: root markers, path escaping, exclusion counts, warnings, error wrapping. |
| 2026-12-23 | better | 347 | 06:49: tuning hashes kept, faster report, finer stopping; also added build lock. |
| 2026-12-23 | better | 442 | 09:35: cloud files never downloaded; otherwise mostly stale-line, torn-write and marker safeguards. |
| 2026-12-23 | bloat | 492 | 14:43: closed-pipe handling and wide-character column padding. |
| 2026-12-23 | worse | 571 | 17:33: extra Windows stat per file (cost unmeasured), plus more safeguards. |

### Every version on record: 11

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 190 | 2026-12-04 | 216 | private original |
| 152 | 2026-12-05 | 219 | private original |
| 1280 | 2026-12-08 | 224 | private original |
| 1185 | 2026-12-16 | 227 | private original |
| 4305 | 2026-12-21 | 241 | private original |
| 3532 | 2026-12-22 | 289 | `git show 70ccd2136a:skills/datasets-frontier-prefetch/scripts/count.py` |
| 2909 | 2026-12-23 | 571 | `git show ea562de877:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/count.py` |
| 3175 | 2026-12-23 | 492 | `git show 16ac0908d4:skills/datasets-frontier-prefetch/scripts/count.py` |
| 3253 | 2026-12-23 | 442 | `git show a49cc0d741:skills/datasets-frontier-prefetch/scripts/count.py` |
| 3431 | 2026-12-23 | 347 | `git show b17f8a3c28:skills/datasets-frontier-prefetch/scripts/count.py` |
| 3473 | 2026-12-23 | 293 | `git show 7a522b7c68:skills/datasets-frontier-prefetch/scripts/count.py` |

### What the old guides said about it: 14 lines

Commands here are the old ones, kept to read.

- **branch:** 1.4.0 added copy counting, a disk index held in RAM, holder and bridge (775845fd, 4 December). 1.5.0 released the idle graphics card (HISTORY.md, number 2300)
- **rule:** Avoid searches over two minutes (whole-drive scans too slow, replaced by count.py index); a second single-thread hash of 18 GB repeated count.py's work (full-guide.md, number 2410)
- **procedure:** `python -I -B scripts/count.py build project COUNT`, then `count.py report COUNT --depth 1` (live-directory.md, number 2413)
- **rule:** Needs no model; hashes only eligible files sharing a size; counts secret-looking names without opening them (live-directory.md, number 2413)
- **rule:** `--threads auto` times 1, 4, 8, 16 readers and keeps the fastest (8 if under 2,000 files to hash); `--meter N` progress seconds; `--top N` folders listed (default 40) (live-directory.md, number 2413)
- **number:** 16 readers hashed 1,856 files/s vs 653 with one, on one laptop (live-directory.md, number 2413)
- **rule:** `--seconds N` or a `STOP` file in COUNT stops hashing; in-flight files are saved, next build resumes and removes STOP; one build per COUNT (second exits 2) (live-directory.md, number 2413)
- **rule:** "No known copy" doesn't prove uniqueness; "Has a copy outside" may be in another folder being deleted, so check copies against staying folders; a file count doesn't prove git history is held elsewhere, so look up every ref tip in a staying copy before deleting (live-directory.md, number 2413)
- **rule:** Run the count first on a large tree (free, shows what's worth reading, is the delete check); hand agents the count index; walk only with a pruned, time-limited `os.walk`, since raw deep walks time out readers and can hang a search over an hour (live-directory.md, number 2413)
- **number:** One tree of 320,000 files, 12 GB, one laptop, once: counted in 23 s, 308,000 files hashed in 158 s, 61% of space was copies (live-directory.md, number 2413)
- **number:** Separate run: whole drive of 2.4 M files counted and hashed in 41 min (live-directory.md, number 2413)
- **rule:** Hashes are reused when size and time match and describe the last count, not the current file (live-directory.md, number 2413)
- **procedure:** `count.py build project COUNT` then `count.py report COUNT --depth 1`; no model (live-directory.md, number 3529)
- **rule:** Hashes only eligible files sharing a size; counts secret-named files without opening; "No known copy" does not prove uniqueness, check files before deleting (live-directory.md, number 3529)
