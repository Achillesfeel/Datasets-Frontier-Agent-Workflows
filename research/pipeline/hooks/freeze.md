# `freeze`

**An installer (`install_freeze.py`) for a hook that refused AI edits to files in skills folders.**

| Born | Size | Versions | Now |
|---|---|---|---|
| Not recorded | Not recorded | Not recorded | Retired. Sources removed 2026-12-11 |

## How it works

```text
install_freeze.py  (options: --check, --remove)
 ├► copies skill_freeze.py ► shared hooks folder
 │                           as skill-freeze.py
 └► adds hook to settings.json (4 accounts, with backup)

AI tries Write, Edit or NotebookEdit
 │
 ▼
skill-freeze hook (before the tool runs)
 ├─ switch "skill-freeze": "off" ► freeze not applied
 └─ file under a skills folder ──► edit refused
```

The hook's own code and message were not available for this page.

## The numbers

No measurement on record.

## How it was tested

**1. Build checks, date not recorded**
- **Tested on:** the freeze build. What each check covered is not recorded
- **Against:** not recorded
- **Run by:** not recorded
- **Judged by:** checks passing
- **Result:** 49 checks passed. Conditions not recorded
- **Falls short:** does not show the freeze helped. It cannot catch shell writes, links, short path names or edits made outside Claude Code
- **Verdict:** only shows that it runs
- **Source:** number 3943 is linked to the build and its off switch

## Where it broke

Date not recorded: went live at 3:54 pm and was removed by 4:28 pm at the owner's request. The exact fault is not recorded.

## Worth keeping

The lesson on record: "No skill freeze, no self-editing skills".
To trace it: numbers 4047 (first) and 3943 (last, only renames two accounts), and removal commit 68b3d0c2.

---

## The full record

**freeze: not a hook but the installer, `install_freeze.py`, for the skill-freeze hook (PreToolUse on Write|Edit|NotebookEdit, refuses edits under skills folders); first number 4047, last number 3943, which only renames two logins; the hook's own code and message are not in the packet.**
It copies `skill_freeze.py` to the shared hooks folder as `skill-freeze.py` and adds the entry to four logins' `settings.json`, with a backup, `--check`, `--remove` and a `"skill-freeze": "off"` switch (number 3943); built and passed 49 checks, it cannot catch shell writes, links, short path names or edits outside Claude Code.
It went live at 3:54 pm and the owner had it removed by 4:28 pm (date not given); the lesson is "No skill freeze, no self-editing skills". Its sources were removed as a retired hook on 2026-12-11 (commit 68b3d0c2).
