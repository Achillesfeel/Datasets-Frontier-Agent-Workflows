# `compact_reorient`

**After a chat is shrunk (compacted), it reminded Claude of the count and the skill list.**

| Born | Size | Versions | Now |
|---|---|---|---|
| 3 Dec 2026 | lines not recorded (its message was under 4,000 characters) | 2 shown (the second renames a skill) | Retired 8 Dec 2026, never installed. No replacement named |

## How it works

```text
chat is compacted
 │
 ├► switched off, or remote session? ─► stop quietly
 ▼
count past compactions in the chat record, add 1
 │
 ├► count 20 or more? ─► also say: offer a handover
 ▼
add the skill list after it (only the list is cut if too long)
 │
 ▼
note to Claude + count shown to the owner (never blocks)
```

## The numbers

| What | Before or without | After or with |
|---|---|---|
| Hook test cases passed (test setup) | not recorded | 23 of 23 |
| Marker text found only on marker lines (one 115 MB chat record, 2 Dec 2026) | not recorded | 14 of 14 marker lines, nowhere else |
| Marker written just after start-up hooks ran (same record) | not recorded | 14 of 14 compactions |

Why it was built (the motive, not a test of the hook):
- One chat compacted 13 times and held about 30 jobs.
- After compaction, the assistant stopped loading skills that fit the task.
- Source: retro of 2 Dec 2026, in number 4095.

Whether it helped Claude load skills or offer handovers was not measured.

## How it was tested

**1. Marker check, 2 Dec 2026**
- **Tested on:** one 115 MB chat record with 14 compactions
- **Against:** all other text in that record
- **Run by:** not recorded
- **Judged by:** where the marker text showed up, and when it was written
- **Result:** found only on the 14 marker lines; written after the hooks in 14 of 14
- **Falls short:** one chat only; shows the counting idea holds, not that the hook helps
- **Verdict:** thin
- **Source:** number 4095

**2. Hook test cases, date not recorded**
- **Tested on:** 23 test cases for this hook
- **Against:** expected behaviour of each case
- **Run by:** not recorded
- **Judged by:** pass or fail
- **Result:** 23 of 23, inside a full hook run of 843 of 843
- **Falls short:** no live firing was seen in the app
- **Verdict:** only shows that it runs
- **Source:** packet "What was measured"; built in commit 6f441e87, pull request #6

## Where it broke

- 8 Dec 2026: found never installed, so it was removed as a dead item (removal merged 11 Dec, pull request #48).
- Date not recorded: some notes still call it built or "kept, not installed". Fix not recorded.
- A lesson still says to use this retired hook instead of the dropped 100k cost-warning hook (ADR-0026).

## Worth keeping

Count compactions from the chat record: it survives restarts and needs no saved file (by design).
Reach for it if long chats lose track of skills, but test it live first.
Keep the size cap, the off switch and "if it fails, stay out of the way" (not proven live).

---

## The full record

**What it was for:**
After a compaction, it put back the compaction count and the skill map (number 4095).
The reasons: "a chat that compacted 13 times held about 30 jobs", and after compaction the assistant stopped loading skills that fit the task (retro of 2 Dec 2026, in number 4095).
The owner's words on the limit: they would say 20 compactions is the stop point.

**Fires on:**
SessionStart, only when `source` is `compact` (number 4095). No tools.
It exits quietly when `CLAUDE_CODE_REMOTE` is `true` (number 4095).

**Does:** note only. It never blocks or asks for permission, always exits 0 and keeps no file (number 4095).
It adds context after every compaction, and shows the count to the owner.
From compaction N ≥ S (20) it also tells Claude to offer a handover.
If there is neither a count nor a map, it says nothing.

**The words it says:**
To the chat, every time:
> Compaction {n} of {s} in this chat.

Added from the stop point, first version (number 4095):
> This chat has reached its stop point of {s} compactions. [the owner]'s rule: at the next safe point, offer him a handover (df:session-handoff) and a fresh chat; carry on here if he says so.

Added from the stop point, last version (number 3958):
> This chat has reached its stop point of {s} compactions. [the owner]'s rule: at the next safe point, offer him a handover (datasets-frontier:session-handoff) and a fresh chat; carry on here if he says so.

Then a blank line and the text of `skill-map.md` (number 4095).
If the map is too long, it is cut and ends:
> [skill map cut at {room} characters: the whole page is {mapFile}]

Shown to the owner (`systemMessage`): the count line. From the stop point it adds:
> Stop point reached: Claude will offer a handover and a fresh chat.

**Its settings and switch:**
Switch: `"compact-reorient": "off"` in `switches.json`, read by `Get-HookOff` in `guard-lib.ps1`. It exits at once and logs it (ADR-0018, number 4095).
Stop point: `stop-point` in `compact-limits.json`. Default 20, and any value that is not a whole number from 1 up falls back to 20 (number 4095).
Map: `skill-map.md` beside the hook, copied from the settings copy of `skill-map.md` (number 4095).
Size: context stays under 4,000 characters (3,999 max). Only the map is cut (number 4095).
Count: `compact_boundary` system lines in the transcript, not sidechain ones, plus 1 for the current compaction (number 4095).
Failure: a part it cannot read is left out (number 4095).

**How it went:**
2026-12-03: built with the skill map and a bare-agent launch script (commit 6f441e87), merged in PR #6 (commit ffb56ad3).
2026-12-08: skill name changed from `df:` to `datasets-frontier:` (number 3958; PR #42, commit 5cee3ada).
2026-12-08: removed as a dead item, never installed.
2026-12-11: removal of the hook source committed (commit 68b3d0c2), merged in PR #48 (commit 6bf8db8d).
No version shows it being weakened, made optional or split.

**What was measured:**
23 of 23 cases passed, inside an 843 of 843 hook run.
115 MB transcript read on 2 Dec: the marker text was on the 14 marker lines and nowhere else (number 4095).
Same transcript: in 14 of 14 compactions the marker was written just after the SessionStart hooks ran (number 4095).
One chat compacted 13 times and held about 30 jobs. This is the motive, not a test of the hook (number 4095).
Effect on skill loading or handovers: not measured.
Live firing in the app: not seen.

**What they ruled:**
No date given: the owner said they would put the stop point at 20 compactions. The retro had proposed offering from the second compaction, and they changed it.
8 December 2026: the owner said to remove the dead list too.
No date or exact words: they chose to drop the 100k cost-warning hook, and the lesson says to use this one instead (ADR-0026).

**State at the end:**
Retired. Removed on the owner's word on 8 Dec as a dead item, because it was not installed on any login.
Its helper, tests, `compact-limits.json` and `register-compact-hooks.py` went with it. They are in git history.
No replacement is named.
Some notes still describe it as built or "kept, not installed".

**Worth keeping:**
Worked in tests: 23 of 23 cases.
Counting from the transcript survives restarts and cannot drift, by design (number 4095). The 14-line check supports the marker match (number 4095).
The +1 for the marker not yet written rests on 14 of 14 compactions in one transcript (number 4095).
Design points: a capped size with only the map cut, fail-open behaviour, and an off switch (number 4095). The packet gives no live proof of these.
Went wrong: it was never installed or seen firing, so its purpose was never proven.

**Where:**
First: number 4095.
Best: number 3958 (my judgement: it differs only in the updated skill name).
Last: number 3958.
