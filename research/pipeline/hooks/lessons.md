# `lessons`

**A helper command that adds one dated line to a project's LESSONS.md without reading the file.**
It was built to serve the 250,000-token milestone hook (commit ae4af61a, 7 Dec).

| Born | Size | Versions | Now |
|---|---|---|---|
| 7 Dec 2026 | 82 lines at first, 139 at most | 4 | A command run by hand or by other tools; no event fires it and it has no switch |

## How it works

```text
┌───────────────────────────────┐
│ lessons.py add                │
│ win, loss, convention or      │
│ preference                    │
└───────────────┬───────────────┘
                ▼
     file lock (added 11 Dec)
                │
                ▼
  one dated line added to LESSONS.md
```

## The numbers

No measurement on record.

## How it was tested

**1. File lock test, 11 Dec 2026**
- **Tested on:** the file lock; the job used is not recorded
- **Against:** the same test failing before the lock
- **Run by:** not recorded
- **Judged by:** tests passed
- **Result:** went from failing to 4 out of 4 passing
- **Falls short:** shows the lock passes its test, not that the lessons help anyone; test conditions not recorded
- **Verdict:** proven for the lock fix only, as far as that test goes
- **Source:** number 3909, commit 595e69f2

## Where it broke

11 Dec 2026: a file locking fault, shown by a failing test; fixed with a file lock (number 3909). What harm it caused in real use is not recorded.

## Worth keeping

The file lock, which was the one working fix on record.
Use `add` to note a win, loss, convention or preference without reading the whole file.
The command's text now sends wider lessons to WORKS.md in a private record (numbers 4547, 4538).

---

## The full record

lessons.py is not a hook but a helper command: `lessons.py add` appends one dated line (win, loss, convention or preference) to a project's LESSONS.md without reading the file; it fires on no event and has no switch (number 3995).
It served the 250,000-token milestone hook (commit ae4af61a, 7 Dec); 11 Dec added a file lock, with its test going from failing to 4/4 (number 3909; commit 595e69f2); 28 and 31 Dec changed only where its text says wider lessons go, ending at WORKS.md in the private setup repository (numbers 4547, 4538).
Versions: first is number 3995; last, and the most current, is number 4538 (the packet does not rank a best); number 3909 brought the one working fix, the lock.
