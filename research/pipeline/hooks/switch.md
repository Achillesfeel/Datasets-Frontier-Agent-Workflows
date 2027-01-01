# `switch.ps1`

**It checks whether the owner has switched a hook off.**

| Born | Size | Versions | Now |
|---|---|---|---|
| Date not recorded (first number 1433) | Not recorded | Total not recorded. Numbers 1433 and 1438 hold the same code, with a changed comment | In use as a shared helper (`Get-HookOff`) |

## How it works

```text
hook starts
    │
    ▼
Get-HookOff reads switches.json  ◄─ owner sets it
    │
    ├─ hook's name there once, exactly "off"
    │      └─► log "<time> <hook> off" in hooks.log ─► true
    │
    └─ anything else, or file missing or broken
           └─► hook stays ON
```

The owner's switch is guarded by `scratch-guard` and `repo-watch` (number 1438).

## The numbers

No measurement on record.

## How it was tested

**1. Bad switch values, date not recorded**
- **Tested on:** corrupt, missing, duplicate and differently capitalised values
- **Against:** nothing recorded
- **Run by:** not recorded
- **Judged by:** whether the hook stayed on
- **Result:** the hook stayed on in these cases
- **Falls short:** shows it fails safely, not that it helps anyone. Number of cases and test conditions are not recorded
- **Verdict:** thin
- **Source:** packet summary for `switch`; exact test file not recorded

## Where it broke

No failure on record.

## Worth keeping

Keep the rule that anything unclear leaves the hook on. Use it when a hook needs an off switch.
When tracing code, check `guard-lib.ps1`: the comment says it keeps its own copy of this check.
Commit `c3d917f0` says it loads the check from `switch.ps1`. The two records disagree.

---

## The full record

**switch (`switch.ps1`) is a helper, not a hook:** `Get-HookOff` is the shared on/off check (ADR-0018) that hooks call first, returning true, and logging `<time> <hook> off` to `hooks.log`, only when `switches.json` holds that hook's key once with exactly `"off"` (number 1433).
Worth reusing: anything else, including a missing or broken file, leaves the hook ON; the owner sets the switch, guarded by scratch-guard and repo-watch (number 1438); tests of corrupt, missing, duplicate and differently cased values left the hook on.
Where: first number 1433, last and best-documented number 1438 (same code; only the comment changed, to say guard-lib.ps1 keeps its own copy, though commit c3d917f0's message says guard-lib loads it from switch.ps1).
