# `lane.py`

**It reads a project once, keeps it in memory, and answers questions about it.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 5 Dec 2026 | Lines not recorded | Count not recorded | In use (Frontier Loadout 1.2.0) |

## How it works

```text
project folder
   │
   ▼
open ► read new or changed files ► save copy outside project
   │
   ▼
held in memory ◄─ changed files are read again when asked
   ├─ ask  (plain words) ───► nearest places and their lines
   ├─ find (exact text) ────► every line it is on
   ├─ read (file and lines) ► those lines
   ├─ status ───────────────► how far loading is
   └─ close, or 45 quiet minutes ► memory let go
Search by meaning is added only if its extras are installed
```

## The numbers

These come from records of the 5 December design or the releases after it. It had commands such as `changed` and `check`, which are not in the top part of today's code.

| What | Before or without | After or with |
|---|---|---|
| Time to check 57 picks (machine not recorded) | Not recorded | 0.6 seconds |
| `changed` with 200 edited files (machine and run count not recorded) | Not recorded | 1.97 seconds, of which 1.9 was re-reading |
| Reader lines confirmed before judging (conditions not recorded) | 235 lines given | 202 confirmed |

## How it was tested

**1. Real run on a scratch copy, about 5 December 2026**
- **Tested on:** a copy with one added file, one changed file and some findings to check
- **Against:** known true and false findings
- **Run by:** built by one bare agent and confirmed by a second; Claude Fable 5.2 is co-author of the commit
- **Judged by:** changes seen, true findings confirmed, false ones rejected
- **Result:** saw both file changes, confirmed 6 true findings, rejected 1 false one. The record also says 20 tests passed
- **Falls short:** very small. The checker repeated only the count-only part. It does not show a job got better
- **Verdict:** thin
- **Source:** commit fe6c5531; lessons "Prefetch lane, holder and bridge" and "lane.py for big runs"

**2. Checking reader lines in an orientation run, date not recorded**
- **Tested on:** 235 lines from readers
- **Against:** nothing
- **Run by:** agent or model not recorded
- **Judged by:** number of lines confirmed
- **Result:** 202 confirmed before judges saw them. The run cost US$1.29 (dollar type assumed)
- **Falls short:** does not say whether the other 33 were wrong, or what happens without the check
- **Verdict:** can't tell
- **Source:** lesson "lane.py run manager"

**3. Speed timings, date not recorded**
- **Tested on:** 57 picks, and a project with 200 edited files
- **Against:** nothing
- **Run by:** a script for the 57 picks; not recorded for the 200 files
- **Judged by:** seconds
- **Result:** see the table above. Machines not recorded
- **Falls short:** shows speed only, not whether answers were better
- **Verdict:** can't tell
- **Source:** `references/live-directory.md` line 91; `CHANGELOG.md` line 130

**4. Today's automatic tests, date not recorded**
- **Tested on:** a made-up three-file shop project, on Linux and Windows
- **Against:** expected output
- **Run by:** a script, with stand-in models
- **Judged by:** pass or fail
- **Result:** covers open, ask, find, read, close, moving a held folder, output size and the hooks. Pass results for this run are not recorded
- **Falls short:** the real search models are not used
- **Verdict:** only shows that it runs
- **Source:** the automatic tests that run it

**5. Release checks, 23 December 2026**
- **Tested on:** the whole Prefetch plugin, not just this script
- **Against:** expected output
- **Run by:** the test suite, plus a second reader (model not recorded)
- **Judged by:** pass or fail, and review findings
- **Result:** on Windows, 743 passed and 3 skipped
- **Falls short:** not run on Linux or macOS
- **Verdict:** only shows that it runs
- **Source:** pull request Datasets-Frontier-Prefetch #6

## Where it broke

- By 7 Dec 2026: crashed on some unusual file names. Fixed.
- By 22 Dec 2026: a failed `open` could leave its background holder running. Fixed.
- By 23 Dec 2026: an interrupted `open` could not be closed. Fixed.
- By 25 Dec 2026: a leftover holder note had to be removed by hand. Fixed.
- 28 Dec 2026: `close --page` could write over any file, including project files. Fixed.
- 28 Dec 2026: `close` could stop a holder its own `open` had not started. Fixed.
- 28 Dec 2026: `close` did not say which wait had run out. Fixed.

## Worth keeping

Hold the project once, then ask it many times. Reach for it on big jobs with repeated questions.
No record measures how much this helps, or how good the search by meaning is.

---

## The full record

- **The code:** [`lane.py`](../../../plugins/frontier-loadout/scripts/lane.py)
- **Every change to it:** `git log --follow -- plugins/frontier-loadout/scripts/lane.py`
- **Its tests:** [`tests/test_it_works.py`](../../../tests/test_it_works.py), which use a stand-in for the models
