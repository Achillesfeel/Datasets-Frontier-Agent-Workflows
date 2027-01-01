# `register.sh`

**An installer that sets up the `cloud-guard.sh` safety hook, so it can ask before risky commands.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 2026-11-29 | not recorded | 1 (number 4134) | not recorded as on; not wired into the setup script when added |

## How it works

```text
register.sh
 │
 ├─ with --check ─► prints the result only
 │
 └─ normal run
      │
      ▼
    copy cloud-guard.sh into Claude's hooks folder
      │
      ▼
    add one Bash check before tool use (timeout 15)
    to settings.json, keeping what is there
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Register checks passed (2026-11-29, conditions not recorded) | not recorded | 17 of 17 |

## How it was tested

**1. Register checks, 2026-11-29**
- **Tested on:** the installer; the test setup is not recorded
- **Against:** nothing recorded
- **Run by:** not recorded
- **Judged by:** checks passed
- **Result:** 17 of 17 passed; conditions not recorded
- **Falls short:** does not show that the hook helps, or that it ran in a live chat
- **Verdict:** only shows that it runs
- **Source:** commit b48af4a0; number 4134

## Where it broke

No failure on record.

## Worth keeping

It adds the hook entry while keeping existing settings. Reach for it to install `cloud-guard.sh`.
Use `--check` to only print the result.
No ruling from the owner is on record.

---

## The full record

register (`register.sh`) is not a hook but an installer: it copies `cloud-guard.sh` to the hooks folder in the home folder's `.claude` and adds one PreToolUse entry for Bash (timeout 15) to `settings.json`, keeping what is there; `--check` only prints the result (number 4134).
It was added with `cloud-guard.sh`, a hook that asks before a push to a default branch, a merge into one, a force push or a recursive delete outside scratch folders; proof given was 17/17 register checks, and it was not wired into the setup script (commit b48af4a0, 2026-11-29).
The only version is number 4134 (first and last), and the packet shows no ruling of the owner's on it and no record of it running in a live chat.
