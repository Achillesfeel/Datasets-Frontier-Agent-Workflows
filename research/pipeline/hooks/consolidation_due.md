# `consolidation-due`

**At session start, it reminded the owner that the three-weekly tidy-up of notes was due.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 5 Dec 2026 | 102 lines at first, at most 172 | 8 | Retired 28 Dec 2026. The replacement is not named |

Why it was retired: the notes it gathered had moved elsewhere from 22 Dec, and the owner judged the new one simpler and better.

## How it works

```text
session starts
  │
  ├─ switched off, or a helper agent? ──► say nothing
  ├─ already said today on this login? ─► say nothing
  ▼
read the date of the last tidy-up
  ├─ under 21 days old ─────────────────► say nothing
  ├─ none yet, before 26 Dec 2026 ──────► say nothing
  ▼
note: "the consolidation is due" + the command to type
  (a note only, never blocks; any error is silent)
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Reminder and gather tests together, 12 Dec | Old scripts: 78 passed, 4 failed | New scripts: 83 of 83 |
| File-lock tests across several hooks, 11 Dec (this hook's figure not recorded) | 3/4, 3/4 and 2/4 | 4/4 each |

Whether the reminder got the tidy-up done was not measured. How often it fired was not measured.

## How it was tested

No test on record shows whether it helped.

**1. Reminder and gather tests, 12 Dec 2026**
- **Tested on:** `test_consolidation.py`
- **Against:** the old scripts
- **Run by:** a test script; who ran it is not recorded
- **Judged by:** tests passed
- **Result:** 78 passed and 4 failed on the old, 83 of 83 on the new
- **Falls short:** also covers the gather, so the reminder's share is unknown. Does not show it helps
- **Verdict:** only shows that it runs
- **Source:** commit c32fe1af

**2. File-lock tests, 11 Dec 2026**
- **Tested on:** several hooks sharing state between logins
- **Against:** the hooks before the fix
- **Run by:** not recorded
- **Judged by:** tests passed out of 4
- **Result:** 3/4, 3/4 and 2/4 before; 4/4 each after
- **Falls short:** which figure belongs to this hook is not recorded
- **Verdict:** thin
- **Source:** commit 595e69f2

**3. Installer tests, 12 Dec 2026**
- **Tested on:** the installer
- **Against:** nothing
- **Run by:** not recorded
- **Judged by:** tests passed
- **Result:** 14 of 14
- **Falls short:** says nothing about whether the reminder helps
- **Verdict:** only shows that it runs
- **Source:** commit c32fe1af

## Where it broke

- 11 Dec: logins could lose each other's once-a-day entry. Fixed the same day, though another record says "not installed".
- 11 Dec: a fresh install put old, unfixed hooks back. Fixed by making the installed copy the source.
- 12 Dec: default folders pointed at an old user. Fixed.
- Date not recorded: app chats could be put under the wrong account. No fix shown.
- By 28 Dec: the tidy-up had never run to the end. With no earlier run, the default first due date was only 26 Dec, so this says little about the reminder.

## Worth keeping

- One file lock and a whole-file swap for state shared between logins. It waits at most 2 s, then goes ahead.
- Build default folders from the current user's home (`Path.home()`).

---

## The full record

**What it was for:** the owner said they would rather set it to 30 days, with a scheduled reminder to run the consolidation of the md files across all projects, which then decides the global MD changes (number 4036).
It was built as a session-start note every 3 weeks, not 30 days (number 4036).

**Fires on:** SessionStart, no tools (number 4036). A later catalogue lists clear, resume and startup.
**Does:** note only. It never asks or blocks (number 4590).
- Due when the stamp file's date is 21 or more days old. With no stamp, due from 2026-12-26 (number 4036).
- At most once a day for each login. Helper agents get nothing (number 4036).
- Always exits 0. Any failure is silent (number 4036).

**The words it says:**
`{how}` is either `{since} days since the last one, on {date}` or `it has never been run`.

First version (number 4036):
```
The three-weekly consolidation is due: {how}.
Chat logs older than 30 days are deleted.
Tell [the owner] in your first reply that the consolidation is due.
The command he types: python "[folder]/consolidate.py" gather
It gathers every CANDIDATES.md and COMPLETED.md and starts no agent.
This is a note, not a block.
```
Last version (number 4590):
```
The three-weekly consolidation is due: {how}.
Tell [the owner] in your first reply that the consolidation is due.
The command he types: python "[folder]/consolidate.py" gather
It gathers every LESSONS.md, CANDIDATES.md and COMPLETED.md and starts no agent.
This is a note, not a block.
```

**Its settings and switch:**
- `consolidation-due.json` beside the script, all keys optional: `stamp`, `days` (21), `first_due` (2026-12-26), `command` (number 4036).
- Default stamp: `CONSOLIDATION-LAST.txt`, in a work folder under the user's home in the last version (number 4590).
- Switch: `"consolidation-due": "off"` in `switches.json` or in its own json (number 4036).
- Test variables: `CONSOLIDATION_STAMP`, `CONSOLIDATION_TODAY`, `CONSOLIDATION_DUE_STATE` (number 4036).

**How it went:** (version dates are "first seen")
- 5 Dec: first version, source added to the repo (number 4036, commit 37ac7c82).
- 7 Dec: the words now include LESSONS.md, as the gather began reading it. Reminder noted as live (number 3992, commit 74e037f9).
- 8 Dec: only the example login name in the docstring changed (number 3935).
- 11 Dec: grew from 102 to 172 lines. A file lock and whole-file swap stop logins losing each other's once-a-day entry (number 3905, commit 595e69f2).
- 11 Dec: the installed copy became the source, because a fresh install had been putting back the pre-fix hooks (commit 595e69f2).
- 12 Dec: defaults moved from the old Windows user's folder to the current user's home (number 3880, commit c32fe1af).
- 13 Dec: example login changed after one login was deleted (number 3724, commit 61e6cd32).
- 13 Dec: installed on the 3 logins on the owner's card.
- 22 Dec: the line "Chat logs older than 30 days are deleted." was removed (number 3579). The commit of that date reads "Keep startup and hook advice scoped to the active request" (commit 75fb7131).
- 24 Dec: docstring only, wording saying the owner had picked it became "It is" (number 4590). This fits the rewording of old choices treated as rulings (commit 42afa4d1).
- 28 Dec: retired.
- It was not split or newly made optional. The off switch was there from the first version (number 4036).

**What was measured:**
- `test_consolidation.py` on 12 Dec: 78 passed and 4 failed on the old scripts, 83 of 83 on the new. It covers the gather as well as the reminder (commit c32fe1af).
- Installer tests on 12 Dec: 14 of 14 (commit c32fe1af).
- 11 Dec file-lock tests across several hooks: 3/4, 3/4 and 2/4 before, 4/4 each after. The packet does not say which figure is this hook's (commit 595e69f2).
- Whether the reminder got the consolidation run, and how often it fired: not measured.

**What they ruled:**
- Date not given: the owner said they would rather set it to 30 days, with a scheduled reminder to run the consolidation of the md files across all projects, which then decides the global MD changes (number 4036).
- 8 Dec (date from the Lessons rows): the owner said the consolidation-due reminder is kept (H1003).
- 11 Dec, card: "My small fixes" (commit c32fe1af).
- 13 Dec, card: "Install all 4".
- 28 Dec: the owner agreed to retire the old one because the new one is simpler and better.

**State at the end:** retired on 28 Dec by the owner.
- The reason given: the notes it gathered had gone to the conventions and failures pages from 22 Dec.
- It "never ran to the end": there was no `CONSOLIDATION-LAST.txt`.
- "The new one" is not named in the packet. Whether it was removed from each login is not stated.
- Code: in git history at commit d04c41c.

**Worth keeping:**
- Worked: one lock and a whole-file swap for state shared between logins. It waits at most 2 s, then goes ahead (number 3905; tests in commit 595e69f2).
- Worked: defaults built from `Path.home()`. Wrong before: they pointed at the old Windows user (commit c32fe1af).
- Went wrong: the login label comes from the `.claude` folder, so app chats can be put under the wrong account. No fix is shown applied.
- Went wrong: repo sources fell behind the installed copies, and a fresh install undid fixes (commit 595e69f2).
- Went wrong: the consolidation it reminded about was never completed.
- Records disagree: Lessons rows call an 11 Dec consolidation-due fix "not installed". Commit 595e69f2 says it was fixed and installed 11 Dec 11:15.

**Where:** first number 4036; best number 4590 (my pick: it has the lock, the home defaults and the shorter note); last number 4590.
