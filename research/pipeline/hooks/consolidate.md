# `consolidate.py`

**A helper for the three-weekly notes review, run by typed commands.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 5 Dec 2026 | 350 lines at first, 401 at most | 5 | Retired 28 Dec 2026. A simpler new one replaced it (name not recorded). Lessons now go to CONVENTIONS.md and FAILURES.md |

## How it works

```text
typed command (no event fires it)
  │
  ├─► gather ─┐
  ├─► status  ├─ the script starts no agent
  └─► finish ─┘

the review around it:
  chain of bare agents ──► Claude does the judging
```

## The numbers

No measurement on record.

## How it was tested

Nobody tested it, as far as the records show.

## Where it broke

- Date not recorded: the record says "It never ran to the end". Not recorded as fixed; it was retired.
- Date not recorded: with repeated or overlapping folders, `finish` could move a fresh empty file over judged notes. Fixed in the last version, first seen 22 Dec 2026 (commit dde5fb81).

## Worth keeping

- The fix: visit repeated or overlapping folders only once, so judged notes are not overwritten.
- Old code is in git history at commit d04c41c. Retired in commit dede90c1.
- The reminder, `consolidation_due.py`, is a separate file.

---

## The full record

**consolidate: not a hook but a helper** (`consolidate.py`, typed commands `gather` / `finish` / `status`, starts no agent, fires on no event) for the three-weekly notes review: a chain of bare agents, with the judging left to Claude (number 4035); the reminder `consolidation_due.py` is a separate file.
**Retired** 28 Dec 2026: the owner agreed to retire the old one because the new one is simpler and better; "It never ran to the end", and lessons now go to CONVENTIONS.md and FAILURES.md (commit dede90c1); the code is in git history at commit d04c41c.
**Where:** first number 4035; best and last number 4640, which walks repeated or overlapping roots once, so `finish` no longer moves a fresh empty file over judged notes (commit dde5fb81).
