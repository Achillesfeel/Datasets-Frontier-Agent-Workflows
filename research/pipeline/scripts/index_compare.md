# `index_compare.py`

**It says which files in one folder already exist in another folder or a Git copy, and lists near-copies.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 31 Dec 2026 | 1077 lines at first, and at most | 1 | `files.py --against` does one part of the job: exact copies between two folders |

## How it works

```text
Folder A + its file list (made first by count.py)
  │
  ├─► Folder B + list ─► same contents? (names ignored)
  │
  ├─► Git copy ────────► already in Git's records?
  │
  └─► near option ─────► mostly the same words? (estimate)
  │
  ▼
A verdict for each file: same, only, not decided, and so on
  │
  ▼
Report only. Compared files are not changed or deleted
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.
The near-copy option has a built-in self-check.
It checks planted copies before the scan.
This is part of the script, not a recorded test result.

## Where it broke

No failure on record.

## Worth keeping

Exact-copy check: use it to see what is already held elsewhere before clearing a folder.
Git check: by default, work never pushed does not count, and it only knows what was last fetched.
It needs file lists first. A near-copy is an estimate, not proof of a match.

---

## The full record

### Every step

| Date | Kind | Lines | What changed |
|---|---|---:|---|
| 2026-12-31 | born | 1077 | Indexed folder comparison, Git clone matching and near-copy listing in one script |

### Every version on record: 1

| Number | First seen | Lines | Read it |
|---:|---|---:|---|
| 2341 | 2026-12-31 | 1077 | `git show 291d4f97bf:plugins/prefetch/skills/datasets-frontier-prefetch/scripts/index_compare.py` |

### What the old guides said about it: 21 lines

Commands here are the old ones, kept to read.

- **procedure:** Before clearing out, merging or archiving folder A: `count.py build A WORK/index-a` and `count.py build B WORK/index-b`, then `python -I -B "${CLAUDE_SKILL_DIR}/scripts/index_compare.py" --a A WORK/index-a --b B WORK/index-b --near --out WORK/rows.tsv` (python3 on Linux/macOS; by hand, substitute the skill folder's full path); the first report line is the answer (index-compare.md, number 2337)
- **rule:** Answers which files of A have an identical copy in folder B (`--b`), are in a local Git clone (`--git`) or are nearly the same as another file (`--near`) (index-compare.md, number 2337)
- **rule:** Read-only, no model, network or fetch; never changes, deletes, moves or merges; writes only `--out`/`--near-out` files and temporary files it removes; deleting afterwards needs its own approval (index-compare.md, number 2337)
- **rule:** Works from `count.py build` indexes; keep each index outside the folder it lists; outputs may not be inside a compared folder, index or clone (index-compare.md, number 2337)
- **rule:** Exit 0 = `ALL THERE` (every A file has an identical file); 1 = `NOT ALL THERE`; 2 = `CANNOT DECIDE` or error (files unchecked or run refused) (index-compare.md, number 2337)
- **rule:** Verdicts: `same`, `crlf`, `differs`, `only`, `repeat`, `named`, `closed`, `undecided`, `unlisted` (meanings in report and `--help`); `--rows only,repeat` keeps only those rows; paths with tab, line break, control character or non-UTF-8 bytes are written as `./` plus a JSON string (index-compare.md, number 2337)
- **rule:** Compares bytes not names, so renamed copies count; `--b ROOT INDEX` repeats; A may lie inside B (a file is never its own copy); `--skip FOLDER` leaves out a folder in B about to go; to ask the reverse, swap A and B (index-compare.md, number 2337)
- **rule:** Secret-looking files are never opened, stay `closed`, so the answer is not `ALL THERE`; `--names` matches them by name and size, a hint not proof (index-compare.md, number 2337)
- **procedure:** A is re-listed after comparing; a file made since the count is `unlisted`: count A again, then compare again (index-compare.md, number 2337)
- **procedure:** Against Git: `index_compare.py --a old-copy WORK/index-a --git path/to/clone --heads`; repeat `--git` for more clones (index-compare.md, number 2337)
- **rule:** Without `--heads`, searches the whole history of remote-tracking refs as of last fetch (unpushed commits don't count); with `--heads`, files on every branch head including local, naming branch and path, default branch first; `differs` = same path holds other content (index-compare.md, number 2337)
- **rule:** `--refs pushed\|branches\|all` sets refs counted; only `pushed` says anything about a remote, as of last fetch; bare or mirror clones work with `branches` or `all` (index-compare.md, number 2337)
- **rule:** Checkout-CRLF files get `crlf` and count as missing unless `--crlf-ok`; each match is read back, `undecided` if not readable whole; a missing blob refuses the run (exit 2); a link stored in Git is not a file copy (index-compare.md, number 2337)
- **rule:** Partial clones are refused (reading could fetch); shallow clones are read, and the report says files held only by missing older commits look missing (index-compare.md, number 2337)
- **procedure:** Near-copies within A: `index_compare.py --a notes WORK/index-notes --near --near-out WORK/pairs.tsv`; with `--b`, `--near` compares A files lacking a copy against B (index-compare.md, number 2337)
- **rule:** Pairs differing only by true/false, on/off, yes/no or 0/1 come first because a flip matters; `format` pairs differ in case, punctuation or spacing; exact copies listed once (use `count.py report` for copies inside one folder) (index-compare.md, number 2337)
- **rule:** `--threshold` 0.1–0.9, default 0.5; planted copies are checked at that setting first, and if one is missed nothing is scanned (exit 2) (index-compare.md, number 2337)
- **rule:** Lines that may hold a password or token aren't printed (common words and key forms, can miss); other changed lines are, so treat the report as project text (index-compare.md, number 2337)
- **rule:** A near-copy is not a copy and doesn't change `--b` verdicts or exit code (index-compare.md, number 2337)
- **rule:** Does not see files made in B since its count (can only make a file look missing), compare empty folders, permissions or dates, follow links in A (counted only), or match Git LFS pointers or other Git-filtered files (index-compare.md, number 2337)
- **rule:** Similarity is an estimate from 64 values, so near-threshold pairs can be missed; files under 25 words pair only as `format` or true/false; near-copies cover text up to 32 MB, excluding UTF-16, package and cache folders; tens of thousands of text files can take several minutes (index-compare.md, number 2337)
