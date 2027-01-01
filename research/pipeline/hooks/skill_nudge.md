# `skill_nudge`

**Adds a note when a chat runs a skill's script without first loading the skill. It never blocks.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 24 Dec 2026 as its own file (first built inside `prefetch_nudge.py`, date not recorded) | 157 lines at first and at most; 156 in the last | 3 | On |

## How it works

```text
Command runs (Bash or PowerShell) and names "scripts"
 │
 ▼
Switched off? ─────────────────► yes: say nothing
 │
 ▼
A script in a skill's scripts folder? ─► no: say nothing
 │
 ▼
Helper agent, or skill log unreadable? ─► yes: say nothing
 │
 ▼
Skill loaded, or already noted in this chat? ─► yes: nothing
 │
 ▼
Note: "check its steps with the Skill tool if needed"
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Hook starts a day, after the move to its own narrower file | 2,178 | about 235 |
| Time per call, first version inside the shared file (conditions not recorded) | 372 ms | 321 ms |
| Real commands that set off the first version | not recorded | 51 of 1,195 |

## How it was tested

**Nobody has measured whether chats follow the note.**

**1. Real commands, date not recorded**
- **Tested on:** 1,195 real commands, first version
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** how often it fired, and on what
- **Result:** 51 fired, all of them skill scripts
- **Falls short:** does not show missed cases, or that the note helps
- **Verdict:** thin
- **Source:** hook record; no commit or number given

**2. Fewer starts, date not recorded**
- **Tested on:** hook starts per day
- **Against:** the wider wiring before it
- **Run by:** not recorded
- **Judged by:** number of starts
- **Result:** 2,178 cut to about 235 a day
- **Falls short:** how it was counted is not recorded; says nothing about whether the note helps
- **Verdict:** thin
- **Source:** hook record; the split is commit 5201529a

**3. Time per call, date not recorded**
- **Tested on:** first version, inside `prefetch_nudge.py`
- **Against:** an earlier timing
- **Run by:** not recorded
- **Judged by:** milliseconds per call
- **Result:** 372 ms before, 321 ms after
- **Falls short:** conditions not recorded; not a timing of the separate file
- **Verdict:** thin
- **Source:** hook record; no commit or number given

**4. Code tests, date not recorded**
- **Tested on:** first version, inside the shared file
- **Against:** expected behaviour; old nudge tests also re-run
- **Run by:** not recorded
- **Judged by:** pass or fail
- **Result:** 26 of 26 passed, and the old tests still passed
- **Falls short:** does not show the note helps
- **Verdict:** only shows that it runs
- **Source:** hook record; no commit or number given

**5. Code review, date not recorded**
- **Tested on:** the hook's code
- **Against:** nothing
- **Run by:** a Sonnet model
- **Judged by:** gaps found, then tests that failed before their fixes
- **Result:** 9 more tests, each failing before its fix
- **Falls short:** does not show the note helps
- **Verdict:** only shows that it runs
- **Source:** hook record; no commit or number given

## Where it broke

- Why it was built: Claude ran skill scripts by path without loading the skills. It skipped the steps on their pages. The owner approved building the hook on 12 Dec 2026 (a private record, number 4609).
- Found by 24 Dec 2026: sharing a file meant a switched-off reminder still started on every read, search, command and message. Fixed by the split (commit 5201529a).
- Date not recorded: a review found gaps in the code. Fixed, with 9 tests.

## Worth keeping

- The narrow start filter: use it when a hook only cares about a few commands.
- One note per chat and skill: use it to stop repeat reminders.
- If something goes wrong it stays out of the way: use this for advice-only hooks.

---

## The full record

**What it was for:** A note when a chat runs a skill's script without having loaded the skill, because the owner said that no skills were ever being used; on 12 Dec 2026 the owner said yes, to build it. Claude had run Prefetch and Bare Agents scripts by path, skipping the steps on their pages (number 4609).
**Fires on:** PostToolUse, Bash and PowerShell, only for commands naming `scripts` (an `"if"` filter) (number 4613). **Does:** note only, never blocks. It fires when a command runs a script in a skill's `scripts` folder and this chat's skill log shows no load; once per skill per chat; none for helper agents (number 4613). It says nothing if the log cannot be read (number 4613).
**The words it says:** "A script from {name} ran without a matching skill load. Check its relevant steps with the Skill tool if needed." (same in numbers 3587 and 4613)
**Its settings and switch:**
- Off: `"skill-nudge": "off"` in `switches.json` beside the script. A missing or unreadable file means on (number 4613).
- Skill log: `SKILL_LOG_FILE`, else `"log"` in `skill-log.json`, else `skill-loads.tsv` under the user's home (number 4613).
- Store: 1 empty file per chat and skill; `SKILL_NUDGE_STORE` overrides the place (number 4613).

**How it went:**
- Date not given: first built as a skill nudge inside `prefetch_nudge.py`. It also noted a turn of 5 or more tool calls that loaded no skill.
- 23 Dec 2026: the Prefetch half was switched off, but the hook still started on every read, search, command and message.
- 24 Dec 2026: split into its own file, starting only on commands naming a scripts folder; `install.py` removes the old entries (commit 5201529a). The number 4613 header dates the split the same day.
- 24 Dec 2026: header gained the owner's quote (number 4609).
- 24 Dec 2026: header dropped the line about a chat open across the install hearing a second note (number 4613). The code is unchanged in the diff.
- 24 Dec 2026: later commits note when the old switch key can go (3430a11f) and reword old choices treated as fixed rulings (42afa4d1). The packet does not say either changed this hook.
- 25 Dec 2026: live on the 3 logins in place of `prefetch-nudge`.

**What was measured:**
- Tests: 26 of 26 passed, and the old nudge tests still passed (first version, inside `prefetch_nudge.py`).
- 51 of 1,195 real commands fired the first version, all of them skill scripts.
- Time per call: 372 ms before, 321 ms after (first version).
- Hook starts: 2,178 cut to about 235 a day (the narrowed replacement).
- A Sonnet review led to 9 more tests that were red before their fixes.
- Prefetch half, not this note: followed 0 times in 29 of the owner's chats (number 4613).
- Whether chats follow the skill note: not measured.

**What they ruled:**
- 12 Dec 2026: the owner said yes, to build it (number 4609).
- 8 Dec 2026, about the prefetch nudge, not this note: the owner said it was the most cost-saving tool they had made.

**State at the end:** On. Live on the 3 logins since 25 Dec 2026. An undated "open" lesson says "Not installed", from the pull request text about the earlier `prefetch_nudge.py` form. Whether it overlaps the plugin's lanes and route hooks was left unchecked.

**Worth keeping:**
- Worked: a narrow `"if"` filter, cutting starts from 2,178 to about 235 a day.
- Worked: every fire in the first version's sample was a real skill script, 51 of 1,195 commands.
- Worked: a fresh Sonnet review found gaps, giving 9 red-first tests.
- Worked, by design: once per chat and skill through exclusive file creation, and fail-open with exit 0 (number 4613).
- Went wrong: sharing a file with the Prefetch reminder meant a switched-off feature still started on every read, search, command and message (commit 5201529a).
- Not shown: that the note changes what a chat does. No follow rate is in the packet.

**Where:** first number 3587; best number 4613 (my pick: last version, same code, fullest accurate header); last number 4613.
