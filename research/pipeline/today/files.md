# `files.py`

**Shows what fills a folder, and which files are the same.**

| Born | Size | Versions | Now |
|---|---|---|---|
| not recorded | first: not recorded; now about 73 lines | not recorded (ships in Frontier Loadout 1.2.0) | in use |

## How it works

```text
folder (and a second folder, if asked)
  │
  ▼
list files and sizes (skips .git and links)
  │
  ▼
fingerprint only files whose size has a match
  │
  ├─► one folder: size by folder, size by kind, twin files
  │
  └─► two folders: how many are in both, which are only here
                   (prints up to 200 "only here" names)
```

## The numbers

No measurement on record.

## How it was tested

**1. Finds a twin file, date not recorded**
- **Tested on:** a made-up small shop project with one file copied, on Linux and Windows
- **Against:** nothing
- **Run by:** an automatic test, with a stand-in for the models
- **Judged by:** the two matching file names show up as a pair
- **Result:** the test expects the pair to be listed; the run result is not recorded
- **Falls short:** does not check sizes or the two-folder mode. Does not show it saves time or helps anyone
- **Verdict:** only shows that it runs and spots one twin
- **Source:** automatic test `test_files_and_db`

## Where it broke

No failure on record.

## Worth keeping

Matching by content finds copies even when the names differ.
Use it to see what fills a folder, or what exists only in one of two folders.
With two folders, it prints no more than 200 of the "only here" names.
From reading the code: with two folders, empty or unreadable files show as "only here", so check those before deleting.

---

## The full record

- **The code:** [`files.py`](../../../plugins/frontier-loadout/scripts/files.py)
- **Every change to it:** `git log --follow -- plugins/frontier-loadout/scripts/files.py`
- **Its tests:** [`tests/test_it_works.py`](../../../tests/test_it_works.py), which use a stand-in for the models
