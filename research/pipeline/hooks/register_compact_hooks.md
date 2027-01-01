# `register-compact-hooks.py`

**A helper, not a hook: it adds the after-compaction hook to Claude's settings files.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 3 Dec 2026 | 87 lines | 1 (number 4098) | Retired, removed as dead |

## How it works

```text
settings.json files
        │
        ├─► with --check: writes nothing
        ▼
back up each file
        │
        ▼
register compact-reorient.ps1
(SessionStart │ matcher "compact" │ 30 s timeout)
```

## The numbers

No measurement on record.

## How it was tested

**1. Registration tests, date not recorded**
- **Tested on:** registering the hook
- **Against:** not recorded
- **Run by:** not recorded
- **Judged by:** tests passed
- **Result:** 13 of 13 passed; conditions not recorded
- **Falls short:** does not show that the hook it registers helps
- **Verdict:** only shows that it runs
- **Source:** number 4098; added in commit 6f441e87

## Where it broke

No failure on record.

It was removed on the owner's word (8 Dec 2026), along with the compaction hook, which was installed on no login. It remains in git history (commit 68b3d0c2, 11 Dec).

## Worth keeping

Backing up each settings file first, and a `--check` mode that writes nothing. Reach for these when a script edits settings.

---

## The full record

**register-compact-hooks.py is not a hook but a helper** that registers the compaction hook `compact-reorient.ps1` (SessionStart, matcher "compact", 30 s timeout) in `settings.json` files, backing each one up first; `--check` writes nothing (number 4098).
It was added on 3 Dec 2026 (commit 6f441e87), and its registration tests passed 13 of 13; it is the first, best and last version (number 4098).
It was removed as dead on the owner's word to remove the dead list too (8 Dec 2026), with the compaction hook, which was installed on no login; it remains in git history (commit 68b3d0c2, 11 Dec).
