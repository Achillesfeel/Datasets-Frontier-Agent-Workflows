# switch
**switch (`switch.ps1`) is a helper, not a hook:** `Get-HookOff` is the shared on/off check (ADR-0018) that hooks call first, returning true, and logging `<time> <hook> off` to `hooks.log`, only when `switches.json` holds that hook's key once with exactly `"off"` (number 1433).
Worth reusing: anything else, including a missing or broken file, leaves the hook ON; the owner sets the switch, guarded by scratch-guard and repo-watch (number 1438); tests of corrupt, missing, duplicate and differently cased values left the hook on.
Where: first number 1433, last and best-documented number 1438 (same code; only the comment changed, to say guard-lib.ps1 keeps its own copy, though commit c3d917f0's message says guard-lib loads it from switch.ps1).
