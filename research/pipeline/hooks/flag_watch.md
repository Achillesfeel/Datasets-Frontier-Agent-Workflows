# `flag_watch`

**Warns you when a hidden Claude Code setting that can change effort or model is switched on.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 11 Dec 2026 (first source on record) | 40 lines at first, at most 50 | 6 | Unclear if running. A note says no documented hook ran on 31 Dec |

## How it works

```text
Chat starts, resumes or clears (compact is skipped)
  │
  ▼
Switched off? ──► yes: stop
  │ no
  ▼
Read this login's own saved settings
  │
  ▼
Any of 5 watched flags on? ──► no: stay quiet
  │ yes
  ▼
New or changed for this login? ──► no: stay quiet
  │ yes
  ▼
Show a note (never blocks or changes anything)
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Proof test, 11 Dec 2026: old code against the fix | 2 of 6 passed | 6 of 6 passed |

## How it was tested

**1. Proof test of the fix, 11 Dec 2026**
- **Tested on:** reading each login's own flags (the 6 checks are not listed)
- **Against:** the old code
- **Run by:** not recorded
- **Judged by:** checks passed out of 6
- **Result:** old 2 of 6, fix 6 of 6. Test conditions not recorded
- **Falls short:** does not show that a warning helps anyone
- **Verdict:** only shows that the code runs and passes its checks
- **Source:** commit 595e69f2 (number 3907)

Nobody measured how often it warned, or whether a warning helped.

## Where it broke

- Until 11 Dec 2026: read one login's flags for every login. Fixed.
- Until 11 Dec 2026: installed copy had no saved source, so a reinstall would lose it. Fixed.
- 12 Dec 2026: message still said effort was locked when it no longer was. Fixed (adec3254).
- Date not recorded: its login labels can't show which account an app chat bills. Fix not recorded.
- Date not recorded: the automatic repo checks did not run its on/off switch tests. Fix not recorded.

## Worth keeping

Read only the running login's own settings, with no fallback to another's.
Warn, never reset: the next sync overwrites a reset.
Speak only on a new or changed flag, for less noise (effect not measured).

---

## The full record

**What it was for:** warn when a cached Claude Code feature flag that touches effort or model is switched on (number 3907). No words from the owner on its purpose.
**Fires on:** SessionStart: startup, resume, clear. It ignores compact from number 3633. **Does:** note only (systemMessage), never asks or blocks, exits 0 and stays silent on any error.
Condition: any watched flag is on in this login's state file, `cachedGrowthBookFeatures` (number 3907).
State file: `.claude.json` in the folder named by `CLAUDE_CONFIG_DIR` if that variable is set, else the `.claude.json` in the home folder (number 3907).
Watched: `tengu_grey_step2` (.enabled), `tengu-fable-off-switch` (.activated), `tengu_crystal_beam` (.budgetTokens), `tengu_fennel_kite_model` (truthy), `tengu-model-error-overrides` (truthy) (number 3907).
From number 3609 it speaks once per login, when a flag first appears or its value changes (number 3580).
**The words it says:**
First (number 3907): "Flag watch: <flags> is on in the flag cache. Check the effort shown for this chat. Effort is locked by CLAUDE_CODE_EFFORT_LEVEL in settings.json."
Last (number 3580, wording from number 3772): "Flag watch: <flags> is on in the flag cache. Check the effort shown for this chat. It starts at the level the launch set; change it with /effort."
`<flags>` is the flag names joined by ", ".
**Its settings and switch:** `"flag-watch": "off"` in `switches.json`, or remove its entry from settings.json (number 3580). The repo's entries were in a template `settings.json`. From number 3633 it uses `notice_state.py` beside it to remember what it has said; if that fails to load, it warns every time a flag is on.
**How it went:**
11 Dec 2026: fixed to read each login's own flags instead of only one login's; first source in the repo (number 3907, commit 595e69f2). Installed on the owner's card.
12 Dec: stopped saying effort is locked, as parity no longer writes the variable (number 3772, adec3254).
13 Dec: one login removed from the docstring after the account was deleted (number 3728, 61e6cd32). A card installed flag-watch among 4 items on 3 logins.
21 Dec: weakened: skips compact, and repeats of an unchanged flag only on startup or clear. Also marks the clock's "minute" notice (number 3633, 79cd2354).
22 Dec: weakened: once per login per new or changed flag, with no repeat on startup or clear (number 3609, 75fb7131).
23 Dec: clock marking removed, as the clock stopped using notice_state.py (number 3580, e0d92880).
**What was measured:** flag-watch proof test: 2/6 on the old source, 6/6 on the fix (commit 595e69f2). A note from one login that the effort variable refused `/effort max` 4 times on another login concerns the setting, not this hook. Nothing on how often the hook warned or whether a warning helped.
**What they ruled:**
11 Dec 2026, 11:12, card answer: the owner picked the recommended option, to install all 8 (the set included the flag-watch fix).
13 Dec 2026, 4:35 pm, card answer: the owner chose to install all 4 (flag-watch is in the list given with it).
On the effort setting, not this hook: the owner said their choice should override it, and that the setting must never lock them out of choosing.
Warn-only as a recorded decision (R-030): proposed, to be accepted only on their word; no acceptance found.
**State at the end:** unclear whether it was running. The source stands at number 3580. Its README row was cut on 21 Dec by `79cd235`, the commit that combined advisory checks. A lesson says that on 31 Dec all four logins had `disableAllHooks` true, no hook entry and no hooks folder, so no documented hook ran. The catalogue lists it with "yes | yes".
**Worth keeping:**
Worked: reading the running login's own state file, with no fallback to another login's (number 3907; 2/6 → 6/6, 595e69f2).
Worked: warn only and never reset, because "a reset is overwritten at the next sync" (number 3907).
Worked: staying quiet on compact and on unchanged flags (number 3580). This is a design choice; its effect was not measured.
Went wrong: it read only one login's flags for every login until 11 Dec.
Went wrong: its message claimed effort was locked after that stopped being true (adec3254).
Went wrong: the installed copy had no source in the repo, so a reinstall would have lost it.
Went wrong: its login labels cannot be trusted to show which account an app chat bills.
Went wrong: CI did not run its switch tests.
**Where:** first number 3907; best number 3580 (my judgement: own-login read, correct wording, quietest); last number 3580.
